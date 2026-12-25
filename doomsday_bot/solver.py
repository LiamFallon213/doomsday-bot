"""The site's Solver tab: describe any board, get the best piles the rules check can find for it.

It works in short steps, so the page can show what it has so far and stop at any time.
"""

from __future__ import annotations

import itertools
import json
import math
import random
import time

from . import engine, metagame, practice, puzzles

MOXES = {"Chrome Mox (imprinting Brainstorm)": "blue", "Chrome Mox (imprinting Dark Ritual)": "black"}
# Their deck, when you only know what it plays: counterspells, Strip Mine, or both
BLUE, STRIP, BOTH = "Blue", "Strip Mine", "Blue and Strip Mine"
NOT_MODELLED = {"Pithing Needle"}
LAST_TURN = 2  # the check looks as far as the turn after next
SHOW = 5  # how many different piles to list
LOOKS = (4000, 12000, engine.SCORE_LIMIT)  # positions to go through for one pile's score: a quick look, then longer ones if it's promising
REMEMBER = 100_000   # positions, and piles, to remember before starting over, so a long search doesn't fill up memory
# Searched first. Everything else in the deck comes after.
CORE = {"Thassa's Oracle", "Brainstorm", "Thought Scour", "Consider", "Narcomoeba", "Unearth", "Ponder", "Demonic Tutor",
        "Polluted Delta", "Watery Grave", "Cavern of Souls"}
MORE_LANDS = {"Darkslick Shores", "Undercity Sewers", "Flooded Strand"}


def options() -> dict:
    """Everything the form can offer: only cards and wording the rules check understands."""
    in_play = sorted((set(engine.OPP_CREATURES) | engine.OPP_STATIC | {"Strip Mine", "Ragavan, Nimble Pilferer"}) - NOT_MODELLED)
    return {
        "timings": [t for t, _ in puzzles.TIMINGS],
        "cards": sorted(engine.deck_counts(True)),
        "side_only": sorted(engine.deck_counts(True).keys() - engine.deck_counts(False).keys()),
        "lands": sorted(engine.LANDS.keys() & engine.deck_counts(True).keys()),
        "shaman": engine.SHAMAN,  # goes with the lands: it taps for mana
        "moxes": list(MOXES),
        "opp_in_play": in_play + [f"Chalice of the Void (on {n})" for n in range(4)],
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
    allowed = {"hand": opts["cards"], "battlefield": opts["lands"] + opts["moxes"] + [engine.SHAMAN],
               "tapped": opts["lands"] + [engine.SHAMAN], "graveyard": opts["cards"]}
    for zone, cards in zones.items():
        for c in cards:
            if c not in allowed[zone]:
                raise ValueError(f"The solver doesn't know {c} there.")
    postboard = bool(spec.get("postboard"))
    counts = engine.deck_counts(postboard)
    used = [c.split(" (")[0] for cards in zones.values() for c in cards]
    for c in sorted(set(used)):
        if used.count(c) > counts.get(c, 0):
            if c not in counts:
                raise ValueError(f"{c} is a sideboard card. Tick Sideboards in to use it.")
            raise ValueError(f"The deck has {counts[c]} {c}, and this board uses {used.count(c)}.")
    in_play = [c for c in spec.get("opp_in_play") or [] if c in opts["opp_in_play"]]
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
        "twist": twist if twist in opts["twists"] else "", "postboard": postboard,
        "opponent_detail": {"life": 20, "lands": lands, "untapped": min(lands, _number(spec, "opp_untapped", 0, 20, 0)),
                            "in_play": in_play, "holding": holding, "notes": [],
                            "graveyard_lands": _number(spec, "opp_gy_lands", 0, 20, 0)},  # food for your Deathrite Shaman
    }


