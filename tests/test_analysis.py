"""Doomfish's reasons: why one pile is better, what each card is for, and the plan if they have the card that hurts most."""

import base64
import json

import pytest

from doomsday_bot import analysis, engine, fast, puzzles, solver

ORACLE = "Thassa's Oracle"
SPEC = {"timing": puzzles.TIMINGS[0][0], "life": 8, "storm": 0, "hand": ["Brainstorm"], "battlefield": ["Watery Grave", "Watery Grave", "Swamp"], "tapped": [],
        "graveyard": ["Doomsday"], "opp_lands": 3, "opp_untapped": 0, "opp_deck": "UBx Tempo"}
SCOUR = ["Thought Scour", "Cavern of Souls", ORACLE, "Unearth", ORACLE]
MOX = ["Chrome Mox", ORACLE, "Thought Scour", "Unearth", ORACLE]
SLOW = ["Thought Scour", "Watery Grave", "Chrome Mox", "Cavern of Souls", ORACLE]


def ask(kind, piles, spec=SPEC, **k):
    return analysis.answer(analysis.KINDS[kind](spec, piles, **k))


def total(pile, spec=SPEC):
    r = engine.check(solver.build(spec), pile)
    return r["score"]["total"] if r["score"] else 0


def test_it_credits_the_order_and_not_the_card():
    """These differ by Cavern of Souls and Chrome Mox, but neither does anything here: what counts is what's on top if Brainstorm gets countered."""
    assert total(["Thought Scour", "Chrome Mox", ORACLE, "Unearth", ORACLE]) == total(SCOUR) > total(MOX)
    r = ask("compare", [SCOUR, MOX])
    said = " ".join(r["why"])
    assert r["better"] == 0 and r["totals"] == [total(SCOUR), total(MOX)] and f"better by {total(SCOUR) - total(MOX)} points" in r["head"]
    assert "The points come from the order, not the card" in said and "your next draw is Chrome Mox" in said and "is worth" not in said


def test_the_same_answer_whichever_way_round_you_ask():
    one, two = ask("compare", [SCOUR, SLOW], names=("A", "B")), ask("compare", [SLOW, SCOUR], names=("B", "A"))
    assert one["head"] == two["head"] and one["why"] == two["why"] and (one["better"], two["better"]) == (0, 1)
    assert [r["is"] for r in one["rows"]] == [r["is"][::-1] for r in two["rows"]]


def test_what_a_card_is_worth_is_what_swapping_it_costs():
    r = ask("compare", [SCOUR, SLOW])
    said, spot = " ".join(r["why"]), next(c for c in r["cards"] if c["is"][0] == "Unearth")
    swap = [SCOUR[0], SCOUR[1], SCOUR[2], "Watery Grave", SCOUR[4]]
    assert spot["is"][1] == "Watery Grave" and spot["worth"] == total(SCOUR) - total(swap)
    assert spot["text"] == f"With Watery Grave in its place, nothing brings back Oracle. You win a turn later: {total(swap)} instead of {total(SCOUR)}."
    assert "wins this turn and this one wins next turn" in said and "On the other hand, if they have Daze" in said


def test_a_pile_that_loses_says_so():
    r = ask("compare", [SCOUR, ["Daze", "Daze", "Swamp", "Daze", "Daze"]], names=("the best pile", "your pile"))
    assert r["head"] == "Your pile doesn't surely win on this board." and r["better"] == 0
    both = ask("compare", [["Daze", "Daze", "Swamp", "Daze", "Daze"], ["Daze", "Swamp", "Daze", "Daze", "Daze"]])
    assert both["head"].startswith("Neither")


def test_a_tie_goes_to_the_one_that_does_better_against_a_counterspell():
    spec = {**SPEC, "opp_deck": "Mardu Energy"}
    same = [SCOUR, ["Thought Scour", "Chrome Mox", ORACLE, "Unearth", ORACLE]]
    r = ask("compare", same, spec=spec)
    assert r["better"] is None and r["head"].startswith("Both score") and len(r["why"]) >= 2


