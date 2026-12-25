"""The site's Solver tab: describe any board, get the best piles the rules check can find for it.

It works in short steps, so the page can show what it has so far and stop at any time.
"""

from __future__ import annotations

import itertools
import json
import math
import random
import time

from . import clock, engine, metagame, odds, practice, puzzles

MOX = "Chrome Mox"
MOXES = {"Chrome Mox (imprinting Brainstorm)": "blue", "Chrome Mox (imprinting Dark Ritual)": "black"}
# Their deck, when you only know what it plays: counterspells, Strip Mine, or both
BLUE, STRIP, BOTH = "Blue", "Strip Mine", "Blue and Strip Mine"
NOT_MODELLED = {"Pithing Needle"}
NO_CREATURES = "No creatures"  # an answer for their side: with nothing listed, the score uses a typical board
LAST_TURN = engine.LAST_TURN
SHOW = 5  # how many different piles to list
VARIANTS = 4  # how many close variants to list under each
SETTLED = 6  # how many steps a pile has to stay on show before its line gets tidied up
TIES = 20  # how many tied piles to test for the tie-break, at most
LOOKS = (4000, 12000, engine.SCORE_LIMIT)  # positions to go through for one pile's score: a quick look, then longer ones if it's promising
WATCH = 3  # when ruling a pile out quickly: how many of the unseen cards that hurt most to count
REMEMBER = 100_000   # positions, and piles, to remember before starting over, so a long search doesn't fill up memory
# Searched first. Everything else in the deck comes after.
CORE = {"Thassa's Oracle", "Brainstorm", "Thought Scour", "Consider", "Narcomoeba", "Unearth", "Ponder", "Demonic Tutor",
        "Polluted Delta", "Watery Grave", "Cavern of Souls"}
_O = "Thassa's Oracle"
MOX_PILES = (  # with Brainstorm in hand: the first is Liam's
    [MOX, _O, "Thought Scour", "Unearth", _O], [MOX, _O, "Thought Scour", "Unearth", "Narcomoeba"],
    [MOX, _O, "Consider", "Unearth", _O], [MOX, _O, "Consider", "Unearth", "Narcomoeba"],
    [MOX, _O, "Thought Scour", "Unearth", "Cavern of Souls"], [_O, "Thought Scour", MOX, "Unearth", _O],
    [MOX, "Thought Scour", "Unearth", _O, _O], ["Thought Scour", _O, MOX, "Unearth", _O],
)
MORE_LANDS = {"Darkslick Shores", "Undercity Sewers", "Flooded Strand"}


def _clocked_cards() -> set[str]:
    """Permanents that only matter for how soon they kill you, in the decks with simulated games."""
    return {c for w in clock.WEIGHTS.values() for c in w[1]["damage"]}


def options() -> dict:
    """Everything the form can offer: only cards and wording the rules check understands."""
    in_play = sorted((set(engine.OPP_CREATURES) | engine.OPP_STATIC | {"Strip Mine", "Ragavan, Nimble Pilferer"} | _clocked_cards()) - NOT_MODELLED)
    return {
        "timings": [t for t, _ in puzzles.TIMINGS],
        "cards": sorted(engine.deck_counts(True)),
        "companion": engine.LURRUS,  # only in hand if you put it there
        "side_only": sorted(engine.deck_counts(True).keys() - engine.deck_counts(False).keys()),
        "lands": sorted(engine.LANDS.keys() & engine.deck_counts(True).keys()),
        "shaman": engine.SHAMAN,  # goes with the lands: it taps for mana
        "moxes": list(MOXES),
        "attackers": odds.attackers(in_play), "clocked": sorted(clock.WEIGHTS),  # decks whose clock depends on what they have in play
        "opp_in_play": [NO_CREATURES] + in_play + [f"Chalice of the Void (on {n})" for n in range(4)],
        "opp_holding": sorted(engine.COUNTERS | engine.HELD_HATE | {"Strip Mine", "Ragavan, Nimble Pilferer"}),
        "decks": [d["name"] for d in metagame.DECKS],
        "twists": [t for t in dict.fromkeys(puzzles.TWISTS) if t],
    }


