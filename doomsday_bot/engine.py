"""Pile checker: plays out a Doomsday pile against the day's board.

A small rules engine for one deck: the Dimir Doomsday list on Metaconfluence's
Timeless tier list (metagame.py). Piles may only use that deck's cards, and the
checker knows what each of them does. It tries every order of plays the pile
and the board allow and asks one question: can you resolve Thassa's Oracle's
trigger with no more cards in your library than your devotion to blue?

The opponent gets a say. Their held card (a counterspell or graveyard hate) is
tried at every point where they could legally use it, and their permanents
(Chalice of the Void, Thalia, the Moon effects, Leyline, Bowmasters and so on)
change what you can do. A pile "works" only if it wins whatever they do with
what the board shows. Its score, out of 100, is the chance it wins once the
cards they might have (odds.py) and the turns it gives them are counted too.

Its verdict decides piles (works: accepted, fails: rejected, can't tell: a
moderator decides), and moderators can override it on appeal. What isn't modelled is listed in the README ("The rules check") and in each result.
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

from . import metagame, odds

DECK_NAME = "Dimir Doomsday"
WORKS, FAILS, UNSURE = "works", "fails", "can't tell"
NODE_LIMIT = 40000
TIDY_LIMIT = 6000  # for picking which of the best lines to show
NEVER = (99, 999)
SCORE_LIMIT = 30000  # for the search that also weighs what they might have
CAREFUL = 10  # with up to this many unseen cards to worry about, work out for each whether they'd use it now or hold it
AT_THEM = "Target the opponent"  # how the step reads when you aim Thought Scour at them
DETOUR = 20  # how many more steps it's worth to not do that, when the score is the same
CLOSE = 0.003  # close enough to the best line possible: it would round to the same score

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

LURRUS = "Lurrus of the Dream-Den"  # the companion
RESTING = "Deathrite Shaman (can't activate)"  # one of theirs that's summoning sick or tapped. Anything in brackets after its name means this
SHAMAN = "Deathrite Shaman"  # taps for a mana of any color by exiling a land from a graveyard

# Cards the checker holds but never casts, and why.
NOT_CAST = {
    "Doomsday": "a second Doomsday isn't modelled",
    "Lurrus of the Dream-Den": "Lurrus isn't modelled",
    "Carpet of Flowers": "Carpet of Flowers isn't modelled",
    "Consign to Memory": "your own Consign to Memory isn't modelled",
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


def pile_cost(pile) -> int:
    """What a pile's cards cost in all. Between piles that are just as good, it's the cheaper one that you want (Liam)."""
    return sum(mana_value(c) for c in pile)


def is_blue(card: str) -> bool:
    return any("U" in p for p in pips(card))


def colors_of(card: str) -> str:
    return "".join(sorted({c for p in pips(card) for c in p if c in "WUBRG"}))


# --- the opponent's cards ------------------------------------------------------
DEVOTION = {"Thassa's Oracle": 2, "Narcomoeba": 1}  # blue pips each adds to devotion to blue

COUNTERS = {"Force of Will", "Force of Negation", "Daze", "Spell Pierce", "Flusterstorm",
            "Stern Scolding", "Stifle", "Consign to Memory"}
HELD_HATE = {"Faerie Macabre", "Surgical Extraction", "Endurance", "Brain Freeze"}
OPP_CREATURES = {"Thalia, Guardian of Thraben": 2, "Orcish Bowmasters": 2, "Dauthi Voidwalker": 2,
                 "Deathrite Shaman": 1, "Harbinger of the Seas": 3, "Magus of the Moon": 3, "Sheoldred, the Apocalypse": 4}
CRYPT = "Tormod's Crypt"
OPP_STATIC = {"Blood Moon", "Leyline of the Void", CRYPT}
# What the cards they play on their own turn cost them, where it isn't 2
TURN_COST = {"Blood Moon": 3, "Harbinger of the Seas": 3, "Anointed Peacekeeper": 3, "Sheoldred, the Apocalypse": 4, "Strip Mine": 0, "Reanimate": 1, "Graveyard artifact": 0}
DRAWS = {"Brainstorm", "Ponder", "Consider", "Thought Scour", "Treasure Cruise", "Manamorphose"}  # what they'd flash in Orcish Bowmasters for


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def deck() -> dict:
    return metagame.deck_named(DECK_NAME)


def deck_counts(postboard: bool = True) -> dict[str, int]:
    """Card counts in the list: main deck, plus the sideboard in a post-board game. Lurrus is always the companion
    (Liam), so it's never in your hand or library."""
    counts: dict[str, int] = {}
    for zone in ("main", "side") if postboard else ("main",):
        for n, card, _ in deck()[zone]:
            if card != LURRUS:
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
    for c in out + [canonical(x) for x in elsewhere(board)]:
        if c:
            used[c] = used.get(c, 0) + 1
    for c in out:
        if used[c] > counts[c]:
            raise ValueError(f"The deck has {counts[c]} {c}, and this pile and the board use {used[c]}.")
    return out


def elsewhere(board: dict) -> list[str]:
    """Your cards that weren't in your library or graveyard for Doomsday to find, so they can't go in the pile. "exiled" is the
    ones that were already in exile: delved away, exiled to Force of Will or Chrome Mox, or hit by Surgical Extraction."""
    return [c for zone in ("hand", "battlefield", "tapped", "graveyard", "exiled") for c in board.get(zone) or []]


def pile_choices(board: dict, chosen: list[str] = ()) -> list[tuple[str, int]]:
    """Cards a pile can still use on this board, with how many copies are left: the deck list
    (with the sideboard when post-board) minus copies on the board and copies already chosen.
    The website's card grid and Discord's autocomplete both use this."""
    counts = deck_counts(board.get("postboard", True))
    used: dict[str, int] = {}
    for c in [canonical(x) for x in elsewhere(board)] + [canonical(x) for x in chosen]:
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
_O = "Thassa's Oracle"
STARTER_PILES = (
    ["Brainstorm", _O, "Polluted Delta", "Thought Scour", "Unearth"],
    ["Thought Scour", _O, "Unearth", "Consider", "Daze"],
    ["Consider", _O, "Unearth", _O, "Cavern of Souls"],
    ["Brainstorm", "Thought Scour", "Force of Will", _O, "Unearth"],
    ["Brainstorm", _O, "Chrome Mox", "Force of Will", "Watery Grave"],
    ["Brainstorm", _O, "Consider", "Unearth", "Polluted Delta"],
    ["Brainstorm", "Force of Will", _O, "Cavern of Souls", "Consider"],
    ["Thought Scour", "Daze", "Watery Grave", "Dark Ritual", _O],
    ["Thought Scour", _O, "Chrome Mox", "Unearth", _O],  # Liam's: wins next turn on two lands
)


