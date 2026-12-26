"""What they're holding, how many, and what's already gone: both engines, the odds, the puzzles and the form."""

import random
import sys
from pathlib import Path

import pytest

from doomsday_bot import clock, engine, fast, metagame, odds, practice, puzzles, solver

sys.path.insert(0, str(Path(__file__).parent))
from native import Native  # noqa: E402

ORACLE, FORCE = "Thassa's Oracle", "Force of Will"
MAIN, UPKEEP = puzzles.TIMINGS[0][0], next(t for t, _ in puzzles.TIMINGS if "upkeep" in t.lower())
GOOD = ["Thought Scour", "Cavern of Souls", ORACLE, "Unearth", ORACLE]  # wins this turn with Brainstorm


def spec(**k):
    return {"timing": MAIN, "life": 8, "hand": ["Brainstorm"], "battlefield": ["Watery Grave", "Watery Grave", "Swamp"], "graveyard": ["Doomsday"],
            "opp_lands": 3, "opp_untapped": 0, "opp_deck": "UBx Tempo", **k}


def check(pile, **k):
    return engine.check(solver.build(spec(**k)), pile)


def chance(threat, turns=1, mana=3, **k):
    return odds.Odds(solver.build(spec(**k))).chance(threat, turns, mana)


def test_a_lone_force_of_will_has_nothing_to_exile():
    pile = ["Thought Scour", ORACLE, "Watery Grave", "Unearth", ORACLE]
    alone, two = check(pile, opp_holding=FORCE, opp_hand=1), check(pile, opp_holding=FORCE, opp_hand=2)
    assert alone["verdict"] == engine.WORKS and alone["score"]["turn"] == 0  # they can't cast it this turn
    assert two["verdict"] != engine.WORKS or two["score"]["turn"] > 0
    unsaid = check(pile, opp_holding=FORCE)  # without a count, they have something
    assert (two["verdict"], two["score"]["turn"]) == (unsaid["verdict"], unsaid["score"]["turn"])
    rich = check(pile, opp_holding=FORCE, opp_hand=1, opp_lands=5, opp_untapped=5)  # but five lands will do
    assert rich["verdict"] != engine.WORKS or rich["score"]["turn"] > 0


def test_they_draw_a_card_to_exile_after_a_turn():
    now, later = ({"opp_holding": FORCE, "opp_hand": 1, "timing": MAIN, "hand": [], "battlefield": ["Watery Grave", "Watery Grave"], "tapped": t} for t in ([], ["Swamp"]))
    slow = [ORACLE, "Daze", "Daze", "Swamp", "Watery Grave"]
    assert check(slow, **now)["verdict"] == check(slow, **{**now, "opp_hand": 3})["verdict"]  # a turn on, it's the same as holding three


@pytest.mark.parametrize("card, deck", [("Blood Moon", "Mono-Red Stompy"), ("Magus of the Moon", "Mono-Red Stompy"), ("Harbinger of the Seas", "Temur Eldrazi")])
def test_a_moon_in_hand_comes_down_on_their_turn(card, deck):
    hand = {"hand": [], "battlefield": ["Watery Grave", "Watery Grave"], "tapped": ["Watery Grave"], "opp_deck": deck}
    pile = [ORACLE, "Daze", "Consider", "Thought Scour", "Unearth"]
    seen = check(pile, **hand, opp_holding=card)
    assert seen["verdict"] == check(pile, **hand, opp_in_play=[card])["verdict"] or seen["verdict"] == engine.FAILS
    assert not any(card in n for n in seen["notes"])  # it used to say it couldn't matter
    early = check(pile, **hand, opp_holding=card, opp_lands=0)  # they can't afford it in time
    assert early["verdict"] == check(pile, **hand, opp_lands=0)["verdict"]