def test_what_each_card_is_for():
    r = ask("cards", SCOUR)["cards"]
    assert [c["card"] for c in r] == SCOUR
    for i, c in enumerate(r):
        blank = SCOUR[:i] + ["Doomsday"] + SCOUR[i + 1:]
        assert c["lost"] == total(SCOUR) - total(blank) or c["vital"]
    assert r[1]["lost"] == 0 and "if you know they have Daze" in r[1]["text"]  # Cavern of Souls: only in case
    assert ask("cards", SLOW)["cards"][4]["vital"]  # its only Oracle


def test_the_plan_if_they_have_it():
    r = ask("backup", SCOUR)
    held = engine.check(solver.build({**SPEC, "opp_holding": "Daze"}), SCOUR)
    assert r["card"] == "Daze" and r["steps"] == held["steps"] and f"scores {held['score']['total']}" in r["text"]
    safe = ask("backup", SCOUR, spec={**SPEC, "opp_deck": "Mardu Energy"})
    assert safe["card"] is None and "steps" not in safe


MOON = {"timing": next(t for t, _ in puzzles.TIMINGS if "already played" in t), "life": 8, "storm": 0, "hand": ["Mystical Tutor", "Mystical Tutor"], "battlefield": [],
        "tapped": ["Watery Grave"] * 3, "graveyard": ["Doomsday"], "opp_lands": 3, "opp_untapped": 0, "opp_deck": "Mono-Red Stompy", "opp_in_play": ["Blood Moon"], "postboard": True}


def test_a_tie_that_is_not_one_if_they_have_the_card():
    """Liam's board. Both leave an empty library, so Narcomoeba does nothing. But with Oracle third you can still cast it a turn later if
    they have Faerie Macabre. That's the order, and it says so."""
    mine, other = ["Manamorphose", "Thought Scour", ORACLE, "Narcomoeba", "Unearth"], ["Manamorphose", "Thought Scour", "Ponder", ORACLE, "Unearth"]
    assert total(mine, MOON) == total(other, MOON)
    r = ask("compare", [mine, other], spec=MOON, names=("your pile", "the best pile"))
    said = " ".join(r["why"])
    assert "Your pile wins the tie-break" in r["head"] and "if you know they have Faerie Macabre, your pile can still win and the best pile can't" in said
    assert "That's the order, not the card: it's the same with Ponder in your pile. Your pile has Oracle third, and the best pile has it fourth." in said
    assert "your library is empty, so Oracle wins without it" in r["cards"][0]["roles"][0]
    same = ask("compare", [other, [*mine[:3], "Ponder", "Unearth"]], spec=MOON, names=("your pile", "the best pile"))
    assert "The best pile has Oracle third, and your pile has it fourth." in same["why"]
    level = ask("compare", [mine, [*mine[:3], "Ponder", "Unearth"]], spec=MOON)
    assert level["head"].startswith("Both score") and "tie-break" not in level["head"] and "Your library is empty either way" in " ".join(level["why"])


def test_ties_against_decks_without_counterspells():
    """The tie-break is every card they're likeliest to have, weighed by how likely it is."""
    x = solver.Solver(solver.build(MOON))
    assert not x.counter and [t for t, _ in x.breakers][:2] == ["Kill", "Faerie Macabre"] and len(x.breakers) == solver.BREAKERS
    third, fourth = ("Manamorphose", "Thought Scour", ORACLE, "Ponder", "Unearth"), ("Manamorphose", "Thought Scour", "Ponder", ORACLE, "Unearth")
    for p in (fourth, third):
        x._keep(list(p), engine.check(x.board, list(p)))
    while x._tied():
        x._break_tie()
    assert x.sturdy[third] > x.sturdy[fourth] and x.top()[0]["pile"] == list(third)
    known = solver.Solver({**x.board, "opponent_detail": {**x.board["opponent_detail"], "holding": "Faerie Macabre"}})
    assert known.breakers == []  # there's room for one card you know about


def test_a_backup_card_says_what_you_do_with_it():
    """The second Oracle does nothing in the line on show, so it's about the line for when they have Daze."""
    r = ask("cards", SCOUR)["cards"][4]
    assert r["role"].startswith("It's your second Oracle. If they have Daze: ") and "its trigger wins" in r["role"]
    plan = " ".join(ask("backup", SCOUR)["steps"])
    assert "They cast Daze" in plan and "Cast Thassa's Oracle" in plan  # not Unearth, this time


