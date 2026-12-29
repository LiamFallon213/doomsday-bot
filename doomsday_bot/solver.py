"""The site's Doomfish tab: describe any board, get the best piles the rules check can find for it.

Solver searches in Python, a short step at a time. The bot uses it. The page has the compiled search instead (fast.py),
which gets through hundreds of times as many piles: there, Compiled sets it up and keeps the list.
"""

from __future__ import annotations

import base64
import itertools
import json
import math
import random
import time

from . import clock, engine, explain, fast, metagame, odds, practice, puzzles, stock

MOX = "Chrome Mox"
MOXES = {"Chrome Mox (imprinting Brainstorm)": "blue", "Chrome Mox (imprinting Dark Ritual)": "black"}
# Their deck, when you only know what it plays: counterspells, Strip Mine, or both
BLUE, STRIP, BOTH, COMPANION, BLUE_COMPANION = VAGUE = ("Blue", "Strip Mine", "Blue and Strip Mine", "Lurrus", "Blue and Lurrus")
NOT_MODELLED = {"Pithing Needle"}
NO_CREATURES = "No creatures"  # an answer for their side: with nothing listed, the score uses a typical board
LAST_TURN = engine.LAST_TURN
SHOW = 5  # how many different piles to list
VARIANTS = 4  # how many close variants to list under each
SETTLED = 6  # how many steps a pile has to stay on show before its line gets tidied up
TIES = 20  # how many tied piles to test for the tie-break, at most
BREAKERS = 4  # how many of their cards ties are tested against, if they don't have counterspells
LOOKS = (4000, 12000, engine.SCORE_LIMIT)  # positions to go through for one pile's score: a quick look, then longer ones if it's promising
WATCH = 3  # when ruling a pile out quickly: how many of the unseen cards that hurt most to count
REMEMBER = 100_000   # positions, and piles, to remember before starting over, so a long search doesn't fill up memory
# Searched first. Everything else in the deck comes after.
CORE = {"Thassa's Oracle", "Brainstorm", "Thought Scour", "Consider", "Narcomoeba", "Unearth", "Ponder", "Demonic Tutor",
        "Polluted Delta", "Watery Grave", "Cavern of Souls"}
_O = "Thassa's Oracle"
MOX_PILES = (  # with Brainstorm in hand: the first is Liam's
    [MOX, _O, "Thought Scour", "Unearth", _O], [MOX, _O, "Thought Scour", "Unearth", MOX],
    [MOX, _O, "Consider", "Unearth", _O], [MOX, MOX, "Thought Scour", _O, "Unearth"], [MOX, MOX, _O, "Consider", "Unearth"],
    [MOX, _O, "Thought Scour", "Unearth", "Cavern of Souls"], [_O, "Thought Scour", MOX, "Unearth", _O],
    [MOX, "Thought Scour", "Unearth", _O, _O], ["Thought Scour", _O, MOX, "Unearth", _O],
)
# Post-board (Liam): mana, then Cauldron's Gift with three black. It mills Thassa's Oracle and returns it in one go, so there's no
# moment to exile it with Surgical Extraction, Faerie Macabre, Tormod's Crypt or Deathrite Shaman. These are the only Gift piles worth a look.
GIFT, _R = "Cauldron's Gift", "Dark Ritual"
GIFT_PILES = tuple([*front, _O, *rest][:5] for front, rests in (
    ([_R, _R, GIFT], ([_O], [MOX], ["Daze"], ["Cavern of Souls"])), ([GIFT, _R, _R], ([_O], ["Daze"])),
    ([_R, GIFT], ([_O, "Daze"], [MOX, _O], ["Daze", "Daze"])), ([GIFT, _R], ([_O, "Daze"], [MOX, _O], ["Daze", "Daze"])),
    ([GIFT], ([_O, "Daze", "Daze"], [MOX, _O, "Daze"])), ([_R, MOX, GIFT], ([_O], ["Daze"])), ([_R, "Manamorphose", GIFT], ([_O], ["Daze"])),
    ([_R, "Watery Grave", GIFT], ([_O], ["Daze"]))) for rest in rests)
MORE_LANDS = {"Darkslick Shores", "Undercity Sewers", "Flooded Strand"}


def _clocked_cards() -> set[str]:
    """Permanents that only matter for how soon they kill you, in the decks with simulated games."""
    return clock.hurts()


def _holdable() -> list[str]:
    """The cards the form can put in their hand: anything the rules check knows how they'd use on you."""
    return sorted([*odds.THREAT_OF, engine.SHAMAN])  # a Shaman is ready the turn after they cast it