def test_known_cards_do_what_they_do():
    win = check(GOOD)
    assert win["verdict"] == engine.WORKS and win["score"]["turn"] == 0
    for card in ("Blood Moon", "Chalice of the Void", "Thoughtseize", "Tormod's Crypt"):  # too slow for a win this turn
        r = check(GOOD, opp_holding=card, opp_untapped=3)
        assert r["verdict"] == engine.WORKS and r["score"]["turn"] == 0 and f"whatever they do with their {card}" in r["summary"]
    fast_win = lambda card, mana: (lambda r: r["verdict"] == engine.WORKS and r["score"]["turn"] == 0)(check(GOOD, opp_holding=card, opp_untapped=mana))
    for card, mana in (("Fatal Push", 1), ("Swords to Plowshares", 1), ("Into the Flood Maw", 1), ("Dismember", 1)):  # Oracle leaves with its trigger on the stack
        assert fast_win(card, mana - 1) and not fast_win(card, mana), card
    # evoked for free, unless it's their only card
    assert not check(GOOD, opp_holding="Solitude", opp_hand=2)["score"] or check(GOOD, opp_holding="Solitude", opp_hand=2)["score"]["turn"] > 0
    assert check(GOOD, opp_holding="Solitude", opp_hand=1)["score"]["turn"] == 0
    # Bowmasters comes in while Brainstorm is on the stack: 1 damage, and 1 more for each card you draw
    pinged = [check(GOOD, opp_holding="Orcish Bowmasters", opp_untapped=2, life=n)["score"] for n in (3, 8)]
    assert (not pinged[0] or pinged[0]["turn"] > 0) and pinged[1]["turn"] == 0


def test_every_card_the_form_offers_is_one_the_check_uses():
    opts = solver.options()
    assert {"Blood Moon", "Magus of the Moon", "Chalice of the Void", "Thalia, Guardian of Thraben", "Thoughtseize", "Swords to Plowshares",
            "Orcish Bowmasters", "Tormod's Crypt", FORCE, "Strip Mine"} <= set(opts["opp_holding"])
    for card in opts["opp_holding"]:
        r = check(GOOD, opp_holding=card)
        assert not any("isn't modelled" in n or "can't be cast at instant speed" in n for n in r["notes"]), card
    assert set(opts["held"]) == {d["name"] for d in metagame.DECKS} and "Blood Moon" in opts["held"]["Mono-Red Stompy"]


def test_both_engines_agree_about_their_hand(monkeypatch):
    """Each card they could hold, twice, with different hands and boards."""
    for limit in ("NODE_LIMIT", "SCORE_LIMIT", "TIDY_LIMIT"):
        monkeypatch.setattr(engine, limit, 400_000)
    native, rng, wins, changed = Native(), random.Random(4), 0, 0
    for i, card in enumerate(2 * solver.options()["opp_holding"]):
        board = solver.build(spec(
            timing=(MAIN, MAIN, UPKEEP)[i % 3], life=rng.choice([1, 3, 8]), hand=rng.sample(["Brainstorm", "Consider", "Unearth", "Ponder", "Daze"], 1 + i % 2), tapped=["Darkslick Shores"],
            opp_lands=rng.choice([1, 2, 3, 5]), opp_untapped=rng.choice([0, 1, 2, 5]), opp_hand=rng.choice(["", 1, 1, 2, 4]), opp_holding=card,
            opp_gone=rng.sample(["Daze", FORCE, "Fatal Push", "Ponder"], i % 3), opp_in_play=rng.choice([[], ["Deathrite Shaman"]])))
        pile = [ORACLE, ORACLE, "Thought Scour"] + rng.sample(["Consider", "Narcomoeba", "Cavern of Souls", "Watery Grave", "Dark Ritual"], 2)
        rng.shuffle(pile)
        want = engine._run(board, pile)
        native.load(board)
        got = native.check(pile)
        assert (got["status"] == 1) == (want["verdict"] == engine.WORKS), (board, pile)
        if got["status"] == 1:
            line = fast.replay(board, pile, got["path"])
            assert line["score"] == want["score"] and line["steps"] == want["steps"], (board, pile)
            wins += 1
        free = engine.check({**board, "opponent_detail": {**board["opponent_detail"], "holding": None}}, pile)
        changed += free["verdict"] != want["verdict"] or (free["score"] or {}).get("turn") != (want["score"] or {}).get("turn")
    assert wins > 25 and changed > 10


