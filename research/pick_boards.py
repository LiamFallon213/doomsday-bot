"""Picks the boards that tests/test_fast.py compares the two engines on: a few hundred that all use the code differently.

It makes up a lot of varied boards, runs each through a build of the compiled engine that counts which branches run,
and keeps a board only if it reaches a branch none of the others did, or runs one a very different number of times.

    clang++ -c -fPIC -O1 -o /tmp/cov.o research/cover.cpp
    clang++ -shared -fPIC -std=c++20 -O1 -g -fno-inline -DCOVER -fno-exceptions -fno-rtti \\
        -fsanitize-coverage=edge,inline-8bit-counters,pc-table -o /tmp/cover.so fast/search.cpp /tmp/cov.o
    python3 research/pick_boards.py /tmp/cover.so 300      # seconds to spend; writes tests/boards.json
"""

import ctypes
import json
import pathlib
import random
import signal
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from doomsday_bot import engine, fast, solver  # noqa: E402
import native  # noqa: E402

MOST_NODES = 6000  # leave out hard boards, and
SLOWEST = 1.2     # ones the Python needs more seconds than this for
OPTS = solver.options()
STAPLES = ["Thassa's Oracle", "Brainstorm", "Ponder", "Dark Ritual", "Unearth", "Force of Will", "Daze", "Thought Scour", "Consider", "Mystical Tutor"]


def some(rng, cards, most, often=0.5):
    return [rng.choice(cards) for _ in range(rng.randint(0, most))] if rng.random() < often else []


def random_spec(rng) -> dict:
    """A board as the Doomfish tab would send it. Odd cards come up far more often than in a real game: that's the point."""
    lands, moxes = OPTS["lands"], OPTS["moxes"]
    hand = [rng.choice(STAPLES if rng.random() < 0.55 else OPTS["cards"]) for _ in range(rng.choice([0, 1, 1, 2, 2, 3, 3, 4]))]
    field = [rng.choice(lands) for _ in range(rng.choice([0, 1, 1, 2, 2, 3]))] + some(rng, moxes + ["Deathrite Shaman"] * 2, 2, 0.25)
    n = rng.choice([0, 0, 1, 2, 3, 4])
    return {
        "timing": rng.choice(OPTS["timings"]), "life": rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14]), "storm": rng.choice([0, 1, 2, 5]), "hand": hand,
        "battlefield": field, "tapped": [rng.choice(lands) for _ in range(rng.choice([0, 0, 1, 1, 2]))] + some(rng, ["Deathrite Shaman"], 1, 0.1),
        "graveyard": ["Doomsday"] + some(rng, ["Thassa's Oracle", "Narcomoeba", "Deathrite Shaman", "Watery Grave", "Ponder", "Brainstorm", "Dark Ritual", "Polluted Delta"], 7, 0.45),
        "opp_deck": rng.choice([*OPTS["decks"], "", solver.BLUE, solver.STRIP, solver.BOTH]), "opp_in_play": some(rng, OPTS["opp_in_play"], 2, 0.4),
        "opp_holding": rng.choice(OPTS["opp_holding"]) if rng.random() < 0.4 else "", "opp_lands": n, "opp_untapped": rng.randint(0, n),
        "opp_gy_lands": rng.choice([0, 0, 0, 1, 2]), "postboard": rng.random() < 0.5, "twist": rng.choice(["", "", "", *OPTS["twists"]]),
    }


def python_time(board, pile) -> float:
    """How long the Python takes, or infinity if that's too long."""
    engine.NODE_LIMIT = engine.SCORE_LIMIT = engine.TIDY_LIMIT = 200_000
    def ring(*_):
        raise TimeoutError
    signal.signal(signal.SIGALRM, ring)
    signal.setitimer(signal.ITIMER_REAL, SLOWEST)
    t = time.time()
    try:
        engine._run(board, pile)
        return time.time() - t
    except TimeoutError:
        return float("inf")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def random_pile(rng, board) -> list[str] | None:
    left = dict(engine.pile_choices(board))
    if rng.random() < 0.3:
        pile = list(rng.choice([*engine.STARTER_PILES, *solver.MOX_PILES]))
    else:
        pile = [rng.choice(STAPLES if rng.random() < 0.6 else list(left)) for _ in range(5)]
        if rng.random() < 0.8 and "Thassa's Oracle" not in pile:
            pile[rng.randrange(5)] = "Thassa's Oracle"
    return pile if all(pile.count(c) <= left.get(c, 0) for c in pile) else None


def main(library: str, seconds: float) -> None:
    native.LIBRARY = pathlib.Path(library)
    n = native.Native()
    n.lib.cov_at.restype = ctypes.POINTER(ctypes.c_uint8)
    n.lib.cov_pc.restype = n.lib.cov_base.restype = ctypes.c_void_p
    size, at = n.lib.cov_n(), n.lib.cov_at()
    seen, kept, tries, end, rng = set(), [], 0, time.time() + seconds, random.Random(1)
    bucket = [0, 1] + [2] * 254  # once, or more than once
    while time.time() < end:
        spec = random_spec(rng)
        try:
            board = solver.build(spec)
        except ValueError:
            continue
        if engine.setup(board, [])[0] is None:
            continue
        n.load(board)
        for _ in range(6):
            pile = random_pile(rng, board)
            if not pile or engine.twist_problem(board, pile):
                continue
            tries += 1
            n.lib.cov_reset()
            r = n.check(pile)
            if n.lib.nodesUsed() > MOST_NODES or r["rushed"] or r["status"] == 2:
                continue
            raw = ctypes.string_at(at, size)
            hit = {i for i, c in enumerate(raw) if c}
            counts = {(i, bucket[raw[i]]) for i in hit}
            if (hit | counts) - seen:
                slow = python_time(board, pile)
                if slow < SLOWEST:
                    seen |= hit | counts
                    kept.append((spec, pile, hit, counts, slow))
    # Now drop the ones that later finds made unnecessary: branches first, then how often
    left, out = set().union(*(k[2] | k[3] for k in kept)), []
    while left:
        best = max(kept, key=lambda k: (len((k[2] | k[3]) & left), -k[4]))
        out.append(best)
        left -= best[2] | best[3]
        kept.remove(best)
    edges = set().union(*(k[2] for k in out))
    print(f"{tries} piles tried, {len(out)} kept. They reach {len(edges)} of {size} branches, and take the Python {sum(k[4] for k in out):.0f} seconds.")
    (ROOT / "tests" / "boards.json").write_text(
        "[\n" + ",\n".join(json.dumps({"spec": {k: v for k, v in s.items() if v}, "pile": p}, ensure_ascii=False) for s, p, *_ in out) + "\n]\n", encoding="utf-8")
    base = min(int(line.split("-")[0], 16) for line in open("/proc/self/maps") if library in line)
    missed = [hex(n.lib.cov_pc(i) - base) for i in range(size) if i not in edges]
    text = subprocess.run(["llvm-symbolizer", f"--obj={library}", "--functions=short", "--no-inlines", "--output-style=GNU", *missed], capture_output=True, text=True).stdout.split("\n")
    where = sorted({(int(b.rsplit(":", 1)[1].split()[0]) if b.rsplit(":", 1)[1].split()[0].isdigit() else 0, a) for a, b in zip(text[::2], text[1::2])})
    print("Not reached:", "; ".join(f"{line} {name[:40]}" for line, name in where))


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]))
