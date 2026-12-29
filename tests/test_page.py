"""Keeps the sandbox page (docs/index.html) in step with the bot."""

import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from doomsday_bot import sandbox
from doomsday_bot.config import Config

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")


def test_page_runs_the_same_python_as_the_bot():
    """Every module the page embeds is byte-for-byte the package's file."""
    run = subprocess.run([sys.executable, str(ROOT / "tools" / "build_sandbox.py"), "--check"],
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    embedded = dict(re.findall(r'<script type="text/x-python" data-path="doomsday_bot/([a-z_]+\.py)">\n(.*?)</script>',
                               PAGE, re.S))
    assert {"service.py", "scoring.py", "puzzles.py", "metagame.py", "sandbox.py", "db.py"} <= set(embedded)
    for name, src in embedded.items():
        assert src == (ROOT / "doomsday_bot" / name).read_text(encoding="utf-8"), name


def test_bot_help_lists_every_command():
    from doomsday_bot.bot import DoomsdayCog
    names = {c.name for c in DoomsdayCog.df.commands}
    for name in names:
        assert f"<code>/df {name}</code>" in PAGE, name
    assert "<code>/pile</code>" in PAGE


def test_handle_round_trip():
    sb = sandbox.sample(Config(timezone="UTC"), date(2026, 12, 21))
    st = json.loads(sb.handle("state"))["state"]
    assert st["board"]["format"] == "Timeless"
    assert st["opponent_credit"]["source_name"] == "Metaconfluence"
    assert st["board"]["opponent_detail"]["in_play"]
    left = dict(st["deck_left"])  # the card grid's cards and copies left
    assert left and all(n > 0 for n in left.values()) and "Brainstorm" in left
    assert 'id="cardgrid"' in PAGE and "setupPicker" in PAGE
    # The rules check decides each pile when it's sent; anyone can appeal.
    assert json.loads(sb.handle("practice", json.dumps({"n": 1})))["ok"]
    assert json.loads(sb.handle("play_as", json.dumps({"name": "sam"})))["ok"]
    out = json.loads(sb.handle("submit", json.dumps({"cards": ["Daze", "Daze", "Consider", "Thassa's Oracle", "Unearth"], "line": "x"})))
    sid = max(p["id"] for p in out["state"]["piles"])
    pile = next(p for p in out["state"]["piles"] if p["id"] == sid)
    assert pile["status"] == "accepted" and pile["decided_by"] == "engine"
    assert ["sam", pile["rules"]["score"]["total"]] in out["state"]["week"]
    assert json.loads(sb.handle("play_as", json.dumps({"name": "jo"})))["ok"]
    out = json.loads(sb.handle("appeal", json.dumps({"id": sid, "reason": "misses Daze"})))
    assert out["ok"] and next(p for p in out["state"]["piles"] if p["id"] == sid)["appeals"] == [{"by": "jo", "reason": "misses Daze"}]
    assert not json.loads(sb.handle("appeal", json.dumps({"id": sid})))["ok"]  # once per person
    out = json.loads(sb.handle("rule", json.dumps({"id": sid, "verdict": "rejected"})))
    assert not out["ok"] and out["error"] == "Only admins can do that."
    # saving and loading the table keeps everything
    from doomsday_bot.db import Database
    again = sandbox.Sandbox(Database(":memory:", sb.export()), Config(timezone="UTC"))
    assert again.state()["piles"] == sb.state()["piles"]


def test_credits_cover_every_deck():
    c = sandbox.credits()
    assert len(c["decks"]) == 21
    assert all(d["list"].startswith("https://moxfield.com/decks/") for d in c["decks"])
    assert all(d["page"].startswith("https://metaconfluence.com/") for d in c["decks"])


def test_page_actions_exist():
    """Every action the page sends is one the sandbox answers."""
    sent = set(re.findall(r'act\("([a-z_]+)"', PAGE))
    assert sent
    src = (ROOT / "doomsday_bot" / "sandbox.py").read_text()
    for action in sent:
        assert f'"{action}":' in src, action


def test_test_puzzles_on_the_page():
    sb = sandbox.Sandbox(__import__("doomsday_bot.db", fromlist=["Database"]).Database(":memory:"), Config(timezone="UTC"), date(2026, 12, 21))
    out = json.loads(sb.handle("practice", json.dumps({"n": 4})))
    assert out["ok"] and out["state"]["board"]["practice"] == 4 and len(out["state"]["practice_list"]) == 14
    out = json.loads(sb.handle("submit", json.dumps({"cards": ["Brainstorm", "Thassa's Oracle", "Thassa's Oracle", "Polluted Delta", "Unearth"], "line": "two oracles"})))
    assert out["ok"], out
    assert out["state"]["piles"][0]["rules"]["verdict"] == "works"
    out = json.loads(sb.handle("daily"))
    assert out["ok"] and "practice" not in out["state"]["board"]
    assert 'id="testlist"' in PAGE and "data-copy" in PAGE


def test_random_puzzles():
    from doomsday_bot import engine
    sb = sandbox.Sandbox(__import__("doomsday_bot.db", fromlist=["Database"]).Database(":memory:"), Config(timezone="UTC"), date(2026, 12, 21))
    sb.post()
    today, seen = sb.board(), []
    for _ in range(3):
        out = json.loads(sb.handle("random"))
        b = out["state"]["board"]
        assert out["ok"] and b["random"] and b["title"] == "Random puzzle" and engine.winnable(b)
        seen.append(json.dumps(b, sort_keys=True))
    assert len(set(seen)) == 3
    # the page checks one with the compiled search first, then says which it was
    from doomsday_bot import puzzles, solver
    d = json.loads(solver.handle(json.dumps({"do": "random"})))
    assert d["least"] == puzzles.LEAST and d["plan"]["boards"]
    assert json.loads(sb.handle("random", json.dumps({"n": d["n"]})))["state"]["board"] == json.loads(json.dumps(puzzles.random_board(d["n"])))
    assert json.loads(sb.handle("daily"))["state"]["board"] == json.loads(json.dumps(today))  # the day's own board is still there
    practice_tab = PAGE.split('id="view-practice"')[1].split('id="view-solver"')[0]
    assert practice_tab.index('id="random"') < practice_tab.index('id="testlist"')  # at the top


def test_a_saved_table_moves_on_to_today():
    from doomsday_bot import puzzles
    from doomsday_bot.db import Database
    cfg = Config(timezone="UTC")
    load = lambda sb, today: (lambda t: (t.catch_up(today), t)[1])(sandbox.Sandbox(Database(":memory:", sb.export()), cfg))
    sb = sandbox.Sandbox(Database(":memory:"), cfg, date(2026, 12, 27))
    sb.post()
    same = load(sb, "2026-12-27")
    assert same.day == "2026-12-27" and same.board() == json.loads(json.dumps(puzzles.deal("2026-12-27", "Timeless")))
    sb.random()  # a random puzzle is still up if you reload the same day, but not the next
    assert load(sb, "2026-12-27").board().get("random")
    later = load(sb, "2026-12-29")
    assert later.day == "2026-12-29" and later.board() == json.loads(json.dumps(puzzles.deal("2026-12-29", "Timeless")))
    sb.next_day(5)
    assert load(sb, "2026-12-28").day == "2026-12-28"  # and skipping ahead doesn't last
    # a board from before the puzzles changed is dealt again, unless you've played it
    old = {**puzzles.generate("2026-12-28", "Timeless", 99), "title": "old"}
    for played in (False, True):
        sb = sandbox.Sandbox(Database(":memory:"), cfg, date(2026, 12, 28))
        sb.post()
        sb.db.save_puzzle("2026-12-28", old, "generator")
        if played:
            sb.submit(["Doomsday", "Dark Ritual", "Dark Ritual", "Polluted Delta", "Polluted Delta"], "x")
        assert (load(sb, "2026-12-28").board()["title"] == "old") == played


def test_no_leaderboard_or_players_on_the_page_for_now():
    markup = PAGE.split("<body>")[1].split("<!-- PYTHON:BEGIN")[0].split("The Discord bot's commands")[0]
    assert not re.search(r"leaderboard|moderator|appeal|admin", markup, re.I) and 'id="who"' not in PAGE and 'id="lb"' not in PAGE


def test_core_cards_are_pinned_on_the_page():
    assert 'id="pinnedgrid"' in PAGE and "S.core_cards" in PAGE


def test_better_pile_is_kept_with_the_pile():
    sb = sandbox.sample(Config(timezone="UTC"), date(2026, 12, 21))
    sb.practice(1)
    sb.submit(["Brainstorm", "Consider", "Ponder", "Daze", "Dark Ritual"], "test")
    sid = sb.piles()[-1]["id"]
    out = json.loads(sb.handle("better", json.dumps({"id": sid})))
    pile = next(p for p in out["state"]["piles"] if p["id"] == sid)
    assert out["ok"] and pile["better"] and pile["better"]["score"]["total"] > pile["better"]["yours"]


def test_better_pile_shows_its_points_and_stale_hints_are_dropped():
    assert "${pointsRow(x.score)}" in PAGE
    sb = sandbox.sample(Config(timezone="UTC"), date(2026, 12, 21))
    sb.practice(1)
    sb.submit(["Brainstorm", "Consider", "Ponder", "Daze", "Dark Ritual"])  # no explanation needed
    sid = str(sb.piles()[-1]["id"])
    sb.better(int(sid))
    sb.save()
    assert sandbox.Sandbox(sb.db, sb.base).s["better"][sid]
    sb.s["better"][sid]["score"]["total"] += 1  # as if an older, buggy check had scored it
    sb.save()
    assert sid not in sandbox.Sandbox(sb.db, sb.base).s["better"]


def test_solver_tab_is_wired_up():
    for part in ('id="tab-solver"', 'id="view-solver"', "def solve(message):", 'data-path="doomsday_bot/solver.py"'):
        assert part in PAGE


def test_piles_say_how_many_cards_they_leave():
    """The note under the points matches the last step of the line, for piles that leave some cards and piles that leave none."""
    from doomsday_bot import engine
    from tests.test_engine import board
    assert "left in your deck</b> when Oracle's trigger resolves" in PAGE
    for pile in (["Brainstorm", "Thassa's Oracle", "Thought Scour", "Unearth", "Watery Grave"], ["Consider", "Thassa's Oracle", "Narcomoeba", "Unearth", "Daze"]):
        r = engine.check(board(), pile)
        if r["verdict"] == engine.WORKS:
            n = r["score"]["left"]
            assert f"sees {'no cards' if not n else '1 card' if n == 1 else f'{n} cards'} in your library with devotion {r['score']['devotion']}" in r["steps"][-1]


def test_card_pictures_can_be_carried_over():
    """The claude.ai copy can't load pictures, so it takes a file. The button that saves one is off the public page for now."""
    assert PAGE.count('kind !== "doomsday-cards"') == 1
    assert '<details class="fold" id="pics" hidden>' in PAGE and "pics-save" not in PAGE


def test_screenshot_button_starts_hidden():
    """It only shows where the page can ask Claude, which the GitHub Pages site can't."""
    assert '<button id="sv-shot" hidden>' in PAGE and "if (!window.claude?.use) return;" in PAGE


def test_pyodide_comes_from_the_right_place():
    """claude.ai blocks the CDN, so the artifact loads its own copy; GitHub Pages uses the CDN."""
    assert 'window.claude?.use ? new URL("pyodide/", document.baseURI).href : "https://cdn.jsdelivr.net/pyodide/' in PAGE


def test_a_pile_stays_with_the_board_it_was_built_for():
    from datetime import date
    from doomsday_bot import practice, sandbox
    from doomsday_bot.config import Config
    sb = sandbox.sample(Config(timezone="UTC"), date(2027, 1, 6))
    sb.practice(1)
    _, good, _ = practice.get(1)
    sb.submit(good)
    (mine,), points = sb.piles(), sb.leaderboard("all")
    assert mine["rules"]["score"]["total"] == 100 and dict(points)["liam"] == 100
    sb.practice(4)
    assert not sb.piles()  # it isn't a pile for this board
    sb.set_setting("points_accepted", 80)  # recounts every day
    assert sb.leaderboard("all") == points and sb.s["settings"]["points_accepted"] == 80
    again = sandbox.Sandbox(sandbox.Database(":memory:", sb.export()), Config(timezone="UTC"))  # and it's saved
    again.practice(1)
    assert again.piles()[0]["rules"] == mine["rules"] and again.leaderboard("all") == points


def test_the_code_runs_on_the_oldest_python_the_readme_promises():
    """The same kind of quote inside an f-string's braces only works from Python 3.12."""
    import pathlib
    import sys
    import tokenize
    import pytest
    if sys.version_info < (3, 12):
        pytest.skip("this Python would already have refused it")
    root = pathlib.Path(__file__).resolve().parent.parent
    for path in (*root.glob("doomsday_bot/*.py"), *root.glob("tools/*.py")):
        quotes = []
        with open(path, "rb") as f:
            for t in tokenize.tokenize(f.readline):
                if t.type == tokenize.FSTRING_START:
                    assert t.string[-1] not in [q[-1] for q in quotes if len(q) == 1], (path.name, t.start)
                    quotes.append(t.string.lstrip("rRfFbBuU"))
                elif t.type == tokenize.FSTRING_END:
                    quotes.pop()
                elif t.type == tokenize.STRING and quotes and len(quotes[-1]) == 1:
                    assert not t.string.lstrip("rRbBuU").startswith(quotes[-1]), (path.name, t.start)


def test_the_page_check_ignores_how_the_search_was_zipped():
    """Another Python can zip the same search into different bytes, which isn't an out-of-date page."""
    import base64
    import gzip
    import pathlib
    import re
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
    import build_sandbox as tool
    page = tool.PAGE.read_text(encoding="utf-8")
    wasm = (tool.ROOT / "fast" / "search.wasm").read_bytes()
    swap = lambda data: re.sub(re.escape(tool.WASM) + "[^<]*", tool.WASM + base64.b64encode(data).decode(), page)
    other = swap(gzip.compress(wasm, 1, mtime=0))
    assert other != page and tool.built(other) == other
    for wrong in (gzip.compress(wasm[:-1]), b"not a zip file", gzip.compress(wasm)[:-20]):  # a real difference still counts
        assert tool.built(swap(wrong)) != swap(wrong)


def test_cards_show_regular_magic_art():
    """Scryfall picks the newest printing, which is often a crossover. Doomsday and Dark Ritual have theirs picked by hand."""
    import asyncio
    from doomsday_bot import scryfall
    assert scryfall.lookup("doomsday") == ("https://api.scryfall.com/cards/mb2/182", {})
    assert scryfall.lookup("daze") == ("https://api.scryfall.com/cards/named", {"fuzzy": "daze"})
    assert 'const PRINTS = { "Doomsday": ["mb2", "182"], "Dark Ritual": ["30a", "394"] };' in PAGE

    class Reply:
        def __init__(self, status, data): self.status, self.data = status, data
        async def json(self): return self.data
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False

    class Session:
        closed, asked = False, []
        def get(self, url, params):
            self.asked.append((url, params))
            if url.endswith("/named"):
                name = {"swamp": "Swamp", "orcish bowmasters": "Orcish Bowmasters", "daze": "Daze"}[params["fuzzy"]]
                return Reply(200, {"name": name, "type_line": "first", "promo_types": [] if name == "Daze" else ["universesbeyond"]})
            if "Bowmasters" in params["q"]:
                return Reply(404, {"object": "error"})
            return Reply(200, {"data": [{"name": "Other // Swamp", "type_line": "wrong"}, {"name": "Swamp", "type_line": "regular"}]})

    async def run():
        s = scryfall.Scryfall()
        s.session = Session()
        return [(await s.card(n))["type"] for n in ("Swamp", "Orcish Bowmasters", "Daze")], s.session.asked
    kinds, asked = asyncio.run(run())
    assert kinds == ["regular", "first", "first"] and len(asked) == 5
    assert asked[1] == ("https://api.scryfall.com/cards/search", {"q": '!"Swamp" -is:universesbeyond', "unique": "cards"})


def test_best_piles_tab():
    """The tab's numbers are the ones in research/, and every pile is five cards from the list, no more copies than it plays."""
    from collections import Counter
    from doomsday_bot import engine, metagame
    d = json.loads(re.search(r'id="best-piles">(.*?)</script>', PAGE, re.S)[1])
    assert d["decks"] == [x["name"] for x in metagame.DECKS]
    assert len(d["hands"]) == 48 == len({(h["turn"], h["with"], h["land"], h["on"]) for h in d["hands"]})
    has = engine.deck_counts(False)
    for h in d["hands"]:
        assert len(h["decks"]) == 21 and h["field"] and h["blue"]
        for pile, score, fits, _ in [*h["field"], *h["blue"], *h["decks"], [*h["backup"], 0]]:
            n = Counter(d["cards"][c] for c in pile)
            assert sum(n.values()) == 5 and all(has[c] >= k for c, k in n.items()), n
            assert 0 < score <= 100 and 0 < fits <= 100
        assert all(x[3] >= 0 for x in h["decks"])
    names = lambda pile: ", ".join(d["cards"][c] for c in pile)
    text = (ROOT / "research" / "best_piles.md").read_text(encoding="utf-8")
    first = d["hands"][0]["field"][0]
    assert f"| {names(first[0])} | {first[1]} |" in text
    assert 'href="#piles"' in PAGE and 'id="view-best"' in PAGE


def test_best_piles_are_explained():
    d = json.loads(re.search(r'id="best-piles">(.*?)</script>', PAGE, re.S)[1])
    for h, x in enumerate(d["hands"]):
        for pile in [p[0] for p in [*x["field"], *x["blue"], *x["decks"]]] + [None]:
            key = f"{h}|{'.'.join(map(str, pile or x['backup'][0]))}" + ("" if pile else "|b")
            seen, turns, ways, slots = d["why"][key]
            assert all(0 <= int(i) < 5 and len(same) <= tried and all(n <= seen for _, n in does) for i, (does, same, tried) in slots.items())
            assert ways and sum(w[0] for w in ways) <= seen and sum(turns) <= seen
            for _, idea, hand, roles, beats, board in ways:
                assert hand and d["boards"][board]["life"] > 0 and len(roles) == 5 and all(d["say"][i].endswith(".") for i in [idea, *roles, *beats])
        for who, piles in [("field", x["field"]), ("blue", x["blue"]), *((i, [p]) for i, p in enumerate(x["decks"]))]:
            assert f"{h}|{who}|{'.'.join(map(str, piles[0][0]))}" in d["cost"]


def test_a_best_pile_can_be_sent_to_doomfish():
    """The example hand on the Best piles tab makes a board Doomfish takes, and the pile wins on it."""
    from doomsday_bot import engine, puzzles, solver
    d = json.loads(re.search(r'id="best-piles">(.*?)</script>', PAGE, re.S)[1])
    assert d["has"] == [engine.deck_counts(False)[c] for c in d["cards"]]
    for h, x in list(enumerate(d["hands"]))[::5]:
        cards = x["field"][0][0]
        _, _, hand, _, _, board = d["why"][f"{h}|{'.'.join(map(str, cards))}"][2][0]
        pile = [d["cards"][c] for c in cards]
        spec = {**d["boards"][board], "hand": hand, "graveyard": ["Doomsday"], "storm": 2, "opp_deck": "", "timing": puzzles.TIMINGS[0][0]}
        built = solver.build(spec)
        left = dict(engine.pile_choices(built))
        assert all(pile.count(c) <= left.get(c, 0) for c in pile)
        assert engine.check(built, pile)["verdict"] == engine.WORKS
    assert "function bpSend" in PAGE and 'data-send="' in PAGE


def test_brainstorm_answers_are_shown_with_the_right_pile():
    """Where holding Brainstorm changes the best pile, Best piles says so. Each one beats the pile on show, and can be built."""
    from doomsday_bot import engine
    data = json.loads(PAGE.split('id="best-piles">')[1].split("</script>")[0])
    left, n = engine.deck_counts(False), 0
    for h in data["hands"]:
        for who, list_ in (h.get("split") or {}).items():
            top = h[who][0][0] if who in ("field", "blue") else h["decks"][int(who)][0]
            for has, pile, score, shown in list_:
                cards, n = [data["cards"][i] for i in pile], n + 1
                assert pile != top and score > shown and all(cards.count(c) + (has and c == "Brainstorm") <= left[c] for c in cards)
    assert n > 30
