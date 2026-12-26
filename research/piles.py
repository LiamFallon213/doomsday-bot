"""Which piles are best in the usual Doomsday hands?

    python research/piles.py run DIR       search, improve and score. It saves as it goes in DIR, so a stopped run carries on from there
    python research/piles.py report DIR    write best_piles.md, best_piles_by_deck.md and piles.csv

It needs the compiled search (python tools/build_fast.py), and takes about three hours on two cores.

The kinds of hand are Liam's: turn 1 or turn 2 with a land, Dark Ritual and Doomsday, with or without a Force of Will or Daze to
back it up, and the land left in hand: none, a blue one that can come in untapped, or only fetches. The rest of each hand is random
cards from the real 60 (game 1), on the play or on the draw. The scores are the solver's: its chance of winning, out of 100.
"""
import base64
import collections
import csv
import ctypes
import json
import multiprocessing
import pathlib
import random
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from doomsday_bot import engine, fast, metagame, odds, puzzles, solver  # noqa: E402

TURNS = {f"T{t}, {'interaction' if i else 'no interaction'}": (t, i) for t in (1, 2) for i in (True, False)}
KINDS = [(head, held, play) for head in TURNS for held in ("no land", "blue land", "only fetches") for play in (True, False)]
MARDU, REANIMATOR, BLUE, FIELD = "Mardu Energy", "Dimir Reanimator", "blue decks", "whole metagame"
GROUPS = (MARDU, REANIMATOR, BLUE, FIELD)
DECKS = [d["name"] for d in metagame.DECKS]
WEIGHT = {d["name"]: metagame.TIER_WEIGHTS[d["tier"]] for d in metagame.DECKS}
BLUES = {d["name"] for d in metagame.DECKS if odds.SPELL_COUNTERS & odds.counts(d, False).keys()}
CARDS = sorted(set(engine.deck_counts(False)) - {"Doomsday"})

BLACK = {"Watery Grave": 4, "Darkslick Shores": 4, "Swamp": 1, "fetch": 8}      # lands that cast Dark Ritual, by copies
SECOND = {**BLACK, "Breeding Pool": 1, "Undercity Sewers": 1}
FETCHES = ("Polluted Delta", "Flooded Strand", "Scalding Tarn")
FORCE, DAZE, ORACLE = "Force of Will", "Daze", "Thassa's Oracle"
# How often each deck has already done 0, 1, 2, ... damage when you cast Doomsday after two of its turns, in percent, from
# 20,000 simulated games each. After one turn it's nearly always 0.
EARLY_DAMAGE = {
    "Mardu Energy": (24, 53, 14, 8, 1), "Dimir Reanimator": (41, 52, 7), "Temur Eldrazi": (60, 0, 27, 2, 9, 0, 0, 0, 2), "UBx Tempo": (46, 46, 8),
    "Mono-Red Stompy": (66, 0, 27, 1, 5, 1), "Izzet Lurrus": (23, 48, 24, 5), "Azorius Blink": (51, 49), "Mono-White Stompy": (86, 0, 9, 4, 1),
    "Simic Nadu": (35, 46, 19), "Golgari Midrange": (57, 9, 2, 20, 6, 1, 5), "Mono-Black Scam": (45, 7, 0, 28, 9, 2, 7, 2), "Izzet Affinity": (70, 16, 3, 11),
    "Dimir Doomsday": (84, 10, 6), "Izzet Tempo": (31, 59, 1, 9), "Jund Midrange": (69, 17, 8, 6), "Mono-Black Aggro": (45, 10, 13, 13, 7, 6, 4, 2),
    "Daze Shredder": (35, 13, 18, 14, 7, 7, 4, 2), "Golgari Fleshraker": (87, 2, 9, 2)}

SEARCHES, SECONDS = 24, 3     # hands of each kind to search against each of GROUPS, and for how long
TRAIN, QUICK = 40, 12         # hands to improve piles on, and how many of them for a first look
FINAL = 100                   # fresh hands for the final scores


# --- random hands ----------------------------------------------------------------------------------------------------
def pick(rng, weights):
    return rng.choices(list(weights), list(weights.values()))[0]


