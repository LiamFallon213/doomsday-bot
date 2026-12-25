"""The pile checker, with piles worked out by hand."""

import copy

import pytest

from doomsday_bot import engine

GOOD = ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth"]


def board(**changes):
    b = {
        "format": "Timeless",
        "timing": "Your upkeep, before your draw step.",
        "life": 8,
        "hand": ["No other cards in hand."],
        "battlefield": ["Watery Grave", "Watery Grave", "Swamp"],
        "twist": "",
        "opponent_detail": {"life": 20, "lands": 3, "untapped": 0, "in_play": [], "holding": None, "notes": []},
    }
    opp = changes.pop("opp", {})
    b.update(changes)
    b["opponent_detail"] = {**b["opponent_detail"], **opp}
    return copy.deepcopy(b)


def test_known_good_pile_works_and_shows_the_line():
    # Draw Brainstorm; Brainstorm puts Oracle second from the top; Thought Scour mills it; Unearth returns it.
    r = engine.check(board(), GOOD)
    assert r["verdict"] == engine.WORKS
    assert any("Thought Scour" in s for s in r["steps"])
    assert r["steps"][-1].endswith("you win")


def test_pile_without_a_way_to_reach_oracle_fails():
    r = engine.check(board(), ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Daze"])
    assert r["verdict"] == engine.FAILS


def test_held_force_of_will_stops_it_and_says_where():
    r = engine.check(board(opp={"holding": "Force of Will"}), GOOD)
    assert r["verdict"] == engine.FAILS
    assert "Force of Will" in r["summary"] and "at step" in r["summary"]


def test_your_own_force_of_will_beats_theirs():
    r = engine.check(board(hand=["Force of Will", "Daze"], opp={"holding": "Force of Will"}), GOOD)
    assert r["verdict"] == engine.WORKS
    assert any("Counter their Force of Will" in s for s in r["steps"])


def test_daze_needs_mana_to_pay_for():
    # Daze costs them nothing; you have no spare mana to pay for it, so it stops the line.
    assert engine.check(board(opp={"holding": "Daze"}), GOOD)["verdict"] == engine.FAILS
    # With a fourth land you can pay the 1.
    four = board(battlefield=["Watery Grave", "Watery Grave", "Swamp", "Darkslick Shores"], opp={"holding": "Daze"})
    assert engine.check(four, GOOD)["verdict"] == engine.WORKS


def test_leyline_exiles_the_milled_oracle():
    r = engine.check(board(opp={"in_play": ["Leyline of the Void"]}), GOOD)
    assert r["verdict"] == engine.FAILS and "Leyline of the Void" in r["summary"]


def test_chalice_on_one_counters_the_cheap_spells():
    r = engine.check(board(opp={"in_play": ["Chalice of the Void (on 1)"]}), GOOD)
    assert r["verdict"] == engine.FAILS and "Chalice of the Void" in r["summary"]


def test_stifle_on_the_oracle_trigger():
    r = engine.check(board(opp={"holding": "Stifle", "untapped": 1}), GOOD)
    assert r["verdict"] == engine.FAILS
    # Tapped out, they can't cast it.
    assert engine.check(board(opp={"holding": "Stifle", "untapped": 0}), GOOD)["verdict"] == engine.WORKS


def test_twists_are_enforced():
    assert engine.check(board(twist="Your pile may not contain a land."), GOOD)["verdict"] == engine.FAILS
    assert engine.check(board(twist="You may cast at most two spells after Doomsday resolves."), GOOD)["verdict"] == engine.FAILS


def test_other_formats_are_not_checked():
    assert engine.check(board(format="Legacy"), GOOD)["verdict"] == engine.UNSURE


def test_piles_must_come_from_the_doomsday_list():
    b = board()
    assert engine.validate_pile(b, ["brainstorm", "Thassas Oracle", "polluted delta", "Thought Scour", "Unearth"]) == GOOD
    with pytest.raises(ValueError, match="Lotus Petal"):
        engine.validate_pile(b, ["Lotus Petal", "Brainstorm", "Daze", "Daze", "Daze"])
    with pytest.raises(ValueError, match="The deck has 1 Unearth"):
        engine.validate_pile(b, ["Unearth", "Unearth", "Daze", "Daze", "Daze"])
    with pytest.raises(ValueError, match="The deck has 1 Swamp"):
        engine.validate_pile(b, ["Swamp", "Brainstorm", "Daze", "Daze", "Daze"])  # one Swamp is already in play


def test_every_card_in_the_deck_is_known():
    for card in engine.deck_counts():
        assert engine.canonical(card) == card
