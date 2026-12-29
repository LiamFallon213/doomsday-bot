"""How likely the opponent is to have each card the board doesn't show."""

import csv
import pathlib
import re
from math import comb

import pytest

from doomsday_bot import clock, engine, metagame, odds

ROOT = pathlib.Path(__file__).resolve().parent.parent


def board(deck=None, **k):
    detail = {"lands": 3, "untapped": 1, "in_play": [], "holding": None, **k.pop("opp", {})}
    return {"opponent_deck": deck, "opponent_detail": detail, "life": 8, "postboard": False, **k}


def test_drawing_at_least_one_copy():
    assert abs(odds.at_least_one(4, 7, 60) - (1 - comb(56, 7) / comb(60, 7))) < 1e-9
    assert odds.at_least_one(0, 7, 60) == odds.at_least_one(4, 0, 60) == 0
    assert odds.at_least_one(4, 1, 60) < odds.at_least_one(4, 1.5, 60) < odds.at_least_one(4, 2, 60)


def test_only_cards_their_deck_plays():
    for d in metagame.DECKS:
        for post in (False, True):
            have = odds.counts(d, post)
            for t in odds.Odds(board(d["name"], postboard=post)).names:
                assert any(c in have for c in odds.THREATS[t]), (d["name"], t)
    assert "Force of Will" not in odds.Odds(board("Mardu Energy")).names
    assert "Force of Will" in odds.Odds(board("Dimir Reanimator")).names


def test_every_threat_is_in_someones_list():
    cards = {c for d in metagame.DECKS for z in ("main", "side") for _, c, _ in d[z]}
    assert not {c for t in odds.THREATS.values() for c in t} - cards - {"Tormod's Crypt", "Blood Moon"}
    assert not {c for group in odds.COLORS.values() for c in group} - cards


def test_mana_copies_and_turns_matter():
    o = odds.Odds(board("UBx Tempo", postboard=True))
    assert o.chance("Stern Scolding", 0, 0) == 0 < o.chance("Stern Scolding", 0, 1)  # needs a mana
    assert o.chance("Force of Will", 0, 0) > 0  # doesn't
    assert o.chance("Strip Mine", 0, 3) == 0 < o.chance("Strip Mine", 1, 3) < o.chance("Strip Mine", 2, 3)  # played on their turn
    seen = odds.Odds(board("UBx Tempo", opp={"holding": "Force of Will"}))
    assert seen.chance("Force of Will", 0, 0) < odds.Odds(board("UBx Tempo")).chance("Force of Will", 0, 0)


def test_not_knowing_their_deck_averages_over_the_ones_it_could_be():
    any_deck, blue = odds.Odds(board()), odds.Odds(board(opponent_blue=True))
    assert 0 < any_deck.chance("Force of Will", 0, 0) < blue.chance("Force of Will", 0, 0)
    seen = odds.Odds(board(opp={"holding": "Daze"}))  # a card you've seen narrows it down too
    assert seen.chance("Force of Will", 0, 0) > any_deck.chance("Force of Will", 0, 0)
    strip = odds.Odds(board(opponent_strip=True))
    assert strip.chance("Strip Mine", 1, 3) > any_deck.chance("Strip Mine", 1, 3)
    assert abs(sum(w for _, w in odds.possible_decks(board())) - 1) < 1e-9