def _number(spec: dict, key: str, low: int, high: int, default: int) -> int:
    try:
        return max(low, min(high, int(spec.get(key, default))))
    except (TypeError, ValueError):
        return default


def build(spec: dict) -> dict:
    """The form's answers as a board for the rules check. Raises ValueError with what to fix."""
    opts = options()
    if spec.get("timing") not in opts["timings"]:
        raise ValueError("Pick when Doomsday resolved.")
    zones = {k: [str(c) for c in spec.get(k) or []] for k in ("hand", "battlefield", "tapped", "graveyard")}
    allowed = {"hand": opts["cards"] + [engine.LURRUS], "battlefield": opts["lands"] + opts["moxes"] + [engine.SHAMAN],
               "tapped": opts["lands"] + [engine.SHAMAN], "graveyard": opts["cards"]}
    for zone, cards in zones.items():
        for c in cards:
            if c not in allowed[zone]:
                raise ValueError(f"The solver doesn't know {c} there.")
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
        raise ValueError(f"The solver doesn't know {holding} in their hand.")
    lands = _number(spec, "opp_lands", 0, 20, 3)
    twist = spec.get("twist") or ""
    their_deck = spec.get("opp_deck") or ""
    return {
        "title": "Solver board", "opponent_deck": their_deck if their_deck in opts["decks"] else None, "opponent_blue": their_deck in (BLUE, BOTH),
        "opponent_strip": their_deck in (STRIP, BOTH), "format": "Timeless", "timing": spec["timing"], "goal": "", "mana": "", "opponent": "",
        "life": _number(spec, "life", 1, 40, 8), "storm": _number(spec, "storm", 0, 40, 0),
        "hand": zones["hand"], "battlefield": zones["battlefield"], "tapped": zones["tapped"], "graveyard": zones["graveyard"],
        "twist": twist if twist in opts["twists"] else "", "postboard": postboard, "creatures_unknown": unknown,
        "opponent_detail": {"life": 20, "lands": lands, "untapped": min(lands, _number(spec, "opp_untapped", 0, 20, 0)),
                            "in_play": in_play, "holding": holding, "notes": [],
                            "graveyard_lands": _number(spec, "opp_gy_lands", 0, 20, 0)},  # food for your Deathrite Shaman
    }


