"""Copy the bot's Python rules into the sandbox page (docs/index.html).

The page runs these exact files in the browser with Pyodide, so the sandbox
and the Discord bot share one set of rules. The compiled pile search goes in
too: if engine.py's rules change, change fast/search.cpp to match and run
tools/build_fast.py first. The Best piles tab's numbers go in as well, from
research/best_piles.md, best_piles_by_deck.md, piles.csv and pile_ideas.json (if
the piles change, run research/explain_piles.py first). Run this after
changing any of them:

    python tools/build_sandbox.py          # rewrite the page
    python tools/build_sandbox.py --check  # exit 1 if the page is out of date
"""

from __future__ import annotations

import base64
import csv
import gzip
import html
import json
import re
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import engine, odds  # noqa: E402

PAGE = ROOT / "docs" / "index.html"
BEGIN = "<!-- PYTHON:BEGIN (written by tools/build_sandbox.py, don't edit by hand) -->"
END = "<!-- PYTHON:END -->"
PILES_BEGIN = "<!-- PILES:BEGIN (written by tools/build_sandbox.py from research/, don't edit by hand) -->"
PILES_END = "<!-- PILES:END -->"

# Everything the sandbox needs. bot.py, claude_client.py and sim.py stay out:
# they need Discord, the Anthropic SDK or a terminal.
MODULES = [
    "__init__.py",
    "config.py",
    "scoring.py",
    "db.py",
    "metagame.py",
    "clock_weights.py",
    "deals.py",
    "stock.py",
    "clock_boards.py",
    "clock.py",
    "odds.py",
    "puzzles.py",
    "engine.py",
    "fast.py",
    "practice.py",
    "service.py",
    "solver.py",
    "explain.py",
    "analysis.py",
    "sandbox.py",
]


WASM = '<script type="application/gzip" id="search-wasm">'


def packed_wasm(page: str) -> str:
    """The compiled search, zipped. Pythons zip the same file into different bytes, so if the page already holds
    this exact search, keep its copy."""
    wasm = (ROOT / "fast" / "search.wasm").read_bytes()
    old = re.search(re.escape(WASM) + "([^<]*)", page)
    if old:
        try:
            if gzip.decompress(base64.b64decode(old[1])) == wasm:
                return old[1]
        except (OSError, EOFError, ValueError, zlib.error):
            pass  # damaged: zip it again
    return base64.b64encode(gzip.compress(wasm, 9, mtime=0)).decode()


def block(page: str) -> str:
    parts = [BEGIN]
    for name in MODULES:
        src = (ROOT / "doomsday_bot" / name).read_text(encoding="utf-8")
        if "</script" in src.lower() or "<!--" in src:
            raise SystemExit(f"{name} contains text that would break the page's script tag")
        path = html.escape(f"doomsday_bot/{name}", quote=True)
        parts.append(f'<script type="text/x-python" data-path="{path}">\n{src}</script>')
    # the compiled pile search (tools/build_fast.py)
    parts.append(f"{WASM}{packed_wasm(page)}</script>")
    parts.append(END)
    return "\n".join(parts)


def rows(text: str, title: str) -> list[list[str]]:
    """The table under one heading of a Markdown file, without its two header lines."""
    part = text.split(f"\n## {title}\n", 1)[1].split("\n## ", 1)[0]
    return [[c.strip() for c in line[1:-1].split("|")] for line in part.splitlines() if line.startswith("|")][2:]


def best_piles() -> str:
    """What the Best piles tab shows, as JSON. A pile is [its cards' numbers, score, how often it fits, extra]: extra is 1 for
    a tie with the first pile, and in "decks" it's the points gained over the whole metagame's pile (0 when it is that pile)."""
    main, by_deck = ((ROOT / "research" / n).read_text(encoding="utf-8") for n in ("best_piles.md", "best_piles_by_deck.md"))
    with open(ROOT / "research" / "piles.csv", newline="", encoding="utf-8") as f:
        scored = {(r["hand"], r["land"], r["on_the"], r["pile"].replace(" / ", ", ")): r for r in csv.DictReader(f)}
    cards: list[str] = []

    def pile(text: str) -> list[int]:
        names = text.split(", ")
        assert len(names) == 5, text
        cards.extend(c for c in names if c not in cards)
        return [cards.index(c) for c in names]

    def group(title: str, fits: int) -> dict:
        out: dict = {}
        for r in rows(main, title):
            if r[0]:
                key = tuple(r[:2])
            spot = out.setdefault(key, {"piles": []})
            text, score, often = r[2], int(r[3]), int(r[fits].rstrip("%"))
            if text.startswith("**Backup:** "):
                spot["backup"] = [pile(text.removeprefix("**Backup:** ")), score, often]
            else:
                spot["piles"].append([pile(text.removeprefix("= ")), score, often, int(text.startswith("= "))])
        return out

    field, blue = group("The best piles", 7), group("Against blue decks", 4)
    hands = []
    for (hand, on), spot in field.items():
        turn, interaction, land = hand.split(", ")
        hands.append({"turn": turn, "with": interaction, "land": land, "on": on, "field": spot["piles"], "backup": spot.get("backup"),
                      "blue": blue[hand, on]["piles"], "decks": []})
    decks = re.findall(r"^## (.+)$", by_deck, re.M)
    for d in decks:
        table = {tuple(r[:2]): r for r in rows(by_deck, d)}
        for h, (key, spot) in zip(hands, field.items()):
            _, _, text, score, gain, often = table[key]
            n = int(gain.lstrip("+") or 0)
            if n < 0:  # the metagame's pile is better on the hands both fit
                top, _, much, _ = spot["piles"][0]
                got = scored[f"{h['turn']}, {h['with']}", h["land"], h["on"], ", ".join(cards[c] for c in top)][d]
                h["decks"].append([top, round(float(got)), much, 0])
            else:
                h["decks"].append([pile(text), int(score), int(often.rstrip("%")), n])
    # where holding Brainstorm changes the answer (research/brainstorm.py): {who: [[1 with it or 0 without, pile, score, the shown pile's score on those hands]]}
    at = {(f"{h['turn']}, {h['with']}", h["land"], h["on"]): h for h in hands}
    for r in json.loads((ROOT / "research" / "brainstorm.json").read_text(encoding="utf-8")):
        h, who = at[r["hand"], r["land"], r["on_the"]], {"whole metagame": "field", "blue decks": "blue"}.get(r["against"]) or decks.index(r["against"])
        top = h[who][0] if isinstance(who, str) else h["decks"][who]
        if [cards[c] for c in top[0]] == r["page"]:  # it's about the pile that's on show
            h.setdefault("split", {})[who] = [[int(k == "with"), pile(", ".join(r[k]["pile"])), r[k]["score"], r[k]["page"]] for k in ("with", "without") if k in r]
    return json.dumps({"cards": cards, "decks": decks, "hands": hands}, separators=(",", ":"))


