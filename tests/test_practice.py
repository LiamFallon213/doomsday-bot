"""The test puzzles: each solvable, each with a pile that does worse, never a daily board."""

import pytest

from doomsday_bot import engine, practice, puzzles

BEST = {1: 100, 2: 100, 3: 80, 4: 53, 5: 83, 6: 100, 7: 100, 8: 77, 9: 100, 10: 100, 11: 58, 12: 77, 13: 100, 14: 100}


@pytest.mark.parametrize("n", range(1, 15))
def test_each_test_puzzle_has_a_known_answer_and_a_worse_pile(n):
    board, good, bad = practice.get(n)
    assert board["practice"] == n and board["tests"]
    r = engine.check(board, engine.validate_pile(board, good))
    assert r["verdict"] == engine.WORKS, r["summary"]
    assert r["score"]["total"] == BEST[n]
    w = engine.check(board, engine.validate_pile(board, bad))
    assert w["verdict"] == engine.FAILS or w["score"]["total"] < r["score"]["total"], w["summary"]


def test_test_puzzles_exercise_what_they_say():
    steps = {n: " | ".join(engine.check(practice.get(n)[0], practice.get(n)[1])["steps"]) for n in range(1, 15)}
    fight = engine.check(practice.get(3)[0], ["Thought Scour", "Daze", "Watery Grave", "Dark Ritual", "Thassa's Oracle"])
    assert "Counter their Force of Will with Force of Will" in " | ".join(fight["steps"])
    assert "Cast Thassa's Oracle (tap Cavern of Souls" in steps[3]
    assert "They cast Stifle on Thassa's Oracle's trigger" in steps[4]
    assert "Play Polluted Delta" in steps[8] and "Crack Polluted Delta" in steps[8]
    assert "Unearth" in steps[2] and "Thought Scour" in steps[2]
    assert practice.get(7)[0]["postboard"] and "Veil of Summer" in practice.get(7)[0]["hand"]
    # Without Veil of Summer the same pile loses to their Force of Will.
    b, _, _ = practice.get(7)
    good = ["Brainstorm", "Thassa's Oracle", "Consider", "Unearth", "Polluted Delta"]
    assert engine.check(b, good)["verdict"] == engine.WORKS
    b["hand"] = ["No other cards in hand."]
    assert engine.check(b, good)["verdict"] == engine.FAILS


def test_listing_and_never_a_daily_board():
    names = practice.listing()
    assert [t["n"] for t in names] == list(range(1, 15)) and all(t["name"] and t["tests"] for t in names)
    for d in range(1, 29):
        assert "practice" not in puzzles.generate(f"2027-03-{d:02d}", "Timeless")
    with pytest.raises(ValueError):
        practice.get(15)


def test_strip_mine_and_ragavan_name_the_step_they_break():
    board, good, bad = practice.get(11)
    r = engine.check(board, bad)
    assert r["verdict"] == engine.FAILS and "Strip Mine stops it" in r["summary"] and "before step" in r["summary"]
    assert "They destroy your" in " | ".join(engine.check(board, good)["steps"]) or engine.check(board, good)["verdict"] == engine.WORKS
    # The usual pile puts Thassa's Oracle second, so losing the top card costs it a turn.
    board, good, bad = practice.get(12)
    assert engine.check(board, bad)["score"]["total"] < engine.check(board, good)["score"]["total"]
    # This one can't win at all once Ragavan connects.
    board["hand"] = ["Thought Scour"]
    r = engine.check(board, ["Dark Ritual", "Mystical Tutor", "Watery Grave", "Undercity Sewers", "Thassa's Oracle"])
    assert r["verdict"] == engine.FAILS and "Ragavan stops it" in r["summary"] and "Ragavan can attack after step" in r["summary"]


def test_brainstorm_and_ponder_puzzles_win_the_same_turn():
    for n, card in ((13, "Brainstorm"), (14, "Ponder")):
        board, good, _ = practice.get(n)
        r = engine.check(board, good)
        assert board["hand"][0] == card and r["score"]["turn"] == 0 and r["score"]["left"] == 0
        assert f"Cast {card}" in " | ".join(r["steps"])