class Solver:
    """Searches for high-scoring piles a little at a time. The best ones so far are always in top()."""

    def __init__(self, board: dict):
        self.board = board
        self.left = dict(engine.pile_choices(board))
        self.found: dict[tuple, tuple[int, list[str], dict]] = {}  # same cards in another order: keep the best
        self.tried = 0
        self.unsure = 0
        self.finished = False  # nothing left to try
        self.unsettled: dict[tuple, tuple] = {}  # piles that ran out of time: (a guess at its chance, the most it could score, the next look)
        self.fast: dict[int, dict[tuple, float]] = {t: {} for t in range(LAST_TURN + 1)}
        self.checkers: dict[int, engine.Checker] = {}
        self.best = 0
        self.first_turn = 0 if "main phase" in board["timing"].lower() else 1  # the first turn a win can come on
        self.ceiling = engine.MAX_SCORE
        self.unseen = [t["threat"] for t in engine.threats(board)]  # what they might have
        self.cards = [k[0] for k in self._kinds()]
        self.work = self._run()
        self.quick_wins = False  # a win on the first turn has turned up
        self.swept = False  # every kind of pile has had the quick check

    def _keep(self, pile: list[str], result: dict) -> int:
        total, cards = result["score"]["total"], tuple(sorted(pile))
        self.best = max(self.best, total)
        if cards not in self.found or total > self.found[cards][0]:
            self.found[cards] = (total, list(pile), result)
        return total

    def _checker(self, ctx, turn: int) -> engine.Checker:
        """All piles share these: different piles often reach the same position, and a checker remembers the ones
        it has seen, which makes this many times faster than checking each pile alone."""
        c = self.checkers.get(turn)
        if c is None or len(c.memo) + len(c.turns) + len(c.followed) > REMEMBER:
            c = self.checkers[turn] = engine.Checker(engine.replace(ctx, max_turn=turn))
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
            c = self._checker(ctx, turn)
            try:
                score = engine.MAX_SCORE * c.score(("you", st))
            except engine.TooBig:
                self.unsure += 1
            if score and round(score) >= self.best:
                score = engine.MAX_SCORE * self._look(pile, st, notes, c, 0)
        known[key] = score
        return score

    def _look(self, pile: list[str], st, notes, c: engine.Checker, look: int) -> float:
        """The pile's chance against what they might have. If the checker ran out of time, it goes on the list for a longer look."""
        c.limit = LOOKS[look]
        try:
            chance, *line = c.best_line(engine.replace(st, live=tuple(sorted(c.ctx.odds.names))))
        except engine.TooBig:
            return 0.0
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
            dead |= {"Daze", "Force of Will", "Veil of Summer"}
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
        rng = random.Random(seed)
        for kinds in (core, everything):  # piles of only the core cards first: most winners are made of them
            n, total = len(kinds), len(kinds) ** 5
            step = rng.randrange(total // 3, total) if total > 3 else 1
            while math.gcd(step, total) != 1:  # then stepping by it visits every number below total once
                step += 1
            at = rng.randrange(total) if total else 0
            for _ in range(total):
                at = (at + step) % total
                pick = tuple(kinds[at // n ** k % n] for k in range(5))
                if need and (oracle,) not in pick or kinds is everything and all(k in core for k in pick):
                    continue
                pile = self._deal(pick)
                if pile:
                    yield pile

    def _known_piles(self):
        """Piles that do well on many boards: the starters, and the test puzzles' answers."""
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
        yield from self._known_piles()
        searches = {"full": self._full_search(), "quick": self._quick_search()}
        spent = {"full": 0.0, "quick": 0.0, "settle": 0.0}
        while searches or self.unsettled:
            k = min([*searches, *(["settle"] if self.unsettled else [])], key=spent.get)
            start = time.monotonic()
            if k == "settle":
                self._settle()
            else:
                try:
                    next(searches[k])
                except StopIteration:
                    del searches[k]
                    self.swept = self.swept or k == "quick"
            # First-turn wins get a small share of the time until one turns up: on many boards there are none
            spent[k] += (time.monotonic() - start) * (4 if k == "quick" and not self.quick_wins else 1)
            yield
        self.finished = True

    def top(self) -> list[dict]:
        """The best piles, sooner wins first on a tie, skipping any that share four or more cards with a better one."""
        out: list[tuple[int, list[str], dict]] = []
        for f in sorted(self.found.values(), key=lambda f: (-f[0], f[2]["score"]["turn"])):  # ties: the sooner win
            if all(sum(min(f[1].count(c), g[1].count(c)) for c in set(f[1])) < 4 for g in out):
                out.append(f)
                if len(out) == SHOW:
                    break
        return [{"pile": p, "score": r["score"], "summary": r["summary"], "steps": r["steps"], "notes": r["notes"]} for _, p, r in out]

    def step(self, seconds: float) -> dict:
        end = time.monotonic() + seconds
        for _ in self.work:
            if time.monotonic() >= end:
                break
        top = self.top()
        full = len(top) == SHOW and top[-1]["score"]["total"] >= self.ceiling
        return {"tried": self.tried, "unsure": self.unsure, "ceiling": self.ceiling, "top": top, "threats": engine.threats_text(self.board),
                "done": full or self.finished, "swept": self.swept, "finished": self.finished}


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
    return {**top[0], "yours": mine} if top and top[0]["score"]["total"] > mine else None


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
            _current = Solver(build(m["spec"]))
        if _current is None:
            raise ValueError("Start a search first.")
        return json.dumps(_current.step(float(m.get("seconds", 0.25))))
    except ValueError as e:
        return json.dumps({"error": str(e)})
