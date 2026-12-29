"""The compiled pile search against the Python rules.

boards.json has a few hundred boards that all use the rules differently: research/pick_boards.py chose them, by which
parts of the code each one runs. On every one, both engines have to agree on the verdict, the score, each thing that
costs points, and every step of the line they show."""

import base64
import ctypes
import itertools
import json
import pathlib
import shutil
import subprocess
import sys

import pytest

from doomsday_bot import engine, explain, fast, puzzles, solver

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from native import LIBRARY, Native  # noqa: E402

ORACLE = "Thassa's Oracle"
BOARDS = json.loads((ROOT / "tests" / "boards.json").read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def with_narcomoeba(monkeypatch):
    """The list no longer plays Narcomoeba, but both engines still know it, and these boards test it."""
    counts = engine.deck_counts
    monkeypatch.setattr(engine, "deck_counts", lambda post=True: {**counts(post), "Narcomoeba": 1})
# and a few by hand: graveyard hate against a second copy, and numbers far out of the ordinary
BOARDS += [{"spec": {"timing": puzzles.TIMINGS[0][0], "life": 9, "hand": ["Unearth", "Ponder"], "battlefield": ["Watery Grave", "Watery Grave"],
                     "graveyard": ["Doomsday", ORACLE, ORACLE], "opp_lands": 2, "opp_untapped": 1, "opp_holding": held},
            "pile": ["Thought Scour", "Consider", "Narcomoeba", "Brainstorm", "Daze"]} for held in ("Faerie Macabre", "Surgical Extraction", "")]
# their Reanimate on your Oracle, and a Deathrite Shaman that untaps, when you mill it and have to wait a turn
BOARDS += [{"spec": {"timing": puzzles.TIMINGS[0][0], "life": 8, "hand": hand, "battlefield": ["Watery Grave"], "tapped": ["Watery Grave", "Swamp"],
                     "graveyard": ["Doomsday"], "opp_deck": deck, "opp_lands": 2, "opp_untapped": 0, "opp_in_play": seen},
            "pile": pile}
           for deck, seen, hand, pile in (
               ("Dimir Reanimator", [], ["Thought Scour"], [ORACLE, "Consider", "Unearth", ORACLE, "Daze"]),
               ("Dimir Reanimator", [], ["Thought Scour", "Force of Will"], [ORACLE, "Narcomoeba", "Consider", "Unearth", "Brainstorm"]),
               ("Dimir Reanimator", ["Deathrite Shaman"], ["Thought Scour"], [ORACLE, "Consider", "Unearth", ORACLE, "Daze"]),
               ("Dimir Reanimator", ["Atraxa, Grand Unifier"], ["Thought Scour"], ["Consider", ORACLE, "Unearth", "Watery Grave", ORACLE]),
               ("Golgari Midrange", ["Deathrite Shaman"], ["Consider"], [ORACLE, "Thought Scour", "Unearth", ORACLE, "Cavern of Souls"]),
               ("", [], ["Thought Scour"], [ORACLE, "Consider", "Unearth", ORACLE, "Daze"]))]
BOARDS += [{"spec": {"timing": puzzles.TIMINGS[i][0], "life": 40, "storm": 40, "hand": ["Ponder", "Daze"], "battlefield": ["Watery Grave", "Watery Grave"],
                     "graveyard": ["Doomsday"], "opp_deck": deck, "opp_lands": 20, "opp_untapped": 20, "postboard": True},
            "pile": ["Thought Scour", ORACLE, "Unearth", "Cavern of Souls", "Consider"]} for i, deck in ((0, "Mardu Energy"), (3, "Sneak and Show"))]

# cards with rules of their own (Sheoldred, Brain Freeze, Show and Tell), how many cards they hold, and lines that can pay less life
BOARDS += [{"spec": {"timing": puzzles.TIMINGS[i][0], "life": life, "storm": 1, "hand": hand, "battlefield": ["Watery Grave", "Darkslick Shores"], "tapped": ["Swamp"],
                     "graveyard": ["Doomsday"], "opp_deck": deck, "opp_lands": 3, "opp_untapped": open_, "opp_in_play": seen, "opp_holding": held, "opp_hand": cards}, "pile": pile}
           for i, life, hand, deck, open_, seen, held, cards, pile in (
               (0, 9, ["Brainstorm", "Unearth"], "Mono-Black Scam", 0, ["Sheoldred, the Apocalypse"], "", "", [ORACLE, "Thought Scour", "Consider", ORACLE, "Daze"]),
               (3, 9, ["Consider"], "Golgari Midrange", 1, ["Sheoldred, the Apocalypse"], "", 2, ["Thought Scour", ORACLE, "Unearth", "Polluted Delta", ORACLE]),
               (1, 6, ["Ponder", "Polluted Delta"], "Mono-Black Scam", 2, [], "", 0, [ORACLE, "Consider", "Unearth", "Watery Grave", ORACLE]),
               (0, 8, ["Consider", "Daze"], "Misson Breach", 2, [], "", "", ["Thought Scour", ORACLE, "Unearth", "Consider", "Force of Will"]),
               (3, 8, ["Force of Will", "Ponder"], "Misson Breach", 3, [], "", 4, ["Consider", ORACLE, "Unearth", ORACLE, "Thought Scour"]),
               (2, 8, ["Force of Will", "Daze", ORACLE], "Misson Breach", 2, [], "Brain Freeze", 1, ["Consider", "Daze", "Watery Grave", ORACLE, "Thought Scour"]),
               (0, 10, [ORACLE, "Brainstorm"], "Sneak and Show", 1, [], "", "", ["Consider", "Daze", "Ponder", "Thought Scour", "Force of Will"]),
               (0, 7, [ORACLE, "Thought Scour", "Consider"], "Sneak and Show", 0, [], "", 5, ["Swamp", "Daze", "Watery Grave", "Cavern of Souls", "Force of Will"]),
               (0, 8, ["Consider", "Polluted Delta"], "Mardu Energy", 1, ["Ragavan, Nimble Pilferer"], "", 3, ["Polluted Delta", ORACLE, "Watery Grave", "Unearth", ORACLE]))]

# Thought Scour aimed at them, or not, and lines that can pay less life with Ragavan about
BOARDS += [{"spec": {"timing": puzzles.TIMINGS[i][0], "life": life, "storm": 2, "hand": hand, "battlefield": ["Watery Grave", "Darkslick Shores"], "tapped": tapped,
                     "graveyard": ["Doomsday"], "opp_deck": deck, "opp_lands": lands, "opp_untapped": lands, "opp_in_play": seen, "postboard": post}, "pile": [card, *rest]}
           for i, life, hand, tapped, deck, lands, seen, post, rest in (
               (0, 9, ["Brainstorm", "Darkslick Shores", "Demonic Tutor", "Polluted Delta"], ["Swamp"], "Izzet Lurrus", 2, [], False, [ORACLE, "Unearth", ORACLE, "Watery Grave"]),
               (0, 7, ["Daze", "Force of Will", "Mystical Tutor", "Polluted Delta"], [], "Izzet Lurrus", 1, [], True, ["Brainstorm", ORACLE, "Force of Will", "Unearth"]),
               (0, 8, ["Daze", "Polluted Delta"], ["Watery Grave"], "Mardu Energy", 2, ["Ragavan, Nimble Pilferer"], False, ["Brainstorm", ORACLE, "Daze", "Unearth"]),
               (3, 6, ["Force of Will", "Ponder"], [], "Dimir Reanimator", 2, [], False, [ORACLE, "Thought Scour", ORACLE, "Daze"]),
               (1, 8, ["Force of Will", "Flooded Strand"], [], "", 2, [], False, ["Brainstorm", ORACLE, "Polluted Delta", "Unearth"]))
           for card in ("Thought Scour", "Consider")]

# their Deathrite Shaman, ready or not, against Unearth, Narcomoeba, low life and Fatal Push, and the Cauldron's Gift pile that beats it (Liam's)
_READY, _REST = engine.SHAMAN, engine.RESTING
BOARDS += [{"spec": {"timing": puzzles.TIMINGS[i][0], "life": life, "storm": 1, "hand": hand, "battlefield": ["Watery Grave", "Swamp"], "tapped": ["Watery Grave"],
                     "graveyard": ["Doomsday"], "opp_deck": deck, "opp_lands": 2, "opp_untapped": open_, "opp_in_play": seen, "postboard": post}, "pile": pile}
           for i, life, hand, deck, open_, seen, post, pile in (
               *((0, 8, ["Thought Scour", "Unearth"], "Golgari Midrange", 2, seen, False, [ORACLE, "Narcomoeba", "Consider", "Daze", "Daze"])
                 for seen in ([_READY], [_REST], [_READY, _READY], [_READY, _REST])),
               (0, 8, ["Consider", "Brainstorm"], "UBx Tempo", 1, [_READY], False, ["Narcomoeba", ORACLE, "Unearth", "Thought Scour", ORACLE]),
               (0, 8, ["Consider"], "UBx Tempo", 0, [_REST], False, [ORACLE, "Thought Scour", "Unearth", "Narcomoeba", "Cavern of Souls"]),
               (0, 2, ["Thought Scour", "Unearth"], "Golgari Midrange", 1, [_READY], False, [ORACLE, "Narcomoeba", "Consider", "Daze", "Daze"]),
               (3, 4, ["Polluted Delta", "Unearth"], "Golgari Midrange", 2, [_READY, _READY], False, ["Thought Scour", ORACLE, "Consider", ORACLE, "Daze"]),
               (0, 8, ["Fatal Push", "Unearth"], "Golgari Midrange", 1, [_READY, _REST], True, ["Thought Scour", ORACLE, "Consider", ORACLE, "Daze"]),
               (0, 8, ["Brainstorm", "Daze", "Force of Will"], "UBx Tempo", 1, [_READY], True, ["Dark Ritual", "Dark Ritual", "Cauldron's Gift", ORACLE, "Daze"]))]


@pytest.fixture(scope="module")
def native():
    if not LIBRARY.exists() or LIBRARY.stat().st_mtime < (ROOT / "fast" / "search.cpp").stat().st_mtime:
        if not shutil.which("clang++"):
            pytest.skip("needs clang++ to build fast/search.cpp")
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_fast.py"), "--test-only"], check=True)
    return Native()


def test_the_compiled_search_is_up_to_date():
    subprocess.run([sys.executable, str(ROOT / "tools" / "build_fast.py"), "--check"], check=True)


@pytest.mark.parametrize("part", range(8))
def test_both_engines_agree(native, monkeypatch, part):
    for limit in ("NODE_LIMIT", "SCORE_LIMIT", "TIDY_LIMIT"):  # let the Python finish every one
        monkeypatch.setattr(engine, limit, 200_000)
    for case in BOARDS[part::8]:
        board, pile = solver.build(case["spec"]), case["pile"]
        want = engine._run(board, pile)
        native.load(board)
        got = native.check(pile)
        assert (got["status"] == 1) == (want["verdict"] == engine.WORKS), case
        if got["status"] == 1:
            line = fast.replay(board, pile, got["path"])
            assert line["score"] == want["score"] and line["steps"] == want["steps"], case
            assert got["total"] == want["score"]["total"], case


def test_what_it_calls_hopeless_really_is(tmp_path):
    """The search skips positions that can't win in time, by a quick count of mana and cards. This build plays those out
    as well, on every position these boards lead to, and counts any that win after all."""
    if not shutil.which("clang++"):
        pytest.skip("needs clang++ to build fast/search.cpp")
    out = tmp_path / "prove.so"
    subprocess.run(["clang++", "-shared", "-fPIC", "-std=c++20", "-O2", "-DPROVE", "-fno-exceptions", "-fno-rtti", "-o", str(out), str(ROOT / "fast" / "search.cpp")], check=True)
    n = Native(out)
    n.lib.setLimit(60_000)
    for case in BOARDS:
        n.load(solver.build(case["spec"]))
        n.check(case["pile"])
    assert n.lib.claimed() > 50_000 and n.lib.wrongly() == 0


def breakers(native, plan):
    """The cards ties are tested against."""
    native.lib.setTieBreak(len(plan["boards"]) - 1)
    for i, w in enumerate(plan["weights"]):
        native.lib.setTieWeight(i + 1, ctypes.c_double(w))


def search(native, plan, workers, floor=0.0):
    """Run a plan to the end, one worker after another. Returns the finds and how many piles each worker looked at."""
    finds, tried = [], []
    for me in range(workers):
        for i, b in enumerate(plan["boards"]):
            native.put(base64.b64decode(b))
            native.lib.load(i)
        breakers(native, plan)
        native.put(base64.b64decode(plan["search"]))
        native.lib.plan(me, workers)
        going = True
        while going:
            going = native.lib.step(floor, 0.0) != -1
            n = native.lib.take()
            raw = ctypes.string_at(native.at, 8 * n)
            finds += [list(raw[8 * i:8 * i + 8]) for i in range(n)]
        tried.append(int(native.lib.triedSoFar()))
    return finds, tried


def small_search(monkeypatch, kinds):
    monkeypatch.setattr(solver.Solver, "_kinds", lambda self: [(k,) for k in kinds])
    board = solver.build({"timing": puzzles.TIMINGS[0][0], "life": 8, "storm": 0, "hand": ["Ponder"], "battlefield": ["Watery Grave", "Darkslick Shores"],
                          "tapped": ["Watery Grave"], "graveyard": ["Doomsday"], "opp_deck": "Sneak and Show", "opp_lands": 1})
    s = solver.Compiled(board)
    s._starts = lambda: []
    return board, s


def test_the_workers_cover_every_pile_between_them(native, monkeypatch):
    kinds = [ORACLE, "Thought Scour", "Unearth", "Dark Ritual", "Daze"]  # one of them isn't a core card
    board, s = small_search(monkeypatch, kinds)
    finds, tried = search(native, s.plan(), 3)
    assert min(tried) > 0
    want = {}
    native.load(board)
    for pile in itertools.product(kinds, repeat=5):
        if ORACLE in pile and all(pile.count(c) <= s.left[c] for c in pile):
            got = native.check(list(pile))
            if got["status"] == 1:
                want[pile] = got["total"]
    got = {tuple(fast.names(f[:5])): f[5] for f in finds}
    assert got.keys() == want.keys() and len(want) > 100
    # A pile above the cutoff only gets a second look, for a line that doesn't aim Thought Scour at them, once it's on the list
    off = {p for p in want if got[p] != want[p]}
    assert all("Thought Scour" in p and want[p] - 1 == got[p] for p in off) and len(off) < 0.2 * len(want)


def test_a_cutoff_only_drops_piles_below_it(native, monkeypatch):
    _, s = small_search(monkeypatch, [ORACLE, "Thought Scour", "Unearth", "Consider", "Narcomoeba"])
    plan = s.plan()
    everything = {tuple(f) for f in search(native, plan, 1)[0]}
    cut = sorted((f[5] for f in everything), reverse=True)[20] - 1
    assert {tuple(f) for f in search(native, plan, 1, float(cut))[0]} == {f for f in everything if f[5] > cut}


def test_the_page_gets_a_list_with_every_line(native):
    spec = {"timing": puzzles.TIMINGS[0][0], "life": 7, "hand": ["Brainstorm", "Mystical Tutor", "Dark Ritual"], "battlefield": ["Darkslick Shores", "Watery Grave"],
            "tapped": ["Watery Grave"], "graveyard": ["Doomsday"], "opp_deck": "Sneak and Show", "opp_lands": 1, "postboard": True}
    ask = lambda **m: json.loads(solver.handle(json.dumps(m)))
    plan = ask(do="plan", spec=spec)
    for i, b in enumerate(plan["boards"]):
        native.put(base64.b64decode(b))
        native.lib.load(i)
    breakers(native, plan)
    native.put(base64.b64decode(plan["search"]))
    native.lib.plan(0, 1)
    r = {"floor": 0, "best": 0}
    for _ in range(12):
        for _ in range(60):
            native.lib.step(float(r["floor"]), float(r["best"]))
        n = native.lib.take()
        raw = ctypes.string_at(native.at, 8 * n)
        r = ask(do="news", add=[list(raw[8 * i:8 * i + 8]) for i in range(n)])
    lines = []
    for ids in r["need"]:
        native.put(bytes(ids))
        native.lib.check(0, 1)
        lines.append([ids, base64.b64encode(ctypes.string_at(native.at, 8192)).decode()])
    r = ask(do="news", lines=lines)
    assert not r["need"] and len(r["top"]) == solver.SHOW and r["tie"] == "if they're holding Force of Will"
    best = r["top"][0]
    assert best["steps"] and best["held"] is not None and best["score"]["total"] >= 81
    # once the search is over, the page asks what to do if they have the card that costs the best pile most, and it stays with the pile
    after = ask(do="after")["after"]
    assert ask(do="news")["top"][0].get("after", "") == after
    # checking one of those piles by itself gives the same answer
    alone = ask(do="plan", spec=spec, pile=best["pile"])
    native.put(base64.b64decode(alone["boards"][0]))
    native.lib.load(0)
    native.put(bytes(alone["pile"]))
    native.lib.check(0, 1)
    r = ask(do="check", spec=spec, pile=best["pile"], line=base64.b64encode(ctypes.string_at(native.at, 8192)).decode())
    assert r["score"] == best["score"] and r["steps"] == best["steps"]


def test_a_line_the_rules_dont_allow_is_refused():
    board = solver.build({"timing": puzzles.TIMINGS[0][0], "hand": ["Ponder"], "battlefield": ["Watery Grave"], "graveyard": ["Doomsday"]})
    for path in ([["m", 99]], [["m", 0]], [["c", 0, []]]):
        with pytest.raises(fast.Mismatch):
            fast.replay(board, [ORACLE] * 2 + ["Ponder"] * 3, path)


def test_a_setback_that_costs_next_to_nothing_isnt_a_loss(native):
    """Each turn you give a slow deck costs exactly 0.1%, right where a setback stops counting. The compiled search
    used to give up on those lines, and scored this pile 23 instead of 100."""
    board = solver.build({"timing": puzzles.TIMINGS[0][0], "life": 9, "hand": ["Dark Ritual", "Deathrite Shaman", "Flooded Strand", "Unearth"],
                          "battlefield": ["Darkslick Shores"], "tapped": ["Watery Grave"], "graveyard": ["Doomsday"],
                          "opp_deck": "Azorius Blink", "opp_lands": 1, "opp_untapped": 0})
    pile = ["Consider", "Thassa's Oracle", "Thassa's Oracle", "Cavern of Souls", "Watery Grave"]
    _, ctx = engine.setup(board, pile)[0]
    assert ctx.keeps[2] / ctx.keeps[1] == pytest.approx(0.999)  # or this board no longer tests it
    native.load(board)
    assert native.check(pile, 0, False)["total"] == engine.check(board, pile)["score"]["total"] == 100


def test_what_you_do_once_they_have_used_it(native):
    """Under the best pile's biggest cost: the line goes on from the card they used, and really wins."""
    W, pile = "Watery Grave", ["Thought Scour", "Brainstorm", ORACLE, "Unearth", "Cavern of Souls"]
    spec = {"timing": puzzles.TIMINGS[0][0], "life": 8, "storm": 2, "hand": ["Darkslick Shores", "Daze", "Consider"], "battlefield": [W, "Darkslick Shores"], "tapped": [W],
            "graveyard": ["Doomsday"], "opp_deck": "Blue", "opp_lands": 2, "opp_untapped": 2}
    board = solver.build(spec)
    native.load(board)
    got = native.check(pile)
    risks = [r for r in fast.replay(board, pile, got["path"])["score"]["risks"] if r["threat"] in engine.COUNTERS]
    kept = [r for r in risks if not r["stops"]]
    assert kept
    for r in kept:
        f = fast.fallback(board, pile, got["path"], r["threat"])
        text = explain.fallback(board, pile, f)
        walk = explain.Walk(board, pile, f["steps"])
        assert walk.end == f["end"] and walk.end[0] <= walk.end[1] and f["what"].startswith(r["threat"])
        assert text.startswith("If they use it on ") and "you can still win" in text and text.endswith(f"about {f['keeps']}% of your chances.")
        assert f["keeps"] in {k["keeps"] for k in risks if k["threat"] == r["threat"]}
    assert fast.fallback(board, pile, got["path"], "Ragavan") is None  # it isn't one of this line's risks
