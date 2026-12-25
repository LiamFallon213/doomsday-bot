"""How likely a deck is to kill you when a pile gives it turns, and to have each card that beats a pile.

The weights are in clock_weights.py. They were fitted by research/fit.py to simulated games (Mardu Energy so far:
research/mardu_clock.csv and mardu_cards.csv have every result), so they can be changed or refitted without simulating again.

    need   = your life + whatever slows them down - the damage their board does by itself
    killed = how often they find that much more from their hand, their draws and their mana

"The damage their board does" is added up card by card, with a bit more for cards that work together.
"""

from __future__ import annotations

from .clock_weights import WEIGHTS

# --- judgement calls: how real games go, which a simulation without you in it can't say ------------------
HOLDS_UP = 0.25                  # how often they play around you by keeping a mana up for Swords to Plowshares
DEALT_WITH = (0.70, 0.25, 0.05)  # when you don't say what they have: you've dealt with 0, 1 or 2 of their creatures
STRIP_USED = 0.5                 # how often they fire off Strip Mine as soon as they can, so don't still have one from earlier
OTHER_CREATURE = 2               # damage a turn from a creature the simulation didn't have
SAFEST = 0.02                    # nothing is quite certain: this much chance is always left

GUIDE, BOMBARDMENT = "Guide of Souls", "Goblin Bombardment"
GROUPS = ("nothing", "one creature", "more creatures", "only Bombardment", "Bombardment and creatures")


def look(curve: list, x: float) -> float:
    """Read a curve of percentages (at 0, 1, 2, ...) between its points, as a chance."""
    if x <= 0:
        return curve[0] / 100
    i = int(x)
    if i >= len(curve) - 1:
        return curve[-1] / 100
    return (curve[i] + (curve[i + 1] - curve[i]) * (x - i)) / 100


def _lands(lands: int) -> int:
    return max(1, min(4, lands)) - 1


def board_damage(w: dict, cards: list[str], lands: int) -> float:
    """What these permanents do to you by themselves over these turns. w = WEIGHTS[deck][turns]."""
    d, extra = w["damage"], w["extra"]
    bombs, creatures = cards.count(BOMBARDMENT), sum(c != BOMBARDMENT for c in cards)
    out = sum(d.get(c, OTHER_CREATURE * w["turns"]) for c in cards)
    out += extra["Guide of Souls, each land after the first"] * cards.count(GUIDE) * _lands(lands)
    if bombs:
        out += extra["Goblin Bombardment, each creature"] * creatures
        out += extra["Goblin Bombardment with Ajani"] * cards.count("Ajani, Nacatl Pariah")
        out += extra["Goblin Bombardment with Orcish Bowmasters"] * cards.count("Orcish Bowmasters")
    return out


def group(cards: list[str]) -> str:
    """The kind of board, for how much more damage they tend to find."""
    if BOMBARDMENT in cards:
        return "Bombardment and creatures" if any(c != BOMBARDMENT for c in cards) else "only Bombardment"
    return ("nothing", "one creature", "more creatures")[min(2, len(cards))]


def finds(w: dict, cards: list[str], lands: int) -> list:
    """The curve for how often they find 0, 1, 2, ... more damage than the board has."""
    return w["finds"][group(cards)][_lands(lands)]


def kill_chance(deck: str, turns: int, life: int, lands: int, cards: list[str] | None = None, hand: float = 4, post: bool = False) -> float:
    """The chance they kill you within this many turns of theirs. cards: their permanents that hurt you, or None if you don't know."""
    if turns <= 0:
        return 0.0
    if lands <= 0:  # they haven't had a turn yet: after one, they're where a deck with one land starts
        return kill_chance(deck, turns - 1, life, 1, cards or None, hand, post)
    w, i = WEIGHTS[deck][min(turns, 3)], _lands(lands)
    slower = w["slower" if cards is None else "slower on a board you can see"]
    need = life + (slower["post-board"][i] if post else 0)
    held = [(1 - HOLDS_UP, 0.0), (HOLDS_UP, slower["holds up Swords"][i])]
    if cards is None:
        gone = [0.0, slower["their best creature is gone"][i], slower["their best two are gone"][i]]
        return sum(a * b * look(w["typical"][i], need + x + y) for a, x in zip(DEALT_WITH, gone) for b, y in held)
    need -= board_damage(w, cards, lands) + w["each card in hand after four"] * (max(1, min(6, hand)) - 4)
    curve = finds(w, cards, lands)
    return sum(b * look(curve, need + y) for b, y in held)


def has_chance(deck: str, threat: str, turns: int, lands: int, post: bool) -> float | None:
    """The chance they have this for you after this many turns of theirs, or None if it wasn't simulated.
    Strip Mine, Ragavan and discard count once they've had a turn to use them; the others have to be in hand."""
    table = WEIGHTS.get(deck, {}).get("has post-board" if post else "has", {})
    if threat not in table:
        return None
    if lands <= 0 and not post and threat in ("Ragavan", "Discard"):  # two mana, and they have no land yet
        turns -= 1
        if turns <= 0:
            return 0.0

    def at(name):
        return table[name][min(turns, 3)][_lands(lands)] / 100
    if threat == "Strip Mine":
        return (1 - STRIP_USED) * at(threat) + STRIP_USED * at("Strip Mine, used as soon as they can")
    return at(threat)