def pile_reasons(shown: dict) -> dict:
    """How each pile wins, from research/pile_ideas.json. "why" is by hand and pile: [hands it was played with, how many it won this
    turn, next turn, in two and in three, [[hands, idea, example hand, what each card does, what the finish beats, example board], ...],
    {place: [[[what a card that's idle in the example does with other hands, how many], ...], cards that do about as well there, how many
    were tried]}], with sentences as their numbers in "say", and boards as theirs in "boards". "cost" is what costs the best pile the
    most points, by hand and opponent."""
    say: dict[str, int] = {}
    boards: dict[str, int] = {}
    number = lambda text: say.setdefault(text, len(say))
    at = {(f"{h['turn']}, {h['with']}", h["land"], h["on"] == "play"): i for i, h in enumerate(shown["hands"])}
    group = {"whole metagame": "field", "blue decks": "blue", **{d: i for i, d in enumerate(shown["decks"])}}
    why, cost = {}, {}
    for (kind, against, pile, stuck), got in json.loads((ROOT / "research" / "pile_ideas.json").read_text(encoding="utf-8")):
        h = at[tuple(kind)]
        cards = ".".join(str(shown["cards"].index(c)) for c in pile)
        if not stuck:
            cost.setdefault(f"{h}|{group[against]}|{cards}", [[{"turns": "the time they get to kill you", "life": "the life it costs you", "graveyard": "filling their graveyard"}.get(c) or odds.say(c), n]
                                                               for c, n in got["costs"][:3] if n >= 1])
        if got["ways"]:
            ways: dict = {}
            for w in got["ways"]:  # two ways can read the same: then the more common one's cards speak for both
                if w["idea"] in ways:
                    ways[w["idea"]][0] += w["hands"]
                else:
                    ways[w["idea"]] = [w["hands"], number(w["idea"]), w["hand"], [number(r) for r in w["roles"]], [number(b) for b in w["beats"]],
                                        boards.setdefault(json.dumps(w["board"]), len(boards))]
            why[f"{h}|{cards}" + ("|b" if stuck else "")] = [got["seen"], got["turns"], sorted(ways.values(), key=lambda w: -w[0]),
                                                                 {i: [[[number(u), n] for u, n in s["does"]], [number(c) for c in s["same"]], s["tried"]] for i, s in got["slots"].items()}]
    has = engine.deck_counts(False)
    out = {"say": list(say), "boards": [json.loads(b) for b in boards], "has": [has[c] for c in shown["cards"]], "why": why, "cost": cost}
    for h, x in enumerate(shown["hands"]):
        for who, piles in (("field", x["field"]), ("blue", x["blue"]), *((i, [p]) for i, p in enumerate(x["decks"]))):
            for n, p in enumerate(piles):
                cards = ".".join(map(str, p[0]))
                if f"{h}|{cards}" not in why or not n and f"{h}|{who}|{cards}" not in cost:
                    raise SystemExit("research/pile_ideas.json is missing some piles: run python research/explain_piles.py")
    return out


def piles_block() -> str:
    shown = json.loads(best_piles())
    return f'{PILES_BEGIN}\n<script type="application/json" id="best-piles">{json.dumps({**shown, **pile_reasons(shown)}, ensure_ascii=False, separators=(",", ":"))}</script>\n{PILES_END}'


def built(page: str) -> str:
    for begin, stop, new in ((BEGIN, END, block(page)), (PILES_BEGIN, PILES_END, piles_block())):
        start, end = page.index(begin), page.index(stop) + len(stop)
        page = page[:start] + new + page[end:]
    return page


def main(argv: list[str]) -> int:
    page = PAGE.read_text(encoding="utf-8")
    new = built(page)
    if "--check" in argv:
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_fast.py"), "--check"], check=True)
        if new != page:
            print("docs/index.html is out of date: run python tools/build_sandbox.py")
            return 1
        print("docs/index.html matches the bot's Python and the best piles.")
        return 0
    PAGE.write_text(new, encoding="utf-8")
    print(f"Wrote {len(MODULES)} modules into {PAGE.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