def options() -> dict:
    """Everything the form can offer: only cards and wording the rules check understands."""
    in_play = sorted((set(engine.OPP_CREATURES) | engine.OPP_STATIC | {"Strip Mine", "Ragavan, Nimble Pilferer"} | _clocked_cards()) - NOT_MODELLED)
    theirs = in_play + [f"Chalice of the Void (on {n})" for n in range(4)]
    theirs.insert(theirs.index(engine.SHAMAN) + 1, engine.RESTING)
    plays = {d["name"]: odds.counts(d, True).keys() | clock.WEIGHTS.get(d["name"], {1: {"damage": {}}})[1]["damage"].keys() for d in metagame.DECKS}
    return {
        "timings": [t for t, _ in puzzles.TIMINGS],
        "cards": sorted(engine.deck_counts(True)),
        "companion": engine.LURRUS,  # only in hand if you put it there
        "side_only": sorted(engine.deck_counts(True).keys() - engine.deck_counts(False).keys()),
        "lands": sorted(engine.LANDS.keys() & engine.deck_counts(True).keys()),
        "resting": engine.RESTING,  # their Shaman, when it can't activate
        "shaman": engine.SHAMAN,  # goes with the lands: it taps for mana
        "moxes": list(MOXES),
        "attackers": odds.attackers(in_play) + [engine.RESTING], "clocked": sorted(clock.WEIGHTS),  # decks whose clock depends on what they have in play
        "opp_in_play": [NO_CREATURES] + theirs,
        "theirs": {d: [c for c in theirs if c.split(" (")[0] in cards] for d, cards in plays.items()},  # what each deck could have there
        "opp_gone": sorted({c for d in metagame.DECKS for zone in ("main", "side") for _, c, _ in d[zone]}),  # for their graveyard and exile
        "lists": {d["name"]: sorted(odds.counts(d, True)) for d in metagame.DECKS},
        "opp_holding": _holdable(),
        "threats": {t: odds.say(t) for t in odds.THREATS},
        "held": {d: [c for c in _holdable() if c in cards] for d, cards in plays.items()},  # and in their hand
        "decks": [d["name"] for d in metagame.DECKS], "vague": list(VAGUE),  # what you can say when you don't know the deck
        "kinds": {c: ["Land", engine.LANDS[c]["colors"]] if c in engine.LANDS else [engine.SPELLS[c][0].capitalize(), engine.colors_of(c)]
                  for c in engine.deck_counts(True)},  # for drawing the cards
    }


def guess_deck(seen: list[str]) -> str:
    """The deck that best fits the cards you've seen them play, or "" if it isn't clear yet."""
    fits = [odds.fit(odds.counts(d, True), set(seen)) for d in metagame.DECKS]
    best = max(range(len(fits)), key=fits.__getitem__)
    return metagame.DECKS[best]["name"] if fits[best] > .8 * sum(fits) else ""


def likely_decks(board: dict, most: int = 3) -> dict:
    """The decks that go best with what they've shown, for the form: {"seen": how many different cards, "decks": [{"deck", "percent"}]}."""
    decks = sorted(odds.possible_decks({**board, "opponent_deck": None}), key=lambda d: -d[1])
    return {"seen": len(odds.seen_cards(board)), "decks": [{"deck": d["name"], "percent": round(100 * w)} for d, w in decks[:most] if w >= 0.01]}


def _number(spec: dict, key: str, low: int, high: int, default: int) -> int:
    try:
        return max(low, min(high, int(spec.get(key, default))))
    except (TypeError, ValueError):
        return default


def build(spec: dict) -> dict:
    """The form's answers as a board for the rules check. Raises ValueError with what to fix."""
    if spec.get("board"):  # a puzzle from the Play or Practice tab: it's a board already
        return spec["board"]
    opts = options()
    if spec.get("timing") not in opts["timings"]:
        raise ValueError("Pick when Doomsday resolved.")
    zones = {k: [str(c) for c in spec.get(k) or []] for k in ("hand", "battlefield", "tapped", "graveyard", "exiled")}
    allowed = {"hand": opts["cards"] + [engine.LURRUS], "battlefield": opts["lands"] + opts["moxes"] + [engine.SHAMAN],
               "tapped": opts["lands"] + [engine.SHAMAN], "graveyard": opts["cards"], "exiled": opts["cards"]}
    for zone, cards in zones.items():
        for c in cards:
            if c not in allowed[zone]:
                raise ValueError(f"Doomfish doesn't know {c} there.")
    postboard = bool(spec.get("postboard"))
    counts = engine.deck_counts(postboard)
    used = [c.split(" (")[0] for cards in zones.values() for c in cards if c != engine.LURRUS]
    for c in sorted(set(used)):
        if used.count(c) > counts.get(c, 0):
            if c not in counts:
                raise ValueError(f"{c} is a sideboard card. Tick Sideboards in to use it.")
            raise ValueError(f"The deck has {counts[c]} {c}, and this board uses {used.count(c)}.")
    in_play = [c for c in spec.get("opp_in_play") or [] if c in opts["opp_in_play"]]
    unknown = NO_CREATURES not in in_play and not any(c in opts["attackers"] for c in in_play)
    in_play = [c for c in in_play if c != NO_CREATURES]
    holding = spec.get("opp_holding") or None
    if holding and holding not in opts["opp_holding"]:
        raise ValueError(f"Doomfish doesn't know {holding} in their hand.")
    if zones["hand"].count(engine.LURRUS) > 1:
        raise ValueError(f"You only have one {engine.LURRUS}, your companion.")
    lands = _number(spec, "opp_lands", 0, 20, 3)
    their_deck = spec.get("opp_deck") or ""
    return {
        "title": "Doomfish board", "opponent_deck": their_deck if their_deck in opts["decks"] else None, "opponent_blue": their_deck in (BLUE, BOTH, BLUE_COMPANION),
        "opponent_strip": their_deck in (STRIP, BOTH), "opponent_lurrus": their_deck in (COMPANION, BLUE_COMPANION), "format": "Timeless", "timing": spec["timing"], "goal": "", "mana": "", "opponent": "",
        "life": _number(spec, "life", 1, 40, 8), "storm": _number(spec, "storm", 0, 40, 0),
        "hand": zones["hand"], "battlefield": zones["battlefield"], "tapped": zones["tapped"], "graveyard": zones["graveyard"],
        "exiled": zones["exiled"],  # before Doomsday, so it couldn't find them
        "twist": "", "postboard": postboard, "creatures_unknown": unknown,
        "opponent_detail": {"life": 20, "lands": lands, "untapped": min(lands, _number(spec, "opp_untapped", 0, 20, 0)),
                            "in_play": in_play, "holding": holding, "notes": [],
                            "hand": None if spec.get("opp_hand") in (None, "") else _number(spec, "opp_hand", 0, 20, 0),  # blank: an average hand
                            "gone": [c for c in spec.get("opp_gone") or [] if c in opts["opp_gone"]][:60],  # in their graveyard or exile
                            "seen": [c for c in spec.get("opp_seen") or [] if c in opts["opp_gone"]][:75],  # anything else they've shown this match
                            "graveyard_lands": _number(spec, "opp_gy_lands", 0, 20, 0)},  # food for your Deathrite Shaman
    }


