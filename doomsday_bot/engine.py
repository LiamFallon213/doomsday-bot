"""Pile checker: plays out a Doomsday pile against the day's board.

A small rules engine for one deck: the Dimir Doomsday list on Metaconfluence's
Timeless tier list (metagame.py). Piles may only use that deck's cards, and the
checker knows what each of them does. It tries every order of plays the pile
and the board allow and asks one question: can you resolve Thassa's Oracle's
trigger with no more cards in your library than your devotion to blue?

The opponent gets a say. Their held card (a counterspell or graveyard hate) is
tried at every point where they could legally use it, and their permanents
(Chalice of the Void, Thalia, the Moon effects, Leyline, Bowmasters and so on)
change what you can do. A pile "works" only if it wins whatever they do.

Its verdict decides piles (works: accepted, fails: rejected, can't tell: a moderator decides), and moderators can override it on appeal. What
isn't modelled is listed in the README ("The rules check") and in each result.
"""

from __future__ import annotations

import itertools
import json
import random
import re
import time
from dataclasses import dataclass
from dataclasses import replace as _dc_replace
from functools import lru_cache
from typing import NamedTuple

from . import metagame

DECK_NAME = "Dimir Doomsday"
WORKS, FAILS, UNSURE = "works", "fails", "can't tell"
NODE_LIMIT = 40000

# --- your cards ----------------------------------------------------------------
# One string per mana symbol: "*" is generic, "UB" style strings are hybrid.
SPELLS = {
    "Thassa's Oracle": ("creature", ("U", "U")),
    "Narcomoeba": ("creature", ("*", "U")),  # {1}{U}: one blue for devotion
    "Deathrite Shaman": ("creature", ("BG",)),
    "Lurrus of the Dream-Den": ("creature", ("*", "WB", "WB")),
    "Demonic Tutor": ("sorcery", ("*", "B")),
    "Doomsday": ("sorcery", ("B", "B", "B")),
    "Ponder": ("sorcery", ("U",)),
    "Treasure Cruise": ("sorcery", ("*",) * 7 + ("U",)),
    "Unearth": ("sorcery", ("B",)),
    "Cauldron's Gift": ("sorcery", ("*",) * 4 + ("B",)),
    "Thoughtseize": ("sorcery", ("B",)),
    "Brainstorm": ("instant", ("U",)),
    "Consider": ("instant", ("U",)),
    "Dark Ritual": ("instant", ("B",)),
    "Daze": ("instant", ("*", "U")),
    "Force of Will": ("instant", ("*", "*", "*", "U", "U")),
    "Mystical Tutor": ("instant", ("U",)),
    "Thought Scour": ("instant", ("U",)),
    "Consign to Memory": ("instant", ("U",)),
    "Fatal Push": ("instant", ("B",)),
    "Manamorphose": ("instant", ("*", "RG")),
    "Veil of Summer": ("instant", ("G",)),
    "Chrome Mox": ("artifact", ()),
    "Carpet of Flowers": ("enchantment", ("G",)),
}

# Cards the checker holds but never casts, and why.
NOT_CAST = {
    "Doomsday": "a second Doomsday isn't modelled",
    "Lurrus of the Dream-Den": "Lurrus isn't modelled",
    "Carpet of Flowers": "Carpet of Flowers isn't modelled",
    "Consign to Memory": "your own Consign to Memory isn't modelled",
    "Deathrite Shaman": "Deathrite Shaman does nothing the turn it comes down",
}

# colors: what it taps for. kind: shock (pay 2 life or enter tapped), tapped,
# fast (untapped with two or fewer other lands), cavern, basic, or a fetch.
LANDS = {
    "Watery Grave": {"colors": "UB", "types": ("Island", "Swamp"), "kind": "shock"},
    "Breeding Pool": {"colors": "GU", "types": ("Forest", "Island"), "kind": "shock"},
    "Undercity Sewers": {"colors": "UB", "types": ("Island", "Swamp"), "kind": "tapped"},
    "Darkslick Shores": {"colors": "UB", "types": (), "kind": "fast"},
    "Cavern of Souls": {"colors": "C", "types": (), "kind": "cavern"},
    "Swamp": {"colors": "B", "types": ("Swamp",), "kind": "basic"},
    "Island": {"colors": "U", "types": ("Island",), "kind": "basic"},
    "Polluted Delta": {"colors": "", "types": (), "kind": "fetch", "finds": ("Island", "Swamp")},
    "Flooded Strand": {"colors": "", "types": (), "kind": "fetch", "finds": ("Plains", "Island")},
    "Scalding Tarn": {"colors": "", "types": (), "kind": "fetch", "finds": ("Island", "Mountain")},
}


def kind_of(card: str) -> str:
    return "land" if card in LANDS else SPELLS[card][0]


def pips(card: str) -> tuple:
    return () if card in LANDS else SPELLS[card][1]


def mana_value(card: str) -> int:
    return len(pips(card))


def is_blue(card: str) -> bool:
    return any("U" in p for p in pips(card))


def colors_of(card: str) -> str:
    return "".join(sorted({c for p in pips(card) for c in p if c in "WUBRG"}))


# --- the opponent's cards ------------------------------------------------------
DEVOTION = {"Thassa's Oracle": 2, "Narcomoeba": 1}  # blue pips each adds to devotion to blue

COUNTERS = {"Force of Will", "Force of Negation", "Daze", "Spell Pierce", "Flusterstorm",
            "Stern Scolding", "Stifle", "Consign to Memory"}
HELD_HATE = {"Faerie Macabre", "Surgical Extraction", "Endurance"}
OPP_CREATURES = {"Thalia, Guardian of Thraben": 2, "Orcish Bowmasters": 2, "Dauthi Voidwalker": 2,
                 "Deathrite Shaman": 1, "Harbinger of the Seas": 3, "Magus of the Moon": 3}
OPP_STATIC = {"Blood Moon", "Leyline of the Void", "Tormod's Crypt"}


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def deck() -> dict:
    return metagame.deck_named(DECK_NAME)


def deck_counts(postboard: bool = True) -> dict[str, int]:
    """Card counts in the list: main deck, plus the sideboard in a post-board game."""
    counts: dict[str, int] = {}
    for zone in ("main", "side") if postboard else ("main",):
        for n, card, _ in deck()[zone]:
            counts[card] = counts.get(card, 0) + n
    return counts


_NAMES = {_key(c): c for c in list(SPELLS) + list(LANDS)}


def canonical(name: str) -> str | None:
    """The official name of a card the checker knows, from what someone typed."""
    base = name.split(" (")[0]
    return _NAMES.get(_key(base))


def validate_pile(board: dict, cards: list[str]) -> list[str]:
    """Check a submitted pile uses only the deck's cards, in legal numbers.
    Returns the cards with their official names, or raises ValueError."""
    postboard = board.get("postboard", True)
    counts = deck_counts(postboard)
    by_key = {_key(c): c for c in counts}
    side = {_key(c) for c in deck_counts(True)} - set(by_key)
    out = []
    for raw in cards:
        name = by_key.get(_key(raw.split(" (")[0]))
        if name is None:
            if _key(raw.split(" (")[0]) in side:
                raise ValueError(f"{raw} is a sideboard card, and this puzzle is game 1, before sideboarding.")
            raise ValueError(f"{raw} isn't in the {DECK_NAME} list, and piles can only use cards from that deck.")
        out.append(name)
    used: dict[str, int] = {}
    shown = board.get("hand", []) + board.get("battlefield", []) + board.get("tapped", []) + board.get("graveyard", [])
    for c in out + [canonical(x) for x in shown]:
        if c:
            used[c] = used.get(c, 0) + 1
    for c in out:
        if used[c] > counts[c]:
            raise ValueError(f"The deck has {counts[c]} {c}, and this pile and the board use {used[c]}.")
    return out