def land(rng, deck, weights, untapped):
    """Put a land from the deck into play: (what it is once it's there, the life it cost)."""
    while True:
        name = pick(rng, weights)
        real = rng.choices(FETCHES, [deck[f] for f in FETCHES])[0] if name == "fetch" else name
        if deck[real] <= 0 or name == "fetch" and deck["Watery Grave"] <= 0:
            continue
        deck[real] -= 1
        cost = 0
        if name == "fetch":
            deck["Watery Grave"] -= 1
            name, cost = "Watery Grave", 1
        return name, cost + 2 * (untapped and engine.LANDS[name]["kind"] == "shock")


def spare_land(hand):
    """The kind of land left in hand. Hands where it's only a Swamp, Undercity Sewers or Cavern of Souls aren't in any kind."""
    if any(c in ("Watery Grave", "Darkslick Shores", "Breeding Pool") for c in hand):
        return "blue land"
    if any(c in FETCHES for c in hand):
        return "only fetches"
    return "other" if any(c in engine.LANDS for c in hand) else "no land"


def deal(rng, kind):
    """A random board of this kind, as the Solver tab's form, before their deck is filled in."""
    head, held, play = kind
    turn, interaction = TURNS[head]
    while True:
        deck = collections.Counter(engine.deck_counts(False))
        deck["Doomsday"] -= 1
        deck["Dark Ritual"] -= 1
        if turn == 1:
            lands = [land(rng, deck, BLACK, True)]
        else:  # the first land came in tapped if it could, unless it had something to cast
            lands = [land(rng, deck, SECOND, rng.random() < 0.5), land(rng, deck, SECOND, True)]
        names = [n for n, _ in lands]
        black = sorted((n for n in names if "B" in engine.LANDS[n]["colors"]), key=lambda n: "U" in engine.LANDS[n]["colors"])
        if not black or turn == 2 and lands[1][0] == "Undercity Sewers":
            continue
        hand = rng.sample([c for c, n in deck.items() for _ in range(n)], 4 if play else 5)
        force = FORCE in hand and any(engine.is_blue(c) for c in hand if c != FORCE) or hand.count(FORCE) > 1
        if (force or DAZE in hand) != interaction or not interaction and FORCE in hand or spare_land(hand) != held:
            continue
        theirs = turn - 1 if play else turn                      # the turns they've had, a land each
        names.remove(black[0])                                   # it cast Dark Ritual
        return {"timing": puzzles.TIMINGS[0][0], "life": 20 - sum(c for _, c in lands), "storm": 2, "hand": sorted(hand), "battlefield": names, "tapped": [black[0]],
                "graveyard": ["Doomsday"], "opp_lands": theirs, "opp_untapped": rng.choice([0, theirs])}


