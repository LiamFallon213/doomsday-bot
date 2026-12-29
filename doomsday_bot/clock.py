"""How likely a deck is to kill you when a pile gives it turns, and to have each card that beats a pile.

Every number comes from simulated games of that deck's real list, against someone who doesn't interact. research/decks has
all of them, a folder for each deck, and research/weights.py turns them into clock_weights.py and clock_boards.py.
Post-board, they mulligan for a free counterspell or a hate piece, because they know what you're playing.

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
TAPS_OUT = {"Mardu Energy": 0.1}  # decks that do it more or less often: Mardu normally just kills you (Liam)
DEALT_WITH = (0.70, 0.25, 0.05)  # when you don't say what they have: you've dealt with 0, 1 or 2 of their creatures
STRIP_USED = 0.5                 # how often they fire off Strip Mine as soon as they can, so don't still have one from earlier
OTHER_CREATURE = 2               # damage a turn from a creature the simulation didn't have
SAFEST = 0.02                    # nothing is quite certain: this much chance is always left
ADJUST: dict[str, float] = {}    # damage a turn to add for a deck that turns out faster than its games, or take off for a slower one

# How often Sneak and Show still kills you when Show and Tell is a dead card for it: with 1, 2 and 3 or more lands, after giving it
# this many turns, for the last 1, 2 and 3 of them. From 20,000 games for each (research/decks/sneak_and_show/show_and_tell.csv).
SHOW_DECK = "Sneak and Show"
WITHOUT_SHOW = {1: {1: (0.03,), 2: (0.82, 0.21), 3: (0.95, 0.75, 0.50)},
                2: {1: (0.51,), 2: (0.94, 0.60), 3: (0.98, 0.90, 0.71)},
                3: {1: (0.87,), 2: (0.98, 0.85), 3: (1.00, 0.95, 0.86)}}

# Thought Scour aimed at them puts two cards in their graveyard, which plenty of decks use. Consider draws you the same card without it,
# so it always costs a little (Liam), even if they get no more turns: they might still stop you. For decks that use it, clock_weights
# says how much more often it kills you.
SCOURED = 0.99
SOME_USE = 1.1                   # what it multiplies the odds they kill you by, for a deck with no simulated games

NONE_THEN = ", if they couldn't stop Doomsday"
# Only for when you say how many cards they hold: for each turn you give them, how many cards' worth of looking for each of these they do.
# A big number means their hand size hardly matters. From research/weights.py, which prints them: python research/weights.py hands
FOUND = {
    'Anointed Peacekeeper': 1.9, 'Blood Moon': 1.7, 'Bounce': 0.8, 'Brain Freeze': 2.2, 'Chalice of the Void': 2.0,
    'Consign to Memory': 0.0, 'Containment Priest': 0.9, 'Dauthi Voidwalker': 1.1, 'Daze': 0.8,
    "Daze, if they couldn't stop Doomsday": 10.0, 'Discard': 2.6, 'Disruptor Flute': 1.1, 'Endurance': 0.5, 'Exile': 0.1,
    'Faerie Macabre': 0.8, 'Flusterstorm': 0.8, "Flusterstorm, if they couldn't stop Doomsday": 10.0, 'Force of Negation': 0.4,
    "Force of Negation, if they couldn't stop Doomsday": 1.0, 'Force of Will': 0.5,
    "Force of Will, if they couldn't stop Doomsday": 10.0, 'Graveyard artifact': 3.0, 'Harbinger of the Seas': 2.3, 'Kill': 0.5,
    'Orcish Bowmasters': 0.3, 'Ragavan': 4.0, 'Reanimate': 0.9, 'Sheoldred, the Apocalypse': 0.8, 'Spell Pierce': 0.8,
    "Spell Pierce, if they couldn't stop Doomsday": 6.0, 'Stern Scolding': 1.1, 'Stifle': 0.1, 'Strip Mine': 0.5,
    'Surgical Extraction': 0.4, 'Thalia, Guardian of Thraben': 0.6,
}
HANDS = 2.5                      # cards over or under their average hand. The games rarely have more, so that counts as this many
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


def without_show(turns: int, ready: int, lands: int) -> float:
    """What to multiply Sneak and Show's chance of killing you by when Show and Tell is dead for the last `ready` of these turns."""
    t = max(1, min(3, turns))
    return WITHOUT_SHOW[max(1, min(3, lands))][t][min(ready, t) - 1] if ready > 0 else 1.0


def scoured(deck: str, turns: int, post: bool) -> float:
    """What two more cards in their graveyard multiply the odds that they kill you by, over their next few turns."""
    if turns <= 0:
        return 1.0
    return max(1.0, WEIGHTS[deck]["scoured"][post][min(turns, 3) - 1]) if deck in WEIGHTS else SOME_USE


def _row(table: list, lands: int):
    """The entry for this many lands. No lands is when you went first and they haven't had a turn."""
    return table[max(0, min(4, lands))]