def pile_choices(board: dict, chosen: list[str] = ()) -> list[tuple[str, int]]:
    """Cards a pile can still use on this board, with how many copies are left: the deck list
    (with the sideboard when post-board) minus copies on the board and copies already chosen.
    The website's card grid and Discord's autocomplete both use this."""
    counts = deck_counts(board.get("postboard", True))
    shown = board.get("hand", []) + board.get("battlefield", []) + board.get("tapped", []) + board.get("graveyard", [])
    used: dict[str, int] = {}
    for c in [canonical(x) for x in shown] + [canonical(x) for x in chosen]:
        if c:
            used[c] = used.get(c, 0) + 1
    return [(c, counts[c] - used.get(c, 0)) for c in sorted(counts) if counts[c] - used.get(c, 0) > 0]


# The core combo chunk that goes in most piles (Liam's pick). The site pins them above the card grid,
# and autocomplete lists them first, but only when the board leaves a copy to use.
CORE_CARDS = ("Thassa's Oracle", "Brainstorm", "Thought Scour", "Consider", "Narcomoeba", "Unearth", "Cavern of Souls")


def core_first(names: list[str]) -> list[str]:
    return [c for c in CORE_CARDS if c in names] + [c for c in names if c not in CORE_CARDS]


def suggest(board: dict, typed: str, chosen: list[str] = (), limit: int = 25) -> list[str]:
    """Autocomplete: legal cards whose name matches what's typed so far (start of a word first),
    with the core cards ahead of the rest in each group."""
    t = _key(typed)
    names = [c for c, _ in pile_choices(board, chosen)]
    if not t:
        return core_first(names)[:limit]
    starts = [c for c in names if any(_key(w).startswith(t) for w in c.split())]
    inside = [c for c in names if t in _key(c) and c not in starts]
    return (core_first(starts) + core_first(inside))[:limit]


# --- known good piles -----------------------------------------------------------------
# Starting points for the search: piles that do well on many boards.
_O, _N = "Thassa's Oracle", "Narcomoeba"
STARTER_PILES = (
    ["Brainstorm", _O, "Polluted Delta", "Thought Scour", "Unearth"],
    ["Thought Scour", _O, "Unearth", "Consider", "Daze"],
    [_N, "Daze", "Consider", "Ponder", _O],
    ["Consider", _N, _O, "Ponder", "Daze"],
    [_O, _N, "Brainstorm", "Consider", "Ponder"],
    ["Brainstorm", _O, "Consider", "Unearth", "Polluted Delta"],
    ["Brainstorm", "Watery Grave", _N, "Consider", "Ponder"],
    ["Thought Scour", "Daze", "Watery Grave", "Dark Ritual", _O],
    ["Thought Scour", _O, _N, "Unearth", _O],  # Liam's: wins next turn on two lands
)


# Cards the winnable check builds extra piles from, when none of the starters win.
_FILL = ("Thassa's Oracle", "Brainstorm", "Thought Scour", "Consider", "Narcomoeba", "Unearth", "Ponder", "Dark Ritual",
         "Polluted Delta", "Watery Grave", "Daze", "Demonic Tutor", "Swamp", "Darkslick Shores", "Force of Will", "Chrome Mox")
WIN_TRIES, WIN_NODES = 300, 60000


def _wins(board: dict, pile: list[str]) -> tuple[bool, int]:
    """Does this pile win, and how many positions did it take to find out?"""
    built, _, _ = setup(board, pile)
    if built is None or twist_problem(board, pile):
        return False, 0
    c = Checker(built[1])
    try:
        return c.value(("you", built[0])), c.nodes
    except TooBig:
        return False, c.nodes


def winnable(board: dict, tries: int = WIN_TRIES, nodes: int = WIN_NODES) -> list[str] | None:
    """The first winning pile found for this board, or None. Tries the starter piles, then a fixed
    list of random ones. It stops after a set amount of work, never a set time, so a phone, a PC and
    the bot's server all reach the same answer (they have to agree on the day's board)."""
    left = dict(pile_choices(board))
    rng = random.Random("winnable")

    def piles():
        yield from (list(p) for p in STARTER_PILES)
        for _ in range(tries):
            p = [rng.choice(_FILL) for _ in range(5)]
            if _O not in p:
                p[rng.randrange(5)] = _O
            yield p

    for p in piles():
        if any(p.count(c) > left.get(c, 0) for c in p):
            continue
        won, used = _wins(board, p)
        if won:
            return p
        nodes -= used
        if nodes <= 0:
            return None
    return None


# --- game state ------------------------------------------------------------------
def replace(obj, **changes):
    """Copy with changes. State is a NamedTuple (fast to copy, which the search does a lot)."""
    return obj._replace(**changes) if hasattr(obj, "_replace") else _dc_replace(obj, **changes)


class State(NamedTuple):
    phase: str            # "pre" (instant speed before your main phase) or "main"
    pre_kind: str         # "upkeep" or "end_step" while in "pre"
    lib: tuple            # top first
    hand: tuple
    gy: tuple
    lands: tuple          # sorted (name, tapped)
    mox: tuple            # sorted (colors, tapped)
    pool: str
    life: int
    land_drop: bool
    storm: int
    devotion: int
    spells: int
    veil: bool
    revolt: bool
    opp_held: str | None
    opp_mana: int
    opp_creatures: tuple
    opp_crypt: bool
    opp_drs: bool
    opp_once: bool        # the twist's one free graveyard exile
    opp_cast: bool        # they cast a blue or black spell this turn (Veil of Summer)
    turn: int = 0         # your turns since the one Doomsday resolved on (0 = that same turn)
    opp_removal: bool = False  # bonus search only: a removal spell they aren't shown to have (Liam: the pile
    #                           is judged as if they have none unless the board gives them one)
    opp_strip: bool = False    # Strip Mine in play: they can destroy one of your lands
    opp_strip_hand: bool = False  # Strip Mine in hand: they play it on their turn
    opp_ragavan: bool = False  # Ragavan in play, or in hand to dash on their turn
    safe: bool = False     # the Oracle whose trigger is up came in from something they couldn't counter
    won: bool = False


def _s(t) -> tuple:
    return tuple(sorted(t))


def _remove(t: tuple, item) -> tuple:
    lst = list(t)
    lst.remove(item)
    return tuple(lst)


LOSE = ("end", False)
WHEN = ("the turn Doomsday resolved", "on your next turn", "the turn after next", "later")


class TooBig(Exception):
    pass


@dataclass
class Ctx:
    chalice: frozenset
    blood_moon: bool
    leyline: bool
    crypt: bool
    max_spells: int | None
    oracle_banned: bool
    max_turn: int = 0     # the last of your turns the search may win on
    perfect: bool = False  # (unused, kept for old callers)
    opp_lands: int = 0     # their lands, untapped on their turn
    bonus: int = 0         # points for an uncounterable Oracle on this board (uncounterable_bonus)
    strip: int = 0         # points for winning through a Strip Mine they might have (set for that search only)
    removal: bool = False  # scoring search where the opponent gets one removal (+1 if you still win)


# The search ranks lines by points first, then by the sooner win: a rank is points * RANK plus the turns to spare.
RANK = 4


def rank(points: int, turn: int) -> int:
    return points * RANK + max(0, RANK - 1 - turn)


def leaf_score(st: "State", removal: bool, bonus: int = 0, strip: int = 0) -> int:
    """The rank of a won state. Its points, out of 10: works 2, speed 6/3/1, then perfect pile 2, or 1 for
    winning through one removal when the pile isn't perfect (a perfect pile already wins through removal)."""
    extra = PERFECT_PTS if not st.lib else (REMOVAL_PTS if removal else 0)
    return rank(WORKS_PTS + SPEED.get(st.turn, 0) + extra + (bonus if st.safe else 0) + strip, st.turn)