def test_lurrus_is_a_small_metagame_of_its_own():
    # Every deck that could have it as a companion: it's in the sideboard, and no permanent in the main deck costs more than two
    facts = dict((m[0], (int(m[1]), int(m[2]))) for m in re.findall(r'\{"([^"]+)", (\d+), \d+, \d+, \{[\d,]+\}, (\d+),', (ROOT / "research" / "decks.h").read_text(encoding="utf-8")))
    legal = [d["name"] for d in metagame.DECKS if any(c == "Lurrus of the Dream-Den" for _, c, _ in d["side"])
             and all(facts[c][0] <= 2 or not facts[c][1] & (2 | 4 | 8 | 16) for _, c, _ in d["main"])]
    assert sorted(legal) == sorted(metagame.LURRUS_DECKS)
    o = odds.Odds(board(opponent_lurrus=True, opp={"lands": 0, "untapped": 0}))
    share = {name: w for name, _, w in o.decks}
    assert set(share) == set(metagame.LURRUS_DECKS) and sum(share.values()) == pytest.approx(1)
    assert max(share, key=share.get) == "Mardu Energy" and "Mardu Energy 31%" in o.clock_from()
    # It's the average of its decks, weighted by how common they are
    apart = {n: odds.Odds(board(n, opp={"lands": 0, "untapped": 0})) for n in share}
    assert o.chance("Discard", 1, 1) == pytest.approx(sum(w * apart[n].chance("Discard", 1, 1) for n, w in share.items()))
    assert o.keeps(1) == pytest.approx(sum(w * apart[n].keeps(1) for n, w in share.items()), abs=0.01)
    blue = odds.Odds(board(opponent_lurrus=True, opponent_blue=True))
    assert {n for n, *_ in blue.decks} == {"UBx Tempo", "Izzet Lurrus", "Dimir Doomsday", "Daze Shredder"}


def test_giving_turns_costs_more_at_low_life_and_against_fast_decks():
    fast, slow = odds.Odds(board("Sneak and Show")), odds.Odds(board("Azorius Blink"))
    assert fast.keeps(0) == 1 > slow.keeps(1) > fast.keeps(1) > fast.keeps(2) > 0
    assert odds.Odds(board("Azorius Blink", life=3)).keeps(2) < slow.keeps(2)


def test_the_board_lists_what_to_plan_for():
    text = engine.threats_text(board("Mardu Energy", format="Timeless"))
    assert "a kill spell on Oracle" in text and "exile removal on Oracle" in text and "Strip Mine 24%" in text
    assert engine.threats_text(board("Mardu Energy", format="Legacy")) == ""


# --- how soon they kill you: simulated games for Mardu Energy (clock.py) ---------------------------------------

def mardu(in_play=(), **over):
    lands = over.pop("lands", 2)
    return odds.Odds(board("Mardu Energy", opp={"in_play": list(in_play), "lands": lands}, **over))


def test_the_simulated_clock_moves_the_right_way():
    ajani, bomb = "Ajani, Nacatl Pariah", "Goblin Bombardment"
    guide = mardu(["Guide of Souls"])
    assert guide.keeps(0) == 1 > guide.keeps(1) > guide.keeps(2) > guide.keeps(3) > 0
    assert mardu(["Guide of Souls", ajani]).keeps(1) < guide.keeps(1)               # more on the board
    assert mardu([ajani, bomb]).keeps(1) < 0.2 < mardu([ajani]).keeps(1)            # Ajani and Bombardment together
    assert mardu(["Guide of Souls", ajani], life=5).keeps(1) < mardu(["Guide of Souls", ajani], life=9).keeps(1)
    assert mardu(["Guide of Souls", ajani], lands=4).keeps(1) < mardu(["Guide of Souls", ajani], lands=2).keeps(1)
    crowd = mardu([ajani, ajani, bomb, "Ocelot Pride", "Amped Raptor", "Guide of Souls"], life=1)
    assert 1 > crowd.keeps(1) > crowd.keeps(2) > crowd.keeps(3) > 0                 # never a certain loss: the search needs that


def test_not_saying_what_they_have_uses_a_typical_board():
    empty, unknown = mardu(lands=3), mardu(lands=3, creatures_unknown=True)
    assert empty.keeps(1) > 0.9 and unknown.keeps(1) < 0.6
    assert "no creatures and 3 lands" in empty.clock_from() and "a typical board with 3 lands" in unknown.clock_from()
    assert "simulated Sneak and Show games" in odds.Odds(board("Sneak and Show")).clock_from()
    assert "the 21 decks they could be on" in odds.Odds(board()).clock_from()        # an average of every deck
    mixed = odds.Odds(board(opp={"lands": 3}, creatures_unknown=True))               # one of the decks it could be
    assert mixed.keeps(1) < odds.Odds(board(opp={"lands": 3})).keeps(1)


