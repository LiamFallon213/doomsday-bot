"""How likely the opponent is to have each card the board doesn't show."""

from math import comb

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
    assert "a kill spell on Oracle" in text and "exile removal on Oracle" in text and "Strip Mine 20%" in text
    assert engine.threats_text(board("Mardu Energy", format="Legacy")) == ""