class Solver:
    """Searches for high-scoring piles a little at a time. The best ones so far are always in top().

    On a computer with cores to spare the page runs a few at once. Number 0 keeps the list. The others (helper 1, 2, ...)
    go through the piles in an order of their own and only pass on what they find: see help() and add()."""

    def __init__(self, board: dict, helper: int = 0):
        self.board = board
        self.helper = helper
        self.passed: set[tuple] = set()  # a helper's finds that it has already passed on
        self.left = dict(engine.pile_choices(board))
        self.found: dict[tuple, tuple[int, list[str], dict]] = {}  # by pile, in order
        self.sturdy: dict[tuple, int] = {}  # the tie-break: scores if they do hold self.counter
        self.listed: dict[tuple, int] = {}  # the piles on show, best first, and how many steps in a row they've been there
        self.tidied: set[tuple] = set()  # the ones whose line has been tidied up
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
        self.cards = [k[0] for k in self._kinds()]
        self.work = self._run()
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
        """Sorts found piles: the score, then how it does if they do have a counterspell, then the sooner win."""
        key, (total, _, r) = item
        return -total, -self.sturdy.get(key, -1), r["score"]["turn"]

    def _second_counter(self) -> str | None:
        """The counterspell ties are tested against: Force of Will if they could have it, else their likeliest one."""
        if self.board["opponent_detail"].get("holding"):
            return None  # the score already counts one you know about
        could = [t for t in self.unseen if t in engine.odds.SPELL_COUNTERS]
        return "Force of Will" if "Force of Will" in could else next(iter(could), None)

    def _tied(self) -> list[tuple]:
        """Piles tied for the best score that haven't been tested for the tie-break yet."""
        if not self.counter:
            return []
        level = [k for k, f in self.found.items() if f[0] == self.best]
        new = [k for k in level if k not in self.sturdy]
        return new if len(level) > 1 and len(level) - len(new) < TIES else []

    def _break_tie(self) -> None:
        """Score one tied pile again as if they're known to hold that counterspell."""
        key = self._tied()[0]
        detail = {**self.board["opponent_detail"], "holding": self.counter}
        (st, ctx), _, notes = engine.setup({**self.board, "opponent_detail": detail}, list(key))
        ctx = engine.replace(ctx, last=engine.HORIZON)  # a slow recovery still beats none
        c = engine.Checker(ctx)
        c.limit = LOOKS[1]
        try:
            chance, *line = c.best_line(engine.replace(st, live=tuple(sorted(ctx.odds.names))))
            self.sturdy[key] = engine.works(ctx, st.opp_held, *line, notes)["score"]["total"] if chance else 0
        except engine.TooBig:
            self.sturdy[key] = 0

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
        result = engine.works(ctx, st.opp_held, *line, notes) if chance else None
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
                score = engine.MAX_SCORE * c.plain(("you", st), last=turn)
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
            self._keep(pile, engine.works(c.ctx, st.opp_held, *line, notes))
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
        if not any(c in engine.OPP_CREATURES or c.startswith("Ragavan") for c in d["in_play"]) and not held.startswith("Ragavan"):
            dead.add("Fatal Push")
        legal = [c for c in engine.core_first(sorted(self.left)) if not engine.twist_problem(b, [c])]
        groups: dict[str, list[str]] = {}
        for c in legal:
            same = "dead" if c in dead else "Island fetch" if c in ("Flooded Strand", "Scalding Tarn") else c
            groups.setdefault(same, []).append(c)
        # Daze first among the dead cards: it's blue, the most useful color to imprint on Chrome Mox
        return [tuple(sorted(g, key=lambda c: c != "Daze")) for g in groups.values()]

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
        b = self.board
        lands = sum(c in engine.LANDS for c in b["hand"] + b["battlefield"] + (b.get("tapped") or []))
        wanted = CORE | {"Daze"} | (MORE_LANDS if lands < 2 else set())  # short on lands, the pile has to bring them
        core = [k for k in everything if k[0] in wanted]
        oracle = "Thassa's Oracle"
        need = oracle not in self.board["hand"] + (self.board.get("graveyard") or [])
        rng = random.Random(f"{seed} {self.helper}" if self.helper else seed)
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
        for p in MOX_PILES if self.brainstorm_ready() else ():
            self._slow(list(p))
            yield
        for p in itertools.chain(engine.STARTER_PILES, (good for _, good, _ in practice.PUZZLES)):
            self._slow(list(p))
            yield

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
        if not self.helper:
            yield from self._known_piles()
        searches = {"full": self._full_search(), "quick": self._quick_search()}
        spent = {"full": 0.0, "quick": 0.0, "settle": 0.0, "ties": 0.0, "tidy": 0.0}
        while searches or self.unsettled or self._tied() or self._untidy():
            ties = not self.helper and self._tied()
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
                    variants.append({"pile": list(k), "total": self.found[k][0], "held": self.sturdy.get(k)})
            listed.append({"pile": list(key), "score": r["score"], "summary": r["summary"], "steps": r["steps"], "notes": r["notes"],
                           "held": self.sturdy.get(key), "variants": variants})
        return listed

    def step(self, seconds: float) -> dict:
        end = time.monotonic() + seconds
        for _ in self.work:
            if time.monotonic() >= end:
                break
        top = self.top()
        self.listed = {k: self.listed.get(k, 0) + 1 for k in (tuple(t["pile"]) for t in top)}
        self.floor = (top[-1]["score"]["total"] - 1) / engine.MAX_SCORE if len(top) == SHOW else 0.0
        full = len(top) == SHOW and top[-1]["score"]["total"] >= self.ceiling and not self._tied() and self.tidied.issuperset(self.listed)
        return {"tried": self.tried, "unsure": self.unsure, "ceiling": self.ceiling, "top": top, "threats": engine.threats_text(self.board), "counter": self.counter,
                "done": full or self.finished, "swept": self.swept, "finished": self.finished}


    def help(self, seconds: float, best: int, floor: float) -> dict:
        """A helper's step. best and floor come from the solver that keeps the list, so it doesn't bother with worse piles."""
        end = time.monotonic() + seconds
        self.best, self.floor = max(self.best, best), max(self.floor, floor)
        for _ in self.work:
            if time.monotonic() >= end:
                break
        news = [k for k, (total, _, _) in self.found.items() if k not in self.passed and total > engine.MAX_SCORE * self.floor]
        news = sorted(news, key=lambda k: -self.found[k][0])[:12]
        self.passed.update(news)
        return {"tried": self.tried, "news": [[self.found[k][1], self.found[k][2]] for k in news], "finished": self.finished}

    def add(self, news: list) -> None:
        """Piles the helpers found, already scored: they join the list."""
        for pile, result in news:
            self._keep(pile, result)


