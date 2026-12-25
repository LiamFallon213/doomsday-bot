"""How likely a deck is to kill you when a pile gives it turns, and to have each card that beats a pile.

The weights are in clock_weights.py. They were fitted by research/fit.py to simulated games of Mardu Energy and Dimir
Reanimator (research/ has every result: mardu_clock.csv, mardu_cards.csv, reanimator_clock.csv and reanimator_cards.csv),
so they can be changed or refitted without simulating again.

    need   = your life + whatever slows them down - the damage their board does by itself
    killed = how often they find that much more from their hand, their draws and their mana

"The damage their board does" is added up card by card, with a bit more for cards that work together.
"""

from __future__ import annotations

from .clock_weights import WEIGHTS

# --- judgement calls: how real games go, which a simulation without you in it can't say ------------------
HOLDS_UP = 0.25                  # how often they play around you by keeping a mana up for Swords to Plowshares or Fatal Push
DEALT_WITH = (0.70, 0.25, 0.05)  # when you don't say what they have: you've dealt with 0, 1 or 2 of their creatures
STRIP_USED = 0.5                 # how often they fire off Strip Mine as soon as they can, so don't still have one from earlier
STILL_HAS_COUNTER = 0.5          # Doomsday resolved, though they'd have countered it if they could: how often that says nothing about
                                 # their hand (you fought through one, or they held it). Otherwise they had no Force of Will or Daze then
OTHER_CREATURE = 2               # damage a turn from a creature the simulation didn't have
SAFEST = 0.02                    # nothing is quite certain: this much chance is always left

NONE_THEN = ", if they couldn't stop Doomsday"
GUIDE, BOMBARDMENT, SHAMAN, ATRAXA = "Guide of Souls", "Goblin Bombardment", "Deathrite Shaman", "Atraxa, Grand Unifier"

# Damage from cards that work together, on top of what each does alone: how many times each counts on a board
EXTRA = {
    "Guide of Souls, each land after the first": lambda cards, lands: cards.count(GUIDE) * _lands(lands),
    "Goblin Bombardment, each creature": lambda cards, lands: (BOMBARDMENT in cards) * sum(c != BOMBARDMENT for c in cards),
    "Goblin Bombardment with Ajani": lambda cards, lands: (BOMBARDMENT in cards) * cards.count("Ajani, Nacatl Pariah"),
    "Goblin Bombardment with Orcish Bowmasters": lambda cards, lands: (BOMBARDMENT in cards) * cards.count("Orcish Bowmasters"),
    "Deathrite Shaman, each land after the first": lambda cards, lands: cards.count(SHAMAN) * _lands(lands),
    "Two Deathrite Shamans with one land": lambda cards, lands: int(cards.count(SHAMAN) > 1 and lands <= 1),
}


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
    out = sum(w["damage"].get(c, OTHER_CREATURE * w["turns"]) for c in cards)
    return out + sum(each * EXTRA[name](cards, lands) for name, each in w["extra"].items())


def group(cards: list[str]) -> str:
    """The kind of board, for how much more damage they tend to find."""
    if ATRAXA in cards:
        return "Atraxa"
    if BOMBARDMENT in cards:
        return "Bombardment and creatures" if any(c != BOMBARDMENT for c in cards) else "only Bombardment"
    return ("nothing", "one creature", "more creatures")[min(2, len(cards))]


def finds(w: dict, cards: list[str], lands: int) -> list:
    """The curve for how often they find 0, 1, 2, ... more damage than the board has."""
    kind = group(cards)
    return w["finds"][kind if kind in w["finds"] else "more creatures" if len(cards) > 1 else "one creature"][_lands(lands)]


def kill_chance(deck: str, turns: int, life: int, lands: int, cards: list[str] | None = None, hand: float = 4, post: bool = False,
                untapped: int = 0) -> float:
    """The chance they kill you within this many turns of theirs. cards: their permanents that hurt you, or None if you don't know.
    untapped: the lands they have open now."""
    if turns <= 0:
        return 0.0
    if lands <= 0:  # they haven't had a turn yet: after one, they're where a deck with one land starts
        return kill_chance(deck, turns - 1, life, 1, cards or None, hand, post, untapped)
    w, i = WEIGHTS[deck][min(turns, 3)], _lands(lands)
    slower = w["slower" if cards is None else "slower on a board you can see"]
    need = life + (slower["post-board"][i] if post else 0)
    held = [(1 - HOLDS_UP, 0.0), (HOLDS_UP, slower["holds up removal"][i])]
    if cards is None:
        gone = [0.0, slower["their best creature is gone"][i], slower["their best two are gone"][i]]
        return sum(a * b * look(w["typical"][i], need + x + y) for a, x in zip(DEALT_WITH, gone) for b, y in held)
    need -= board_damage(w, cards, lands) + w["each card in hand after four"] * (max(1, min(6, hand)) - 4)
    need -= 2 * min(cards.count(SHAMAN), untapped)  # one more drain before you pass, and it untaps for their turn
    curve = finds(w, cards, lands)
    return sum(b * look(curve, need + y) for b, y in held)


def has_chance(deck: str, threat: str, turns: int, lands: int, post: bool) -> float | None:
    """The chance they have this for you after this many turns of theirs, or None if it wasn't simulated.
    Strip Mine, Ragavan, discard and Reanimate count once they've had a turn to use them; the others have to be in hand."""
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
    if threat + NONE_THEN in table:
        return STILL_HAS_COUNTER * at(threat) + (1 - STILL_HAS_COUNTER) * at(threat + NONE_THEN)
    return at(threat)