def versus(spec, deck, rng):
    """The same board against one deck, after what it has done to you and paying half your life."""
    hits = EARLY_DAMAGE.get(deck, (1,)) if spec["opp_lands"] == 2 else (1,)
    return {**spec, "opp_deck": deck, "life": (spec["life"] - rng.choices(range(len(hits)), hits)[0]) // 2}


def opponent(rng, against):
    """A deck from this group, by tier. A deck's own name is just that deck."""
    pool = [d for d in DECKS if against == FIELD or against == BLUE and d in BLUES] or [against]
    return rng.choices(pool, [WEIGHT[d] for d in pool])[0]


def fits(pile, spec):
    left = dict(engine.pile_choices({**spec, "postboard": False}))
    return all(pile.count(c) <= left.get(c, 0) for c in pile)


def hands(use, kind, against, n, stuck=None):
    """n boards of this kind. stuck: only hands where you can't build this pile."""
    out, i = [], 0
    while len(out) < n:
        rng = random.Random(f"{use} {kind} {i}")
        spec = deal(rng, kind)
        if not stuck or not fits(stuck, spec):
            out.append(versus(spec, opponent(random.Random(f"{use} {against} {kind} {i}"), against), rng))
        i += 1
    return out


# --- the compiled search -----------------------------------------------------------------------------------------------
search = None


def native():
    global search
    if search is None:
        from native import Native
        search = Native()
        search.lib.setLimit(100_000)
    return search


def grade(piles, specs):
    """[[each pile's score, or None if you're holding one of its cards] for each hand]"""
    n, out = native(), []
    for spec in specs:
        board = solver.build(spec)
        left = dict(engine.pile_choices(board))
        n.load(board)
        out.append([round(100 * n.check(p, 0, False).get("chance", 0.0), 2) if all(p.count(c) <= left.get(c, 0) for c in p) else None for p in piles])
    return out


def find(job):
    """The best piles for one hand."""
    kind, against, i = job
    spec = hands("find", kind, against, i + 1)[i]
    n, s = native(), solver.Compiled(solver.build(spec))
    plan, lib = s.plan(), n.lib
    n.put(base64.b64decode(plan["boards"][0]))
    lib.load(0)
    n.put(base64.b64decode(plan["search"]))
    lib.plan(0, 1)
    lib.setTieBreak(0)
    found, top, end = {}, 0, time.monotonic() + SECONDS
    while time.monotonic() < end:
        got = lib.step(float(max(0, top - 4)), float(top))
        if got > 0:
            k = lib.take()
            raw = ctypes.string_at(n.at, 8 * k)
            for j in range(k):
                found[raw[8 * j:8 * j + 5]] = raw[8 * j + 5]
                top = max(top, raw[8 * j + 5])
        elif got < 0:
            break
    best = sorted(((v, fast.names(p)) for p, v in found.items() if v >= top - 3), key=lambda x: (-x[0], x[1]))
    keep = best[:10] + random.Random(str(job)).sample(best[10:], min(10, len(best[10:])))
    return {"job": job, "deck": spec["opp_deck"], "hand": spec["hand"], "best": top, "tried": int(lib.triedSoFar()), "piles": [p for _, p in keep]}


# --- improving them ------------------------------------------------------------------------------------------------------
def behind(column, best, always=False):
    """Points behind the best known pile, on average over the hands it fits. A pile has to fit two hands in five.
    always: count the hands it doesn't fit too, as losses."""
    if always:
        return sum(b - (v or 0) for v, b in zip(column, best)) / len(best)
    have = [b - v for v, b in zip(column, best) if v is not None]
    return sum(have) / len(have) if len(have) >= 0.4 * len(best) else 99.0


def climb(job):
    """Start from the piles the search found for this kind of hand, and try every one-card change and swap over many hands."""
    kind, against, starts, rounds, *stuck = job
    train, seen = hands("train", kind, against, TRAIN if against in GROUPS else TRAIN // 2, *stuck), {}
    began, few = time.monotonic(), train[:QUICK if against in GROUPS else QUICK // 2]

    def full(piles):
        new = [p for p in map(tuple, piles) if p not in seen]
        for p, *scores in zip(new, *grade(new, train)) if new else ():
            seen[p] = scores

    def order():
        best = [max(v[i] or 0 for v in seen.values()) for i in range(len(train))]
        return sorted(seen, key=lambda p: behind(seen[p], best, bool(stuck)))

    def shortlist(piles, n):
        piles = [p for p in dict.fromkeys(map(tuple, piles)) if p not in seen]
        rows = grade(piles, few)
        best = [max([v or 0 for v in row] or [0]) for row in rows]
        cols = list(zip(*rows))
        return [piles[j] for j in sorted(range(len(piles)), key=lambda j: behind(cols[j], best, bool(stuck)))[:n]]
    full(shortlist(starts, 24))
    tried = set()
    for _ in range(rounds):
        base = next((p for p in order()[:3] if p not in tried), None)
        if base is None:
            break
        tried.add(base)
        near = [(*base[:i], c, *base[i + 1:]) for i in range(5) for c in CARDS if c != base[i]]
        near += [tuple(base[{i: j, j: i}.get(k, k)] for k in range(5)) for i in range(5) for j in range(i)]
        full(shortlist(near, 10))
    return {"job": [kind, against], "piles": [list(p) for p in order()[:4]], "looked": len(seen), "seconds": round(time.monotonic() - began)}


def backup(job):
    """The best pile for the hands where you can't build this one: [pile, a runner-up] and their scores on fresh hands like that."""
    kind, _, starts, best = job
    began, piles = time.monotonic(), climb((kind, FIELD, starts, 6, best))["piles"][:3]
    specs = hands("backup", kind, FIELD, FINAL, best)
    return {"job": [kind, FIELD], "for": best, "piles": piles, "decks": [s["opp_deck"] for s in specs], "scores": grade(piles, specs), "seconds": round(time.monotonic() - began)}


def final(job):
    """The finalists of one kind of hand on hands they weren't chosen on, against every deck."""
    kind, deck, piles = job
    specs = hands("final", kind, deck, FINAL)
    return {"job": [kind, deck], "scores": grade(piles, specs), "life": [s["life"] for s in specs]}


# --- running it ------------------------------------------------------------------------------------------------------------
def stage(pool, name, function, jobs, folder):
    """Every job's result, from the file or by doing it now."""
    path = folder / f"{name}.jsonl"
    done = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    key = lambda j: json.dumps(j if name == "find" else j[:2])
    have = {json.dumps(r["job"]) for r in done}
    todo = [j for j in jobs if key(j) not in have]
    began = time.monotonic()
    with path.open("a") as f:
        for i, r in enumerate(pool.imap_unordered(function, todo), 1):
            done.append(json.loads(json.dumps(r)))
            f.write(json.dumps(r) + "\n")
            f.flush()
            if i % max(1, len(todo) // 40) == 0 or i == len(todo):
                spent = time.monotonic() - began
                print(f"{name}: {i} of {len(todo)}, {spent / 60:.0f} min, about {spent / i * (len(todo) - i) / 60:.0f} left", flush=True)
    return {json.dumps(r["job"]): r for r in done}


def old_best():
    """The best all-round piles from the last study (best_piles.md before this one): {(turn and interaction, land?, on the play?): pile}."""
    path = pathlib.Path(sys.argv[2]) / "old_piles.csv"
    scores = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(path.open()) if path.exists() else ():
        if r["score"]:
            scores[r["class"], r["on_the"] == "play"][r["pile"]].append(float(r["score"]))
    out = {}
    for (cls, play), piles in scores.items():
        head, has = cls.rsplit(", ", 1)
        most = max(map(len, piles.values()))
        best = max((p for p in piles if len(piles[p]) >= 0.4 * most), key=lambda p: sum(piles[p]) / len(piles[p]))
        out[head, has == "land", play] = best.split(" / ")
    return out


def run(folder):
    folder.mkdir(parents=True, exist_ok=True)
    k = lambda *x: json.dumps(x)
    with multiprocessing.Pool(2) as pool:
        found = stage(pool, "find", find, [(kind, a, i) for i in range(SEARCHES) for kind in KINDS for a in GROUPS], folder)
        old = old_best()

        def starts(kind, against):
            piles = [p for i in range(SEARCHES) for p in found[k(kind, against, i)]["piles"]]
            count = collections.Counter(map(tuple, piles))
            before = old.get((kind[0], kind[1] != "no land", kind[2]))
            return [*([before] if before else []), *(list(p) for p in engine.STARTER_PILES), *(list(p) for p, _ in count.most_common(140))]
        groups = stage(pool, "groups", climb, [(kind, a, starts(kind, a), 6) for kind in KINDS for a in GROUPS], folder)
        every = {kind: [p for a in GROUPS for p in groups[k(kind, a)]["piles"]] for kind in KINDS}
        decks = stage(pool, "decks", climb, [(kind, d, [*every[kind], *starts(kind, BLUE if d in BLUES else FIELD)[:40]], 3) for kind in KINDS for d in DECKS if d not in GROUPS], folder)
        finalists = {}
        for kind in KINDS:
            piles = [p for a in GROUPS for p in groups[k(kind, a)]["piles"]] + [p for d in DECKS if d not in GROUPS for p in decks[k(kind, d)]["piles"][:2]]
            before = old.get((kind[0], kind[1] != "no land", kind[2]))
            finalists[kind] = [list(p) for p in dict.fromkeys(map(tuple, piles + ([before] if before else [])))]
        (folder / "finalists.json").write_text(json.dumps([[kind, p] for kind, p in finalists.items()]))
        stage(pool, "final", final, [(kind, d, finalists[kind]) for kind in KINDS for d in DECKS], folder)
        from piles_report import load
        kinds, _ = load(folder)
        top = {kind: K.piles[K.rank(FIELD)[0]] for kind, K in kinds.items()}
        stage(pool, "backup", backup, [(kind, FIELD, [*starts(kind, FIELD), *starts(kind, BLUE), *finalists[kind]], top[kind]) for kind in KINDS], folder)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(pathlib.Path(sys.argv[2]))
    else:
        from piles_report import write
        write(pathlib.Path(sys.argv[2]))
