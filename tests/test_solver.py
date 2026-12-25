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


ORACLE = "Thassa's Oracle"


def test_uncounterable_oracle_bonus():
    cavern = spec(battlefield=["Watery Grave", "Watery Grave", "Cavern of Souls"])
    pile = ["Thought Scour", "Dark Ritual", "Dark Ritual", ORACLE, "Dark Ritual"]
    def score(pile, **k):
        r = engine.check(solver.build(cavern | k), pile)
        return r["score"]["total"], r["score"]["max"], [p["points"] for p in r["score"]["parts"] if "countered" in p["reason"]]
    plain = score(pile)
    assert plain[1:] == (10, [])
    assert score(pile, opp_deck="Blue") == (plain[0] + 1, 11, [1])
    assert score(pile, opp_deck="Sneak and Show") == (plain[0] + 1, 11, [1])
    assert score(pile, opp_deck="Simic Nadu") == plain
    board, good, _ = practice.get(3)  # Sneak and Show holding Force of Will: 3, not 3 and 1
    shown = engine.check(board, good)["score"]
    assert shown["max"] == 13 and [p["points"] for p in shown["parts"] if "countered" in p["reason"]] == [3]
    assert score(pile, opp_holding="Stifle")[1] == 10  # Stifle hits the trigger, which Cavern doesn't stop
    # No Cavern: nothing extra, even on the same board.
    r = engine.check(solver.build(spec(opp_deck="Blue")), pile)
    assert r["score"]["max"] == 11 and not any("countered" in p["reason"] for p in r["score"]["parts"])


def test_decks_count_as_blue_by_their_lists():
    assert engine.is_blue_deck({"opponent_deck": "Dimir Reanimator"}) and not engine.is_blue_deck({"opponent_deck": "Jund Midrange"})
    assert not engine.is_blue_deck({"opponent_deck": "Izzet Affinity"})  # Force of Negation is in its sideboard
    assert engine.is_blue_deck({"opponent_deck": "Izzet Affinity", "postboard": True})


def test_the_solver_leans_toward_cavern_against_blue():
    free = run(spec(battlefield=["Watery Grave", "Watery Grave"]), 12)["top"][0]
    r = json.loads(solver.handle(json.dumps({"do": "start", "seconds": 8, "spec": spec(battlefield=["Watery Grave", "Watery Grave"], opp_holding="Force of Will")})))
    assert "Cavern of Souls" in r["top"][0]["pile"] and any(p["points"] == 3 for p in r["top"][0]["score"]["parts"]), (free, r["top"][0])


def test_better_pile_finds_same_turn_wins():
    board = practice.get(13)[0]
    found = solver.better_pile(board, ["Brainstorm", ORACLE, "Polluted Delta", "Thought Scour", "Unearth"], 8)
    assert found["score"]["total"] >= 10 and found["yours"] == 7


def test_strip_mine_deck_bonus():
    three = spec(battlefield=["Watery Grave", "Watery Grave", "Swamp"], timing=puzzles.TIMINGS[0][0], hand=["Thought Scour"])
    slow = spec(timing=puzzles.TIMINGS[0][0], battlefield=[], tapped=["Darkslick Shores", "Swamp"])
    def parts(s, pile):
        r = engine.check(solver.build(s), pile)
        return r["score"]["max"], [p["points"] for p in r["score"]["parts"] if "Strip Mine" in p["reason"]]
    fast = ["Daze", "Daze", "Consider", ORACLE, "Unearth"]
    assert parts(three, fast) == (10, [])
    for deck in ("Strip Mine", "Mardu Energy"):
        assert parts(three | {"opp_deck": deck}, fast) == (11, [1])  # wins before they could play it
    assert parts(three | {"opp_deck": "Blue and Strip Mine"}, fast)[0] == 12
    assert parts(three | {"opp_deck": "Simic Nadu"}, fast)[0] == 10
    # Two lands, both needed next turn: a Strip Mine would cost the win, so no bonus.
    pile = ["Thought Scour", ORACLE, "Narcomoeba", "Unearth", "Daze"]
    r = engine.check(solver.build(slow | {"opp_deck": "Strip Mine"}), pile)
    assert r["score"]["max"] == 11 and not any("Strip Mine" in p["reason"] for p in r["score"]["parts"])
    # A shown one isn't a bonus: the pile has to beat it.
    assert engine.strip_bonus(solver.build(slow | {"opp_deck": "Strip Mine", "opp_in_play": ["Strip Mine"]})) == 0