@pytest.mark.parametrize("deck", [d["name"] for d in metagame.DECKS])
def test_the_weights_match_the_simulated_games(deck):
    """The solver's numbers against research/decks, so weights that weren't made from those games show up."""
    import csv
    import pathlib
    from doomsday_bot import clock
    w, folder = clock.WEIGHTS[deck], pathlib.Path(__file__).parent.parent / "research" / "decks" / deck.lower().replace(" ", "_").replace("-", "_")
    checked, big = 0, []
    for r in csv.DictReader(open(folder / "boards.csv", encoding="utf-8")):
        if r["family"] == "board" and r["scenario"].endswith("hand=4"):
            name, rest = r["scenario"].split(" lands=")
            cards, lands, k = [] if name == "nothing" else [c.replace(";", ",") for c in name.split(" + ")], int(rest[0]), int(r["turns"])
            curve, more, up = clock.board_curve(deck, k, cards, lands)
            assert (more, up) == (0, 1) and all(abs(clock.look(curve, life) - float(r[f"ge{life}"])) < 0.0051 for life in (3, 8, 14)), r["scenario"]
            checked += 1
            if len(cards) == 3:  # a board that isn't there is worked out from one that is
                curve, more, up = clock.board_curve(deck, k, cards, lands, most=2)
                big.append(abs(clock.shift(clock.look(curve, 8 - more), up) - float(r["ge8"])))
    assert checked >= 12 and (not big or sum(big) / len(big) < 0.04)
    # whole games with no board listed are read straight from the results: here, one turn for a deck with two lands
    rows = [float(r["ge4"]) for r in csv.DictReader(open(folder / "games.csv", encoding="utf-8")) if r["family"] == "game_lands" and r["turns"] == "1" and r["scenario"].endswith("taps_out g1 lands=2")]
    assert min(rows) - 0.001 <= clock.look(w[1]["typical"][2], 4) <= max(rows) + 0.001


def test_mardus_cards_come_from_the_simulated_games():
    one, two = mardu(lands=1), mardu(lands=2)
    assert one.chance("Ragavan", 1, 1) < 0.2 and two.chance("Discard", 1, 2) > 0.3  # an early Ragavan would be in play already
    for o in (one, two):
        assert o.chance("Strip Mine", 0, 2) == 0 < o.chance("Strip Mine", 1, 2) < o.chance("Strip Mine", 2, 2)
        assert o.chance("Exile", 1, 0) == 0 < o.chance("Exile", 1, 1)  # Swords needs a mana
    seen = mardu(["Strip Mine"], lands=2)
    assert abs(seen.chance("Strip Mine", 1, 2) - 0.75 * two.chance("Strip Mine", 1, 2)) < 1e-9  # one of the four is on the table
    late, early = mardu(lands=2, postboard=True), mardu(lands=1, postboard=True)
    assert early.chance("Discard", 1, 2) > one.chance("Discard", 1, 2)              # Thoughtseize comes in, and they mulligan for hate
    assert late.chance("Discard", 1, 2) < early.chance("Discard", 1, 2)             # but by turn two they've already used it on you


# --- Dimir Reanimator ---------------------------------------------------------------------------------------------

def reanimator(in_play=(), **over):
    lands, untapped = over.pop("lands", 2), over.pop("untapped", 0)
    return odds.Odds(board("Dimir Reanimator", opp={"in_play": list(in_play), "lands": lands, "untapped": untapped}, **over))