class Checker:
    def __init__(self, ctx: Ctx):
        self.ctx = ctx
        self.memo: dict = {}
        self.pay_memo: dict = {}
        self.nodes = 0

    def norm(self, st: State) -> State:
        """Drop details that can't matter for this board, so equal positions share one memo entry."""
        cards = set(st.hand) | set(st.lib)
        changes = {}
        if st.safe:
            changes["safe"] = False  # it's set again for each Oracle
        if st.opp_held != "Flusterstorm":
            changes["storm"] = 0
        if self.ctx.max_spells is None:
            changes["spells"] = 0
        if "Veil of Summer" not in cards:
            changes["opp_cast"] = False
        if "Fatal Push" not in cards:
            changes["revolt"] = False
        return replace(st, **changes) if changes else st

    # --- what's in effect --------------------------------------------------------
    def moon(self, st: State) -> str:
        if self.ctx.blood_moon or "Magus of the Moon" in st.opp_creatures:
            return "R"
        if "Harbinger of the Seas" in st.opp_creatures:
            return "U"
        return ""

    def land_colors(self, st: State, name: str) -> str:
        info = LANDS[name]
        if info["kind"] != "basic" and self.moon(st):
            return self.moon(st)
        return info["colors"]

    def land_types(self, st: State, name: str) -> tuple:
        info = LANDS[name]
        m = self.moon(st)
        if info["kind"] != "basic" and m:
            return ("Mountain",) if m == "R" else ("Island",)
        return info["types"]

    def exiles_gy(self, st: State) -> bool:
        return self.ctx.leyline or "Dauthi Voidwalker" in st.opp_creatures

    def to_gy(self, st: State, cards) -> State:
        cards = list(cards)
        if not cards or self.exiles_gy(st):
            return st
        return replace(st, gy=_s(st.gy + tuple(cards)))

    # --- small steps -----------------------------------------------------------------
    def draw(self, st: State, n: int, draw_step: bool = False):
        """Draw n cards; returns the new state, or None if you'd draw from an empty library."""
        if len(st.lib) < n:
            return None
        pings = n - (1 if draw_step else 0) if "Orcish Bowmasters" in st.opp_creatures else 0
        st = replace(st, lib=st.lib[n:], hand=_s(st.hand + st.lib[:n]), life=st.life - pings)
        return None if st.life <= 0 else st

    def mill(self, st: State, n: int) -> State:
        milled = st.lib[:n]
        st = replace(st, lib=st.lib[n:])
        if self.exiles_gy(st):
            return st
        for c in milled:
            if c == "Narcomoeba":  # comes into play instead of staying in the graveyard
                st = replace(st, devotion=st.devotion + DEVOTION["Narcomoeba"])
            else:
                st = self.to_gy(st, [c])
        return st

    def shuffled(self, st: State, then, keep_top: tuple = ()):
        """The library is shuffled (below keep_top): it has to work in every order."""
        orders = sorted(set(itertools.permutations(st.lib)))
        if len(orders) == 1:
            return then(replace(st, lib=keep_top + st.lib))
        kids = [("", then(replace(st, lib=keep_top + o))) for o in orders]
        return ("and", kids, "shuffle")

    def add_land(self, st: State, name: str, tapped: bool) -> State:
        return replace(st, lands=_s(st.lands + ((name, tapped),)))

    def tap(self, st: State, source) -> State:
        kind, what = source
        if kind == "pool":
            return replace(st, pool=st.pool.replace(what, "", 1))
        if kind == "land":
            lands = list(st.lands)
            lands[lands.index((what, False))] = (what, True)
            return replace(st, lands=_s(lands))
        mox = list(st.mox)
        mox[mox.index((what, False))] = (what, True)
        return replace(st, mox=_s(mox))

    def pay(self, st: State, cost: tuple, oracle: bool = False) -> list:
        """Every distinct way to pay cost. Returns (state, how, uncounterable, black spent)."""
        cost = tuple(sorted(cost, key=lambda p: p == "*"))
        pkey = (st.lands, st.mox, st.pool, cost, oracle, self.moon(st))
        if pkey in self.pay_memo:
            return [(replace(st, lands=l, mox=m, pool=pl), how, unc, b) for l, m, pl, how, unc, b in self.pay_memo[pkey]]
        found: dict = {}
        seen = set()

        def rec(st, i, how, unc, black):
            if (st, i, unc, black) in seen:
                return
            seen.add((st, i, unc, black))
            if i == len(cost):
                found.setdefault((st, unc, min(black, 3)), how)
                return
            pip = cost[i]
            sources = [("pool", c) for c in sorted(set(st.pool))]
            sources += [("land", n) for n in sorted({n for n, t in st.lands if not t})]
            sources += [("mox", c) for c in sorted({c for c, t in st.mox if not t})]
            for src in sources:
                if src[0] == "pool":
                    colors = src[1]
                elif src[0] == "mox":
                    colors = src[1]
                else:
                    colors = self.land_colors(st, src[1])
                    if LANDS[src[1]]["kind"] == "cavern" and oracle and not self.moon(st):
                        colors = "WUBRG"
                for c in colors:
                    if pip == "*" or c in pip:
                        cav = src[0] == "land" and LANDS[src[1]]["kind"] == "cavern" and c != "C"
                        label = src[1] if src[0] == "land" else ("floating mana" if src[0] == "pool" else "Chrome Mox")
                        rec(self.tap(st, src), i + 1, how + [label], unc or cav, black + (c == "B"))
                        break  # one colour per source is enough for this symbol

        rec(st, 0, [], False, 0)
        out = []
        for (s, unc, black), how in found.items():
            out.append((s, _how(how), unc, black))
        self.pay_memo[pkey] = [(s.lands, s.mox, s.pool, how, unc, b) for s, how, unc, b in out]
        return out

    # --- the search ------------------------------------------------------------------
    def value(self, node) -> bool:
        return self.score(node) > 0

    def best_possible(self, st: State) -> int:
        return rank(WORKS_PTS + SPEED.get(st.turn, 0) + PERFECT_PTS + self.ctx.bonus + self.ctx.strip, st.turn)

    def score(self, node) -> int:
        """The best rank (points, then speed) you can make sure of from here. 0: no sure win."""
        kind = node[0]
        if kind == "end":
            return 0
        if kind == "you":
            st = node[1]
            if st.won:
                return leaf_score(st, self.ctx.removal, self.ctx.bonus, self.ctx.strip)
            key = self.norm(st)
            if key in self.memo:
                return self.memo[key]
            self.nodes += 1
            if self.nodes > NODE_LIMIT:
                raise TooBig()
            self.memo[key] = 0  # guards against loops
            best, top = 0, self.best_possible(st)
            for _, child in self.moves(st):
                best = max(best, self.score(child))
                if best >= top:
                    break
            self.memo[key] = best
            return best
        if kind == "or":
            best = 0
            for _, child in node[1]:
                best = max(best, self.score(child))
            return best
        worst = None  # "and": the opponent's choice, or every shuffle order
        for _, child in node[1]:
            v = self.score(child)
            worst = v if worst is None else min(worst, v)
            if worst == 0:
                break
        return rank(MAX_SCORE + self.ctx.bonus + self.ctx.strip, 0) if worst is None else worst

    def line(self, node, out: list, states: list) -> None:
        """Follow a winning line, writing each step. Where the opponent has a choice,
        it shows them using their card at the first chance (every choice was checked)."""
        while True:
            kind = node[0]
            if kind == "end":
                return
            if kind == "you":
                states.append((len(out), node[1]))
                if node[1].won:
                    return
                target = self.score(node)
                for label, child in self.moves(node[1]):
                    if target and self.score(child) >= target:
                        out.append(label)
                        node = child
                        break
                else:
                    return
            elif kind == "or":
                target = self.score(node)
                for label, child in node[1]:
                    if target and self.score(child) >= target:
                        if label:
                            out.append(label)
                        node = child
                        break
                else:
                    return
            else:
                # the opponent's best answer (or the worst shuffle); among equals, their card first
                worst = min(self.score(c) for _, c in node[1])
                label, child = next((lbl, c) for lbl, c in node[1] if self.score(c) == worst)
                if len(node) > 2 and node[2] == "shuffle":
                    out.append("Shuffle your library. This works in every order; one of the worst is shown.")
                elif label:
                    out.append(label)
                node = child

    # --- your moves ----------------------------------------------------------------
    def moves(self, st: State) -> list:
        out = []
        main = st.phase == "main"
        if main and st.land_drop:
            for name in sorted({c for c in st.hand if c in LANDS}):
                base = replace(st, hand=_remove(st.hand, name), land_drop=False)
                for label, node in self.enter_land(base, name, f"Play {name}"):
                    out.append((label, node))
        if not self.moon(st):
            for name in sorted({n for n, t in st.lands if not t and LANDS[n]["kind"] == "fetch"}):
                out.append((f"Crack {name} (1 life)", self.crack(st, name)))
        for card in sorted(set(st.hand)):
            if card in LANDS or card in NOT_CAST or card not in SPELLS:
                continue
            if card in COUNTERS:  # Daze and Force need a spell to target: they're only cast in answer to theirs
                continue
            if SPELLS[card][0] != "instant" and not main:
                continue
            if self.ctx.max_spells is not None and st.spells >= self.ctx.max_spells:
                continue
            out.extend(self.casts(st, card))
        if "Unearth" in st.hand:
            for s, how, _, _ in self.pay(st, ("*", "*")):
                s = replace(s, hand=_remove(s.hand, "Unearth"))
                s = self.to_gy(s, ["Unearth"])
                d = self.draw(s, 1)
                out.append((f"Cycle Unearth ({how}) and draw", ("you", d) if d else LOSE))
        if st.phase == "pre" and (st.pre_kind != "end_step" or st.turn + 1 <= self.ctx.max_turn):
            out.append(self.strip_then_advance(st))
        if main and st.turn + 1 <= self.ctx.max_turn:
            passed = replace(st, phase="pre", pre_kind="end_step", pool="", land_drop=False, storm=0, veil=False,
                             opp_cast=False, opp_mana=self.ctx.opp_lands,
                             opp_strip=st.opp_strip or st.opp_strip_hand, opp_strip_hand=False)
            out.append(("Pass the turn", self.their_turn(passed)))
        return out

    def their_turn(self, st: State):
        """Their turn: Ragavan (in play, or dashed from hand) attacks if you have no creature to block it.
        Connecting deals 2 and exiles the top card of your library."""
        if not st.opp_ragavan or st.devotion > 0:
            return ("you", st)
        hit = replace(st, life=st.life - 2, lib=st.lib[1:])
        top = f"exile {st.lib[0]} from the top of your library" if st.lib else "find your library empty"
        node = ("you", hit) if hit.life > 0 else LOSE
        return ("and", [(f"Ragavan attacks: you take 2 and they {top}", node), ("", ("you", st))])

    def strip_then_advance(self, st: State):
        """Moving on to your draw step (from your upkeep or their end step). Before you untap or draw,
        Strip Mine can destroy one of your lands; tapping it in response gives mana that empties first."""
        label, node = self.advance(st)
        if not st.opp_strip or not st.lands:
            return (label, node)
        kids = []
        for name in sorted({n for n, _ in st.lands}):
            gone = replace(st, lands=_remove(st.lands, next(x for x in st.lands if x[0] == name)), opp_strip=False)
            kids.append((f"They destroy your {name} with Strip Mine", self.advance(gone)[1]))
        return (label, ("and", kids + [("", node)]))

    def enter_land(self, st: State, name: str, verb: str) -> list:
        info = LANDS[name]
        if self.moon(st) and info["kind"] != "basic":
            return [(f"{verb}", ("you", self.add_land(st, name, False)))]
        k = info["kind"]
        if k == "shock":
            res = [(f"{verb} tapped", ("you", self.add_land(st, name, True)))]
            if st.life > 2:
                res.insert(0, (f"{verb}, paying 2 life to have it untapped", ("you", self.add_land(replace(st, life=st.life - 2), name, False))))
            return res
        if k == "fast":
            return [(verb, ("you", self.add_land(st, name, len(st.lands) > 2)))]
        if k == "tapped":
            s = self.add_land(st, name, True)
            if not s.lib:
                return [(f"{verb} (enters tapped)", ("you", s))]
            (bin_it, a), (keep, b) = self.surveil(s)[1]
            return [(f"{verb} (enters tapped) and s{bin_it[1:]}", a), (f"{verb} (enters tapped) and s{keep[1:]}", b)]
        return [(verb, ("you", self.add_land(st, name, False)))]

    def surveil(self, st: State):
        """Surveil 1: you see the top card, then choose."""
        if not st.lib:
            return ("you", st)
        top = st.lib[0]
        return ("or", [(f"Surveil {top} to the graveyard", ("you", self.mill(st, 1))),
                       (f"Surveil and keep {top} on top", ("you", st))])

    def crack(self, st: State, name: str):
        st = replace(st, lands=_remove(st.lands, (name, False)), life=st.life - 1, revolt=True)
        if st.life <= 0:
            return LOSE
        st = self.to_gy(st, [name])

        def resolve(st):
            finds = LANDS[name]["finds"]
            options = []
            for target in sorted({c for c in st.lib if c in LANDS and set(self.land_types(st, c)) & set(finds)}):
                base = replace(st, lib=_remove(st.lib, target))
                if LANDS[target]["kind"] == "tapped" and not self.moon(st):
                    # Search, enter, shuffle, and only then does the surveil trigger resolve: the card it
                    # sees is random, so the line has to work whichever card that is.
                    options.append((f"Fetch {target} (enters tapped)",
                                    self.shuffled(self.add_land(base, target, True), self.surveil)))
                    continue
                for label, node in self.enter_land(base, target, f"Fetch {target}"):
                    if node[0] == "you":
                        options.append((label, self.shuffled(node[1], lambda s: ("you", s))))
                    else:
                        options.append((label, node))
            options.append(("Find nothing", self.shuffled(st, lambda s: ("you", s))))
            return ("or", options)

        # Stifle and Consign to Memory are only tried on Thassa's Oracle's trigger: holding one for a
        # fetchland or Narcomoeba is almost never right when the Oracle trigger is coming.
        return resolve(st)

    def advance(self, st: State):
        if st.pre_kind == "end_step":
            st = replace(st, lands=_s((n, False) for n, _ in st.lands), mox=_s((c, False) for c, _ in st.mox),
                         storm=0, veil=False, opp_cast=False, revolt=False, turn=st.turn + 1)
            label = "Pass to your turn, untap, and draw"
        else:
            label = "Go to your draw step and draw"
        st = replace(st, pool="", phase="main", pre_kind="", land_drop=True)
        d = self.draw(st, 1, draw_step=True)
        if d is None:
            return (label + ", but the library is empty", LOSE)
        return (f"{label} {st.lib[0]}", ("you", d))

    # --- casting -------------------------------------------------------------------
    def costs(self, st: State, card: str) -> list:
        """Ways to pay for a spell: (state after paying, how, uncounterable, black spent)."""
        cost = pips(card)
        if "Thalia, Guardian of Thraben" in st.opp_creatures and kind_of(card) != "creature":
            cost = cost + ("*",)
        hand = _remove(st.hand, card)
        base = replace(st, hand=hand)
        out = []
        if card == "Treasure Cruise":
            for exile in _delve_choices(st.gy):
                s = replace(base, gy=_remove_many(st.gy, exile))
                generic = max(0, 7 - len(exile))
                c = ("*",) * generic + ("U",) + (("*",) if len(cost) > 8 else ())
                for p in self.pay(s, c):
                    note = f", delving {len(exile)}" if exile else ""
                    out.append((p[0], p[1] + note, p[2], p[3]))
            return out
        out.extend(self.pay(base, cost, oracle=card == "Thassa's Oracle"))
        if card == "Force of Will":
            for pitch in sorted({c for c in hand if is_blue(c) and c != "Force of Will"} | ({"Force of Will"} if hand.count("Force of Will") else set())):
                if base.life > 1:
                    out.append((replace(base, hand=_remove(hand, pitch), life=base.life - 1), f"exiling {pitch} and 1 life", False, 0))
        if card == "Daze":
            for land in sorted({n for n, t in st.lands if "Island" in self.land_types(st, n)}):
                for tapped in sorted({t for n, t in st.lands if n == land}):
                    s = replace(base, lands=_remove(st.lands, (land, tapped)), hand=_s(hand + (land,)))
                    out.append((s, f"returning {land} to your hand", False, 0))
        return out

    def casts(self, st: State, card: str) -> list:
        out = []
        for paid, how, unc, black in self.costs(st, card):
            paid = replace(paid, storm=paid.storm + 1, spells=paid.spells + 1)
            label = f"Cast {card}" + (f" ({how})" if how else "")
            out.append((label, self.cast_window(paid, card, unc, black)))
        return out

    def countered(self, st: State, card: str):
        return ("you", self.to_gy(st, [card]))

    def cast_window(self, st: State, card: str, unc: bool, black: int, target: str | None = None):
        """The spell is on the stack: Chalice, then the opponent's chance to answer."""
        if card in ("Unearth",):
            targets = sorted({c for c in st.gy if c in SPELLS and SPELLS[c][0] == "creature" and mana_value(c) <= 3})
            if not targets:
                return ("or", [])
            return ("or", [(f"Target {t}", self._cast_window(st, card, unc, black, t)) for t in targets])
        return self._cast_window(st, card, unc, black, target)

    def _cast_window(self, st, card, unc, black, target):
        safe = unc or st.veil
        if mana_value(card) in self.ctx.chalice and not safe:
            return ("and", [(f"Chalice of the Void counters {card}", self.countered(st, card))])
        if self.ctx.bonus and card in ("Thassa's Oracle", "Unearth", "Cauldron's Gift"):
            # Uncounterable: Cavern of Souls paid for Oracle, or Veil of Summer is up (also when cast in response).
            resolve = lambda s: self.resolve(replace(s, safe=unc or s.veil), card, black, target)
        else:
            resolve = lambda s: self.resolve(s, card, black, target)
        options = []
        held = st.opp_held
        if held and not safe and self.can_counter_spell(st, held, card):
            options.append((f"They cast {held} on {card}", self.opp_counter(st, held, card, resolve)))
        if target:
            options.extend(self.gy_hate(st, target, card, resolve))
        if not options:
            return resolve(st)
        options.append(("", resolve(st)))
        return ("and", options)

    def can_counter_spell(self, st: State, held: str, card: str) -> bool:
        k = kind_of(card)
        if held == "Force of Will" or held == "Daze":
            return True
        if held == "Force of Negation":
            return k != "creature" and (st.pre_kind != "end_step" or st.opp_mana >= 3)
        if st.opp_mana < 1:
            return False
        if held == "Spell Pierce":
            return k != "creature"
        if held == "Flusterstorm":
            return k in ("instant", "sorcery")
        if held == "Stern Scolding":
            return card in ("Thassa's Oracle", "Narcomoeba", "Deathrite Shaman")
        if held == "Consign to Memory":
            return card == "Chrome Mox"
        return False

    def opp_spent(self, st: State, held: str) -> State:
        cost = {"Spell Pierce": 1, "Flusterstorm": 1, "Stern Scolding": 1, "Stifle": 1, "Consign to Memory": 1,
                "Endurance": 3, "Force of Negation": 3 if st.pre_kind == "end_step" else 0}.get(held, 0)
        cast_bb = held not in ("Endurance", "Faerie Macabre")
        return replace(st, opp_held=None, opp_mana=st.opp_mana - cost, opp_cast=st.opp_cast or cast_bb)

    def opp_counter(self, st: State, held: str, card: str, resolve):
        """They counter your spell. You can pay their tax, counter back, or let it go."""
        s = self.opp_spent(st, held)
        options = []
        tax = {"Daze": 1, "Spell Pierce": 2, "Flusterstorm": st.storm + 1}.get(held)
        if tax:
            for paid, how, _, _ in self.pay(s, ("*",) * tax):
                options.append((f"Pay {tax} for {held} ({how})", resolve(paid)))
        for label, s2 in self.answers(s, held):
            options.append((label, resolve(s2)))
        if "Veil of Summer" in s.hand and (self.ctx.max_spells is None or s.spells < self.ctx.max_spells):
            for paid, how, _, _ in self.pay(replace(s, hand=_remove(s.hand, "Veil of Summer")), ("G",)):
                v = replace(self.to_gy(paid, ["Veil of Summer"]), veil=True, storm=paid.storm + 1, spells=paid.spells + 1)
                v2 = self.draw(v, 1) if v.opp_cast else v
                options.append((f"Cast Veil of Summer in response ({how}), so {card} can't be countered",
                                resolve(v2) if v2 else LOSE))
        options.append((f"{card} is countered", self.countered(s, card)))
        return ("or", options)

    def answers(self, st: State, their: str) -> list:
        """Your counterspells against their spell."""
        out = []
        if self.ctx.max_spells is not None and st.spells >= self.ctx.max_spells:
            return out
        for card in ("Force of Will", "Daze"):
            if card not in st.hand:
                continue
            if card == "Daze" and st.opp_mana >= 1:
                continue  # they'd just pay for it
            for paid, how, _, _ in self.costs(st, card):
                paid = replace(self.to_gy(paid, [card]), storm=paid.storm + 1, spells=paid.spells + 1)
                out.append((f"Counter their {their} with {card} ({how})", paid))
        return out

    def gy_hate(self, st: State, target: str, card: str, resolve) -> list:
        """Ways the opponent can exile the card your spell needs from your graveyard."""
        out = []

        def gone(s):
            s = replace(s, gy=_remove(s.gy, target))
            return ("you", self.to_gy(s, [card]))

        held = st.opp_held
        if held == "Faerie Macabre":
            out.append((f"They discard Faerie Macabre to exile {target} from your graveyard", gone(self.opp_spent(st, held))))
        if held == "Surgical Extraction":
            s = self.opp_spent(st, held)
            fizz = replace(s, gy=_remove(s.gy, target), hand=tuple(c for c in s.hand if c != target),
                           lib=tuple(c for c in s.lib if c != target))
            opts = [(f"Counter their Surgical Extraction with {lbl.split(' with ')[1]}", resolve(s2))
                    for lbl, s2 in self.answers(s, "Surgical Extraction")]
            opts.append(("", ("you", self.to_gy(fizz, [card]))))
            out.append((f"They cast Surgical Extraction on {target}, exiling every copy from your hand and library too",
                        ("or", opts)))
        if self.ctx.crypt and st.opp_crypt:
            out.append(("They sacrifice Tormod's Crypt to exile your graveyard",
                        ("you", self.to_gy(replace(st, gy=(), opp_crypt=False), [card]))))
        if "Deathrite Shaman" in st.opp_creatures and st.opp_drs and st.opp_mana >= 1:
            out.append((f"Their Deathrite Shaman exiles {target}", gone(replace(st, opp_drs=False, opp_mana=st.opp_mana - 1))))
        if st.opp_once:
            out.append((f"They exile {target} from your graveyard (the twist)", gone(replace(st, opp_once=False))))
        if st.opp_removal:
            out.append((f"Bonus check: even if they had a removal spell and exiled {target} from your graveyard", gone(replace(st, opp_removal=False))))
        return out

    def oracle_window(self, st: State, what: str, resolve):
        """Thassa's Oracle's trigger goes on the stack: the one place Stifle or Consign to Memory is tried.
        Each Oracle trigger gets its own window, so a second Oracle can still win after the first is stifled."""
        held = st.opp_held
        if held in ("Stifle", "Consign to Memory"):
            if st.opp_mana >= 1:
                s = self.opp_spent(st, held)
                opts = [(lbl, resolve(s2)) for lbl, s2 in self.answers(s, held)]
                opts.append(("", ("you", s)))
                return ("and", [(f"They cast {held} on {what}", ("or", opts)), ("", resolve(st))])
        return resolve(st)

    # --- what each spell does ------------------------------------------------------------
    def resolve(self, st: State, card: str, black: int, target: str | None):
        if SPELLS[card][0] in ("instant", "sorcery"):
            st = self.to_gy(st, [card])
        you = lambda s: ("you", s) if s else LOSE

        if card == "Thassa's Oracle" or card == "Narcomoeba":
            st = replace(st, devotion=st.devotion + DEVOTION[card])
            return self.oracle_trigger(st) if card == "Thassa's Oracle" else you(st)
        if card == "Dark Ritual":
            return you(replace(st, pool=st.pool + "BBB"))
        if card == "Manamorphose":
            d = self.draw(st, 1)
            if d is None:
                return LOSE
            return ("or", [(f"Make {a}{b}", you(replace(d, pool=d.pool + a + b)))
                           for a, b in (("U", "U"), ("B", "B"), ("U", "B"), ("U", "G"), ("B", "G"))])
        if card == "Brainstorm":
            d = self.draw(st, 3)
            if d is None:
                return LOSE
            opts = []
            for top, second in sorted(set(itertools.permutations(d.hand, 2))):
                h = _remove(_remove(d.hand, top), second)
                opts.append((f"Draw {_list(st.lib[:3])}; put back {second}, then {top} on top",
                             you(replace(d, hand=h, lib=(top, second) + d.lib))))
            return ("or", opts)
        if card == "Ponder":
            top = st.lib[:3]
            opts = []
            for order in sorted(set(itertools.permutations(top))):
                s = replace(st, lib=tuple(order) + st.lib[3:])
                d = self.draw(s, 1)
                opts.append((f"Order the top cards {_list(order)}, then draw {order[0] if order else 'nothing'}", you(d)))
            if not top:
                return you(self.draw(st, 1))
            return ("or", opts)
        if card == "Consider":
            if not st.lib:
                return LOSE
            top = st.lib[0]
            milled = self.draw(self.mill(st, 1), 1)
            kept = self.draw(st, 1)
            return ("or", [(f"Put {top} in the graveyard, then draw", you(milled)), (f"Keep {top} on top and draw it", you(kept))])
        if card == "Thought Scour":
            return ("or", [(f"Mill {_list(st.lib[:2])}, then draw", you(self.draw(self.mill(st, 2), 1))),
                           ("Target the opponent, then draw", you(self.draw(st, 1)))])
        if card == "Treasure Cruise":
            return you(self.draw(st, 3))
        if card == "Demonic Tutor":
            opts = [(f"Find {c}", self.shuffled(replace(st, lib=_remove(st.lib, c), hand=_s(st.hand + (c,))), you))
                    for c in sorted(set(st.lib))]
            return ("or", opts) if opts else you(st)
        if card == "Mystical Tutor":
            opts = []
            for c in sorted({c for c in st.lib if c in SPELLS and SPELLS[c][0] in ("instant", "sorcery")}):
                s = replace(st, lib=_remove(st.lib, c))
                opts.append((f"Put {c} on top", self.shuffled(s, you, keep_top=(c,))))
            opts.append(("Find nothing", self.shuffled(st, you)))
            return ("or", opts)
        if card == "Unearth":
            if target not in st.gy:
                return you(st)
            s = replace(st, gy=_remove(st.gy, target), devotion=st.devotion + DEVOTION.get(target, 0))
            return self.oracle_trigger(s) if target == "Thassa's Oracle" else you(s)
        if card == "Cauldron's Gift":
            s = self.mill(st, 4) if black >= 3 else st
            opts = []
            for c in sorted({c for c in s.gy if c in SPELLS and SPELLS[c][0] == "creature"}):
                s2 = replace(s, gy=_remove(s.gy, c), devotion=s.devotion + DEVOTION.get(c, 0))
                opts.append((f"Return {c}", self.oracle_trigger(s2) if c == "Thassa's Oracle" else you(s2)))
            opts.append(("Return nothing", you(s)))
            return ("or", opts)
        if card == "Thoughtseize":
            s = replace(st, life=st.life - 2)
            if s.life <= 0:
                return LOSE
            if s.opp_held:
                return ("or", [(f"Take their {s.opp_held}", you(replace(s, opp_held=None)))])
            return you(s)
        if card == "Fatal Push":
            limit = 4 if st.revolt else 2
            opts = [(f"Destroy their {c}", you(replace(st, opp_creatures=_remove(st.opp_creatures, c))))
                    for c in sorted(set(st.opp_creatures)) if OPP_CREATURES.get(c, 9) <= limit]
            return ("or", opts) if opts else you(st)
        if card == "Veil of Summer":
            s = replace(st, veil=True)
            return you(self.draw(s, 1) if s.opp_cast else s)
        if card == "Chrome Mox":
            opts = [("Imprint nothing", you(replace(st, mox=_s(st.mox + (("", True),)))))]
            for c in sorted({c for c in st.hand if c in SPELLS and SPELLS[c][0] != "artifact" and colors_of(c)}):
                opts.append((f"Imprint {c}", you(replace(st, hand=_remove(st.hand, c), mox=_s(st.mox + ((colors_of(c), False),))))))
            return ("or", opts)
        return you(st)  # cards with no effect the checker needs (Force or Daze cast with nothing to hit)

    def oracle_trigger(self, st: State):
        def resolve(s):
            enough = len(s.lib) == 0 if self.ctx.perfect else len(s.lib) <= s.devotion
            if enough and len(s.lib) <= s.devotion and s.life > 0:
                n = len(s.lib)
                cards = "no cards" if n == 0 else ("1 card" if n == 1 else f"{n} cards")
                when = WHEN[min(s.turn, len(WHEN) - 1)]
                return ("or", [(f"Thassa's Oracle's trigger sees {cards} in your library with devotion {s.devotion}: you win {when}",
                                ("you", replace(s, won=True)))])
            return ("you", s)

        def removal_or(s):
            if s.opp_removal and s.devotion > 0:
                gone = replace(s, opp_removal=False, devotion=s.devotion - 2)
                return ("and", [("Bonus check: even if they had a removal spell and used it on Thassa's Oracle in response", endurance_or(gone)),
                                ("", endurance_or(replace(s, opp_removal=False)))])
            return endurance_or(s)

        def endurance_or(s):
            held = s.opp_held
            if held == "Endurance" and s.opp_mana >= 3 and s.gy:
                e = self.opp_spent(s, held)
                bottom = replace(e, lib=e.lib + e.gy, gy=())
                opts = [(lbl, resolve(s2)) for lbl, s2 in self.answers(e, "Endurance")]
                opts.append(("", resolve(bottom)))
                return ("and", [("They flash in Endurance, putting your graveyard on the bottom of your library", ("or", opts)),
                                ("", resolve(s))])
            return resolve(s)

        return self.oracle_window(st, "Thassa's Oracle's trigger", removal_or)


