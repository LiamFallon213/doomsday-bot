"""How likely a deck is to kill you when a pile gives it turns, and to have each card that beats a pile.

Every number comes from simulated games of that deck's real list, against someone who doesn't interact. research/decks has
all of them, a folder for each deck, and research/weights.py turns them into clock_weights.py and clock_boards.py.

- When you don't say what they have in play, the chance is read from whole games with that many lands.
- When you do, it's read from games that started from that very board, if it has three or fewer permanents that hurt you.
  For a bigger board, it starts from three of them and adds what the others do.
"""

from __future__ import annotations

import base64
import zlib
from functools import lru_cache
from itertools import combinations
from math import log, prod

from .clock_boards import BOARDS
from .clock_weights import WEIGHTS

# --- judgement calls: how real games go, which a simulation without you in it can't say ------------------
HOLDS_UP = 0.25                  # how often they play around you by keeping a mana up for Swords to Plowshares, Fatal Push and so on
DEALT_WITH = (0.70, 0.25, 0.05)  # when you don't say what they have: you've dealt with 0, 1 or 2 of their creatures
STRIP_USED = 0.5                 # how often they fire off Strip Mine as soon as they can, so don't still have one from earlier
OTHER_CREATURE = 2               # damage a turn from a creature the simulation didn't have
SAFEST = 0.02                    # nothing is quite certain: this much chance is always left
ADJUST: dict[str, float] = {}    # damage a turn to add for a deck that turns out faster than its games, or take off for a slower one

NONE_THEN = ", if they couldn't stop Doomsday"
SHAMAN = "Deathrite Shaman"
LIVES = 20                       # each simulated board has the chance of 1 to 20 damage


def look(curve, x: float) -> float:
    """Read a curve of percentages (at 0, 1, 2, ...) between its points, as a chance."""
    if x <= 0:
        return curve[0] / 100
    i = int(x)
    if i >= len(curve) - 1:
        return curve[-1] / 100
    return (curve[i] + (curve[i + 1] - curve[i]) * (x - i)) / 100


def shift(chance: float, odds: float) -> float:
    """The chance after multiplying its odds. Certain stays certain, and impossible stays impossible."""
    return chance * odds / (1 - chance + chance * odds)


def hurts() -> set[str]:
    """Every permanent that helps kill you. Some aren't creatures: Goblin Bombardment, Cori-Steel Cutter and so on."""
    return {c for w in WEIGHTS.values() for c in w[1]["damage"]}


def _row(table: list, lands: int):
    """The entry for this many lands. No lands is when you went first and they haven't had a turn."""
    return table[max(0, min(4, lands))]


def _typical(w: dict, life: float, lands: int, post: bool) -> float:
    """The chance they kill you when you don't know their board. Each case is read from its own games, and cases together
    change the chance by as much as each does alone."""
    base = look(_row(w["typical"], lands), life)

    def times(name: str) -> float:
        return look(_row(w["cases"][name], lands), life) / base if name in w["cases"] and base > 0.003 else 1.0
    gone = sum(a * x for a, x in zip(DEALT_WITH, (1.0, times("their best creature is gone"), times("their best two are gone"))))
    held = 1 - HOLDS_UP + HOLDS_UP * times("holds up removal")
    return min(1.0, base * gone * held * (times("post-board") if post else 1.0))


@lru_cache(maxsize=None)
def simulated_boards(deck: str) -> dict[tuple, bytes]:
    """Every board that was simulated for a deck: {its cards, in order: percentages by turns (1 to 3), lands (1 to 4) and damage}."""
    order, raw = sorted(WEIGHTS[deck][1]["damage"]), zlib.decompress(base64.b85decode(BOARDS[deck]))
    out, at, size = {}, 0, 3 * 4 * LIVES
    while at < len(raw):
        n = raw[at]
        out[tuple(order[i] for i in raw[at + 1:at + 1 + n])] = raw[at + 1 + n:at + 1 + n + size]
        at += 1 + n + size
    return out


def board_curve(deck: str, turns: int, cards: list[str], lands: int, most: int = 3) -> tuple[list, float, float]:
    """How often this board does 0, 1, 2, ... damage. Then for any permanents that leaves out: the damage they add, and what they
    multiply the odds by. most: the most permanents to look up together."""
    boards, damage, odds = simulated_boards(deck), WEIGHTS[deck][turns]["damage"], WEIGHTS[deck][turns]["odds"]

    def matters(some) -> float:
        return sum(damage[c] + 4 * log(odds[c]) for c in some)
    known = sorted(c for c in cards if c in damage)
    for n in range(min(most, len(known)), -1, -1):
        found = [c for c in set(combinations(known, n)) if c in boards]
        if found:
            best, rest = max(found, key=lambda c: (matters(c), c)), list(cards)
            for c in best:
                rest.remove(c)
            at = ((turns - 1) * 4 + max(1, min(4, lands)) - 1) * LIVES
            return [100, *boards[best][at:at + LIVES]], sum(damage.get(c, OTHER_CREATURE * turns) for c in rest), prod(odds.get(c, 1) for c in rest)
    raise ValueError(f"no boards for {deck}")  # there's always one with nothing on it


def kill_chance(deck: str, turns: int, life: float, lands: int, cards: list[str] | None = None, hand: float = 4, post: bool = False,
                untapped: int = 0) -> float:
    """The chance they kill you within this many turns of theirs. cards: their permanents that hurt you, or None if you don't know.
    untapped: the lands they have open now."""
    if turns <= 0:
        return 0.0
    w, i = WEIGHTS[deck][min(turns, 3)], max(1, min(4, lands)) - 1
    life -= ADJUST.get(deck, 0) * turns
    if cards is None or (lands <= 0 and not cards):
        return _typical(w, life, lands, post)
    curve, more, up = board_curve(deck, min(turns, 3), cards, lands)
    more += 2 * min(cards.count(SHAMAN), untapped)  # one more drain before you pass, and it untaps for their turn
    chance = shift(look(curve, life - more), up * w["each card in hand after four"] ** (max(1, min(6, hand)) - 4))
    changes = w["on a board you can see"]
    if post:
        chance = shift(chance, changes["post-board"][i])
    return (1 - HOLDS_UP) * chance + HOLDS_UP * shift(chance, changes["holds up removal"][i])


def has_chance(deck: str, threat: str, turns: int, lands: int, post: bool, used: bool = False) -> float | None:
    """The chance they have this for you after this many turns of theirs, or None if it wasn't simulated.
    Cards they'd play on their own turn count once they've had a turn to use them; the others have to be in hand.
    used: a counterspell they'd have used on Doomsday, so only games where they couldn't have stopped it count."""
    table = WEIGHTS.get(deck, {}).get("has post-board" if post else "has", {})
    if threat not in table:
        return None

    def at(name):
        return _row(table[name][min(turns, 3)], lands) / 100
    if threat == "Strip Mine":
        return (1 - STRIP_USED) * at(threat) + STRIP_USED * at("Strip Mine, used as soon as they can")
    return at(threat + NONE_THEN if used and threat + NONE_THEN in table else threat)