def test_reanimators_clock_moves_the_right_way():
    atraxa, shaman = "Atraxa, Grand Unifier", "Deathrite Shaman"
    assert reanimator([atraxa], life=7).keeps(1) < 0.05 < 0.7 < reanimator([atraxa], life=8).keeps(1)  # she hits for 7
    assert reanimator([atraxa], life=12).keeps(2) < 0.05                                               # and does it again
    assert reanimator([atraxa, shaman], life=8).keeps(1) < 0.05                                        # with a drain for 2 more
    assert reanimator([], life=8).keeps(1) > 0.95 > reanimator([], life=8).keeps(2) > reanimator([shaman], life=8).keeps(2)
    assert reanimator([shaman], life=4, untapped=1).keeps(1) < 0.1 < 0.9 < reanimator([shaman], life=4).keeps(1)  # a drain on your turn too
    assert "simulated Dimir Reanimator games" in reanimator([shaman]).clock_from()


def test_reanimators_cards():
    o = reanimator(untapped=2)
    assert o.chance("Reanimate", 0, 2) == 0 < 0.4 < o.chance("Reanimate", 1, 2) < o.chance("Reanimate", 2, 2)
    assert 0.2 < o.chance("Force of Will", 0, 2) < o.chance("Force of Will", 1, 2) < o.chance("Force of Will", 2, 2)
    assert o.chance("Kill", 1, 0) == 0 < o.chance("Kill", 1, 1) and "Stern Scolding" not in o.names
    assert "Stern Scolding" in reanimator(postboard=True).names
    assert "Reanimate" in odds.Odds(board("Golgari Midrange")).names and "Reanimate" not in odds.Odds(board("Mardu Energy")).names


# --- They never let Doomsday resolve if they can help it ------------------------------------------------------------

def test_a_counterspell_that_could_have_stopped_doomsday_is_one_they_found_since():
    main, upkeep = "Your first main phase. You have already played a land this turn.", "Your upkeep, before your draw step."
    for deck in ("Dimir Reanimator", "UBx Tempo", "Azorius Blink", "Izzet Tempo"):  # simulated or not
        o = odds.Odds(board(deck, timing=main, battlefield=[], opp={"lands": 2, "untapped": 0}))
        for card in ("Force of Will", "Daze"):
            assert o.chance(card, 0, 0) == 0 < 0.1 < o.chance(card, 1, 2) < o.chance(card, 2, 2) < 0.6, (deck, card)
        # they've drawn a card by your next upkeep, as if you'd given them a turn
        later = odds.Odds(board(deck, timing=upkeep, battlefield=[], opp={"lands": 2, "untapped": 0}))
        assert abs(later.chance("Force of Will", 0, 0) - o.chance("Force of Will", 1, 0)) < 1e-9


def test_a_counterspell_that_couldnt_have_stopped_doomsday_may_have_been_there_all_along():
    main = "Your first main phase. You have already played a land this turn."
    tight = odds.Odds(board("Izzet Tempo", timing=main, battlefield=[], postboard=True, opp={"lands": 2, "untapped": 1}))
    spare = odds.Odds(board("Izzet Tempo", timing=main, battlefield=["Watery Grave"], postboard=True, opp={"lands": 2, "untapped": 1}))
    tapped = odds.Odds(board("Izzet Tempo", timing=main, battlefield=[], postboard=True, opp={"lands": 2, "untapped": 0}))
    assert tight.chance("Daze", 0, 1) == 0 < spare.chance("Daze", 0, 1)                   # you'd have paid for Daze
    assert spare.chance("Force of Will", 0, 1) == 0                                       # but not for this
    assert tight.chance("Spell Pierce", 0, 1) == 0 == spare.chance("Spell Pierce", 0, 1)  # one land doesn't pay 2
    assert tapped.chance("Spell Pierce", 1, 1) > tight.chance("Spell Pierce", 1, 1) > 0   # they had no mana for it
    assert "had the mana to pay" in spare.history("Daze") and "found it since" in tight.history("Daze") and "the mana left for it" in tight.history("Kill")