def _how(parts: list) -> str:
    if not parts:
        return ""
    lands = [p for p in parts if p not in ("floating mana", "Chrome Mox")]
    bits = []
    if lands:
        bits.append("tap " + _list(lands))
    if "Chrome Mox" in parts:
        bits.append("tap Chrome Mox")
    n = parts.count("floating mana")
    if n:
        bits.append(f"using {n} floating mana")
    return ", ".join(bits)


def _list(items) -> str:
    items = list(items)
    if not items:
        return "nothing"
    return ", ".join(items[:-1]) + (" and " if len(items) > 1 else "") + items[-1]


def _remove_many(t: tuple, items) -> tuple:
    for i in items:
        t = _remove(t, i)
    return t


def _delve_choices(gy: tuple) -> list:
    """Exile as much as possible, keeping creatures if that's an option."""
    plain = tuple(c for c in gy if not (c in SPELLS and SPELLS[c][0] == "creature"))
    choices = {tuple(sorted(plain[:7])), tuple(sorted((plain + tuple(c for c in gy if c not in plain))[:7]))}
    return sorted(choices)


# --- reading the board -------------------------------------------------------------
TIMING_KINDS = [
    ("end step", ("pre", "end_step", False)),
    ("upkeep", ("pre", "upkeep", False)),
    ("land drop for the turn is still available", ("main", "", True)),
    ("main phase", ("main", "", False)),
]


