"""The site's Solver tab: describe any board, get the best piles the rules check can find for it.

It works in short steps, so the page can show what it has so far and stop at any time.
"""

from __future__ import annotations

import itertools
import json
import random
import time

from . import engine, practice, puzzles

MOXES = {"Chrome Mox (imprinting Brainstorm)": "blue", "Chrome Mox (imprinting Dark Ritual)": "black"}
NOT_MODELLED = {"Pithing Needle"}
SHOW = 5  # how many different piles to list


def options() -> dict:
    """Everything the form can offer: only cards and wording the rules check understands."""
    in_play = sorted((set(engine.OPP_CREATURES) | engine.OPP_STATIC | {"Strip Mine", "Ragavan, Nimble Pilferer"}) - NOT_MODELLED)
    return {
        "timings": [t for t, _ in puzzles.TIMINGS],
        "cards": sorted(engine.deck_counts(True)),
        "side_only": sorted(engine.deck_counts(True).keys() - engine.deck_counts(False).keys()),
        "lands": sorted(engine.LANDS.keys() & engine.deck_counts(True).keys()),
        "moxes": list(MOXES),
        "opp_in_play": in_play + [f"Chalice of the Void (on {n})" for n in range(4)],
        "opp_holding": sorted(engine.COUNTERS | engine.HELD_HATE | {"Strip Mine", "Ragavan, Nimble Pilferer"}),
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
    allowed = {"hand": opts["cards"], "battlefield": opts["lands"] + opts["moxes"], "tapped": opts["lands"], "graveyard": opts["cards"]}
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
    return {
        "title": "Solver board", "format": "Timeless", "timing": spec["timing"], "goal": "", "mana": "", "opponent": "",
        "life": _number(spec, "life", 1, 40, 8), "storm": _number(spec, "storm", 0, 40, 0),
        "hand": zones["hand"], "battlefield": zones["battlefield"], "tapped": zones["tapped"], "graveyard": zones["graveyard"],
        "twist": twist if twist in opts["twists"] else "", "postboard": postboard,
        "opponent_detail": {"life": 20, "lands": lands, "untapped": min(lands, _number(spec, "opp_untapped", 0, 20, 0)),
                            "in_play": in_play, "holding": holding, "notes": []},
    }


class Solver:
    """Searches for high-scoring piles a little at a time. The best ones so far are always in top()."""

    def __init__(self, board: dict):
        self.board = board
        self.left = dict(engine.pile_choices(board))
        self.seen: set[tuple] = set()
        self.found: dict[tuple, tuple[int, list[str], dict]] = {}  # same cards in another order: keep the best
        self.tried = 0
        self.unsure = 0
        self.quick: dict[tuple, int] = {}
        self.checker: engine.Checker | None = None
        self.first_turn = 0 if "main phase" in board["timing"].lower() else 1  # the first turn a win can come on
        self.ceiling = engine.WORKS_PTS + engine.SPEED[self.first_turn] + engine.PERFECT_PTS
        self.work = self._run()

    def _score(self, pile: list[str]) -> int:
        """The pile's score: 0 if it doesn't win, -1 if it was tried before or isn't legal."""
        key = tuple(pile)
        if key in self.seen or any(pile.count(c) > self.left.get(c, 0) for c in pile):
            return -1
        self.seen.add(key)
        self.tried += 1
        r = engine.check(self.board, pile)
        if r["verdict"] != engine.WORKS or not r.get("score"):
            self.unsure += r["verdict"] == engine.UNSURE
            return 0
        total, cards = r["score"]["total"], tuple(sorted(pile))
        if cards not in self.found or total > self.found[cards][0]:
            self.found[cards] = (total, list(pile), r)
        return total

    def _quick(self, pile: list[str]) -> int:
        """The pile's score counting only wins on the first turn possible. Those wins are rare and score
        the most, and looking no further ahead makes this many times faster than a full check."""
        key = tuple(pile)
        if key in self.quick or any(pile.count(c) > self.left.get(c, 0) for c in pile):
            return self.quick.get(key, 0)
        self.tried += key not in self.seen
        built, _, _ = engine.setup(self.board, pile)
        score = 0
        if built is not None and not engine.twist_problem(self.board, pile):
            # One checker for every pile: different piles often reach the same position, and it remembers them.
            if self.checker is None or len(self.checker.memo) > 200_000:
                self.checker = engine.Checker(engine.replace(built[1], max_turn=self.first_turn))
            self.checker.nodes = 0
            try:
                score = self.checker.score(("you", built[0]))
            except engine.TooBig:
                self.checker = None  # it stopped partway, so what it remembers can't be trusted
        self.quick[key] = score
        if score:
            self._score(pile)  # the full check gives the points, the steps and the removal bonus
        return score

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
            moves += [pile[:i] + [c] + pile[i + 1:] for c in engine.core_first(sorted(self.left)) for i in range(5) if pile[i] != c]
            for q in moves:
                s = rate(q)
                yield
                if s > score:
                    pile, score, better = q, s, True
                    break

    def _random_piles(self, seed: str):
        """Endless random piles, leaning on the usual cards, always with a Thassa's Oracle to find."""
        rng = random.Random(seed)
        fill = [c for c in engine._FILL if c in self.left] * 3 + [c for c in sorted(self.left) if c not in engine.NOT_CAST]
        oracle = "Thassa's Oracle"
        while True:
            p = [rng.choice(fill) for _ in range(5)]
            if oracle not in p and oracle in self.left and oracle not in self.board["hand"]:
                p[rng.randrange(5)] = oracle
            yield p

    def _full_search(self):
        """Known good piles first, improved; then random ones, improving each that wins."""
        for p in engine.STARTER_PILES:
            self._score(list(p))
            yield
        if self.found:
            score, pile, _ = max(self.found.values(), key=lambda f: f[0])
            yield from self._climb(pile, score, self._score)
        for p in self._random_piles("full"):
            s = self._score(p)
            yield
            if s > 0:
                yield from self._climb(p, s, self._score)

    def _quick_search(self):
        """Piles that win on the first turn possible: known good ones, then random ones, improving each."""
        known = [good for _, good, _ in practice.PUZZLES]  # the test puzzles' answers fit plenty of other boards
        for p in itertools.chain(known, self._random_piles("quick")):
            s = self._quick(p)
            yield
            if s > 0:
                yield from self._climb(p, s, self._quick)

    def _run(self):
        """Both searches, with two thirds of the time for the quick one. Taking turns by time and not by pile
        matters: one full check can take a hundred times longer."""
        spent = [0.0, 0.0]
        searches = [self._full_search(), self._quick_search()]
        while True:
            k = 0 if spent[0] * 2 <= spent[1] else 1
            start = time.monotonic()
            next(searches[k])
            spent[k] += time.monotonic() - start
            yield

    def top(self) -> list[dict]:
        """The best piles, skipping any that share four or more cards with a better one."""
        out: list[tuple[int, list[str], dict]] = []
        for f in sorted(self.found.values(), key=lambda f: -f[0]):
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
        return {"tried": self.tried, "unsure": self.unsure, "ceiling": self.ceiling, "top": top, "done": full}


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
