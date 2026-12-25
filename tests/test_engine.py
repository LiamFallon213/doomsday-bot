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
    assert "you win on your next turn" in r["steps"][-1]
    # Doomsday resolved last turn (upkeep board), so: works 1 + next turn 2 + perfect pile 2.
    assert r["score"]["total"] == sum(p for p, _ in engine.score_parts(1, 0, False)) and r["score"]["left"] == 0


def total(b, pile=GOOD):
    r = engine.check(b, pile)
    return r["score"]["total"] if r["verdict"] == engine.WORKS else 0


def test_slow_pile_scores_less():
    # Without Unearth the pile only wins by drawing into Oracle the turn after next.
    r = engine.check(board(), ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Daze"])
    assert r["verdict"] == engine.WORKS and r["score"]["turn"] == 2
    assert r["score"]["total"] == sum(p for p, _ in engine.score_parts(2, r["score"]["left"], False))
    assert r["score"]["total"] < engine.check(board(), GOOD)["score"]["total"]


def test_the_best_scoring_line_is_chosen():
    # Brainstorm now, pass, then Thought Scour empties the library: Oracle wins even if it's removed in response.
    b = board(timing="Your first main phase. Your land drop for the turn is still available.", hand=["Brainstorm"])
    r = engine.check(b, ["Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth", "Watery Grave"])
    reasons = [p["reason"] for p in r["score"]["parts"]]
    # Two good lines: win this turn with a card left, or wait a turn for a perfect pile that survives removal.
    # The check scores the better of the two.
    same = sum(p for p, _ in engine.score_parts(0, 1, False))
    slow = sum(p for p, _ in engine.score_parts(1, 0, True))
    assert r["score"]["total"] == max(same, slow)
    assert ("wins the turn Doomsday resolved" in reasons) == (same > slow)


def test_score_numbers():
    # Out of 10: works 2, speed 6 / 3 / 1, perfect pile 2, or 1 for surviving a removal if not perfect.
    assert engine.MAX_SCORE == 10 == sum(p for p, _ in engine.score_parts(0, 0, True))  # removal doesn't stack
    assert sum(p for p, _ in engine.score_parts(0, 1, False)) == 8  # works + same turn
    assert sum(p for p, _ in engine.score_parts(0, 1, True)) == 9   # ... and wins through one removal
    assert sum(p for p, _ in engine.score_parts(1, 2, False)) == 5  # works + next turn
    assert sum(p for p, _ in engine.score_parts(2, 2, False)) == 3  # works + the turn after
    assert sum(p for p, _ in engine.score_parts(3, 2, False)) == 2  # works, later
    assert sum(p for p, _ in engine.score_parts(1, 0, True)) == 7   # next turn and perfect


def test_nothing_wins_within_two_turns_fails():
    b = board(timing="Your first main phase. You have already played a land this turn.", battlefield=["Swamp"])
    assert engine.check(b, ["Daze", "Daze", "Daze", "Daze", "Thassa's Oracle"])["verdict"] == engine.FAILS


def test_held_force_of_will_stops_it_and_says_where():
    r = engine.check(board(opp={"holding": "Force of Will"}), GOOD)
    assert r["verdict"] == engine.FAILS
    assert "Force of Will" in r["summary"] and "at step" in r["summary"]


def test_your_own_force_of_will_beats_theirs():
    r = engine.check(board(hand=["Force of Will", "Daze"], opp={"holding": "Force of Will"}), GOOD)
    assert r["verdict"] == engine.WORKS
    assert any("Counter their Force of Will" in s for s in r["steps"])


def test_daze_needs_mana_to_pay_for():
    # Daze costs them nothing; with no spare mana you can't pay for it, so only a slower line survives.
    assert total(board(opp={"holding": "Daze"})) < total(board())
    # With a fourth land you can pay the 1 and keep the fast, perfect line.
    four = board(battlefield=["Watery Grave", "Watery Grave", "Swamp", "Darkslick Shores"], opp={"holding": "Daze"})
    assert total(four) == total(board())


def test_leyline_exiles_the_milled_oracle():
    # Thought Scour's milled Oracle is exiled, so Unearth has nothing to return: only the slow draw works.
    assert total(board(opp={"in_play": ["Leyline of the Void"]})) < total(board())


def test_chalice_on_one_counters_the_cheap_spells():
    r = engine.check(board(opp={"in_play": ["Chalice of the Void (on 1)"]}), GOOD)
    assert r["verdict"] == engine.FAILS and "Chalice of the Void" in r["summary"]


def test_stifle_on_the_oracle_trigger():
    r = engine.check(board(opp={"holding": "Stifle", "untapped": 1}), GOOD)
    assert r["verdict"] == engine.FAILS
    # Tapped out, they can't cast it.
    assert engine.check(board(opp={"holding": "Stifle", "untapped": 0}), GOOD)["verdict"] == engine.WORKS


def test_stifle_is_only_used_on_the_oracle_trigger():
    # They hold Stifle for the Oracle trigger, and the check says so at the right step.
    r = engine.check(board(opp={"holding": "Stifle", "untapped": 1}), GOOD)
    assert "stop it at step 8" in r["summary"] and "Thassa's Oracle's trigger" in r["steps"][7]
    assert not any("Stifle on Polluted Delta" in s for s in r["steps"])
    for held in ("Stifle", "Consign to Memory"):
        b = board(battlefield=["Watery Grave"] * 4, opp={"holding": held, "untapped": 1})
        # A second Thassa's Oracle wins through the stifled first trigger.
        two = ["Brainstorm", "Thassa's Oracle", "Thassa's Oracle", "Polluted Delta", "Unearth"]
        r = engine.check(b, two)
        assert r["verdict"] == engine.WORKS, r["summary"]
        assert any(f"They cast {held} on Thassa's Oracle's trigger" in s for s in r["steps"])


def test_twists_are_enforced():
    assert engine.check(board(twist="Your pile may not contain a land."), GOOD)["verdict"] == engine.FAILS
    assert total(board(twist="You may cast at most two spells after Doomsday resolves.")) < total(board())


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


def test_sideboard_cards_only_post_board():
    pile = ["Veil of Summer", "Brainstorm", "Daze", "Daze", "Daze"]
    assert engine.validate_pile(board(postboard=True), pile)[0] == "Veil of Summer"
    with pytest.raises(ValueError, match="sideboard card"):
        engine.validate_pile(board(postboard=False), pile)


def test_stifle_is_not_spent_on_a_fetchland():
    b = board(hand=["Polluted Delta"], timing="Your first main phase. Your land drop for the turn is still available.",
              opp={"holding": "Stifle", "untapped": 1})
    r = engine.check(b, ["Watery Grave", "Brainstorm", "Thassa's Oracle", "Thassa's Oracle", "Consider"])
    assert any("Crack Polluted Delta" in s for s in r["steps"])
    assert "Thassa's Oracle's trigger" in r["steps"][int(r["summary"].split("step ")[1].rstrip(".")) - 1]


def test_daze_and_force_need_a_spell_to_target():
    # Brainstorm finds Daze; it can't be cast with nothing on the stack just to bounce and replay a land.
    r = engine.check(board(), ["Thassa's Oracle", "Brainstorm", "Consider", "Ponder", "Daze"])
    assert not any(s.split(". ", 1)[1].startswith("Cast Daze") for s in r["steps"])


def test_card_choices_follow_the_board_and_copy_limits():
    b = board(postboard=False, hand=["Thassa's Oracle"])
    left = dict(engine.pile_choices(b))
    assert left["Thassa's Oracle"] == 1          # 2 in the deck, 1 already in hand
    assert left["Watery Grave"] == 2             # 4 in the deck, 2 on the battlefield
    assert "Veil of Summer" not in left          # game 1: no sideboard cards
    assert "Veil of Summer" in dict(engine.pile_choices(board(postboard=True)))
    assert "Thassa's Oracle" not in dict(engine.pile_choices(b, ["Thassa's Oracle"]))  # last copy picked
    # Autocomplete: start of a word first, then anywhere in the name; only legal cards.
    assert engine.suggest(b, "bra")[0] == "Brainstorm"
    assert engine.suggest(b, "oracle") == ["Thassa's Oracle"]
    assert engine.suggest(b, "oracle", ["Thassa's Oracle"]) == []
    assert engine.suggest(b, "veil") == []
    assert engine.suggest(b, "") == engine.core_first([c for c, _ in engine.pile_choices(b)])[:25]


def test_core_cards_come_first_when_legal():
    b = board()
    assert engine.suggest(b, "")[:3] == ["Thassa's Oracle", "Brainstorm", "Thought Scour"] or "Thought Scour" in b["hand"]
    assert engine.suggest(b, "")[0] == "Thassa's Oracle"
    assert engine.suggest(b, "c")[0] == "Consider"
    # A core card with no copy left on this board isn't offered.
    gone = engine.suggest(b, "", ["Thassa's Oracle", "Thassa's Oracle"])
    assert "Thassa's Oracle" not in gone and gone[0] == "Brainstorm"


def test_lands_in_play_mostly_two_or_three():
    from collections import Counter
    from doomsday_bot import puzzles
    seen = Counter()
    for d in range(1, 29):
        for m in range(1, 7):
            b = puzzles.generate(f"2027-{m:02d}-{d:02d}", "Timeless")
            seen[len([c for c in b["battlefield"] if not c.startswith("No ") and c in puzzles.LANDS["Timeless"]]) + len(b["tapped"])] += 1
    total = sum(seen.values())
    assert (seen[2] + seen[3]) / total > 0.55 and sum(seen[n] for n in seen if n >= 5) / total < 0.12


def test_fetched_surveil_land_surveils_after_the_shuffle():
    # Delta fetches Undercity Sewers: the library is shuffled before Sewers' surveil resolves, so it
    # can't count on binning Narcomoeba (which would add devotion and win through a removal spell).
    b = board(battlefield=["Watery Grave", "Watery Grave"])
    o = "Thassa's Oracle"
    r = engine.check(b, ["Polluted Delta", o, "Narcomoeba", "Undercity Sewers", "Cavern of Souls"])
    assert r["verdict"] == engine.WORKS and r["score"]["total"] == 3
    steps = " | ".join(r["steps"])
    assert steps.index("Fetch Undercity Sewers") < steps.index("Shuffle your library") < steps.index("Surveil")
    # Played from hand there's no shuffle: the surveil sees the real top card.
    st, ctx = engine.setup(board(hand=["Undercity Sewers"]), ["Daze", "Narcomoeba", o, "Daze", "Daze"])[0]
    c = engine.Checker(ctx)
    drawn = c.advance(st)[1][1]
    assert "Play Undercity Sewers (enters tapped) and surveil Narcomoeba to the graveyard" in [l for l, _ in c.moves(drawn)]