def _timing(text: str):
    t = text.lower()
    for words, kind in TIMING_KINDS:
        if words in t:
            return kind
    return None


def setup(board: dict, pile: list[str]):
    """Build the starting state, or return (None, reason) when the board can't be checked."""
    notes: list[str] = []
    if board.get("format") != "Timeless":
        return None, "The rules check covers Timeless boards, built from the Dimir Doomsday list.", notes
    timing = _timing(board.get("timing", ""))
    if timing is None:
        return None, "The checker doesn't understand this board's timing.", notes
    hand, lands, mox = [], [], []
    for raw in board.get("hand", []):
        if raw.startswith("No "):
            continue
        c = canonical(raw)
        if c is None:
            return None, f"{raw} in your hand isn't a card the checker knows.", notes
        hand.append(c)
    for raw in board.get("battlefield", []):
        if raw.startswith("No "):
            continue
        if raw.startswith("Chrome Mox"):
            m = re.search(r"imprinting (.+)\)", raw)
            imp = canonical(m.group(1)) if m else None
            mox.append((colors_of(imp) if imp else "U", False))
            continue
        c = canonical(raw)
        if c is None or c not in LANDS:
            return None, f"{raw} on your battlefield isn't a card the checker knows.", notes
        lands.append((c, False))
    for raw in board.get("tapped", []):
        c = canonical(raw)
        if c is None or c not in LANDS:
            return None, f"{raw} among your tapped lands isn't a card the checker knows.", notes
        lands.append((c, True))
    gy = []
    for raw in board.get("graveyard", []):
        c = canonical(raw)
        if c is None:
            return None, f"{raw} in your graveyard isn't a card the checker knows.", notes
        gy.append(c)
    lib = []
    for raw in pile:
        c = canonical(raw)
        if c is None:
            return None, f"{raw} isn't a card the checker knows.", notes
        lib.append(c)

    detail = board.get("opponent_detail") or {}
    perms = detail.get("in_play", [])
    held = (detail.get("holding") or "").split(" (")[0] or None
    chalice = set()
    creatures = []
    blood_moon = leyline = crypt = strip = strip_hand = ragavan = False
    for p in perms:
        name = p.split(" (")[0]
        if name == "Chalice of the Void":
            m = re.search(r"on (\d+)", p)
            chalice.add(int(m.group(1)) if m else 1)
        elif name in OPP_CREATURES:
            creatures.append(name)
        elif name == "Blood Moon":
            blood_moon = True
        elif name == "Leyline of the Void":
            leyline = True
        elif name == "Tormod's Crypt":
            crypt = True
        elif name == "Pithing Needle":
            notes.append("Pithing Needle isn't modelled: the check assumes it names nothing in your pile.")
        elif name == "Strip Mine":
            strip = True
        elif name == "Ragavan, Nimble Pilferer":
            ragavan = True
    if held == "Strip Mine":  # a land: they play it on their turn, then it can hit one of yours
        strip_hand, held = True, None
    elif held == "Ragavan, Nimble Pilferer":  # dash ({1}{R}) on their turn and attack
        if int(detail.get("lands", 0)) >= 2:
            ragavan = True
        else:
            notes.append("Their Ragavan needs two lands to dash, so it can't attack you in time.")
        held = None
    if held and held not in COUNTERS | HELD_HATE:
        if held in metagame.ROLES and kind_of_opp(held) != "instant":
            notes.append(f"Their {held} can't be cast at instant speed, so it can't stop you this turn.")
        else:
            notes.append(f"Their {held} isn't modelled, so the check ignores it.")
        held = None

    twist = (board.get("twist") or "").lower()
    max_spells = 2 if "at most two spells" in twist else None
    once = "removes one card from your graveyard" in twist
    oracle_banned = "may not contain thassa's oracle" in twist
    for c in set(hand + lib):
        if c in NOT_CAST:
            notes.append(f"The check never casts {c}: {NOT_CAST[c]}.")

    phase, pre_kind, land_drop = timing
    turn = 1 if pre_kind == "upkeep" else 0
    st = State(phase=phase, pre_kind=pre_kind, lib=tuple(lib), hand=_s(hand), gy=_s(gy), lands=_s(lands), mox=_s(mox),
               pool="", life=int(board.get("life", 1)), land_drop=land_drop, storm=int(board.get("storm", 0)),
               devotion=0, spells=0, turn=turn,
               veil=False, revolt=False, opp_held=held, opp_mana=int(detail.get("untapped", 0)),
               opp_creatures=_s(creatures), opp_crypt=crypt, opp_drs=True, opp_once=once, opp_cast=False,
               opp_strip=strip, opp_strip_hand=strip_hand, opp_ragavan=ragavan)
    ctx = Ctx(frozenset(chalice), blood_moon, leyline, crypt, max_spells, oracle_banned,
              bonus=uncounterable_bonus(board), max_turn=2, opp_lands=int(detail.get("lands", detail.get("untapped", 0))))
    return (st, ctx), None, notes