def average_hand(deck: str, lands: int, post: bool) -> float:
    """How many cards they hold on average with this many lands, in the simulated games."""
    return _row(WEIGHTS[deck]["hand"][post], lands)


def holds_up(deck: str) -> float:
    """How often this deck slows down to keep mana up for its removal."""
    return TAPS_OUT.get(deck, HOLDS_UP)


def removal_ready(deck: str, threat: str, turns: int, lands: int, post: bool) -> float:
    """What to multiply the chance they hold this removal by, once they've had turns to spend their mana on something else. Either they
    kept mana up for it (and kept the card too, if it's burn that would have gone at your face), or they spent the turn killing you and
    had enough left over: that part is from the simulated games."""
    has, left = (WEIGHTS.get(deck, {}).get(f"{k} post-board" if post else k, {}) for k in ("has", "mana left"))
    if turns <= 0 or threat not in left or threat not in has:
        return 1.0
    turns, keeps = min(turns, 3), holds_up(deck)
    now, later = _row(has[threat][0], lands), _row(has[threat][turns], lands)
    return keeps * (max(1.0, now / later) if later else 1.0) + (1 - keeps) * _row(left[threat][turns - 1], lands) / 100


def _typical(w: dict, life: float, lands: int, post: bool, keeps: float = HOLDS_UP) -> float:
    """The chance they kill you when you don't know their board. Each case is read from its own games, and cases together
    change the chance by as much as each does alone."""
    base = look(_row(w["typical"], lands), life)

    def times(name: str) -> float:
        return look(_row(w["cases"][name], lands), life) / base if name in w["cases"] and base > 0.003 else 1.0
    gone = sum(a * x for a, x in zip(DEALT_WITH, (1.0, times("their best creature is gone"), times("their best two are gone"))))
    held = 1 - keeps + keeps * times("holds up removal")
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
                untapped: int = 0, known_hand: bool = False, ready: int | None = None) -> float:
    """The chance they kill you within this many turns of theirs. cards: their permanents that hurt you, or None if you don't know.
    untapped: the lands they have open now. known_hand: is `hand` a count, and not a guess?
    ready: how many of their Deathrite Shamans could activate now. None is all of them."""
    if turns <= 0:
        return 0.0
    w, i = WEIGHTS[deck][min(turns, 3)], max(1, min(4, lands)) - 1
    life -= ADJUST.get(deck, 0) * turns
    if cards is None or (lands <= 0 and not cards):
        chance = _typical(w, life, lands, post, holds_up(deck))
        if known_hand and lands > 0:
            over = hand - _row(WEIGHTS[deck]["hand"][post], lands)
            chance = shift(chance, w["each card in hand over the average"][post][i] ** max(-HANDS, min(HANDS, over)))
        return chance
    if post and not known_hand:  # they mulligan for hate or a counterspell post-board, so they have fewer cards left
        hand -= _row(WEIGHTS[deck]["hand"][0], lands) - _row(WEIGHTS[deck]["hand"][1], lands)
    curve, more, up = board_curve(deck, min(turns, 3), cards, lands)
    more += 2 * min(cards.count(SHAMAN) if ready is None else ready, untapped)  # one more drain before you pass, and it untaps for their turn
    chance = shift(look(curve, life - more), up * w["each card in hand after four"] ** (max(0 if known_hand else 1, min(7 if known_hand else 6, hand)) - 4))
    changes = w["on a board you can see"]
    if post:
        chance = shift(chance, changes["post-board"][i])
    keeps = holds_up(deck)
    return (1 - keeps) * chance + keeps * shift(chance, changes["holds up removal"][i])


def has_chance(deck: str, threat: str, turns: int, lands: int, post: bool, used: bool = False, hand: float | None = None) -> float | None:
    """The chance they have this for you after this many turns of theirs, or None if it wasn't simulated.
    Cards they'd play on their own turn count once they've had a turn to use them; the others have to be in hand.
    used: a counterspell they'd have used on Doomsday, so only games where they couldn't have stopped it count.
    hand: how many cards it could be, if you know. Each is as likely to be the one, so with more of them it's likelier."""
    table = WEIGHTS.get(deck, {}).get("has post-board" if post else "has", {})
    if threat not in table:
        return None

    def at(name):
        return _row(table[name][min(turns, 3)], lands) / 100
    name = threat + NONE_THEN if used and threat + NONE_THEN in table else threat
    p = at(name)
    if threat == "Strip Mine":
        p = (1 - STRIP_USED) * p + STRIP_USED * at("Strip Mine, used as soon as they can")
    if hand is None:
        return p
    new = FOUND.get(name, 1.0) * turns
    return 1 - (1 - p) ** ((max(0, hand) + new) / max(0.1, _row(WEIGHTS[deck]["hand"][post], lands) + new))