# Cards the winnable check builds extra piles from, when none of the starters win.
_FILL = ("Thassa's Oracle", "Brainstorm", "Thought Scour", "Consider", "Unearth", "Ponder", "Dark Ritual",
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
    """Copy with changes. State is a tuple, copied by hand because the search does it millions of times."""
    if obj.__class__ is State:
        new = list(obj)
        for name, value in changes.items():
            new[_AT[name]] = value
        return _tuple(State, new)
    return _dc_replace(obj, **changes)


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
    opp_drs: int          # how many of their Deathrite Shamans could activate: not tapped, and not summoning sick
    opp_once: bool        # the twist's one free graveyard exile
    opp_cast: bool        # they cast a blue or black spell this turn (Veil of Summer)
    turn: int = 0         # your turns since the one Doomsday resolved on (0 = that same turn)
    live: tuple = ()      # cards they might have that this line still beats so far (odds.THREATS); see Checker.perhaps
    opp_strip: bool = False    # Strip Mine in play: they can destroy one of your lands
    opp_strip_hand: bool = False  # Strip Mine in hand: they play it on their turn
    opp_ragavan: bool = False  # Ragavan in play, or in hand to dash on their turn
    shaman: str = ""      # your Deathrite Shamans: r can tap for mana, s came down this turn, t is tapped
    opp_gy: int = 0       # lands in their graveyard, which your Shaman can exile too
    taken: int = 0        # life Ragavan has taken: that isn't yours to save, so Checker.best_line() doesn't count it as spent
    won: bool = False


_AT = {name: i for i, name in enumerate(State._fields)}
_tuple = tuple.__new__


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
    last: int = 0         # the last of your turns a pile may need to win by
    max_turn: int = 0     # the last turn it looks at, to see whether you recover from an unseen card
    opp_lands: int = 0     # their lands, untapped on their turn
    shaman_coming: bool = False  # Deathrite Shaman in their hand: they cast it on their first turn
    keeps: tuple = (1.0, 1.0, 1.0)  # by turn you win on: the chance their turns in between don't beat you on their own
    first_turn: int = 0    # the first of your turns a win can come on
    odds: "odds.Odds | None" = None  # how likely they are to have each unseen card
    opp_hand: int | None = None  # how many cards they hold, with any you know about, or None if the board doesn't say
    held_name: str = ""    # the card you know they hold. State.opp_held is what kind of threat it is: "Kill" for Fatal Push
    held_cost: int = 0     # what it costs them, if it's one that isn't a counterspell or graveyard hate
    held_hard: int = 0     # and with nothing to exile to it


def turns_given(st: "State", first: int) -> int:
    """How many turns they've had since the board, counting the one that's ending in their end step."""
    return st.turn - first + (st.phase == "pre" and st.pre_kind == "end_step")


ANY_LIFE = -99  # no limit on the life a line may spend


class Checker:
    def __init__(self, ctx: Ctx):
        self.ctx = ctx
        self.memo: dict = {}
        self.pay_memo: dict = {}
        self.turns: dict = {}  # by position: (the turn you surely win by, the turn you surely can't win by)
        self.followed: dict = {}
        self.keep: tuple = ()  # the unseen cards best_line() has in mind
        self.goal = 0.0  # best_line(): the chance that goes with the pile's fastest win
        self.patient = False  # take a slower win when it's safer (research/piles.py: scores never do)
        self.rushed = False
        self.gave_up = False
        self.bound = 1.0
        self.assume = 0.0
        self.hunch: float | None = None
        self.brief: dict = {}  # tidy(): the tidiest line from each position
        self.enough_life = 0
        self.nodes = 0
        self.limit = NODE_LIMIT
        self.low = ANY_LIFE  # a line that leaves you at this much life or less doesn't count: see best_line()
        self.shun = False    # and neither does one that aims Thought Scour at them
        self.tight: dict[tuple, Checker] = {}  # the same search with those limits, by (low, shun)
        self.thrift: Checker | None = None  # the one that found the last best_line(), if it wasn't this one
        self.free: dict = {}  # for a search with less life to spend: `turns` from the one with all of it

    def norm(self, st: State) -> State:
        """Drop details that can't matter for this board, so equal positions share one memo entry."""
        cards = set(st.hand) | set(st.lib)
        changes = {}
        if st.live and st.turn >= self.ctx.max_turn:  # no more turns of theirs to play these on
            changes["live"] = tuple(t for t in st.live if t in odds.HELD)
        if st.opp_held != "Flusterstorm" and "Flusterstorm" not in st.live:  # two spells is all Brain Freeze needs for your whole pile
            changes["storm"] = min(st.storm, 2) if st.opp_held == "Brain Freeze" or "Brain Freeze" in st.live else 0
        if self.ctx.max_spells is None:
            changes["spells"] = 0
        if "Veil of Summer" not in cards:
            changes["opp_cast"] = False
        if "Fatal Push" not in cards:
            changes["revolt"] = False
        if st.opp_gy and not st.shaman and SHAMAN not in cards and SHAMAN not in st.gy:
            changes["opp_gy"] = 0
        if st.taken and self.low == ANY_LIFE:
            changes["taken"] = 0
        return replace(st, **changes) if changes else st

    # --- what's in effect --------------------------------------------------------
    def moon(self, st: State) -> str:
        if self.ctx.blood_moon or "Magus of the Moon" in st.opp_creatures or "Blood Moon" in st.opp_creatures:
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

    @staticmethod
    def arrives(before: State, st: State | None):
        """After a mill. Narcomoeba waits in your graveyard while its trigger is on the stack, so their Deathrite Shaman can exile it first."""
        if st is None:
            return LOSE
        if st.devotion > before.devotion and st.opp_drs and st.opp_mana >= 1:
            gone = replace(st, devotion=st.devotion - DEVOTION["Narcomoeba"], opp_drs=st.opp_drs - 1, opp_mana=st.opp_mana - 1)
            return ("and", [("Their Deathrite Shaman exiles Narcomoeba before it comes into play", ("you", gone)), ("", ("you", st))])
        return ("you", st)

    # --- small steps -----------------------------------------------------------------
    def draw(self, st: State, n: int, draw_step: bool = False):
        """Draw n cards; returns the new state, or None if you'd draw from an empty library."""
        if len(st.lib) < n:
            return None
        pings = n - (1 if draw_step else 0) if "Orcish Bowmasters" in st.opp_creatures else 0
        if "Sheoldred, the Apocalypse" in st.opp_creatures:  # 2 life a card. Their clock counts your draw steps after turns you give them
            pings += 2 * (n - (1 if draw_step and st.turn > self.ctx.first_turn else 0))
        st = replace(st, lib=st.lib[n:], hand=_s(st.hand + st.lib[:n]), life=st.life - pings)
        return None if st.life <= 0 else st

    def mill(self, st: State, n: int) -> State:
        milled = st.lib[:n]
        st = replace(st, lib=st.lib[n:])
        if self.exiles_gy(st):
            return st
        for c in milled:
            if c == "Narcomoeba" and "Containment Priest" not in st.opp_creatures:  # comes into play from the graveyard
                st = replace(st, devotion=st.devotion + DEVOTION["Narcomoeba"])
            elif c != "Narcomoeba":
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
        if kind == "shaman":  # it exiles a land from a graveyard: theirs first, since yours can still feed Treasure Cruise
            st = replace(st, shaman="".join(sorted(st.shaman.replace("r", "t", 1))))
            return replace(st, opp_gy=st.opp_gy - 1) if st.opp_gy else replace(st, gy=_remove(st.gy, what))
        mox = list(st.mox)
        mox[mox.index((what, False))] = (what, True)
        return replace(st, mox=_s(mox))

    def pay(self, st: State, cost: tuple, oracle: bool = False) -> list:
        """Every distinct way to pay cost. Returns (state, how, uncounterable, black spent)."""
        cost = tuple(sorted(cost, key=lambda p: p == "*"))
        pkey = (st.lands, st.mox, st.pool, cost, oracle, self.moon(st))
        if "r" in st.shaman:
            pkey += (st.shaman, st.gy, st.opp_gy)
        if pkey in self.pay_memo:
            return [(replace(st, **paid), how, unc, b) for paid, how, unc, b in self.pay_memo[pkey]]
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
            if "r" in st.shaman:
                food = "a land in their graveyard" if st.opp_gy else next((c for c in st.gy if c in LANDS), None)
                sources += [("shaman", food)] if food else []
            for src in sources:
                if src[0] == "pool":
                    colors = src[1]
                elif src[0] == "mox":
                    colors = src[1]
                elif src[0] == "shaman":
                    colors = "BUGRW"
                else:
                    colors = self.land_colors(st, src[1])
                    if LANDS[src[1]]["kind"] == "cavern" and oracle and not self.moon(st):
                        colors = "WUBRG"
                for c in colors:
                    if pip == "*" or c in pip:
                        cav = oracle and src[0] == "land" and LANDS[src[1]]["kind"] == "cavern" and not self.moon(st)  # under a Moon effect it's only a land
                        label = {"land": src[1], "pool": "floating mana", "mox": "Chrome Mox", "shaman": f"{SHAMAN}, exiling {src[1]}"}[src[0]]
                        rec(self.tap(st, src), i + 1, how + [label], unc or cav, black + (c == "B"))
                        break  # one colour per source is enough for this symbol

        rec(st, 0, [], False, 0)
        out = []
        for (s, unc, black), how in found.items():
            out.append((s, _how(how), unc, black))
        self.pay_memo[pkey] = [({"lands": s.lands, "mox": s.mox, "pool": s.pool} | (
            {"shaman": s.shaman, "gy": s.gy, "opp_gy": s.opp_gy} if "r" in st.shaman else {}), how, unc, b) for s, how, unc, b in out]
        return out

    # --- the search ------------------------------------------------------------------
    def soonest(self, st: State) -> int:
        """The first of your turns a win could come on. It only rules out this turn when you clearly can't make
        the mana, counting everything in your hand and library as if you already had it."""
        turn = st.turn
        if st.phase == "pre" and st.pre_kind == "end_step":
            turn += 1
        else:
            cards = st.hand + st.lib
            mana = len(st.pool) + sum(not t for _, t in st.lands) + sum(not t for _, t in st.mox) + st.shaman.count("r") \
                + (st.land_drop or st.phase == "pre") + 2 * cards.count("Dark Ritual") + cards.count("Chrome Mox")
            o, unearth = "Thassa's Oracle", "Unearth" in cards or "Cauldron's Gift" in cards
            sewers = "Undercity Sewers" in cards
            need = min(2 if o in st.hand else 9, 1 if o in st.gy and unearth else 9, (1 if sewers else 2) if o in st.lib else 9)
            # Then the library has to be small enough: a mana gets rid of three cards at most (Thought Scour)
            spare = len(st.lib) - st.devotion - 2 * (cards + st.gy).count(o) - (cards + st.gy).count("Narcomoeba") \
                - sum(LANDS[n]["kind"] == "fetch" for n in [*(c for c in cards if c in LANDS), *(n for n, _ in st.lands)]) \
                - sewers - cards.count("Manamorphose") - (st.phase == "pre") - 3 * (o not in st.hand)
            if mana < need + max(0, -(-spare // 3)):
                turn += 1
        return turn

    def wins(self, node, by: int) -> bool:
        """Can you surely win by this turn, against what the board shows?"""
        kind = node[0]
        if kind == "end":
            return False
        if kind == "or":
            return any(self.wins(c, by) for _, c in node[1])
        if kind == "and":
            return all(self.wins(c, by) for _, c in node[1])
        st = node[1]
        if st.won or st.life + st.taken <= self.low:
            return st.life + st.taken > self.low and st.turn <= by
        key = self.norm(st)
        yes, no = self.turns.get(key, (99, -1))  # it surely wins by turn `yes`, and surely can't by turn `no`
        if by >= yes or by <= no:
            return by >= yes
        if self.soonest(st) > by or by <= self.free.get(replace(key, taken=0) if key.taken else key, (99, -1))[1]:
            self.turns[key] = (yes, by)
            return False
        self.nodes += 1
        if self.nodes > self.limit:
            if not self.rushed:
                raise TooBig()
            self.gave_up = True  # not worked out: treat it as a no, but don't remember it as one
            return False
        self.turns[key] = (yes, by)  # guards against loops
        try:
            won = not self.drained(st) and any(self.wins(c, by) for _, c in self.moves(st))
        except TooBig:
            self.turns[key] = (yes, no)  # it isn't worked out, so don't let anything else rely on it
            raise
        if won:
            self.turns[key] = (by, no)
        return won

    @staticmethod
    def drained(st: State) -> bool:
        """Can they finish you off with Deathrite Shaman right now? It exiles an instant or sorcery for 2 damage, and Doomsday is always there."""
        return st.life <= 2 * min(st.opp_drs, st.opp_mana)

    def plain(self, node, floor: float = 0.0, last: int | None = None) -> float:
        """score() for a position with no unseen cards: the chance that goes with the first turn you can win on.
        Asking about one turn at a time is quick, because the first line that makes it is enough."""
        self.gave_up = False
        for by in range(self.ctx.first_turn, (self.ctx.max_turn if last is None else last) + 1):
            if self.ctx.keeps[by] <= floor:
                break
            if self.wins(node, by):
                return self.ctx.keeps[by]
        if self.gave_up:  # out of time, with no win it already knows of
            raise TooBig()
        return 0.0

    def value(self, node) -> bool:
        """Does it surely win in time, against what the board shows?"""
        return self.plain(node, last=self.ctx.last) > 0

    def score(self, node, floor: float = 0.0) -> float:
        """Your chance of winning from here with the best line, 0 to 1. 0 means no line surely beats what's shown.

        Without `live` threats it only counts the turns you give them. With them, it's also the chance they
        don't have a card that beats the line. It may stop early once the answer can't be above `floor`."""
        kind = node[0]
        if kind == "end":
            return 0.0
        if kind == "you":
            st = node[1]
            if st.won:
                return self.ctx.keeps[st.turn] if st.life + st.taken > self.low else 0.0
            if not st.live:
                return self.plain(node, floor)
            key = (self.goal, self.norm(st))
            if key in self.memo:
                return self.memo[key]
            self.nodes += 1
            if self.nodes > self.limit:
                raise TooBig()
            self.memo[key] = 0.0  # guards against loops
            best = 0.0
            try:
                top = self.most(node)
                if top > 0:
                    for _, child in self.moves(st):
                        if self.most(child) <= max(best, self.goal - 1e-9):
                            continue
                        best = max(best, self.score(child, best))
                        if best >= top:
                            break
            except TooBig:
                del self.memo[key]  # it isn't worked out, so don't let anything else rely on it
                raise
            self.memo[key] = best
            return best
        if kind == "or":
            best = 0.0
            for _, child in node[1]:
                if self.goal and self.most(child) < self.goal - 1e-9:
                    continue
                best = max(best, self.score(child, max(best, floor)))
            return best
        if kind == "maybe":
            return self.maybe(node)[0]
        worst = None  # "and": the opponent's choice, or every shuffle order
        for _, child in node[1]:
            v = self.score(child, floor)
            worst = v if worst is None else min(worst, v)
            if worst <= floor:
                break
        return 1.0 if worst is None else worst

    def most(self, node) -> float:
        """The most score(node) could be: the chance if they had nothing the board doesn't show, which is much
        quicker to work out and mostly known already."""
        if node[0] == "you":
            st = node[1]
            return self.plain(("you", replace(st, live=()) if st.live else st))
        if node[0] == "maybe":
            return self.plain(node[2](()))
        if node[0] == "end":
            return 0.0
        return max((self.most(c) for _, c in node[1]), default=0.0) if node[0] == "or" else min((self.most(c) for _, c in node[1]), default=1.0)

    # --- the best line against everything they might have -----------------------------------
    # score() with every unseen card at once can take minutes on a board with tutors and mana to spare. Few of
    # those cards matter to any one line, so best_line() starts with the line that ignores them all, sees which
    # ones beat it, and searches again with just those in mind. Once nothing else beats the line, no line is better.
    def strip(self, node):
        """The same position if the only unseen cards were the ones in self.keep."""
        kind = node[0]
        if kind == "you":
            return ("you", replace(node[1], live=tuple(t for t in node[1].live if t in self.keep))) if node[1].live else node
        if kind == "maybe":
            live = tuple(t for t in node[3] if t in self.keep)
            asks = [a for a in node[1] if a[0] in self.keep]
            return ("maybe", asks, node[2], live) if asks else node[2](live)
        return node if kind == "end" else (kind, [(label, self.strip(c)) for label, c in node[1]], *node[2:])

    def known(self, node, floor: float = 0.0, plain: bool = False) -> float:
        """score(), or 0 once best_line() is out of time and this isn't worked out yet."""
        try:
            return self.plain(node, floor) if plain or not self.keep else self.score(node, floor)
        except TooBig:
            if self.rushed:
                return 0.0
            raise

    def calm(self, node) -> float:
        """most(), or as much of it as is known once best_line() is out of time."""
        return self.known(self.strip(node)) if self.rushed else self.most(node)  # self.keep is empty by then

    @classmethod
    def live(cls, node) -> bool:
        """Are there still unseen cards to worry about here?"""
        return bool(node[1].live) if node[0] == "you" else node[0] == "maybe" or node[0] != "end" and any(cls.live(c) for _, c in node[1])

    @staticmethod
    def taste(label: str) -> tuple:
        """Sorts moves that are equally good, so the line reads the way you'd play it. Crack a fetchland last: it
        shuffles, so there's no reason to do it before you need it. Keep your life. Play your land, then cast Oracle as
        soon as it wins, with Cavern of Souls if you can, and not after cantrips that don't change anything. Only aim
        Thought Scour at them if nothing else will do."""
        label = label.removeprefix("On their turn: ")
        oracle = label.startswith("Cast Thassa's Oracle")
        rank = 0 if label.startswith("Play ") else 2 - ("Cavern of Souls" in label) if oracle else 3
        return label.startswith(AT_THEM), label.startswith("Crack "), "paying 2 life" in label, rank

    def choose(self, node) -> tuple | None:
        """Your best move or choice with self.keep in mind, as (label, node), or None if they all lose."""
        target = self.known(self.strip(node))
        options = sorted(self.moves(node[1]) if node[0] == "you" else node[1], key=lambda m: self.taste(m[0]))
        for label, child in options if target > 0 else ():
            if self.goal and self.live(child) and self.calm(child) < self.goal - 1e-9:
                continue
            if self.known(self.strip(child), target - 1e-9) >= target - 1e-12:
                return label, child
        return None

    def follow(self, node) -> float:
        """How the line that's best against self.keep does against everything they might have."""
        kind = node[0]
        if kind == "end":
            return 0.0
        if kind == "and":
            return min((self.follow(c) for _, c in node[1]), default=1.0)
        if kind == "maybe":
            return self.maybe(node, self.follow)[0]
        if kind == "you" and (node[1].won or not node[1].live):
            return self.known(node)
        key = (self.goal, self.keep, self.norm(node[1])) if kind == "you" else None
        if key in self.followed:
            return self.followed[key]
        step = self.choose(node)
        value = self.follow(step[1]) if step else 0.0
        if key:
            self.followed[key] = value
        return value

    def best_line(self, st: State) -> tuple:
        """(your chance, steps, states, hits) for the best line from here. If it runs out of time, the chance is one
        you really have, but a better line might exist: self.bound is the most any line could reach.

        The search doesn't count the life a line costs, or the cards it puts in their graveyard, until it has one. So if
        the best line aims Thought Scour at them, it looks again for one that wins as fast and doesn't. And while the
        best line costs life, it looks again for one that wins as fast and pays less."""
        self.thrift, found = None, self.one_line(st)
        late = self.rushed or self.bound > found[0]  # it ran out of time

        def better(low: int, shun: bool) -> bool:
            """Look again within these limits, and keep what that finds if it's better."""
            nonlocal found, late
            c = self.tight.get((low, shun))
            if c is None or len(c.memo) + len(c.turns) + len(c.followed) > 100_000:
                c = self.tight[low, shun] = Checker(self.ctx)
            c.low, c.shun, c.limit, c.free = low, shun, self.limit, self.turns
            try:
                other = c.one_line(st, found[2][-1][1].turn)
                late = c.rushed or c.bound > other[0]
            except TooBig:
                late = True
                return False
            if other[0] <= found[0] + 1e-9:
                return False
            found, self.thrift = other, c
            return True

        shun = bool(found[0] and not late and any(s.startswith(AT_THEM) for s in found[1])) and better(ANY_LIFE, True)
        while found[0] and not late:
            factor, paid = life_cost(self.ctx, found[2])
            if paid <= 0 or factor >= 1 or not better(st.life - paid, shun):
                break
        if not late:
            self.bound = found[0]
        return found

    def one_line(self, st: State, turn: int | None = None) -> tuple:
        """best_line() for the life it may spend. turn: only a win on this turn will do."""
        root, best = ("you", st), None
        self.keep, self.rushed, self.bound = (), False, 1.0
        self.hunch = None
        limit, self.limit, self.nodes = self.limit, max(self.limit, NODE_LIMIT), 0
        try:  # first make sure it wins at all: this part always has to finish
            # The line has to win as fast as the pile can (Liam): it never gives them a turn just to play safer
            if turn is None:
                self.goal = self.plain(self.strip(root), last=self.ctx.last)
            else:
                self.goal = self.ctx.keeps[turn] if self.wins(self.strip(root), turn) else 0.0
            if self.goal <= 0:
                return 0.0, [], [], []
            if self.patient:
                self.goal = 0.0
        finally:
            self.limit, self.nodes = limit, 0
        while True:
            try:
                chance, most = self.follow(root), self.known(self.strip(root))
                steps, states, hits = [], [], []
                self.line(root, steps, states, hits)
                raw, chance = chance, chance * line_worth(self.ctx, steps, states)
            except TooBig:
                if best:
                    return best
                self.rushed = True  # out of time: count anything it hasn't worked out as a loss
                self.assume = 0.5   # (and keep a guess of where it would have ended up, for the solver)
                self.followed.clear()
                self.hunch = self.follow(root)
                self.assume = 0.0
                self.followed.clear()
                continue
            self.bound = min(self.bound, most) if not self.rushed else self.bound
            if not best or chance > best[0]:
                best = (chance, steps, states, hits)
            new = {h[0]: h[1] * (1 - h[3]) for h in hits if h[0] not in self.keep}
            if not self.rushed and (raw >= most - CLOSE or not new):
                self.bound = best[0]  # nothing beats this line
            if self.rushed or self.bound == best[0]:
                return best
            self.keep = tuple(sorted(self.keep + tuple(sorted(new, key=new.get, reverse=True)[:2])))

    def beats(self, st: State, floor: float, watch: tuple) -> bool:
        """Could any line from here do better than `floor`? A quick no, for searching: it only counts the few unseen
        cards in `watch`, so what it finds is more than any line really gets. Out of time counts as a yes."""
        root = ("you", st)
        self.keep, self.rushed = (), False
        limit, self.limit, self.nodes = self.limit, max(self.limit, NODE_LIMIT), 0
        try:
            self.goal = self.plain(self.strip(root), last=self.ctx.last)
        finally:
            self.limit, self.nodes = limit, 0
        floor /= self.ctx.odds.most_gain if self.ctx.odds else 1.0
        if self.goal <= floor:
            return False
        self.keep = tuple(t for t in st.live if t in watch)
        try:
            return self.known(self.strip(root), floor) > floor
        except TooBig:
            return True

    # --- cards they might have -------------------------------------------------------
    def perhaps(self, st: State, uses: list, build):
        """A point where they could use a card the board doesn't show. `uses` lists (threat, what they'd do,
        what happens then); build(live) is the position if they don't, with the threats still to worry about."""
        asks = []
        turns = max(0, turns_given(st, self.ctx.first_turn))
        for threat, label, used, *second in uses:
            p = self.ctx.odds.chance(threat, turns, st.opp_mana)
            if p > 0:
                # A counterspell can be followed by another one: the same position again if they're holding that too
                more = (second[0], *self.ctx.odds.again(threat, turns + 1, max(st.opp_mana, self.ctx.opp_lands))) if second and second[0] else None
                asks.append((threat, p, label, used, more))
        asks.sort(key=lambda a: -a[1])  # if time runs out, the likeliest have been worked out
        return ("maybe", asks, build, st.live) if asks else build(st.live)

    def recover(self, used, more) -> float:
        """Your chance once they've used an unseen card. After a counterspell they may have a second: you can take a line
        that beats a hard one, or one that beats Daze (by paying the mana, say), or the fastest and hope for neither."""
        fast = self.plain(used)
        if fast <= 0 or more is None:
            return fast
        held, hard, daze = more
        if hard <= 0 and daze <= 0:
            return fast
        best = fast * (1 - hard) * (1 - daze)
        if daze > 0:
            best = max(best, self.plain(held("Daze"), best / (1 - hard) if hard < 1 else 1.0) * (1 - hard))
        if hard > 0:
            best = max(best, self.plain(held("Force of Will"), best))
        return best

    def maybe(self, node, rate=None):
        """(your chance, the threats that cost you here, the position to go on from) for a "maybe" position.

        If you'd still win just as fast, the threat costs nothing and stays on the lookout. If it beats you, or
        slows you down, the line loses the chance they have it. You don't learn which it is: the line you follow
        is the one for when they don't use it, so it has to work out against every card at once."""
        _, asks, build, live = node
        rate = rate or self.score
        calm = self.known(build(()), plain=True)  # if they had nothing unseen
        if calm <= 0:
            return 0.0, [], build(live)
        cost, hits, slowed = 1.0, [], []
        for threat, p, label, used, more in asks:
            try:
                kept = min(1.0, self.recover(used, more) / calm)  # how much of your chance is left when they use it
            except TooBig:
                if not self.rushed:
                    raise
                kept = self.assume
            if kept <= 0:
                cost *= 1 - p
                hits.append((threat, p, label, 0.0))
                live = tuple(t for t in live if t != threat)
            elif kept < 0.999:
                slowed.append((threat, p, label, kept))
        onward = build(live)
        value = rate(onward)
        if len(self.ctx.odds.names) <= CAREFUL:
            left, factor = live, 1.0
            for hit in sorted(slowed, key=lambda h: h[1] * (h[3] - 1)):  # they can also hold it for a better moment: whichever is worse for you
                threat, p, _, kept = hit
                fewer = tuple(t for t in left if t != threat)
                after = build(fewer)
                v = rate(after) * factor * (1 - p + p * kept)
                if v < value:
                    value, onward, left, factor = v, after, fewer, factor * (1 - p + p * kept)
                    hits.append(hit)
        elif slowed:  # too many to try each: all of them now, or all of them later
            now = {h[0] for h in slowed}
            after = build(tuple(t for t in live if t not in now))
            v = rate(after)
            for _, p, _, kept in slowed:
                v *= 1 - p + p * kept
            if v < value:
                value, onward = v, after
                hits += slowed
        return cost * value, hits, onward

    def line(self, node, out: list, states: list, hits: list | None = None, brief: bool = False) -> None:
        """Follow the best line, writing each step. Where the opponent has a choice, it shows them using
        their card at the first chance (every choice was checked). Unseen cards that would beat the line go
        in `hits`, as (threat, chance, what they'd do, how much of your chance is left, step).
        With `brief`, it's the tidiest of the best lines: see shortest()."""
        wary = node
        while True:
            kind = node[0]
            if kind == "end":
                return
            if kind == "you":
                states.append((len(out), node[1]))
                if node[1].won:
                    return
            if kind in ("you", "or"):
                step = self.shortest(node, wary)[1] if brief else self.choose(node)
                if step is None:
                    return
                if step[0]:
                    out.append(step[0])
                node, wary = step[1], step[-1]
            elif kind == "maybe":
                _, here, node = self.maybe(node, self.follow)
                if hits is not None:
                    hits.extend((*h, len(out)) for h in here)
            else:
                i = self.reply(node)
                if len(node) > 2 and node[2] == "shuffle":
                    out.append("Shuffle your library. This works in every order; one of the worst is shown.")
                elif node[1][i][0]:
                    out.append(node[1][i][0])
                node, wary = node[1][i][1], self.settle(wary)[1][i][1] if brief else None

    def reply(self, node) -> int:
        """The opponent's best answer (or the worst shuffle), by number. Among equals, their card first."""
        each = [self.follow(c) for _, c in node[1]]
        return each.index(min(each))

    @staticmethod
    def settle(node):
        """Past the points where they could have used an unseen card but didn't, still on the lookout for all of them."""
        while node[0] == "maybe":
            node = node[2](node[3])
        return node

    # --- the line to show ------------------------------------------------------------
    # Lots of lines score the same, and choose() just takes one of them. It might cast a tutor and never use the card.
    def tidy(self, st: State, found: tuple) -> tuple:
        """The line to show for what best_line() found: just as good, with no steps that do nothing. If that takes too
        long to work out, it's the line it already had."""
        chance, _, states, _ = found
        if self.thrift:
            c, self.thrift = self.thrift, None
            return c.tidy(st, found)
        if self.rushed or not chance:
            return found
        self.enough_life = states[-1][1].life
        limit, keep = self.limit, self.keep
        try:
            for self.keep in (st.live, keep):  # with every unseen card in mind if there's time, else the ones that mattered
                self.brief, self.limit, self.nodes = {}, TIDY_LIMIT, 0
                steps, states, hits = [], [], []
                try:
                    self.line(("you", st), steps, states, hits, brief=True)
                    if states[-1][1].won and abs(self.follow(("you", st)) * line_worth(self.ctx, steps, states) - chance) < 1e-9:
                        return chance, steps, states, hits
                except TooBig:
                    pass
        finally:
            self.limit, self.keep = limit, keep
        return found

    def shortest(self, node, wary) -> tuple:
        """((life lost, steps), your move as (label, position, wary position)) for the tidiest of the best lines from here.

        Once the score has paid for an unseen card, the search stops thinking about it. You can't: they might still have
        it. `wary` is the same position with every unseen card still to worry about, and splits moves that are level."""
        kind = node[0]
        if kind == "end":
            return NEVER, None
        if kind == "maybe":
            return self.shortest(self.maybe(node, self.follow)[2], wary)
        wary = self.settle(wary)
        if kind == "and":
            i = self.reply(node)
            (life, n), _ = self.shortest(node[1][i][1], wary[1][i][1])
            return (life, n), None
        key = None
        if kind == "you":
            if node[1].won:
                return (max(0, self.enough_life - node[1].life), 0), None
            key = (node[1], wary[1])
            if key in self.brief:
                return self.brief[key]
            self.nodes += 1
            if self.nodes > self.limit:
                raise TooBig()
            self.brief[key] = NEVER, None  # guards against loops
        moves, shadow = (self.moves(node[1]), self.moves(wary[1])) if kind == "you" else (node[1], wary[1])
        target, onward = self.known(self.strip(node)), self.follow(node)
        level = []
        for (label, child), (_, dark) in zip(moves, shadow) if target > 0 else ():
            if self.goal and self.live(child) and self.calm(child) < self.goal - 1e-9:
                continue
            if self.known(self.strip(child), target - 1e-9) >= target - 1e-12 and self.follow(child) >= onward - 1e-12:
                level.append((self.follow(dark), label, child, dark))
        best = NEVER, None
        safest = max((x[0] for x in level), default=0.0)
        for safe, label, child, dark in sorted(level, key=lambda x: self.taste(x[1])):
            if safe >= safest - 1e-9:
                (life, n), _ = self.shortest(child, dark)
                n += DETOUR if label.startswith(AT_THEM) else bool(label)
                if (life, n) < best[0]:
                    best = (life, n), (label, child, dark)
        if key:
            self.brief[key] = best
        return best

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
            if card == SHAMAN and st.turn >= self.ctx.max_turn:  # it can't tap for mana until your next turn
                continue
            if self.ctx.max_spells is not None and st.spells >= self.ctx.max_spells:
                continue
            out.extend(self.casts(st, card))
        if "Unearth" in st.hand:
            for s, how, _, _ in self.pay(st, ("*", "*")):
                s = replace(s, hand=_remove(s.hand, "Unearth"))
                s = self.to_gy(s, ["Unearth"])
                d = self.draw(s, 1)
                out.append((f"Cycle Unearth ({how}) and draw {_top(s)}", ("you", d) if d else LOSE))
        if st.phase == "pre" and st.pre_kind == "end_step":  # after you pass: say these happen on their turn
            out = [(f"On their turn: {label}" if label else label, node) for label, node in out]
        if st.phase == "pre" and (st.pre_kind != "end_step" or st.turn + 1 <= self.ctx.max_turn):
            out.append(self.strip_then_advance(st))
        if main and st.turn + 1 <= self.ctx.max_turn:
            passed = replace(st, phase="pre", pre_kind="end_step", pool="", land_drop=False, storm=0, veil=False,
                             opp_cast=False, opp_mana=max(1, self.ctx.opp_lands),  # with none yet, they play one
                             # They untap, and none of them is summoning sick any more. One from their hand comes down on their first turn, so it's ready on the next
                             opp_drs=min(3, st.opp_creatures.count(SHAMAN) + (self.ctx.shaman_coming and turns_given(st, self.ctx.first_turn) >= 1)),
                             opp_strip=st.opp_strip or st.opp_strip_hand, opp_strip_hand=False)
            out.append(("Pass the turn", self.their_turn(passed)))
        return out

    def their_turn(self, st: State):
        """Their turn. Ragavan (in play, or dashed from hand) attacks if you have no creature to block it:
        connecting deals 2 and exiles the top card of your library. They might also play something unseen."""
        def attacks(s):
            if not s.opp_ragavan or s.devotion > 0:
                return ("you", s)
            hit = replace(s, life=s.life - 2, taken=s.taken + 2, lib=s.lib[1:])
            top = f"exile {s.lib[0]} from the top of your library" if s.lib else "find your library empty"
            node = ("you", hit) if hit.life > 0 else LOSE
            if s.shaman.strip("t"):  # an untapped Shaman can block, and trades with it
                blocked = replace(s, shaman=s.shaman.replace("s" if "s" in s.shaman else "r", "", 1), opp_ragavan=False)
                return ("and", [("Ragavan attacks", ("or", [("Block it with Deathrite Shaman: both die", ("you", blocked)),
                                                          (f"Don't block: you take 2 and they {top}", node)])), ("", ("you", s))])
            return ("and", [(f"Ragavan attacks: you take 2 and they {top}", node), ("", ("you", s))])

        lands = self.ctx.opp_lands + turns_given(st, self.ctx.first_turn)

        def played(s, t, cost, name="") -> tuple:
            """What they do and what happens, or () if it does nothing here. name: the card, if you know which one it is."""
            def unless(node, spent=cost, spell=name or t):  # you can counter it: with Daze only if they're out of mana
                return self.or_counter(replace(s, opp_mana=max(0, lands - spent)), spell, attacks, node)

            def in_play(card, spent=cost):
                return unless(attacks(replace(s, opp_creatures=_s(s.opp_creatures + (card,)), opp_mana=max(0, lands - spent))), spent)
            if t == "Strip Mine":
                return "They play Strip Mine", attacks(replace(s, opp_strip=True))
            if t == "Ragavan":
                return "They dash Ragavan", unless(attacks(replace(s, opp_ragavan=True)))
            if t == "Graveyard artifact":
                return f"They play {name or CRYPT}", unless(attacks(replace(s, opp_crypt=True)))
            if t == "Discard":
                takes = [(f"They take {c}", attacks(self.to_gy(replace(s, hand=_remove(s.hand, c)), [c]))) for c in sorted(set(s.hand)) if c not in LANDS]
                return (f"They make you discard{f' with {name}' if name else ''}", unless(("and", takes), spell=name or "discard spell")) if takes else ()
            if t == "Reanimate":
                takes = [(f"They Reanimate your {c}", attacks(replace(s, gy=_remove(s.gy, c)))) for c in sorted(set(s.gy)) if kind_of(c) == "creature"]
                return (takes[0][0] if len(takes) == 1 else "They Reanimate a creature from your graveyard", unless(("and", takes))) if takes else ()
            if t == "Chalice of the Void":
                return "They play Chalice of the Void", ("and", [("", in_play(f"Chalice of the Void on {n}", 2 * n)) for n in (1, 2) if 2 * n <= lands + 1])
            return f"They play {name or t}", in_play(t)

        def known(s):
            """The card you know about, if it's one they'd play now."""
            t = s.opp_held
            cost = self.price(s)
            if not t or cost > lands or (t not in odds.PLAYED and t != "Orcish Bowmasters"):
                return attacks(s)
            if t == "Orcish Bowmasters":
                b = self.bowmasters(replace(s, opp_mana=lands))
                use = ("They play Orcish Bowmasters", attacks(b) if b.life > 0 else LOSE)
            else:
                use = played(replace(s, opp_held=None), t, cost, self.ctx.held_name)
            return ("and", [use, ("", attacks(s))]) if use else attacks(s)

        if not st.live:
            return known(st)
        bare, uses = replace(st, live=()), []
        for t in st.live:
            if t in odds.PLAYED:
                use = played(bare, t, self.ctx.odds.cost(t) if t == "Discard" else TURN_COST.get(t, 2))
                if use:
                    uses.append((t, *use))
        return self.perhaps(st, uses, lambda live: known(replace(st, live=live)))

    def strip_then_advance(self, st: State):
        """Moving on to your draw step (from your upkeep or their end step). Before you untap or draw,
        Strip Mine can destroy one of your lands; tapping it in response gives mana that empties first.
        A removal spell on Deathrite Shaman works the same way. (In your main phase it's too late: you can tap
        the Shaman before they get to act.)"""
        def go(s):
            node = self.advance(s)[1]
            if not s.opp_strip or not s.lands:
                return node
            kids = []
            for name in sorted({n for n, _ in s.lands}):
                gone = replace(s, lands=_remove(s.lands, next(x for x in s.lands if x[0] == name)), opp_strip=False, opp_gy=s.opp_gy + 1)
                kids.append((f"They destroy your {name} with Strip Mine", self.advance(self.to_gy(gone, [name]))[1]))
            return ("and", kids + [("", node)])

        copies = st.storm if st.pre_kind == "upkeep" else 0  # Brain Freeze's, if they cast it in your upkeep

        def build(live):
            s = replace(st, live=live)
            if s.opp_held == "Brain Freeze" and s.opp_mana >= 2 and s.lib:
                return ("and", [("They cast Brain Freeze in your upkeep, before you draw", self.frozen(s, copies, go)), ("", go(s))])
            if s.opp_held in odds.REMOVAL and s.shaman and s.opp_mana >= self.price(s):
                shot = replace(s, opp_held=None, opp_mana=s.opp_mana - self.price(s), shaman=s.shaman[1:])
                return ("and", [(f"They use {self.ctx.held_name} on your Deathrite Shaman", go(shot)), ("", go(s))])
            return go(s)

        label, bare, uses = self.advance(st)[0], replace(st, live=()), []
        if st.shaman:
            uses += [(t, "A removal spell on your Deathrite Shaman", go(replace(bare, shaman=st.shaman[1:]))) for t in odds.REMOVAL if t in st.live]
        if "Brain Freeze" in st.live and st.opp_mana >= 2 and st.lib:
            uses.append(("Brain Freeze", "Brain Freeze in your upkeep, before you draw", self.frozen(bare, copies, go, real=False)))
        return (label, self.perhaps(st, uses, build) if uses else build(st.live))

    def enter_land(self, st: State, name: str, verb: str) -> list:
        info = LANDS[name]
        if self.moon(st) and info["kind"] != "basic":
            return [(f"{verb}", ("you", self.add_land(st, name, False)))]
        k = info["kind"]
        if k == "shock":
            res = [(f"{verb} tapped", ("you", self.add_land(st, name, True)))]
            if st.life > 2:  # first, because it wins sooner. choose() prefers the other one among equals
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
        return ("or", [(f"Surveil {top} to the graveyard", self.arrives(st, self.mill(st, 1))),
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
                         shaman="r" * len(st.shaman), storm=0, veil=False, opp_cast=False, revolt=False, turn=st.turn + 1)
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
        if card == "Thassa's Oracle":  # the card they'd name
            cost = cost + ("*",) * (3 * ("Disruptor Flute" in st.opp_creatures) + 2 * ("Anointed Peacekeeper" in st.opp_creatures))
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
        mv = mana_value(card)
        if not safe and (mv in self.ctx.chalice or f"Chalice of the Void on {mv}" in st.opp_creatures):
            return ("and", [(f"Chalice of the Void counters {card}", self.countered(st, card))])
        resolve = lambda s: self.resolve(s, card, black, target)
        # With no cards left in your library, Oracle wins, so they don't do it then. Veil of Summer stops them targeting you
        freezes = lambda s: card != "Thassa's Oracle" and not s.veil and s.opp_mana >= 2 and bool(s.lib)

        def build(live):
            s = replace(st, live=live)
            options = []
            held = s.opp_held
            if held and not safe and self.can_counter_spell(s, held, card):
                options.append((f"They cast {held} on {card}", self.opp_counter(s, held, card, resolve)))
            if held == "Brain Freeze" and freezes(s):
                options.append((f"They cast Brain Freeze with {card} on the stack", self.frozen(s, s.storm, resolve)))
            if held == "Orcish Bowmasters" and card in DRAWS and s.opp_mana >= self.price(s):
                b = self.bowmasters(s)
                options.append((f"They flash in Orcish Bowmasters with {card} on the stack", resolve(b) if b.life > 0 else LOSE))
            if target:
                options.extend(self.gy_hate(s, target, card, resolve))
            if not options:
                return resolve(s)
            options.append(("", resolve(s)))
            return ("and", options)

        if not st.live:
            return build(())
        bare, uses = replace(st, live=()), []
        for t in st.live:
            if t in COUNTERS and not safe and self.can_counter_spell(bare, t, card):
                uses.append((t, f"{t} on {card}", self.opp_counter(bare, t, card, resolve, real=False),
                             None if bare.opp_held else lambda held, t=t: self.opp_counter(replace(bare, opp_held=held), t, card, resolve, real=False)))
            elif target and t in ("Faerie Macabre", "Surgical Extraction"):
                uses.append((t, f"{t} on {target} in your graveyard", self.gy_card(bare, t, target, card, resolve, real=False)[1]))
            elif t == "Brain Freeze" and freezes(bare):
                uses.append((t, f"Brain Freeze with {card} on the stack", self.frozen(bare, bare.storm, resolve, real=False)))
        return self.perhaps(st, uses, build)

    def frozen(self, st: State, copies: int, then, real: bool = True):
        """They cast Brain Freeze on you: three cards, and three more for each spell cast before it this turn. Your
        counterspell stops the first three. then(state) is what was happening."""
        s = self.opp_spent(st, "Brain Freeze", real)
        out = [(label, then(self.mill(s2, 3 * copies))) for label, s2 in self.answers(s, "Brain Freeze")]
        return ("or", out + [("", then(self.mill(s, 3 * copies + 3)))])

    def can_exile(self, st: State) -> bool:
        """Do they have another card to exile, to cast Force of Will, Force of Negation or Endurance for free? Not when it's
        their only card, until they've drawn one. With two or more, the check takes it that one of the others is the right color."""
        n = self.ctx.opp_hand
        return n is None or n + turns_given(st, self.ctx.first_turn) >= 2

    def price(self, st: State) -> int:
        """What the card you know about would cost them now."""
        return self.ctx.held_cost if self.can_exile(st) else self.ctx.held_hard

    def bowmasters(self, st: State) -> State:
        """The Orcish Bowmasters you know about comes in. It kills Narcomoeba if you have one, or hits you for 1."""
        s = replace(st, opp_held=None, opp_mana=max(0, st.opp_mana - self.price(st)), opp_creatures=_s(st.opp_creatures + ("Orcish Bowmasters",)))
        return replace(s, devotion=s.devotion - 1) if s.devotion % 2 else replace(s, life=s.life - 1)

    def can_counter_spell(self, st: State, held: str, card: str) -> bool:
        k = kind_of(card)
        if held == "Daze":
            return True
        if held == "Force of Will":
            return st.opp_mana >= 5 or self.can_exile(st)
        if held == "Force of Negation":
            return k != "creature" and (st.opp_mana >= 3 or (st.pre_kind != "end_step" and self.can_exile(st)))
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

    def opp_spent(self, st: State, held: str, real: bool = True) -> State:
        """They've used this card. If it wasn't the one the board shows (real=False), they still have that one."""
        cost = {"Spell Pierce": 1, "Flusterstorm": 1, "Stern Scolding": 1, "Stifle": 1, "Consign to Memory": 1, "Brain Freeze": 2,
                "Force of Will": 0 if self.can_exile(st) else 5, "Endurance": 0 if self.can_exile(st) else 3,
                "Force of Negation": 0 if st.pre_kind != "end_step" and self.can_exile(st) else 3}.get(held, 0)
        cast_bb = held not in ("Endurance", "Faerie Macabre")
        return replace(st, opp_held=None if real else st.opp_held, opp_mana=st.opp_mana - cost, opp_cast=st.opp_cast or cast_bb)

    def opp_counter(self, st: State, held: str, card: str, resolve, real: bool = True):
        """They counter your spell. You can pay their tax, counter back, or let it go."""
        s = self.opp_spent(st, held, real)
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
        """Your counterspells against their spell: Force of Will always, Daze if they can't pay for it."""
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

    def or_counter(self, st: State, their: str, stopped, node):
        """They cast this. You counter it, if you can and it helps (stopped(state) is how that goes on), or it happens (node)."""
        answers = self.answers(st, their)
        return ("or", [(label, stopped(s)) for label, s in answers] + [("", node)]) if answers else node

    def gy_card(self, st: State, held: str, target: str, card: str, resolve, real: bool = True) -> tuple:
        """They use Faerie Macabre or Surgical Extraction on the card your spell needs."""
        s = self.opp_spent(st, held, real)
        if held == "Faerie Macabre":
            two = s.gy.count(target) > 1  # it exiles up to two cards, and a second copy is what you'd fall back on
            gone = replace(s, gy=_remove_many(s.gy, [target] * (1 + two)))
            return (f"They discard Faerie Macabre to exile {'two copies of ' if two else ''}{target} from your graveyard", ("you", self.to_gy(gone, [card])))
        fizz = replace(s, gy=tuple(c for c in s.gy if c != target), hand=tuple(c for c in s.hand if c != target),
                       lib=tuple(c for c in s.lib if c != target))
        opts = [(f"Counter their Surgical Extraction with {lbl.split(' with ')[1]}", resolve(s2))
                for lbl, s2 in self.answers(s, "Surgical Extraction")]
        opts.append(("", ("you", self.to_gy(fizz, [card]))))
        return (f"They cast Surgical Extraction on {target}, exiling every copy from your graveyard, hand and library", ("or", opts))

    def gy_hate(self, st: State, target: str, card: str, resolve) -> list:
        """Ways the opponent can exile the card your spell needs from your graveyard, with what the board shows."""
        out = []

        def gone(s):
            s = replace(s, gy=_remove(s.gy, target))
            return ("you", self.to_gy(s, [card]))

        if st.opp_held in ("Faerie Macabre", "Surgical Extraction"):
            out.append(self.gy_card(st, st.opp_held, target, card, resolve))
        if st.opp_crypt:
            out.append(("They sacrifice Tormod's Crypt to exile your graveyard",
                        ("you", self.to_gy(replace(st, gy=(), opp_crypt=False), [card]))))
        if st.opp_drs and st.opp_mana >= 1:
            out.append((f"Their Deathrite Shaman exiles {target}", gone(replace(st, opp_drs=st.opp_drs - 1, opp_mana=st.opp_mana - 1))))
        if st.opp_once:
            out.append((f"They exile {target} from your graveyard (the twist)", gone(replace(st, opp_once=False))))
        return out

    def oracle_window(self, st: State, what: str, resolve):
        """Thassa's Oracle's trigger goes on the stack: the one place Stifle or Consign to Memory is tried.
        Each Oracle trigger gets its own window, so a second Oracle can still win after the first is stifled."""
        def stifled(s0, held, real):
            s = self.opp_spent(s0, held, real)
            opts = [(lbl, resolve(s2)) for lbl, s2 in self.answers(s, held)]
            opts.append(("", ("you", s)))
            return ("or", opts)

        def build(live):
            s, held = replace(st, live=live), st.opp_held
            if held in ("Stifle", "Consign to Memory") and s.opp_mana >= 1:
                return ("and", [(f"They cast {held} on {what}", stifled(s, held, True)), ("", resolve(s))])
            return resolve(s)

        if not st.live:
            return build(())
        bare = replace(st, live=())
        uses = [(t, f"{t} on {what}", stifled(bare, t, False))
                for t in st.live if t in ("Stifle", "Consign to Memory") and st.opp_mana >= 1]
        return self.perhaps(st, uses, build)

    # --- what each spell does ------------------------------------------------------------
    def resolve(self, st: State, card: str, black: int, target: str | None):
        if SPELLS[card][0] in ("instant", "sorcery"):
            st = self.to_gy(st, [card])
        you = lambda s: ("you", s) if s else LOSE

        if card == "Thassa's Oracle" or card == "Narcomoeba":
            st = replace(st, devotion=st.devotion + DEVOTION[card])
            return self.oracle_trigger(st) if card == "Thassa's Oracle" else you(st)
        if card == SHAMAN:
            return you(self.enters(st, card))
        if card == "Dark Ritual":
            return you(replace(st, pool=st.pool + "BBB"))
        if card == "Manamorphose":
            d = self.draw(st, 1)
            if d is None:
                return LOSE
            return ("or", [(f"Make {a}{b} and draw {_top(st)}", you(replace(d, pool=d.pool + a + b)))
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
            return ("or", [(f"Put {top} in the graveyard, then draw {_top(st, 1)}", self.arrives(st, milled)), (f"Keep {top} on top and draw it", you(kept))])
        if card == "Thought Scour":
            return ("or", [(f"Mill {_list(st.lib[:2])}, then draw {_top(st, 2)}", self.arrives(st, self.draw(self.mill(st, 2), 1))),
                           (f"{AT_THEM}, then draw {_top(st)}", LOSE if self.shun else you(self.draw(st, 1)))])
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
            if "Containment Priest" in st.opp_creatures:  # a creature that wasn't cast is exiled instead
                return you(replace(st, gy=_remove(st.gy, target)))
            s = self.enters(replace(st, gy=_remove(st.gy, target)), target)
            return self.oracle_trigger(s) if target == "Thassa's Oracle" else you(s)
        if card == "Cauldron's Gift":
            s = self.mill(st, 4) if black >= 3 else st
            first = f"Mill {_list(st.lib[:4])}, then return" if black >= 3 and st.lib else "Return"
            opts = []
            for c in sorted({c for c in s.gy if c in SPELLS and SPELLS[c][0] == "creature"} if "Containment Priest" not in s.opp_creatures else ()):
                s2 = self.enters(replace(s, gy=_remove(s.gy, c)), c)
                opts.append((f"{first} {c}", self.oracle_trigger(s2) if c == "Thassa's Oracle" else you(s2)))
            opts.append((f"{first} nothing", you(s)))
            return ("or", opts)
        if card == "Thoughtseize":
            s = replace(st, life=st.life - 2)
            if s.life <= 0:
                return LOSE
            if s.opp_held:
                return ("or", [(f"Take their {self.ctx.held_name or s.opp_held}", you(replace(s, opp_held=None)))])
            return you(s)
        if card == "Fatal Push":
            limit = 4 if st.revolt else 2
            opts = [(f"Destroy their {c}", you(replace(st, opp_creatures=_remove(st.opp_creatures, c), opp_drs=min(st.opp_drs, st.opp_creatures.count(SHAMAN) - (c == SHAMAN)))))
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

    @staticmethod
    def enters(st: State, card: str) -> State:
        """One of your creatures enters the battlefield."""
        if card == SHAMAN:
            return replace(st, shaman="".join(sorted(st.shaman + "s")))
        return replace(st, devotion=st.devotion + DEVOTION.get(card, 0))

    def oracle_trigger(self, st: State):
        def resolve(s):
            enough = len(s.lib) <= s.devotion
            if enough and len(s.lib) <= s.devotion and s.life > 0:
                n = len(s.lib)
                cards = "no cards" if n == 0 else ("1 card" if n == 1 else f"{n} cards")
                when = WHEN[min(s.turn, len(WHEN) - 1)]
                return ("or", [(f"Thassa's Oracle's trigger sees {cards} in your library with devotion {s.devotion}: you win {when}",
                                ("you", replace(s, won=True)))])
            return ("you", s)

        def endurance(s, real):
            e = self.opp_spent(s, "Endurance", real)
            bottom = replace(e, lib=e.lib + e.gy, gy=())
            opts = [(lbl, resolve(s2)) for lbl, s2 in self.answers(e, "Endurance")]
            opts.append(("", resolve(bottom)))
            return ("or", opts)

        def shown(s):
            if s.opp_held == "Endurance" and s.gy and (s.opp_mana >= 3 or self.can_exile(s)):  # evoked for free if they can
                return ("and", [("They flash in Endurance, putting your graveyard on the bottom of your library", endurance(s, True)),
                                ("", resolve(s))])
            t = s.opp_held
            if (t in odds.REMOVAL and s.devotion >= 2 or t == "Orcish Bowmasters" and s.devotion % 2) and s.opp_mana >= self.price(s):
                spent = replace(s, opp_held=None, opp_mana=s.opp_mana - self.price(s))
                after, how = (off_table(spent, t) if t in odds.REMOVAL else (replace(spent, devotion=spent.devotion - 1), "kill Narcomoeba"))
                return ("and", [(f"They {how} with {self.ctx.held_name}, with Oracle's trigger on the stack",
                                 self.or_counter(spent, self.ctx.held_name, resolve, resolve(after))), ("", resolve(s))])
            return resolve(s)

        def off_table(s, t):
            """Thassa's Oracle leaves the battlefield. Where it goes depends on the kind of removal."""
            gone = replace(s, devotion=s.devotion - 2)
            return {"Kill": (self.to_gy(gone, ["Thassa's Oracle"]), "kill Thassa's Oracle"), "Exile": (gone, "exile Thassa's Oracle"),
                    "Bounce": (replace(gone, hand=_s(gone.hand + ("Thassa's Oracle",))), "return Thassa's Oracle to your hand")}[t]

        def in_response(s):
            """With the trigger on the stack: a removal spell on Oracle, Bowmasters' ping on Narcomoeba, or Endurance."""
            if not s.live:
                return shown(s)
            bare, uses = replace(s, live=()), []
            if s.devotion >= 2:
                gone, o = replace(bare, devotion=bare.devotion - 2), "Thassa's Oracle"
                for t, how, after in (("Kill", "They kill Thassa's Oracle (it goes to your graveyard)", lambda: self.to_gy(gone, [o])),
                                      ("Exile", "They exile Thassa's Oracle", lambda: gone),
                                      ("Bounce", "They return Thassa's Oracle to your hand", lambda: replace(gone, hand=_s(gone.hand + (o,))))):
                    if t in s.live:
                        spent = replace(bare, opp_mana=max(0, bare.opp_mana - self.ctx.odds.cost(t)))
                        uses.append((t, how + ", with its trigger on the stack", self.or_counter(spent, "removal spell", shown, shown(after()))))
            if "Orcish Bowmasters" in s.live and s.devotion % 2 and s.opp_mana >= 2:  # odd devotion: Narcomoeba is in play
                spent = replace(bare, opp_mana=bare.opp_mana - 2)
                uses.append(("Orcish Bowmasters", "Orcish Bowmasters kills Narcomoeba, with Oracle's trigger on the stack",
                             self.or_counter(spent, "Orcish Bowmasters", shown, shown(replace(spent, devotion=spent.devotion - 1)))))
            if "Endurance" in s.live and s.gy and (s.opp_mana >= 3 or self.can_exile(s)):
                uses.append(("Endurance", "Endurance puts your graveyard on the bottom of your library", endurance(bare, False)))
            return self.perhaps(s, uses, lambda live: shown(replace(s, live=live)))

        return self.oracle_window(st, "Thassa's Oracle's trigger", in_response)


def _how(parts: list) -> str:
    if not parts:
        return ""
    lands = sorted((p for p in parts if p not in ("floating mana", "Chrome Mox")), key=lambda p: p.startswith(SHAMAN))
    bits = []
    if lands:
        bits.append("tap " + _list(lands))
    if "Chrome Mox" in parts:
        bits.append("tap Chrome Mox")
    n = parts.count("floating mana")
    if n:
        bits.append(f"using {n} floating mana")
    return ", ".join(bits)


def _top(st: State, n: int = 0) -> str:
    """The card n down from the top of your library."""
    return st.lib[n] if len(st.lib) > n else "nothing"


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
    hand, lands, mox, shaman = [], [], [], ""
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
        if c == SHAMAN:
            shaman += "r"
            continue
        if c is None or c not in LANDS:
            return None, f"{raw} on your battlefield isn't a card the checker knows.", notes
        lands.append((c, False))
    for raw in board.get("tapped", []):
        c = canonical(raw)
        if c == SHAMAN:
            shaman += "t"
            continue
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
    creatures, ready = [], 0
    blood_moon = leyline = crypt = strip = strip_hand = ragavan = False
    for p in perms:
        name = p.split(" (")[0]
        if name == "Chalice of the Void":
            m = re.search(r"on (\d+)", p)
            chalice.add(int(m.group(1)) if m else 1)
        elif name in OPP_CREATURES:
            creatures.append(name)
            ready += p == SHAMAN  # not RESTING, which can't do anything until they untap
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
    shaman_coming, held = held == SHAMAN, None if held == SHAMAN else held
    name, held = held or "", odds.THREAT_OF.get(held, held)
    if held and held not in odds.THREATS:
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
               opp_creatures=_s(creatures), opp_crypt=crypt, opp_drs=min(ready, 3), opp_once=once, opp_cast=False,
               opp_strip=strip, opp_strip_hand=strip_hand, opp_ragavan=ragavan, shaman=shaman,
               opp_gy=int(detail.get("graveyard_lands") or 0))
    ctx = Ctx(frozenset(chalice), blood_moon, leyline, crypt, max_spells, oracle_banned,
              last=LAST_TURN, max_turn=HORIZON, opp_lands=int(detail.get("lands", detail.get("untapped", 0))))
    ctx.odds, ctx.first_turn, ctx.keeps = _odds(board, 0 if phase == "main" else 1)
    ctx.opp_hand, ctx.shaman_coming = ctx.odds.counted, shaman_coming
    if held:
        cost, pitch = odds.THREATS[held][name]
        fast = ctx.odds.fast_mana() if held in odds.PLAYED else 0
        ctx.held_name, ctx.held_cost = name, max(0, cost - fast)
        ctx.held_hard = max(ctx.held_cost, odds.HARD_CAST.get(name, 0) - fast) if pitch else ctx.held_cost
    return (st, ctx), None, notes


LAST_TURN = 2  # a pile has to win by the turn after next
HORIZON = 3    # but if an unseen card slows it down, winning a turn after that still counts


def _odds(board: dict, first: int) -> tuple:
    """What they might have on this board. Kept per board: the solver asks for the same one thousands of times."""
    d = board.get("opponent_detail") or {}
    fields = {"opponent_deck": board.get("opponent_deck"), "opponent_blue": bool(board.get("opponent_blue")),
              "opponent_strip": bool(board.get("opponent_strip")), "opponent_lurrus": bool(board.get("opponent_lurrus")), "creatures_unknown": bool(board.get("creatures_unknown")), "postboard": bool(board.get("postboard")), "life": board.get("life", 8),
              "timing": board.get("timing", ""), "battlefield": sorted(canonical(c) or c for c in board.get("battlefield") or []),
              "opponent_detail": {k: d.get(k) for k in ("lands", "untapped", "in_play", "holding", "hand", "gone", "seen") if d.get(k) is not None}}
    return _odds_for(json.dumps(fields, sort_keys=True), first)


@lru_cache(maxsize=64)
def _odds_for(key: str, first: int) -> tuple:
    o = odds.Odds(json.loads(key))
    return o, first, tuple(o.keeps(max(0, t - first)) for t in range(HORIZON + 1))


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


# --- the score --------------------------------------------------------------------------
# Out of 100: roughly how often the pile wins from here (Liam). It has to beat everything the board shows, or it
# fails. After that it loses points for each turn it gives them, and for each unseen card that would beat it,
# by how likely they are to have that card (odds.py).
MAX_SCORE = 100
SCORING = 24  # raise this when scores change, so saved tables and the bot's database get recounted


def threats(board: dict) -> list[dict]:
    """What they might have that the board doesn't show, likeliest first, as percentages."""
    if board.get("format", "Timeless") != "Timeless":
        return []
    return _odds(board, 0)[0].listing()


def danger(board: dict) -> dict:
    """What they could have next turn, as (what, percent), and how often one and two turns kill you (None without simulated games).
    kinds: the same cards by the name odds.py has for them."""
    listed = [t for t in threats(board) if t["percent"] >= 5]
    rows = [(t["say"], t["percent"]) for t in listed]
    o = _odds(board, 0)[0] if rows else None
    dead = tuple(round(100 * (1 - o.keeps(t))) for t in (1, 2)) if o and o.simulated() else None
    return {"cards": rows, "kinds": [t["threat"] for t in listed], "dead": dead}


def threats_text(board: dict) -> str:
    """The same in one line, for the board's post and the page, or ''."""
    d = danger(board)
    if not d["cards"]:
        return ""
    text = "Unseen cards they might have next turn: " + ", ".join(f"{say} {percent}%" for say, percent in d["cards"]) + "."
    if d["dead"]:
        text += " Giving them a turn kills you about {}% of the time, and two turns {}%.".format(*d["dead"])
    return text


def life_cost(ctx: Ctx, states: list) -> tuple[float, int]:
    """Life the line costs you is life they don't have to take. On the winning turn too: at 1 life, you can't crack a fetchland.
    Returns (how much of your chance is left, the life paid)."""
    end, theirs = states[-1][1], 0
    for (_, before), (_, after) in zip(states, states[1:]):
        if before.phase == "main" and after.phase == "pre":  # you pass the turn; anything lost now is their doing
            theirs += before.life - after.life
    turns, paid = end.turn - ctx.first_turn, states[0][1].life - end.life - theirs
    if paid <= 0 or turns <= 0 or ctx.odds is None:
        return 1.0, 0
    return min(1.0, ctx.odds.keeps(turns, paid) / ctx.keeps[end.turn]), paid


def show_gain(ctx: Ctx, states: list) -> float:
    """With a Thassa's Oracle in hand and few enough cards left, their Show and Tell puts it in and you win. So on those turns
    it's a dead card for them. Returns what that multiplies your chance by (1.0 if they don't play it)."""
    ready = 0  # their turns in a row, up to the last one, that you're set up for it
    for (_, before), (_, after) in zip(states, states[1:]):
        if before.phase == "main" and after.phase == "pre":
            ready = ready + 1 if "Thassa's Oracle" in before.hand and len(before.lib) <= before.devotion + 2 else 0
    turns = states[-1][1].turn - ctx.first_turn
    return ctx.odds.show_gain(turns, min(ready, turns)) if ready and turns > 0 and ctx.odds else 1.0


def scoured(ctx: Ctx, steps: list, states: list) -> tuple[float, int]:
    """Thought Scour aimed at them puts two cards in their graveyard, for whatever turns they still get.
    Returns (how much of your chance is left, how many times the line does it)."""
    turns, factor, times = states[-1][1].turn - ctx.first_turn, 1.0, 0
    for i, label in enumerate(steps):
        if label.startswith(AT_THEM):
            now = next(s for at, s in reversed(states) if at <= i)
            factor *= ctx.odds.scoured(turns, turns - turns_given(now, ctx.first_turn)) if ctx.odds else 1.0
            times += 1
    return factor, times


def line_worth(ctx: Ctx, steps: list, states: list) -> float:
    """What the life a line costs, the cards it puts in their graveyard, and being ready for their Show and Tell multiply its chance by."""
    return life_cost(ctx, states)[0] * scoured(ctx, steps, states)[0] * show_gain(ctx, states)


def _parts(ctx: Ctx, turn: int, hits: list, life: tuple[float, int] = (1.0, 0), gain: float = 1.0, fed: tuple[float, int] = (1.0, 0)) -> list[dict]:
    """How a pile's score comes about: 100, less a bit for each thing that could go wrong. `why` explains each one."""
    parts, chance = [{"points": MAX_SCORE, "reason": "beats everything shown", "why": "The pile wins through every card the board shows. "
                      "It starts at 100 and loses points for what the board doesn't show."}], 1.0

    def lose(factor, reason, why, about):
        nonlocal chance
        before, chance = round(MAX_SCORE * chance), chance * factor
        if round(MAX_SCORE * chance) < before:
            parts.append({"points": round(MAX_SCORE * chance) - before, "reason": reason, "why": why, "about": about})

    turns = max(0, turn - ctx.first_turn)
    if turns:
        many = "a turn" if turns == 1 else f"{turns} turns"
        more = "one more turn" if turns == 1 else f"{turns} more turns"
        show = " That counts their Show and Tell as a dead card: with Oracle in your hand, it would win you the game." if gain > 1.0005 else ""
        lose(ctx.keeps[turn] * gain, f"gives them {many}", f"They get {more} before you win, and that loses you the game about "
             f"{round(100 * (1 - ctx.keeps[turn] * gain))}% of the time.{show} {ctx.odds.clock_from()}", "turns")
    if life[1]:
        lose(life[0], f"pays {life[1]} life", f"The line costs you {life[1]} life, so they need that much less damage to stop it. "
             "That counts the turn you win on too: at 1 life, you couldn't crack a fetchland.", "life")
    if fed[1]:
        before = ctx.keeps[turn] * gain * life[0]
        use = f"With them there, they kill you before you win {round(100 * (1 - before * fed[0]))}% of the time instead of {round(100 * (1 - before))}%{ctx.odds.scoured_from()}." \
            if turns and round(100 * before * (1 - fed[0])) > 1 else "They may find a use for them, so that always costs a little."
        lose(fed[0], "fills their graveyard", f"Thought Scour puts {2 * fed[1]} cards in their graveyard. {use} Consider would draw you the same card without that.", "graveyard")
    for threat, p, label, kept, _ in hits:
        verb = "set back by" if kept else "loses to"
        lose(1 - p + p * kept, f"{verb} {odds.say(threat)} ({round(100 * p)}% to have it)", _why(ctx, turn, threat, p, label, kept), threat)
    return parts


def _why(ctx: Ctx, turn: int, threat: str, p: float, label: str, kept: float) -> str:
    """What an unseen card does to the line, and how that turns into points."""
    cards = " or ".join(_list(ctx.odds.cards(threat)).rsplit(" and ", 1))
    o = ctx.odds
    games = " (from simulated games)" if o.simulated() and odds.clock.has_chance(o.decks[0][0], threat, turn, o.lands, o.post) is not None else ""
    have = f"There's about a {round(100 * p)}% chance they have {cards}{games}{o.holding().replace(' and', ', with')}.{o.history(threat)}"
    if not kept:
        return f"{have} If they do, you lose. The step: {label}."
    late = next((t - turn for t in range(turn, len(ctx.keeps)) if abs(ctx.keeps[t] / ctx.keeps[turn] - kept) < 0.005), None)
    if late:
        then = f"you still win, but {'a turn' if late == 1 else f'{late} turns'} later"
    elif threat in COUNTERS:
        then = "your backup is slower, or a second counterspell can stop it"
    else:
        then = "you need a worse backup line"
    worst = " (assuming they take the card that hurts most)" if threat == "Discard" else ""
    return f"{have} If they do{worst}, {then}. That keeps {round(100 * kept)}% of your chances, so it costs " \
           f"{round(100 * p)}% x {100 - round(100 * kept)}%, about {round(100 * p * (1 - kept))}% of the points left at that step."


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
            real.limit = SCORE_LIMIT
            live = replace(st, live=tuple(sorted(ctx.odds.names)))
            _, steps, states, hits = real.tidy(live, real.best_line(live))
            return works(ctx, steps, states, hits, notes)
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
                summary = f"The pile wins only if they don't use their {ctx.held_name}. They can stop it{where}."
                return _result(FAILS, summary, _numbered(steps), notes)
        bare = Checker(replace(ctx, chalice=frozenset(), blood_moon=False, leyline=False, crypt=False))
        st_bare = replace(st, opp_held=None, opp_creatures=(), opp_drs=0, opp_crypt=False, opp_once=False,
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


def works(ctx: Ctx, steps: list, states: list, hits: list, notes=()) -> dict:
    """The result for a winning pile, from the line Checker.best_line() found: the summary, the steps and the score."""
    end = states[-1][1]
    turns = max(0, end.turn - ctx.first_turn)
    parts = _parts(ctx, end.turn, hits, life_cost(ctx, states), show_gain(ctx, states), scoured(ctx, steps, states))
    total = max(1, sum(p["points"] for p in parts))
    lost = {h[0] for h in hits}
    who = f" whatever they do with their {ctx.held_name}" if ctx.held_name else ""
    score = {"total": total, "max": MAX_SCORE, "parts": parts, "turn": end.turn,
             "left": len(end.lib), "devotion": end.devotion,  # when Oracle's trigger resolves: it wins with this many cards or fewer
             "beats": [odds.say(t) for t in _matter(ctx, turns) if t not in lost],
             "risks": [{"threat": t, "percent": round(100 * p), "what": label, "step": max(1, step), "stops": not kept, "keeps": round(100 * kept)}
                       for t, p, label, kept, step in hits]}
    return _result(WORKS, f"The pile wins{who}. Score: {total}/{MAX_SCORE}.", _numbered(steps), notes, score)


def _matter(ctx: Ctx, turns: int) -> list[str]:
    """The unseen cards that could have come up in a win after giving them this many turns, likeliest first."""
    o, mana = ctx.odds, ctx.opp_lands
    now = [(o.chance(t, turns, mana), t) for t in o.names if t in odds.HELD or turns]
    return [t for p, t in sorted(now, reverse=True) if p >= odds.WORTH_ASKING]


def breakdown(score: dict) -> list[str]:
    """The score's parts as text: ['100 beats everything shown', '-15 gives them a turn', ...]."""
    return [f"{p['points']:+d} {p['reason']}" if i else f"{p['points']} {p['reason']}" for i, p in enumerate(score["parts"])]


def beats_text(score: dict) -> str:
    """'Also beats discard and Ragavan, if they have it.', or ''."""
    return f"Also beats {_list(score['beats'])}, if they have it." if score.get("beats") else ""


def points_text(result: dict) -> str:
    """'100 beats everything shown, -15 gives them a turn = 85/100', or '' when there's no score."""
    score = result.get("score")
    if not score:
        return ""
    return ", ".join(breakdown(score)) + f" = {score['total']}/{score.get('max', MAX_SCORE)}"


def short(result: dict) -> str:
    """One line for buttons and lists."""
    label = {WORKS: "Works", FAILS: "Fails", UNSURE: "Can't tell"}[result["verdict"]]
    return f"{label}: {result['summary']}"