def kind_of_opp(card: str) -> str:
    """Card type of an opponent's card, from the metagame lists."""
    for d in metagame.DECKS:
        for zone in ("main", "side"):
            for _, name, kind in d[zone]:
                if name == card:
                    return kind
    return ""


def twist_problem(board: dict, pile: list[str]) -> str | None:
    twist = (board.get("twist") or "").lower()
    names = [canonical(c) or c for c in pile]
    hand = {canonical(c) for c in board.get("hand", [])}
    if "may not contain thassa's oracle" in twist and "Thassa's Oracle" in names:
        return "The twist bans Thassa's Oracle from the pile."
    if "may not contain a land" in twist and any(c in LANDS for c in names):
        return "The twist bans lands from the pile."
    if "already in your hand" in twist and any(c in hand for c in names):
        return "The twist bans cards that are already in your hand."
    if "more than 2 mana" in twist and any(c in SPELLS and mana_value(c) > 2 for c in names):
        return "The twist bans cards that cost more than 2 mana."
    return None


def _result(verdict, summary, steps=(), notes=(), score=None):
    return {"verdict": verdict, "summary": summary, "steps": list(steps), "notes": list(notes), "score": score}


# Scores are out of 10. Each turn sooner is worth at least as much as a perfect pile a turn later, so waiting
# never pays (Liam). Raising PERFECT_PTS or lowering SPEED breaks that: test_engine checks it.
WORKS_PTS, PERFECT_PTS, REMOVAL_PTS = 2, 2, 1  # removal only counts when the pile isn't perfect
SPEED = {0: 6, 1: 3, 2: 1}
MAX_SCORE = WORKS_PTS + SPEED[0] + PERFECT_PTS


