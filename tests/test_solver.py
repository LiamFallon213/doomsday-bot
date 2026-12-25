"""The Solver tab: boards from the form, and the search that runs a step at a time."""

import itertools
import json

import pytest

from doomsday_bot import engine, practice, puzzles, solver


def spec(**changes):
    return {"timing": puzzles.TIMINGS[3][0], "life": 8, "storm": 0, "hand": [], "battlefield": ["Watery Grave", "Watery Grave", "Swamp"],
            "tapped": [], "graveyard": ["Doomsday"], "postboard": False, "twist": "", "opp_in_play": [], "opp_holding": "",
            "opp_lands": 3, "opp_untapped": 0, **changes}


def run(s, steps=60):
    r = json.loads(solver.handle(json.dumps({"do": "start", "spec": s, "seconds": 0.2})))
    while not r["done"] and steps and (not r["top"] or r["top"][0]["score"]["total"] < r["ceiling"]):
        r, steps = json.loads(solver.handle(json.dumps({"do": "step", "seconds": 0.2}))), steps - 1
    return r


def test_every_option_is_a_board_the_check_can_read():
    o = solver.options()
    counts = engine.deck_counts(True)
    for key, cards in (("hand", o["cards"]), ("battlefield", o["lands"] + o["moxes"]), ("tapped", o["lands"]), ("graveyard", o["cards"]),
                       ("opp_in_play", [[c] for c in o["opp_in_play"]]), ("opp_holding", o["opp_holding"]), ("timing", o["timings"]), ("twist", o["twists"])):
        for c in cards:
            v = c if key in ("opp_in_play", "opp_holding", "timing", "twist") else [c]
            built, reason, notes = engine.setup(solver.build(spec(battlefield=[], graveyard=[], postboard=True) | {key: v}), ["Daze"] * 5)
            assert built, reason
            assert key not in ("opp_in_play", "opp_holding") or not any("isn't modelled" in n for n in notes), (c, notes)
    assert set(o["cards"]) == set(counts)


def test_finds_a_top_pile_and_lists_different_ones():
    r = run(spec())
    assert r["top"][0]["score"]["total"] == r["ceiling"] == 7
    for a in r["top"]:
        board = solver.build(spec())
        assert engine.check(board, engine.validate_pile(board, a["pile"]))["score"]["total"] == a["score"]["total"]
        for b in r["top"]:
            assert a is b or sum((min(a["pile"].count(c), b["pile"].count(c)) for c in set(a["pile"]))) < 4


def test_same_turn_board_reaches_ten():
    b = practice.get(13)[0]
    r = run(spec(timing=b["timing"], hand=b["hand"], battlefield=b["battlefield"], tapped=b["tapped"]))
    assert r["ceiling"] == 10 and r["top"][0]["score"]["total"] == 10


def test_same_turn_wins_turn_up_without_the_known_piles():
    x = solver.Solver(practice.get(1)[0])
    piles = x._every_pile("quick")
    assert max(x._quick(next(piles)) for _ in range(1500)) == 10


def test_every_pile_is_worth_trying():
    x = solver.Solver(solver.build(spec(postboard=True)))
    dead = next(k for k in x._kinds() if "Daze" in k)
    assert {"Daze", "Force of Will", "Doomsday", "Thoughtseize", "Veil of Summer", "Fatal Push"} <= set(dead)
    piles = [tuple(p) for p in x._every_pile("quick")]
    assert len(piles) == len(set(piles))
    assert all("Thassa's Oracle" in p and all(p.count(c) <= x.left[c] for c in p) for p in piles)
    # With an Oracle in hand the pile doesn't have to bring one, and against a counterspell Daze matters.
    y = solver.Solver(solver.build(spec(hand=["Thassa's Oracle"], opp_holding="Force of Will")))
    assert any("Thassa's Oracle" not in p for p in y._every_pile("quick"))
    assert ("Daze",) in y._kinds() and ("Force of Will",) in y._kinds()


def test_new_scoring_never_rewards_waiting():
    def pts(*a):
        return sum(p for p, _ in engine.score_parts(*a))
    for turn in (0, 1):
        assert pts(turn, 1, False) >= pts(turn + 1, 0, False)  # sooner, against perfect a turn later
    pile = ["Thought Scour", "Thassa's Oracle", "Narcomoeba", "Unearth", "Thassa's Oracle"]
    board = solver.build(spec(timing=puzzles.TIMINGS[0][0], battlefield=[], tapped=["Darkslick Shores"], hand=["Darkslick Shores"]))
    r = engine.check(board, pile)
    assert r["score"]["turn"] == 1 and r["score"]["total"] == 5  # the tie goes to the sooner win


def test_bad_boards_say_what_to_fix():
    with pytest.raises(ValueError, match="sideboard card"):
        solver.build(spec(hand=["Fatal Push"]))
    with pytest.raises(ValueError, match="The deck has 1 Thought Scour"):
        solver.build(spec(hand=["Thought Scour", "Thought Scour"]))
    out = json.loads(solver.handle(json.dumps({"do": "check", "spec": spec(hand=["Thought Scour"]), "pile": ["Thought Scour"] * 5})))
    assert "error" in out


def test_check_one_pile():
    pile = ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth"]
    assert json.loads(solver.handle(json.dumps({"do": "check", "spec": spec(), "pile": pile})))["verdict"] == "works"


def test_short_on_lands_the_pile_brings_them_early():
    x = solver.Solver(solver.build(spec(battlefield=[])))
    early = list(itertools.islice(x._every_pile("quick"), 2000))
    assert any("Darkslick Shores" in p for p in early)