def test_how_fast_they_find_a_counterspell_matches_the_simulated_games(monkeypatch):
    from doomsday_bot import clock
    b = board("Dimir Reanimator", timing="Your first main phase. You have already played a land this turn.", battlefield=[], opp={"lands": 2, "untapped": 0})
    games = odds.Odds(b)
    monkeypatch.setattr(clock, "WEIGHTS", {})
    counted = odds.Odds(b)
    for card in ("Force of Will", "Daze"):
        assert all(abs(games.chance(card, k, 2) - counted.chance(card, k, 2)) < 0.05 for k in (0, 1, 2, 3))


# --- How many cards they hold -------------------------------------------------------------------------------------

def test_more_cards_in_hand_is_never_better_for_you():
    main = "Your first main phase. You have already played a land this turn."
    for d in metagame.DECKS:
        for post in (False, True):
            by = [odds.Odds(board(d["name"], timing=main, battlefield=[], postboard=post, opp={"lands": 2, "untapped": 2, "hand": h})) for h in range(8)]
            for t in odds.REMOVAL + ("Force of Will", "Daze", "Strip Mine", "Discard"):
                for turns in (0, 1, 2):
                    p = [o.chance(t, turns, 2) for o in by]
                    assert all(b > a - 0.005 for a, b in zip(p, p[1:])) and 0 <= p[0] and p[-1] <= 1, (d["name"], t, turns)
            assert all(by[0].chance(t, 0, 2) == 0 for t in odds.HELD)  # an empty hand holds nothing


def test_their_average_hand_changes_nothing():
    from doomsday_bot import clock
    for deck in ("UBx Tempo", "Mardu Energy", "Dimir Reanimator", "Temur Eldrazi"):
        avg = clock.WEIGHTS[deck]["hand"][0][2]
        for t in clock.WEIGHTS[deck]["has"]:
            if t in odds.THREATS:
                assert abs(clock.has_chance(deck, t, 1, 2, False, hand=avg) - clock.has_chance(deck, t, 1, 2, False)) < 1e-9
        assert abs(clock.kill_chance(deck, 1, 8, 2, hand=avg, known_hand=True) - clock.kill_chance(deck, 1, 8, 2)) < 1e-9


def test_hand_sizes_match_the_simulated_games():
    """The formula against the games themselves: with one land fewer than average cards, and with more."""
    import csv
    import pathlib
    from doomsday_bot import clock
    root, off = pathlib.Path(__file__).resolve().parent.parent / "research" / "decks", []
    for deck in ("UBx Tempo", "Mardu Energy", "Dimir Reanimator", "Izzet Tempo"):
        for r in csv.DictReader(open(root / deck.lower().replace(" ", "_") / "cards.csv", encoding="utf-8")):
            if r["turns_had"] == "2" and r["lands"] == "2" and r["post"] == "0" and r["strips_early"] == "0" and r["hand"] != "all" and int(r["games"]) > 3000 and r["turns_given"] in "12":
                for t in ("Kill", "Exile", "Force of Will", "Daze", "Discard"):
                    if t in r and t in clock.WEIGHTS[deck]["has"]:
                        off.append(abs(clock.has_chance(deck, t, int(r["turns_given"]), 2, False, hand=int(r["hand"])) - float(r[t])))
    assert len(off) > 30 and sum(off) / len(off) < 0.04 and max(off) < 0.15


# --- Cards that need rules of their own -----------------------------------------------------------------------------

def test_they_mulligan_post_board():
    # They know you're on Doomsday, so most decks look for a free counterspell or hate and end up with fewer cards (Liam).
    rows = {r["deck"]: r for r in csv.DictReader(open(ROOT / "research" / "decks" / "mulligans.csv", encoding="utf-8")) if r["on_the"] == "draw"}
    assert len(rows) == len(metagame.DECKS)
    for name, r in rows.items():
        hand, post = clock.WEIGHTS[name]["hand"]
        if not r["looks_for"]:
            continue
        assert post[0] < hand[0] - 0.1, name                                      # before their first turn
        assert float(r["has_one"]) > 60, name                                     # and they usually find one
        assert float(r["four"]) == 0 or r["looks_for"] == "hate", name            # a deck with counterspells never goes below five
        assert float(r["four"]) < 6 and float(r["seven"]) < 75, name
    assert rows["Golgari Fleshraker"]["looks_for"] == ""                          # it has too few cards to look for
    # On a board you've listed, a guess at their hand is a card or so smaller than in game 1. A number you give is used as it is.
    guess, told = (clock.kill_chance("Mono-Red Stompy", 2, 8, 2, ["Hexing Squelcher"], 4, True, known_hand=known) for known in (False, True))
    assert guess < told