# An uncounterable Oracle earns extra, on top of the 10, when it matters (Liam): they've shown a counterspell,
# or their deck plays some. Stifle and Consign to Memory hit the trigger, which this doesn't stop.
SPELL_COUNTERS = COUNTERS - {"Stifle", "Consign to Memory"}
SHOWN_PTS, BLUE_PTS = 3, 1


def is_blue_deck(board: dict) -> bool:
    """Does their deck play counterspells? From its list (sideboard too, after boarding), or marked blue."""
    if board.get("opponent_blue"):
        return True
    deck = metagame.deck_named(board.get("opponent_deck") or "")
    zones = ("main", "side") if board.get("postboard") else ("main",)
    return bool(deck) and any(c in SPELL_COUNTERS for z in zones for _, c, _ in deck[z])


def uncounterable_bonus(board: dict) -> int:
    held = ((board.get("opponent_detail") or {}).get("holding") or "").split(" (")[0]
    return SHOWN_PTS if held in SPELL_COUNTERS else BLUE_PTS if is_blue_deck(board) else 0


STRIP_PTS = 1


def strip_bonus(board: dict) -> int:
    """Points for a pile that would still win if they had a Strip Mine: only when their deck plays it and the
    board doesn't show one. A shown one has to be beaten anyway, or the pile fails."""
    detail = board.get("opponent_detail") or {}
    if "Strip Mine" in [c.split(" (")[0] for c in detail.get("in_play", []) + [detail.get("holding") or ""]]:
        return 0
    deck = metagame.deck_named(board.get("opponent_deck") or "")
    plays = bool(deck) and any(c == "Strip Mine" for _, c, _ in deck["main"])
    return STRIP_PTS if plays or board.get("opponent_strip") else 0