def test_fewer_cards_are_less_likely_to_be_force_of_will():
    by = [chance(FORCE, opp_hand=n) for n in range(8)]
    assert by == sorted(by) and by[0] == 0 and by[1] < 0.75 * by[4]  # with none, the one they draw has nothing to go with it
    assert abs(chance(FORCE, opp_hand=4) - chance(FORCE)) < 0.02  # about what they'd have anyway
    assert chance(FORCE, opp_hand=2, opp_holding="Brainstorm" if "Brainstorm" in odds.THREAT_OF else "Daze") > chance(FORCE, opp_hand=1)  # you know they have a blue card


def test_cards_that_are_gone_arent_in_their_hand():
    counts = [chance(FORCE, 2, opp_gone=[FORCE] * n) for n in range(5)]
    assert counts == sorted(counts, reverse=True) and counts[4] == 0 < counts[3]
    assert chance(FORCE, 2, opp_gone=["Ponder", "Brainstorm", "Fatal Push", "Polluted Delta"]) > counts[0]  # looking through cards that aren't it
    assert chance("Daze", 0, opp_gone=["Daze"] * 4) == 0
    o = odds.Odds(solver.build(spec(opp_gone=[FORCE, FORCE])))
    assert "counts the 2 already in their graveyard or exile" in o.history(FORCE) and "graveyard" not in o.history("Daze")


def test_what_theyve_shown_points_to_a_deck():
    likely = lambda **k: solver.likely_decks(solver.build(spec(opp_deck="", **k)))
    assert likely()["seen"] == 0
    r = likely(opp_gone=["Ocelot Pride"], opp_in_play=["Goblin Bombardment"])
    assert r["seen"] == 2 and r["decks"][0]["deck"] == "Mardu Energy" and r["decks"][0]["percent"] > 90
    unsure = likely(opp_gone=["Daze", "Fatal Push"])["decks"]
    assert len(unsure) > 1 and unsure[0]["percent"] < 80
    odd = likely(opp_gone=["Ocelot Pride", "Guide of Souls", "Show and Tell"])["decks"][0]  # one card off the list doesn't rule it out
    assert odd["deck"] == "Mardu Energy"


def test_exiled_cards_stay_out_of_the_pile():
    board = solver.build(spec(exiled=["Unearth", "Thought Scour", ORACLE]))
    left = dict(engine.pile_choices(board))
    before = dict(engine.pile_choices(solver.build(spec())))
    for c in ("Unearth", "Thought Scour", ORACLE):
        assert left.get(c, 0) == before[c] - 1
    with pytest.raises(ValueError):
        engine.validate_pile(board, [ORACLE] * before[ORACLE] + ["Daze"] * (5 - before[ORACLE]))
    with pytest.raises(ValueError):
        solver.build(spec(exiled=[ORACLE] * 9))
    search = solver.Solver(board)
    search.step(1.0)
    assert all(pile.count(c) <= left.get(c, 0) for t in search.top() for pile in [t["pile"]] for c in pile)


def test_every_puzzle_says_how_many_cards_they_hold():
    boards = [puzzles.generate(f"2027-01-{i % 28 + 1:02d}", "Timeless", i) for i in range(300)] + [b for b, *_ in practice.PUZZLES]
    for b in boards:
        d = b["opponent_detail"]
        assert (1 if d["holding"] else 0) <= d["hand"] <= 7 and f"{puzzles.count_cards(d['hand'])} in hand" in b["opponent"]
        assert f"{puzzles.count_cards(d['hand'])} in hand" in dict(puzzles.board_sections(b))[f"Opponent: {b['opponent_deck']} ({b['opponent_tier']} tier)"]
    alone = [b for b in boards if b["opponent_detail"]["hand"] == 1 and (b["opponent_detail"]["holding"] or "").startswith(FORCE)]
    assert alone and all(any(puzzles.ALONE in n for n in b["opponent_detail"]["notes"]) for b in alone)
    usual = [b["opponent_detail"]["hand"] - clock.average_hand(b["opponent_deck"], b["opponent_detail"]["lands"], b["postboard"]) for b in boards]
    assert abs(sum(usual) / len(usual)) < 0.5