def test_a_card_of_your_choice():
    r = ask("swap", SCOUR, at=0, card="Consider")
    other = ["Consider", *SCOUR[1:]]
    assert r["total"] == total(other) and f"{total(other)} instead of {total(SCOUR)}" in r["text"] and "at most one card in your graveyard" in r["text"]
    assert "already" in ask("swap", SCOUR, at=0, card="Cavern of Souls")["text"] and "left for Doomsday" in ask("swap", SCOUR, at=0, card="Swamp")["text"]


def test_the_smallest_change_that_helps():
    mine = ["Consider", ORACLE, "Unearth", "Brainstorm", "Daze"]
    r = ask("fix", mine)
    assert total(r["pile"]) > total(mine) and [i for i in range(5) if r["pile"][i] != mine[i]] == r["at"] and str(total(r["pile"])) in r["text"]
    lost = ask("fix", ["Daze", "Watery Grave", "Swamp", "Daze", "Daze"], spec={**SPEC, "battlefield": ["Watery Grave", "Watery Grave", "Darkslick Shores"]})
    assert "That wins" in lost["text"] and ORACLE in lost["pile"]


def test_a_puzzle_board_works_too():
    """Play and Practice send their board as it is."""
    board = solver.build(SPEC)
    assert ask("cards", SCOUR, spec={"board": board}) == ask("cards", SCOUR)


def test_every_deck():
    r = ask("decks", [SCOUR, SLOW])
    assert len(r["rows"]) == 21
    row = next(x for x in r["rows"] if x["deck"] == "Mardu Energy")
    assert row["is"] == [total(p, {**SPEC, "opp_deck": "Mardu Energy"}) for p in (SCOUR, SLOW)]


@pytest.mark.parametrize("kind", ["compare", "cards", "backup", "decks"])
def test_the_page_gets_the_same_answer_from_the_compiled_search(kind):
    """The page has its compiled search do the checking. If that can't do one, the Python does."""
    compiled = pytest.importorskip("doomsday_bot.compiled")
    run = compiled.engine()
    if run is None:
        pytest.skip("needs wasmtime")
    piles = [SCOUR, MOX]
    say = lambda **m: json.loads(solver.handle(json.dumps(m)))
    r, turn = say(do="analyze", kind=kind, spec=SPEC, piles=piles if kind in ("compare", "decks") else piles[:1]), 0
    while "jobs" in r:
        lines = []
        for board, ids in r["jobs"]:
            run.put(base64.b64decode(r["boards"][board]))
            run.call("load", 0)
            run.put(bytes(ids))
            run.call("check", 0, 1)
            lines.append(base64.b64encode(run.read(8192)).decode() if turn or board else None)
        r, turn = say(do="analyzed", lines=lines), turn + 1
    assert r["answer"] == json.loads(json.dumps(ask(kind, piles if kind in ("compare", "decks") else SCOUR)))


def test_the_bot_runs_the_compiled_search():
    compiled = pytest.importorskip("doomsday_bot.compiled")
    run = compiled.engine()
    if run is None:
        pytest.skip("needs wasmtime")
    board = solver.build(SPEC)
    top = compiled.search(board, 1.0, run)
    assert top[0]["tried"] > 500 and top[0]["score"]["total"] >= 73 and top[0]["steps"]
    assert top[0]["score"] == engine.check(board, top[0]["pile"])["score"]
    better = solver.better_pile(board, SLOW, 1.0)
    assert better["score"]["total"] >= 73 and better["yours"] == total(SLOW) and "tried" not in better
    # and it can be told what the page found
    assert solver.better_pile(board, SLOW, found=MOX)["pile"] == MOX and solver.better_pile(board, SCOUR, found=MOX) is None
    assert solver.better_pile(board, SLOW, found=[]) is None and fast.names(fast.ids(MOX)) == MOX


def test_without_the_compiled_search_it_looks_in_python(monkeypatch):
    """A bot that hasn't installed wasmtime still finds better piles, only more slowly."""
    compiled = pytest.importorskip("doomsday_bot.compiled")
    monkeypatch.setattr(compiled, "engine", lambda: None)
    better = solver.better_pile(solver.build(SPEC), SLOW, 2.0)
    assert better["score"]["total"] > total(SLOW) and better["steps"]