def better_pile(board: dict, pile: list[str], seconds: float = 4.0) -> dict | None:
    """The best pile found within about `seconds`, if it scores more than this one. Otherwise None.
    Returns {"pile", "score", "summary", "steps", "notes", "yours"}."""
    if board.get("format") != "Timeless":
        return None
    r = engine.check(board, list(pile))
    mine = r["score"]["total"] if r["verdict"] == engine.WORKS and r.get("score") else 0
    search, end = Solver(board), time.monotonic() + seconds
    while time.monotonic() < end and not search.finished and search.best < search.ceiling:
        search.step(min(0.25, seconds))
    top = search.top()
    if not top:
        return None
    best, full = top[0], engine.check(board, top[0]["pile"])  # the search only had a quick look: score it the way yours was scored
    if full["verdict"] == engine.WORKS and full["score"]["total"] >= best["score"]["total"]:
        best = {**best, **{k: full[k] for k in ("score", "summary", "steps", "notes")}}
    return {**best, "yours": mine} if best["score"]["total"] > mine else None


def find_answer(board: dict, seconds: float = 20.0) -> dict | None:
    """A winning pile for a board, for vetting new puzzles, as {"pile", "score", "max"}, or None."""
    found = better_pile(board, ["Daze"] * 5, seconds)
    return {"pile": found["pile"], "score": found["score"]["total"], "max": found["score"]["max"]} if found else None


_current: Solver | None = None


def handle(message: str) -> str:
    """One request from the page, as JSON: options, start (with a board), step, or check (one pile)."""
    global _current
    m = json.loads(message)
    try:
        if m["do"] == "options":
            return json.dumps(options())
        if m["do"] == "check":
            board = build(m["spec"])
            return json.dumps(engine.check(board, engine.validate_pile(board, m["pile"])))
        if m["do"] == "start":
            _current = Solver(build(m["spec"]), int(m.get("helper", 0)))
        if _current is None:
            raise ValueError("Start a search first.")
        if _current.helper:
            return json.dumps(_current.help(float(m.get("seconds", 0.5)), int(m.get("best", 0)), float(m.get("floor", 0))))
        _current.add(m.get("add") or [])
        return json.dumps(_current.step(float(m.get("seconds", 0.25))) | {"floor": _current.floor, "best": _current.best})
    except ValueError as e:
        return json.dumps({"error": str(e)})