def held_card(threat: str, board: dict | None = None) -> str | None:
    """The card to put in their hand for this threat: itself, or for a group like kill spells, the one their deck plays most of."""
    cards = list(odds.THREATS.get(threat, ()))
    if not cards or threat in cards:
        return threat if cards else None
    deck = next((d for d in metagame.DECKS if board and d["name"] == board.get("opponent_deck")), None)
    plays = odds.counts(deck, bool(board.get("postboard"))) if deck else {}
    return max(cards, key=lambda c: plays.get(c, 0))


class Solver:
    """Searches for high-scoring piles a little at a time. The best ones so far are always in top()."""

    def __init__(self, board: dict):
        self.board = board
        self.left = dict(engine.pile_choices(board))
        self.found: dict[tuple, tuple[int, list[str], dict]] = {}  # by pile, in order
        self.sturdy: dict[tuple, float] = {}  # the tie-break: scores if they do hold self.breakers
        self.listed: dict[tuple, int] = {}  # the piles on show, best first, and how many steps in a row they've been there
        self.tidied: set[tuple] = set()  # the ones whose line has been tidied up
        self.paths: dict[tuple, list] = {}  # Compiled: the line for each pile on the list, as the search gave it
        self.after: dict[tuple, str] = {}  # what you do once they've used the card that costs the best pile most
        self.tried = 0
        self.unsure = 0
        self.finished = False  # nothing left to try
        self.unsettled: dict[tuple, tuple] = {}  # piles that ran out of time: (a guess at its chance, the most it could score, the next look)
        self.fast: dict[int, dict[tuple, float]] = {t: {} for t in range(LAST_TURN + 1)}
        self.checker: engine.Checker | None = None
        self.hurt: dict[str, float] = {}  # the unseen cards that have cost piles the most so far
        self.floor = 0.0  # once the list is full: a pile that can't score more than this won't make it
        self.best = 0
        self.first_turn = 0 if "main phase" in board["timing"].lower() else 1  # the first turn a win can come on
        self.ceiling = engine.MAX_SCORE
        self.unseen = [t["threat"] for t in engine.threats(board)]  # what they might have
        self.counter = self._second_counter()
        self.breakers = self._breakers()  # what ties are tested against, and how much each one counts
        self.cards = [k[0] for k in self._kinds()]
        self.work = self._run()
        self.dropped: set[tuple] = set()  # Compiled: piles whose line didn't work out
        self.quick_wins = False  # a win on the first turn has turned up
        self.swept = False  # every kind of pile has had the quick check

    def _keep(self, pile: list[str], result: dict) -> int:
        total, key = result["score"]["total"], tuple(pile)
        self.best = max(self.best, total)
        if key not in self.found or total > self.found[key][0]:
            self.found[key] = (total, list(pile), result)
            self.tidied.discard(key)
        if len(self.found) > 600:  # a long search finds thousands: only the best can make the list
            self.found = dict(sorted(self.found.items(), key=self._rank)[:300])
        return total

    def _rank(self, item: tuple) -> tuple:
        """Sorts found piles: the score, then how it does if they do have a counterspell, then the sooner win, then the cheaper cards."""
        key, (total, _, r) = item
        return -total, -round(self.sturdy.get(key, -1)), r["score"]["turn"], engine.pile_cost(key)

    def _second_counter(self) -> str | None:
        """The counterspell ties are tested against: Force of Will if they could have it, else their likeliest one."""
        if self.board["opponent_detail"].get("holding"):
            return None  # the score already counts one you know about
        could = [t for t in self.unseen if t in engine.odds.SPELL_COUNTERS]
        return "Force of Will" if "Force of Will" in could else next(iter(could), None)

    def _breakers(self) -> list[tuple[str, int]]:
        """Ties go to the pile that does best if they do have it: a counterspell, or else each of the cards they're likeliest to have,
        counted by how likely it is. (Most ties against decks without counterspells are only level because you don't know about, say,
        Faerie Macabre. A pile that can still win through it is the better one.)"""
        if self.counter:
            return [(self.counter, 100)]
        if self.board["opponent_detail"].get("holding"):
            return []
        could = [(t["threat"], t["percent"]) for t in engine.threats(self.board) if t["threat"] != "Reanimate" and held_card(t["threat"], self.board)]  # Reanimate never separates them
        return sorted((c for c in could if c[1] >= 3), key=lambda c: -c[1])[:BREAKERS]

    def _tested(self) -> list[dict]:
        """The board, once for each card ties are tested against, if they're known to hold it."""
        b = self.board
        return [{**b, "opponent_detail": {**b["opponent_detail"], "holding": held_card(t, b)}} for t, _ in self.breakers]

    def tie_text(self) -> str:
        """What the tie-break is, to go after 'Tie-break: 73/100 '."""
        return f"if they're holding {self.counter}" if self.counter else \
            f"on average, if they do have {engine._list([engine.odds.say(t) for t, _ in self.breakers]).replace(' and ', ' or ')}" if self.breakers else ""

    def _tied(self) -> list[tuple]:
        """Piles tied for the best score that haven't been tested for the tie-break yet."""
        if not self.breakers:
            return []
        level = [k for k, f in self.found.items() if f[0] == self.best]
        new = [k for k in level if k not in self.sturdy]
        return new if len(level) > 1 and len(level) - len(new) < TIES else []

    def _break_tie(self) -> None:
        """Score one tied pile again as if they're known to hold each of those cards."""
        key = self._tied()[0]
        got = 0
        for board, (_, weight) in zip(self._tested(), self.breakers):
            (st, ctx), _, notes = engine.setup(board, list(key))
            ctx = engine.replace(ctx, last=engine.HORIZON)  # a slow recovery still beats none
            c = engine.Checker(ctx)
            c.limit = LOOKS[1]
            try:
                chance, *line = c.best_line(engine.replace(st, live=tuple(sorted(ctx.odds.names))))
                got += weight * engine.works(ctx, *line, notes)["score"]["total"] if chance else 0
            except engine.TooBig:
                pass
        self.sturdy[key] = got / sum(w for _, w in self.breakers)

    def _untidy(self) -> tuple | None:
        """The best pile on show whose line hasn't been tidied up yet. Early on the list keeps changing, so a pile has to last a little."""
        return next((k for k, n in self.listed.items() if n >= SETTLED and k not in self.tidied and k in self.found), None)

    def _tidy(self, key: tuple) -> None:
        """Drop the steps that do nothing from a pile's line. The score stays as it is."""
        self.tidied.add(key)
        (st, ctx), _, notes = engine.setup(self.board, list(key))
        c = engine.Checker(ctx)
        c.limit = LOOKS[1]
        st = engine.replace(st, live=tuple(sorted(ctx.odds.names)))
        try:
            chance, *line = c.tidy(st, c.best_line(st))
        except engine.TooBig:
            return
        total, pile, _ = self.found[key]
        result = engine.works(ctx, *line, notes) if chance else None
        if result and result["score"]["total"] >= total:  # this look is longer than the first, so it can find a bit more
            self.found[key] = (result["score"]["total"], pile, result)
            self.best = max(self.best, result["score"]["total"])

    def _checker(self, ctx) -> engine.Checker:
        """All piles share this: different piles often reach the same position, and a checker remembers the ones
        it has seen, which makes this many times faster than checking each pile alone."""
        c = self.checker
        if c is None or len(c.memo) + len(c.turns) + len(c.followed) > REMEMBER:
            c = self.checker = engine.Checker(ctx)
        c.nodes, c.limit, c.rushed = 0, engine.NODE_LIMIT, False
        return c

    def _fast(self, pile: list[str], turn: int) -> float:
        """The pile's score counting only wins by `turn`: first whether it wins at all, then, if it could be
        among the best, a quick look at how it does against what they might have."""
        key = tuple(pile)
        known = self.fast[turn]
        if key in known or any(pile.count(c) > self.left.get(c, 0) for c in pile):
            return known.get(key, 0)
        if len(known) > REMEMBER:
            known.clear()
        self.tried += not any(key in f for f in self.fast.values())
        built, _, notes = engine.setup(self.board, pile)
        score = 0.0
        if built is not None and not engine.twist_problem(self.board, pile):
            st, ctx = built
            c = self._checker(ctx)
            try:
                score = engine.MAX_SCORE * c.plain(("you", st), last=turn) * ctx.odds.most_gain
            except engine.TooBig:
                self.unsure += 1
            if score and round(score) >= self.best:
                score = engine.MAX_SCORE * self._look(pile, st, notes, c, 0)
        known[key] = score
        return score

    def _look(self, pile: list[str], st, notes, c: engine.Checker, look: int) -> float:
        """The pile's chance against what they might have. If the checker ran out of time, it goes on the list for a longer look."""
        c.limit = LOOKS[look]
        st = engine.replace(st, live=tuple(sorted(c.ctx.odds.names)))
        try:
            if self.floor and self.hurt and not c.beats(st, self.floor, sorted(self.hurt, key=self.hurt.get)[-WATCH:]):
                return self.floor
            chance, *line = c.best_line(st)
        except engine.TooBig:
            return 0.0
        for threat, p, _, kept, _ in line[2] if chance else ():
            self.hurt[threat] = self.hurt.get(threat, 0) + p * (1 - kept)
        if chance:
            self._keep(pile, engine.works(c.ctx, *line, notes))
        if c.bound - chance > 0.01 and look + 1 < len(LOOKS):
            hunch = c.hunch if c.hunch is not None else (chance + c.bound) / 2
            self.unsettled[tuple(pile)] = (hunch, engine.MAX_SCORE * c.bound, look + 1)
        return chance

    def _settle(self):
        """Give the most promising pile that ran out of time a longer look."""
        while self.unsettled:
            key = max(self.unsettled, key=self.unsettled.get)
            _, most, look = self.unsettled.pop(key)
            if most <= self.best and not any(tuple(t["pile"]) == key for t in self.top()):
                continue  # even with more time it wouldn't make the list
            (st, ctx), _, notes = engine.setup(self.board, list(key))
            self._look(list(key), st, notes, engine.Checker(ctx), look)
            return

    def _quick(self, pile: list[str]) -> int:
        """Only wins on the first turn possible: rare, worth the most, and the fastest to check."""
        return self._fast(pile, self.first_turn)

    def _slow(self, pile: list[str]) -> int:
        """Wins on any turn the check looks at."""
        return self._fast(pile, LAST_TURN)

    def _climb(self, pile: list[str], score: int, rate):
        """Improve a winning pile one change at a time: swap two cards, or trade one for another."""
        better = True
        while better and score < self.ceiling:
            better = False
            moves = []
            for i, j in itertools.combinations(range(5), 2):
                q = list(pile)
                q[i], q[j] = q[j], q[i]
                moves.append(q)
            moves += [pile[:i] + [c] + pile[i + 1:] for c in self.cards for i in range(5) if pile[i] != c]
            for q in moves:
                s = rate(q)
                yield
                if s > score:
                    pile, score, better = q, s, True
                    break

    def _kinds(self) -> list[tuple[str, ...]]:
        """The cards worth trying, with ones that do the same thing here grouped together.

        A card that can't do anything on this board (Daze when they can't have a counterspell, a spare Doomsday)
        only takes up a slot, so all of those count as one kind: a dead card."""
        b, d = self.board, self.board["opponent_detail"]
        held = (d.get("holding") or "").split(" (")[0]
        dead = set(engine.NOT_CAST)
        if held not in engine.COUNTERS and not any(t in engine.COUNTERS for t in self.unseen):
            dead.add("Veil of Summer")
            if not any(t != "Strip Mine" for t in self.unseen):  # nothing of theirs to counter
                dead |= {"Daze", "Force of Will"}
        if not held:
            dead.add("Thoughtseize")
        if not any(c.split(" (")[0] in engine.OPP_CREATURES or c.startswith("Ragavan") for c in d["in_play"]) and not held.startswith("Ragavan"):
            dead.add("Fatal Push")
        legal = [c for c in engine.core_first(sorted(self.left)) if not engine.twist_problem(b, [c])]
        groups: dict[str, list[str]] = {}
        for c in legal:
            same = "dead" if c in dead else "Island fetch" if c in ("Flooded Strand", "Scalding Tarn") else c
            groups.setdefault(same, []).append(c)
        # Blue first among the dead cards, because that's the most useful color to imprint on Chrome Mox. Then the cheapest
        return [tuple(sorted(g, key=lambda c: (not engine.is_blue(c), engine.mana_value(c)))) for g in groups.values()]

    def _core(self, kinds: list) -> list:
        """The kinds of card that most winning piles are made of."""
        b = self.board
        lands = sum(c in engine.LANDS for c in b["hand"] + b["battlefield"] + (b.get("tapped") or []))
        wanted = CORE | {"Daze"} | (MORE_LANDS if lands < 2 else set())  # short on lands, the pile has to bring them
        wanted |= {"Veil of Summer"} if self._veil() else set()
        return [k for k in kinds if k[0] in wanted]

    def _veil(self) -> bool:
        """Post-board, Veil of Summer is one of the first cards to try if you can already make green for it (Liam). Against a deck without
        counterspells it's a dead card anyway."""
        b = self.board
        return "Veil of Summer" in self.left and any(c in ("Breeding Pool", "Manamorphose", engine.SHAMAN) for c in b["hand"] + b["battlefield"] + (b.get("tapped") or []))

    def _needs_oracle(self) -> bool:
        return "Thassa's Oracle" not in self.board["hand"] + (self.board.get("graveyard") or [])

    def _deal(self, kinds: tuple[tuple[str, ...], ...]) -> list[str] | None:
        """Real cards for a pile of kinds, or None if the deck doesn't have enough copies."""
        left, pile = dict(self.left), []
        for kind in kinds:
            c = next((c for c in kind if left[c] > 0), None)
            if c is None:
                return None
            left[c] -= 1
            pile.append(c)
        return pile

    def _every_pile(self, seed: str):
        """Every pile that's really different from the others, once each: the core cards first, in a scattered order.
        Without a Thassa's Oracle in hand or in the graveyard, a pile has to bring one."""
        everything = self._kinds()
        core = self._core(everything)
        oracle, need = "Thassa's Oracle", self._needs_oracle()
        rng = random.Random(seed)
        # A Mox is for winning now, so only the search for first-turn wins starts with them
        mox = [k for k in everything if MOX in k] if seed == "quick" and self.brainstorm_ready() else []

        def mox_first(pick) -> bool:
            """One Chrome Mox where Brainstorm can reach it, and core cards around it."""
            return bool(mox) and mox[0] in pick[:4] and sum(k == mox[0] for k in pick) == 1 and all(k in core or k == mox[0] for k in pick)

        if mox and core:
            fours = [(slot, *four) for slot in range(4) for four in itertools.product(core, repeat=4)]
            rng.shuffle(fours)
            for slot, *four in fours:
                four.insert(slot, mox[0])
                pile = self._deal(tuple(four)) if (oracle,) in four or not need else None
                if pile:
                    yield pile
            del fours
        for kinds in (core, everything):  # piles of only the core cards first: most winners are made of them
            n, total = len(kinds), len(kinds) ** 5
            step = rng.randrange(total // 3, total) if total > 3 else 1
            while math.gcd(step, total) != 1:  # then stepping by it visits every number below total once
                step += 1
            at = rng.randrange(total) if total else 0
            for _ in range(total):
                at = (at + step) % total
                pick = tuple(kinds[at // n ** k % n] for k in range(5))
                if need and (oracle,) not in pick or kinds is everything and (all(k in core for k in pick) or mox_first(pick)):
                    continue
                pile = self._deal(pick)
                if pile:
                    yield pile

    def brainstorm_ready(self) -> bool:
        """Is there a Brainstorm in hand with a way to make blue for it, now or next turn?"""
        b = self.board
        sources = b["battlefield"] + (b.get("tapped") or []) + b["hand"]
        return "Brainstorm" in b["hand"] and any(
            "blue" in MOXES.get(c, "") or c in engine.LANDS and ("U" in engine.LANDS[c]["colors"] or "Island" in engine.LANDS[c].get("finds", ()))
            for c in sources)

    def _known_piles(self):
        """Piles that do well on many boards: the starters, and the test puzzles' answers. With a Brainstorm to cast,
        Chrome Mox piles come first (Liam): Brainstorm finds the Mox, and a spare card in hand pays for it."""
        for p in self._starts():
            self._slow(p)
            yield

    def _starts(self) -> list[list[str]]:
        gifts = GIFT_PILES if GIFT in self.left and self._needs_oracle() else ()
        return [list(p) for p in (*gifts, *(MOX_PILES if self.brainstorm_ready() else ()), *engine.STARTER_PILES, *(good for _, good, _ in practice.PUZZLES))]

    def _full_search(self):
        """The best known pile, improved; then every kind of pile, improving each that wins."""
        if self.found:
            score, pile, _ = max(self.found.values(), key=lambda f: f[0])
            yield from self._climb(pile, score, self._slow)
        for p in self._every_pile("full"):
            s = self._slow(p)
            yield
            if s and s >= self.best:
                yield from self._climb(p, s, self._slow)

    def _quick_search(self):
        """Every kind of pile, looking only for wins on the first turn possible."""
        for p in self._every_pile("quick"):
            s = self._quick(p)
            yield
            if s > 0:
                self.quick_wins = True
                yield from self._climb(p, s, self._quick)

    def _run(self):
        """All the searches, sharing the time evenly. Taking turns by time and not by pile matters: one slow
        check can take a hundred times longer than a quick one."""
        yield from self._known_piles()
        searches = {"full": self._full_search(), "quick": self._quick_search()}
        spent = {"full": 0.0, "quick": 0.0, "settle": 0.0, "ties": 0.0, "tidy": 0.0}
        while searches or self.unsettled or self._tied() or self._untidy():
            ties = self._tied()
            k = min([*searches, *(["settle"] if self.unsettled else []), *(["ties"] if ties else []), *(["tidy"] if self._untidy() else [])],
                    key=spent.get, default=None)
            if k is None:
                break
            start = time.monotonic()
            if k == "settle":
                self._settle()
            elif k == "ties":
                self._break_tie()
            elif k == "tidy":
                self._tidy(self._untidy())
            else:
                try:
                    next(searches[k])
                except StopIteration:
                    del searches[k]
                    self.swept = self.swept or k == "quick"
            # First-turn wins get a small share of the time until one turns up: on many boards there are none
            spent[k] += (time.monotonic() - start) * (4 if k == "quick" and not self.quick_wins else 1)
            yield
        for key in [k for k in self.listed if k not in self.tidied and k in self.found]:
            self._tidy(key)
            yield
        self.finished = True

    def top(self) -> list[dict]:
        """The best piles that differ by at least two cards, each with its close variants: other orders, and piles one card away."""
        out: list[tuple[tuple, list[tuple]]] = []
        for key, _ in sorted(self.found.items(), key=self._rank):
            near = next((v for k, v in out if sum(min(key.count(c), k.count(c)) for c in set(key)) >= 4), None)
            if near is not None:
                near.append(key)
            elif len(out) < SHOW:
                out.append((key, []))
        listed = []
        for key, near in out:
            r, variants, seen = self.found[key][2], [], set()
            for k in near:  # one order for each set of cards, or the list is all reshuffles
                if tuple(sorted(k)) not in seen and len(variants) < VARIANTS:
                    seen.add(tuple(sorted(k)))
                    variants.append({"pile": list(k), "total": self.found[k][0], "held": self._held(k)})
            listed.append({"pile": list(key), "score": r["score"], "summary": r["summary"], "steps": r["steps"], "notes": r["notes"], "idea": explain.of(r, self.board, list(key)),
                           "held": self._held(key), "variants": variants})
            if self.after.get(key):
                listed[-1]["after"] = self.after[key]
        return listed

    def fallback(self) -> str:
        """What you do if they have the card that costs the best pile most. "" if that loses, or if it isn't a card that costs it
        most. It can take a second, so the page only asks once the search is over."""
        best = next(iter(self.top()), None)
        key = tuple(best["pile"]) if best else None
        if key not in self.paths:
            return ""
        if key not in self.after:
            worst, risks = min(best["score"]["parts"], key=lambda p: p["points"]).get("about"), best["score"]["risks"]
            found = fast.fallback(self.board, list(key), self.paths[key], worst) if any(r["threat"] == worst and not r["stops"] for r in risks) else None
            self.after[key] = explain.fallback(self.board, list(key), found) if found else ""
        return self.after[key]

    def _held(self, key: tuple) -> int | None:
        return round(self.sturdy[key]) if key in self.sturdy else None

    def step(self, seconds: float) -> dict:
        end = time.monotonic() + seconds
        for _ in self.work:
            if time.monotonic() >= end:
                break
        top = self.top()
        self.listed = {k: self.listed.get(k, 0) + 1 for k in (tuple(t["pile"]) for t in top)}
        self.floor = (top[-1]["score"]["total"] - 1) / engine.MAX_SCORE if len(top) == SHOW else 0.0
        full = len(top) == SHOW and top[-1]["score"]["total"] >= self.ceiling and not self._tied() and self.tidied.issuperset(self.listed)
        return {"tried": self.tried, "unsure": self.unsure, "ceiling": self.ceiling, "top": top, "threats": engine.threats_text(self.board), "tie": self.tie_text(),
                "done": full or self.finished, "swept": self.swept, "finished": self.finished}


class Compiled(Solver):
    """The list for the page's compiled search. The search runs outside Python (fast/search.cpp) and sends what it finds
    here, as numbers. The piles that make the list then need their line, which the search works out and this plays through."""

    def plan(self) -> dict:
        """Everything the search needs to start."""
        kinds = self._kinds()
        b = self.board
        boards = [fast.pack(b), *(fast.pack(t, engine.HORIZON) for t in self._tested())]
        known = [p for p in self._starts() if all(p.count(c) <= self.left.get(c, 0) for c in p) and not engine.twist_problem(b, p)]
        mox = [k for k in kinds if MOX in k] if self.brainstorm_ready() else []
        search = fast.pack_search(kinds, self.left, self._core(kinds), known, mox, self._needs_oracle(), 1)
        return {"boards": [base64.b64encode(x).decode() for x in boards], "search": base64.b64encode(search).decode(), "weights": [w for _, w in self.breakers]}

    def add(self, news: list) -> None:
        """Piles it has found: (five card numbers, the score, the tie-break out of 250, the turn it wins)."""
        for *pile, total, held, turn in news:
            pile = fast.names(pile)
            if held != 255:  # it only tests the ones that are tied for the best score
                self.sturdy[tuple(pile)] = held / 2.5
            self._keep(pile, {"score": {"total": total, "max": engine.MAX_SCORE, "turn": turn, "parts": []}, "summary": "", "steps": [], "notes": []})

    def add_line(self, pile: list, raw: str) -> None:
        """The line for a pile on the list."""
        key = tuple(fast.names(pile))
        try:
            path = fast.read(base64.b64decode(raw))["path"]
            result = fast.replay(self.board, list(key), path)
            self.found[key] = (result["score"]["total"], list(key), result)
            self.paths[key] = path
        except fast.Mismatch as e:  # it shouldn't happen. Without a line that the Python agrees with, it isn't shown
            print("The compiled search is wrong about", key, e)
            self.found.pop(key, None)
            self.dropped.add(key)

    def news(self, m: dict) -> dict:
        """The list after adding what the page passed on, and which piles still need their line."""
        for pile, raw in m.get("lines") or []:
            self.add_line(pile, raw)
        self.add([n for n in m.get("add") or [] if tuple(fast.names(n[:5])) not in self.dropped])
        top = self.top()
        full = len(top) == SHOW
        return {"ceiling": self.ceiling, "top": top, "threats": engine.threats_text(self.board), "tie": self.tie_text(),
                "best": self.best, "floor": top[-1]["score"]["total"] - 1 if full else 0, "full": full and top[-1]["score"]["total"] >= self.ceiling,
                "need": [fast.ids(t["pile"]) for t in top if not t["steps"]]}


def _look(board: dict, seconds: float) -> list[dict]:
    """The best piles found in about this long: with the compiled search if the bot can run it (compiled.py), or else in Python."""
    try:
        from . import compiled
        run = compiled.engine()
    except ImportError:  # the page doesn't have that file: it runs the compiled search itself, and passes on what it found
        run = None
    if run:
        return compiled.search(board, seconds, run)
    search, end = Solver(board), time.monotonic() + seconds
    while time.monotonic() < end and not search.finished and search.best < search.ceiling:
        search.step(min(0.25, seconds))
    return search.top()


def better_pile(board: dict, pile: list[str], seconds: float = 4.0, found: list[str] | None = None) -> dict | None:
    """The best pile found within about `seconds`, if it scores more than this one. Otherwise None.
    found: the best one, if you've already looked ([] if there wasn't any).
    Returns {"pile", "score", "summary", "steps", "notes", "yours"}."""
    if board.get("format") != "Timeless":
        return None
    r = engine.check(board, list(pile))
    mine = r["score"]["total"] if r["verdict"] == engine.WORKS and r.get("score") else 0
    top = _look(board, seconds) if found is None else [{"pile": list(found), "score": {"total": 0}}] if found else []
    if not top:
        return None
    best = {k: v for k, v in top[0].items() if k != "tried"}
    full = engine.check(board, best["pile"])  # the search only had a quick look: score it the way yours was scored
    if full["verdict"] == engine.WORKS and full["score"]["total"] >= best["score"]["total"]:
        best = {**best, **{k: full[k] for k in ("score", "summary", "steps", "notes")}}
    return {**best, "yours": mine} if best["score"]["total"] > mine else None


def find_answer(board: dict, seconds: float = 20.0) -> dict | None:
    """A winning pile for a board, for vetting new puzzles, as {"pile", "score", "max"}, or None."""
    found = better_pile(board, ["Daze"] * 5, seconds)
    return {"pile": found["pile"], "score": found["score"]["total"], "max": found["score"]["max"]} if found else None


_current: Compiled | None = None
_talk = None  # the question Doomfish is working on (analysis.py)


def handle(message: str) -> str:
    """One request from the page, as JSON: options, guess (their deck, from the cards seen), decks (the likeliest ones for a board), plan (a board to search), news (what the search found), after (what to do if they have the card that costs the best pile most), check (one
    pile, with the compiled engine's line for it if there is one), analyze (a question about one or two piles) or analyzed (what the question asked for)."""
    global _current, _talk
    m = json.loads(message)
    try:
        if m["do"] == "options":
            return json.dumps(options())
        if m["do"] == "random":  # a random puzzle for the page to check
            n = random.randrange(10 ** 9)
            board = puzzles.random_board(n)
            left = engine.pile_choices(board)
            known = [fast.ids(p) for p in stock.STOCK_PILES if all(p.count(c) <= dict(left).get(c, 0) for c in p)]
            return json.dumps({"n": n, "least": puzzles.LEAST, "clever": puzzles.CLEVER, "stock": known, "plan": Compiled(board).plan()})
        if m["do"] == "decks":
            return json.dumps(likely_decks(build(m["spec"])))
        if m["do"] == "guess":
            return json.dumps({"deck": guess_deck(m["seen"])})
        if m["do"] == "analyze":
            from . import analysis
            board = build(m["spec"])
            piles = [engine.validate_pile(board, p) for p in m["piles"]]
            about = {"names": tuple(m["names"])} if m.get("names") else {"at": int(m["at"]), "card": m["card"]} if m["kind"] == "swap" else {}
            _talk = analysis.Talk(analysis.KINDS[m["kind"]](m["spec"], piles if m["kind"] in ("compare", "decks") else piles[0], **about))
            return json.dumps(_talk.ask())
        if m["do"] == "quiet":  # everything the page needs to look for a better pile on the Play tab, away from Doomfish's own search
            return json.dumps(Compiled(m["board"]).plan() if m["board"].get("format") == "Timeless" else {})
        if m["do"] == "analyzed":
            return json.dumps(_talk.hear(m["lines"]))
        if m["do"] in ("plan", "check"):
            board = build(m["spec"])
        if m["do"] == "check":
            pile = engine.validate_pile(board, m["pile"])
            if m.get("line") and not engine.twist_problem(board, pile):  # the line doesn't know the house rules
                got = fast.read(base64.b64decode(m["line"]))
                if got["status"] == 1:
                    try:
                        return json.dumps(fast.replay(board, pile, got["path"]))
                    except fast.Mismatch as e:
                        print("The compiled search is wrong about", pile, e)
            return json.dumps(engine.check(board, pile))
        if m["do"] == "plan":
            pile = engine.validate_pile(board, m["pile"]) if m.get("pile") else None  # to check just this one
            search = Compiled(board)
            if pile:
                return json.dumps(search.plan() | {"pile": fast.ids(pile)})
            _current = search
            return json.dumps(_current.plan())
        if _current is None:
            raise ValueError("Start a search first.")
        if m["do"] == "after":
            return json.dumps({"after": _current.fallback()})
        return json.dumps(_current.news(m))
    except ValueError as e:
        return json.dumps({"error": str(e)})