def bonus_text(board: dict) -> str:
    """The bonuses on offer, for the board's post and the page, or ''."""
    if board.get("format", "Timeless") != "Timeless":
        return ""
    n, out = uncounterable_bonus(board), []
    why = "they've shown a counterspell" if n == SHOWN_PTS else "their deck plays counterspells"
    if n:
        out.append(f"+{n} for a Thassa's Oracle they can't counter (Cavern of Souls, or Veil of Summer): {why}.")
    if strip_bonus(board):
        out.append(f"+{strip_bonus(board)} if you'd still win through a Strip Mine: their deck plays it.")
    return " ".join(out)


def score_parts(turn: int, left: int, removal: bool, bonus: int = 0, strip: int = 0) -> list:
    """The points a pile's best line earns, as (points, reason)."""
    parts = [(WORKS_PTS, "the pile works")]
    speed = SPEED.get(turn, 0)
    if speed:
        parts.append((speed, f"wins {WHEN[min(turn, len(WHEN) - 1)]}"))
    if left == 0:
        parts.append((PERFECT_PTS, "perfect pile: no cards left in the library"))
    elif removal:  # a perfect pile already wins through removal, so it doesn't count twice
        parts.append((REMOVAL_PTS, "would still win through a removal spell"))
    if bonus:
        parts.append((bonus, "Thassa's Oracle can't be countered"))
    if strip:
        parts.append((strip, "would still win through a Strip Mine"))
    return parts


def _numbered(steps):
    return [f"{i}. {s}" for i, s in enumerate(steps, 1)]


@lru_cache(maxsize=512)
def _check(key: str) -> str:
    board, pile = json.loads(key)
    return json.dumps(_run(board, pile))


def check(board: dict, pile: list[str]) -> dict:
    """Play out the pile on the board. Returns verdict, summary, steps and notes."""
    return json.loads(_check(json.dumps([board, list(pile)], sort_keys=True)))


def _run(board: dict, pile: list[str]) -> dict:
    built, reason, notes = setup(board, pile)
    if built is None:
        return _result(UNSURE, reason, notes=notes)
    st, ctx = built
    problem = twist_problem(board, pile)
    if problem:
        return _result(FAILS, problem, notes=notes)
    held = st.opp_held
    try:
        real = Checker(ctx)
        start = ("you", st)
        if real.value(start):
            best = _best_line(st, ctx, real, strip_bonus(board))
            if best is None:  # every scoring search ran out of room: show the plain winning line
                steps, states = [], []
                real.line(start, steps, states)
                best = (steps, states, False, 0)
            steps, states, removal, strip = best
            end = states[-1][1]
            parts = score_parts(end.turn, len(end.lib), removal, ctx.bonus if end.safe else 0, strip)
            most = MAX_SCORE + ctx.bonus + strip_bonus(board)
            total = sum(p for p, _ in parts)
            who = f" whatever they do with their {held}" if held else ""
            summary = f"The pile wins{who}: {total}/{most} if it's accepted."
            score = {"total": total, "parts": [{"points": p, "reason": r} for p, r in parts],
                     "turn": end.turn, "left": len(end.lib), "max": most}
            return _result(WORKS, summary, _numbered(steps), notes, score)
        if held:
            free = Checker(ctx)
            st_free = replace(st, opp_held=None)
            if free.value(("you", st_free)):
                steps, states = [], []
                free.line(("you", st_free), steps, states)
                at = None
                for (i, s), (_, nxt) in zip(states, states[1:]):
                    if not real.value(("you", replace(s, opp_held=held))) and real.value(("you", replace(nxt, opp_held=held))):
                        at = i + 1
                        break
                if held in ("Stifle", "Consign to Memory"):  # they only ever use these on the Oracle trigger
                    at = next((i + 1 for i, label in enumerate(steps) if "Thassa's Oracle's trigger" in label), at)
                where = f" at step {at}" if at else ""
                summary = f"The pile wins only if they don't use their {held}. They can stop it{where}."
                return _result(FAILS, summary, _numbered(steps), notes)
        bare = Checker(replace(ctx, chalice=frozenset(), blood_moon=False, leyline=False, crypt=False))
        st_bare = replace(st, opp_held=None, opp_creatures=(), opp_crypt=False, opp_once=False,
                          opp_strip=False, opp_strip_hand=False, opp_ragavan=False)
        extra = (["Strip Mine"] if st.opp_strip or st.opp_strip_hand else []) + (["Ragavan"] if st.opp_ragavan else [])
        if (ctx.chalice or ctx.blood_moon or ctx.leyline or st.opp_creatures or extra) and bare.value(("you", st_bare)):
            steps, _ = [], []
            bare.line(("you", st_bare), steps, _)
            perms = sorted(set(st.opp_creatures)) + (["Chalice of the Void"] if ctx.chalice else []) + \
                (["Blood Moon"] if ctx.blood_moon else []) + (["Leyline of the Void"] if ctx.leyline else []) + extra
            summary = f"This would win against an empty board, but their {_list(perms)} stops it."
            if "Strip Mine" in extra:  # it strikes before you untap or draw
                at = next((i + 1 for i, x in enumerate(steps) if x.startswith(("Go to your draw step", "Pass to your turn"))), None)
                if at:
                    summary += f" Strip Mine can destroy a land you need before step {at}."
            if "Ragavan" in extra:  # it attacks on their turn, after you pass
                at = next((i + 1 for i, x in enumerate(steps) if x == "Pass the turn"), None)
                if at:
                    summary += f" Ragavan can attack after step {at} and exile the top card of your library."
            return _result(FAILS, summary, _numbered(steps), notes)
    except TooBig:
        return _result(UNSURE, "There were too many lines to try them all.", notes=notes)
    if any("isn't modelled" in n for n in notes):
        return _result(UNSURE, "No winning line was found, but the pile uses something the checker doesn't model.", notes=notes)
    return _result(FAILS, "No line resolves Thassa's Oracle with few enough cards left in your library.", notes=notes)


def _best_line(st: State, ctx: Ctx, plain: "Checker | None" = None, strip: int = 0):
    """The highest-scoring way the pile wins. Whether it works is judged as if the opponent has no
    removal beyond what the board shows. A second search hands them one imaginary removal spell:
    a line that still wins through it earns the removal bonus. Against a deck with Strip Mine, `strip` is
    the points for also winning if they play an unseen one on their next turn."""
    best = None
    for removal, extra in itertools.product((True, False), (strip, 0) if strip else (0,)):
        c = plain if (plain is not None and not removal and not extra) else Checker(replace(ctx, removal=removal, strip=extra))
        s = replace(st, opp_removal=removal, opp_strip_hand=st.opp_strip_hand or bool(extra))
        try:
            points = c.score(("you", s))
        except TooBig:
            continue
        if points and (best is None or points > best[0]):
            steps, states = [], []
            c.line(("you", s), steps, states)
            if states and states[-1][1].won:
                best = (points, steps, states, removal, extra)
    return None if best is None else best[1:]


def points_text(result: dict) -> str:
    """'2 the pile works + 5 wins the turn Doomsday resolved = 7/10', or '' when there's no score."""
    score = result.get("score")
    if not score:
        return ""
    return " + ".join(f"{p['points']} {p['reason']}" for p in score["parts"]) + f" = {score['total']}/{score.get('max', MAX_SCORE)}"


def short(result: dict) -> str:
    """One line for buttons and lists."""
    label = {WORKS: "Works", FAILS: "Fails", UNSURE: "Can't tell"}[result["verdict"]]
    return f"{label}: {result['summary']}"