def test_an_oracle_in_hand_makes_show_and_tell_a_dead_card():
    show, other = odds.Odds(board("Sneak and Show", creatures_unknown=True)), odds.Odds(board("UBx Tempo", creatures_unknown=True))
    assert show.show_gain(2, 0) == 1 < show.show_gain(2, 1) < show.show_gain(2, 2) <= show.most_gain
    assert other.show_gain(2, 2) == other.most_gain == 1


def test_two_cards_in_their_graveyard_help_the_decks_that_use_it():
    from doomsday_bot import clock
    for d in metagame.DECKS:
        for post in (False, True):
            o = odds.Odds(board(d["name"], creatures_unknown=True) | {"postboard": post})
            table = [[o.scoured(turns, left) for left in range(turns + 1)] for turns in range(4)]
            assert all(0.5 < x <= clock.SCOURED for row in table for x in row), d["name"]  # it always costs a little (Liam)
            assert all(row[0] == clock.SCOURED for row in table)                          # with no more turns, that's all
    cost = lambda deck: 1 - odds.Odds(board(deck, creatures_unknown=True)).scoured(1, 1)
    assert min(map(cost, ("Izzet Lurrus", "Izzet Tempo", "Mono-Black Scam"))) > 0.02 > max(map(cost, ("Mardu Energy", "Izzet Affinity", "Sneak and Show")))
    assert min(map(cost, ("Daze Shredder", "Mono-Black Aggro"))) > cost("Izzet Tempo")    # Moonshadow and Nethergoyf
    unsure = odds.Odds(board("", creatures_unknown=True))
    assert clock.SCOURED >= unsure.scoured(2, 2) > 0.8


def test_removal_needs_mana_left_after_their_turn():
    """Mardu normally taps out to kill you, so after a turn of theirs, Swords is only there if they had mana to spare."""
    from doomsday_bot import clock
    main = "Your first main phase. You have already played a land this turn."
    on = lambda deck, lands: odds.Odds(board(deck, timing=main, battlefield=[], opp={"lands": lands, "untapped": lands}))
    for lands in (1, 2, 3):
        o = on("Mardu Energy", lands)
        held = clock.has_chance("Mardu Energy", "Exile", 1, lands, False)
        assert o.chance("Exile", 0, lands) == pytest.approx(clock.has_chance("Mardu Energy", "Exile", 0, lands, False))  # this turn: just the lands you can see
        assert 0 < o.chance("Exile", 1, lands) < held
    ready = [clock.removal_ready("Mardu Energy", "Exile", 1, lands, False) for lands in (1, 2, 3, 4)]
    assert ready == sorted(ready) and ready[0] < 0.25 and ready[3] > 0.85  # with more lands, they have mana to spare
    assert clock.holds_up("Mardu Energy") < clock.holds_up("UBx Tempo")
    assert clock.removal_ready("Mono-White Stompy", "Exile", 1, 2, False) < clock.removal_ready("Mono-White Stompy", "Exile", 1, 2, True) < 1  # post-board it's mostly Solitude, which is free, and Swords now and then
    for d in metagame.DECKS:
        for post in (False, True):
            for lands in range(5):
                for turns in range(4):
                    assert 0 <= clock.removal_ready(d["name"], "Kill", turns, lands, post)
                    assert 0 <= odds.Odds(board(d["name"], timing=main, battlefield=[], postboard=post, opp={"lands": lands, "untapped": lands})).chance("Kill", turns, lands) <= 1
