"""How likely the opponent is to have each card the board doesn't show."""

from math import comb

import pytest

from doomsday_bot import engine, metagame, odds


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


def test_giving_turns_costs_more_at_low_life_and_against_fast_decks():
    fast, slow = odds.Odds(board("Sneak and Show")), odds.Odds(board("Azorius Blink"))
    assert fast.keeps(0) == 1 > slow.keeps(1) > fast.keeps(1) > fast.keeps(2) > 0
    assert odds.Odds(board("Azorius Blink", life=3)).keeps(1) < slow.keeps(1)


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
    assert "estimate" in odds.Odds(board("Sneak and Show")).clock_from()
    mixed = odds.Odds(board(opp={"lands": 3}, creatures_unknown=True))               # one of the decks it could be
    assert mixed.keeps(1) < odds.Odds(board(opp={"lands": 3})).keeps(1)


@pytest.mark.parametrize("deck, file, boards, worst", [("Mardu Energy", "mardu", 392, (0.08, 0.03, 0.02)), ("Dimir Reanimator", "reanimator", 108, (0.03, 0.03, 0.03))])
def test_the_weights_match_the_simulated_games(deck, file, boards, worst):
    """The solver's sums against a sample of research/*_clock.csv, so an edit to the weights that breaks them shows up."""
    import csv
    import pathlib
    from doomsday_bot import clock
    w = clock.WEIGHTS[deck]
    short = {c.split(",")[0].split()[-1]: c for c in w[1]["damage"]} | {c.split(",")[0].split()[0]: c for c in w[1]["damage"]}
    miss = {1: [], 2: [], 3: []}
    for r in csv.DictReader(open(pathlib.Path(__file__).parent.parent / "research" / f"{file}_clock.csv")):
        if r["family"] == "board" and "hand=4 blockers=0" in r["scenario"] and r["turns"] != "4":
            name, rest = r["scenario"].split(" lands=")
            cards, lands, k = [] if name == "nothing" else [short[c] for c in name.split(" + ")], int(rest[0]), int(r["turns"])
            need = 8 - clock.board_damage(w[k], cards, lands)
            miss[k].append(abs(clock.look(clock.finds(w[k], cards, lands), need) - float(r["ge8"])))
    assert all(len(m) == boards for m in miss.values())
    assert all(sum(miss[k]) / boards < worst[k - 1] for k in miss)


def test_mardus_cards_come_from_the_simulated_games():
    one, two = mardu(lands=1), mardu(lands=2)
    assert one.chance("Ragavan", 1, 1) < 0.12 and two.chance("Discard", 1, 2) > 0.3  # an early Ragavan would be in play already
    for o in (one, two):
        assert o.chance("Strip Mine", 0, 2) == 0 < o.chance("Strip Mine", 1, 2) < o.chance("Strip Mine", 2, 2)
        assert o.chance("Exile", 1, 0) == 0 < o.chance("Exile", 1, 1)  # Swords needs a mana
    seen = mardu(["Strip Mine"], lands=2)
    assert abs(seen.chance("Strip Mine", 1, 2) - 0.75 * two.chance("Strip Mine", 1, 2)) < 1e-9  # one of the four is on the table
    assert mardu(lands=2, postboard=True).chance("Discard", 1, 2) > two.chance("Discard", 1, 2)  # Thoughtseize comes in


# --- Dimir Reanimator ---------------------------------------------------------------------------------------------

def reanimator(in_play=(), **over):
    lands, untapped = over.pop("lands", 2), over.pop("untapped", 0)
    return odds.Odds(board("Dimir Reanimator", opp={"in_play": list(in_play), "lands": lands, "untapped": untapped}, **over))


def test_reanimators_clock_moves_the_right_way():
    atraxa, shaman = "Atraxa, Grand Unifier", "Deathrite Shaman"
    assert reanimator([atraxa], life=7).keeps(1) < 0.05 < 0.8 < reanimator([atraxa], life=8).keeps(1)  # she hits for 7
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
    assert "had the mana to pay" in spare.history("Daze") and "found it since" in tight.history("Daze") and not tight.history("Kill")


def test_how_fast_they_find_a_counterspell_matches_the_simulated_games(monkeypatch):
    from doomsday_bot import clock
    b = board("Dimir Reanimator", timing="Your first main phase. You have already played a land this turn.", battlefield=[], opp={"lands": 2, "untapped": 0})
    games = odds.Odds(b)
    monkeypatch.setattr(clock, "WEIGHTS", {})
    counted = odds.Odds(b)
    for card in ("Force of Will", "Daze"):
        assert all(abs(games.chance(card, k, 2) - counted.chance(card, k, 2)) < 0.05 for k in (0, 1, 2, 3))
