"""The sentences about a pile are read off its winning line. These check that the reading is right."""

import pytest

from doomsday_bot import engine, explain, practice, puzzles, solver

ORACLE = "Thassa's Oracle"


def lines():
    """Winning piles on many kinds of board: the practice puzzles and random ones."""
    out = [(board, list(good)) for board, good, _ in practice.PUZZLES]
    for n in range(36):
        board = puzzles.random_board(n)
        out += [(board, list(p)) for p in engine.STARTER_PILES[n % 3::3]]
    return out


def played():
    for board, pile in lines():
        left = dict(engine.pile_choices(board))
        if all(pile.count(c) <= left.get(c, 0) for c in pile):
            r = engine.check(board, pile)
            if r["verdict"] == engine.WORKS and r["score"]:
                yield board, pile, r


@pytest.fixture(scope="module")
def won():
    found = list(played())
    assert len(found) > 40
    return found


def test_it_follows_every_card(won):
    """After the last step, it has the same library and devotion as the engine."""
    for board, pile, r in won:
        walk = explain.Walk(board, pile, r["steps"])
        assert walk.fits(r), (pile, board["hand"], r["steps"])


def test_every_card_gets_a_sentence(won):
    for board, pile, r in won:
        walk = explain.Walk(board, pile, r["steps"])
        for i in range(5):
            said = explain.role(walk, i)
            assert said.endswith(".") and said[0].isupper() and "None" not in said and "  " not in said, (pile, i, said)
        assert explain.idea(walk).endswith(".")


def test_the_same_line_with_the_same_card_always_works(won):
    """Playing the line again without changing anything gets to the end, whatever they do in it."""
    for board, pile, r in won[::3]:
        if any(s.split(". ", 1)[1].startswith(("They ", "On their turn", "Shuffle")) for s in r["steps"]):
            continue
        walk = explain.Walk(board, pile, r["steps"])
        assert explain.broken(board, walk, 0, pile[0], r["steps"])[0], (pile, r["steps"])


def test_what_breaks_is_true(won):
    """If it says there's no Oracle to win with, the pile really can't win. If the line still works, the pile still wins."""
    said = set()
    for board, pile, r in won[::3]:
        walk, left = explain.Walk(board, pile, r["steps"]), dict(engine.pile_choices(board))
        for i, card in ((i, c) for i in range(5) for c in ("Cavern of Souls", "Narcomoeba")):
            other = pile[:i] + [card] + pile[i + 1:]
            if card == pile[i] or other.count(card) > left.get(card, 0) or engine.twist_problem(board, other):
                continue
            fine, why = explain.broken(board, walk, i, card, r["steps"])
            wins = engine.check(board, other)["verdict"] == engine.WORKS
            if why == "you have no Oracle to win with":
                assert not wins, (pile, i, card)
                said.add("no Oracle")
            if fine and not any("They " in s or "Shuffle" in s for s in r["steps"]):
                assert wins, (pile, i, card)
                said.add("still works")
    assert said == {"no Oracle", "still works"}


def test_why_the_land_is_not_a_cavern():
    """Liam's question. Cavern of Souls can't pay for Consider, but it can pay for Oracle."""
    board = solver.build({"timing": puzzles.TIMINGS[0][0], "life": 8, "hand": [], "battlefield": ["Swamp"], "tapped": [], "graveyard": ["Doomsday"], "opp_deck": "Mardu Energy"})
    pile = ["Watery Grave", "Consider", ORACLE, "Unearth", "Daze"]
    r = engine.check(board, pile)
    walk = explain.Walk(board, pile, r["steps"])
    assert explain.role(walk, 0).endswith("It makes the blue mana for Consider.")
    assert explain.broken(board, walk, 0, "Cavern of Souls", r["steps"]) == (False, "you can't cast Consider: Cavern of Souls only makes colored mana for Oracle")


def test_a_fetchland_shuffles_before_the_surveil():
    """You can't know what Undercity Sewers will see, so nothing says it as if you did."""
    pile = ["Cavern of Souls", "Consider", "Undercity Sewers", "Thassa's Oracle", "Thassa's Oracle"]
    board = solver.build({"timing": puzzles.TIMINGS[0][0], "hand": ["Chrome Mox", "Chrome Mox", "Dark Ritual", "Polluted Delta"], "battlefield": [], "tapped": ["Darkslick Shores"],
                          "graveyard": ["Doomsday", "Dark Ritual"], "life": 9, "storm": 2, "opp_deck": "Dimir Reanimator", "opp_lands": 0, "opp_untapped": 0,
                          "opp_in_play": [], "opp_holding": None, "opp_hand": None, "postboard": False})
    r = engine.check(board, pile)
    walk = explain.Walk(board, pile, r["steps"])
    said = [explain.role(walk, i) for i in range(5)]
    assert any("Shuffle your library" in s for s in r["steps"])
    assert "You shuffle before you surveil" in said[2] and "Consider" not in said[2]
    assert said[1].startswith("If the shuffle puts it on top, ")
    assert said[0].startswith("You draw it next turn")  # before the shuffle, you know the order
