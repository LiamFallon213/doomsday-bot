"""Which piles are best in the usual Doomsday hands?

    python research/piles.py run DIR [T3] [8]    search, improve and score. It saves as it goes in DIR, so a stopped run carries on from there
    python research/piles.py report DIR [T3]     write best_piles.md, best_piles_by_deck.md and piles.csv

Name a turn or a land ("T3", "blue") to do just the hands with that in their name: the report then leaves the other rows alone. The
number is how many hands of each kind to search, if not the usual: fewer will do when piles.csv has good piles for hands like it. It
needs the compiled search (python tools/build_fast.py --test-only). Turns 1 and 2 took about three hours on two cores, and turn 3 about
two.

The kinds of hand are Liam's: turn 1, 2 or 3 with a land, Dark Ritual and Doomsday, with or without a Force of Will or Daze to
back it up, with or without Brainstorm, and the land left in hand: none, only fetches, only blue ones that can come in untapped, or both. The rest of each hand is random
cards from the real 60 (game 1), on the play or on the draw, with no spells cast before Doomsday (or only ones that replaced
themselves). The scores are Doomfish's: its chance of winning, out of 100.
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

CANTRIP = "Brainstorm"  # holding one makes for very different piles, so those hands are kinds of their own (Liam)
TURNS = {f"T{t}, {'interaction' if i else 'no interaction'}, {CANTRIP if b else 'no ' + CANTRIP}": (t, i, b) for t in (1, 2, 3) for i in (True, False) for b in (True, False)}
LANDS = ("no land", "only fetches", "blue only", "blue and fetch")
KINDS = [(head, held, play) for head in TURNS for held in LANDS for play in (True, False)]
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
# 20,000 simulated games each where you went first (`clock DECK early 20000 5`). When they did, on turn 2 on the draw, it's about 0.1 less,
# too little to matter. After one turn it's nearly always 0.
EARLY_DAMAGE = {
    "Mardu Energy": (24, 53, 14, 8, 1), "Dimir Reanimator": (41, 52, 7), "Temur Eldrazi": (60, 0, 27, 2, 9, 0, 0, 0, 2), "UBx Tempo": (46, 46, 8),
    "Mono-Red Stompy": (66, 0, 27, 1, 5, 1), "Izzet Lurrus": (23, 48, 24, 5), "Azorius Blink": (51, 49), "Mono-White Stompy": (86, 0, 9, 4, 1),
    "Simic Nadu": (35, 46, 19), "Golgari Midrange": (57, 9, 2, 20, 6, 1, 5), "Mono-Black Scam": (45, 7, 0, 28, 9, 2, 7, 2), "Izzet Affinity": (70, 16, 3, 11),
    "Dimir Doomsday": (84, 10, 6), "Izzet Tempo": (31, 59, 1, 9), "Jund Midrange": (69, 17, 8, 6), "Mono-Black Aggro": (45, 10, 13, 13, 7, 6, 4, 2),
    "Daze Shredder": (35, 13, 18, 14, 7, 7, 4, 2), "Golgari Fleshraker": (87, 2, 9, 2)}
# The same after three of its turns, when it went first. Games where you'd be dead, or where they have Atraxa, Omniscience or Marit
# Lage out or cast their own Doomsday, aren't counted.
THREE_TURNS = {
    "Mardu Energy": (2, 1, 6, 15, 9, 12, 15, 17, 8, 3, 3, 5, 1, 2, 1), "Dimir Reanimator": (12, 8, 22, 32, 12, 12, 1, 1),
    "Sneak and Show": (92, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 6), "Temur Eldrazi": (11, 0, 13, 2, 22, 3, 3, 7, 3, 10, 8, 3, 2, 3, 3, 1, 2, 2),
    "UBx Tempo": (7, 15, 22, 29, 10, 13, 1, 2), "Mono-Red Stompy": (29, 0, 31, 1, 21, 1, 10, 1, 4, 1, 1), "Izzet Lurrus": (14, 5, 22, 18, 16, 12, 8, 3, 2, 1),
    "Azorius Blink": (24, 7, 51, 8, 10), "Mono-White Stompy": (41, 0, 19, 27, 4, 0, 2, 3, 2, 1),
    "Simic Nadu": (10, 8, 6, 23, 28, 15, 6, 1, 1, 0, 0, 0, 1, 0, 0, 1), "Golgari Midrange": (21, 3, 3, 11, 20, 6, 16, 4, 3, 4, 2, 1, 3, 1, 0, 1, 1),
    "Mono-Black Scam": (16, 2, 0, 21, 9, 6, 16, 4, 4, 9, 3, 3, 3, 1, 0, 2), "Golgari Lands": (77, 0, 2, 2, 19),
    "Izzet Affinity": (29, 18, 28, 10, 1, 3, 2, 3, 3, 0, 1), "Dimir Doomsday": (59, 6, 17, 10, 7, 1), "Izzet Tempo": (17, 9, 24, 23, 10, 5, 5, 3, 1, 1),
    "Jund Midrange": (20, 10, 19, 18, 10, 11, 5, 4, 1, 1), "Mono-Black Aggro": (7, 6, 8, 14, 10, 10, 9, 8, 6, 6, 4, 4, 3, 2, 1, 1),
    "Daze Shredder": (6, 7, 10, 17, 9, 10, 9, 8, 7, 6, 3, 3, 2, 2, 1, 1), "Golgari Fleshraker": (30, 1, 24, 7, 15, 4, 6, 3, 2, 1, 2, 1, 1, 0, 1, 0, 1)}

SEARCHES, SECONDS = 3, 3     # hands of each kind to search against each of GROUPS, and for how long
ROUNDS = 3                    # how many times over to improve the best ones
TRAIN, QUICK = 40, 12         # hands to improve piles on, and how many of them for a first look
LIMIT, QUICK_LIMIT = 100_000, 30_000  # how long to think about a pile, and for a first look. A few piles on a few hands take most of the time
FINAL = 64                    # fresh hands for the final scores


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
    blue, fetch = (any(c in some for c in hand) for some in (("Watery Grave", "Darkslick Shores", "Breeding Pool"), FETCHES))
    if blue or fetch:
        return "only fetches" if not blue else "blue and fetch" if fetch else "blue only"
    return "other" if any(c in engine.LANDS for c in hand) else "no land"


def deal(rng, kind):
    """A random board of this kind, as Doomfish's form, before their deck is filled in."""
    head, held, play = kind
    turn, interaction, cantrip = TURNS[head]
    while True:
        deck = collections.Counter(engine.deck_counts(False))
        deck["Doomsday"] -= 1
        deck["Dark Ritual"] -= 1
        if turn == 1:
            lands = [land(rng, deck, BLACK, True)]
        else:  # the earlier lands came in tapped if they could, unless they had something to cast
            lands = [*(land(rng, deck, SECOND, rng.random() < 0.5) for _ in range(turn - 1)), land(rng, deck, SECOND, True)]
        names = [n for n, _ in lands]
        black = sorted((n for n in names if "B" in engine.LANDS[n]["colors"]), key=lambda n: "U" in engine.LANDS[n]["colors"])
        if not black or turn > 1 and lands[-1][0] == "Undercity Sewers":
            continue
        hand = rng.sample([c for c, n in deck.items() for _ in range(n)], 4 if play else 5)
        force = FORCE in hand and any(engine.is_blue(c) for c in hand if c != FORCE) or hand.count(FORCE) > 1
        if (CANTRIP in hand) != cantrip or (force or DAZE in hand) != interaction or not interaction and FORCE in hand or spare_land(hand) != held:
            continue
        theirs = turn - 1 if play else turn                      # the turns they've had, a land each
        names.remove(black[0])                                   # it cast Dark Ritual
        return {"timing": puzzles.TIMINGS[0][0], "life": 20 - sum(c for _, c in lands), "storm": 2, "hand": sorted(hand), "battlefield": names, "tapped": [black[0]],
                "graveyard": ["Doomsday"], "opp_lands": theirs, "opp_untapped": rng.choice([0, theirs])}


def versus(spec, deck, rng):
    """The same board against one deck, after what it has done to you and paying half your life."""
    hits = {2: EARLY_DAMAGE, 3: THREE_TURNS}.get(spec["opp_lands"], {}).get(deck, (1,))
    hits = hits[:spec["life"] - 1]  # you're still alive, and Doomsday won't kill you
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
    return search


def grade(piles, specs, limit=LIMIT):
    """[[each pile's score, or None if you're holding one of its cards] for each hand]"""
    n, out = native(), []
    n.lib.setLimit(limit)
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
    lib.setLimit(LIMIT)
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
def behind(column, best, always=False, often=0.4):
    """Points behind the best known pile, on average over the hands it fits. A pile has to fit two hands in five.
    always: count the hands it doesn't fit too, as losses."""
    if always:
        return sum(b - (v or 0) for v, b in zip(column, best)) / len(best)
    have = [b - v for v, b in zip(column, best) if v is not None]
    return sum(have) / len(have) if len(have) >= often * len(best) else 99.0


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
        """The n that do best on a few hands. The first of those hands thin them out."""
        piles, rows = [p for p in dict.fromkeys(map(tuple, piles)) if p not in seen], []
        for some, keep in ((few[:5 * len(few) // 12], 4 * n), (few[5 * len(few) // 12:], n)):
            rows += grade(piles, some, QUICK_LIMIT)
            best = [max([v or 0 for v in row] or [0]) for row in rows]
            cols = list(zip(*rows))
            order = sorted(range(len(piles)), key=lambda j: behind(cols[j], best, bool(stuck), 0.4 if keep == n else 0.01))[:keep]
            piles, rows = [piles[j] for j in order], [[row[j] for j in order] for row in rows]
        return piles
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


LIKE = {"blue only": ("blue only", "blue land"), "blue and fetch": ("blue and fetch", "blue land", "only fetches")}  # "blue land" was both, before they were split


def after_a_change(piles, tries=6):
    """The same piles once the deck list has changed: a card that's gone gives way to each of a few others, and the first few piles also
    try a Chrome Mox in every place, now that there are two."""
    has, out = engine.deck_counts(False), []
    legal = lambda p: all(p.count(c) <= has.get(c, 0) for c in p)
    for p in piles:
        gone = [i for i, c in enumerate(p) if c not in has]
        out += [p] if not gone else [[c if j in gone else x for j, x in enumerate(p)] for c in ("Chrome Mox", "Cavern of Souls", "Force of Will", "Consider")]
    out += [[*p[:i], "Chrome Mox", *p[i + 1:]] for p in out[:tries] for i in range(5)]
    return [p for p in out if legal(p)]


def cousins(kind, deck=None, most=6, changes=True):
    """The best piles so far for hands like this one, on this turn and the one before, from piles.csv: good places to start. For a deck,
    the best ones against it."""
    path, turn = pathlib.Path(__file__).resolve().parent / "piles.csv", int(kind[0][1])
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["on_the"] == ("play" if kind[2] else "draw") and r[DECKS[0]] and float(r["fits"]) >= 0.4]
    out = []
    for t in (turn, turn - 1):
        for held in LIKE.get(kind[1], (kind[1],)):
            same = [r for r in rows if r["land"] == held and r["hand"] in (f"T{t}{kind[0][2:]}", f"T{t}{kind[0][2:].rsplit(', ', 1)[0]}")]  # or from before Brainstorm had its own
            out += sorted(same, key=lambda r: -float(r[deck]) if deck else -sum(WEIGHT[d] * float(r[d]) for d in DECKS))[:most]
    known = [list(p) for p in dict.fromkeys(tuple(r["pile"].split(" / ")) for r in out)]
    return after_a_change(known) if changes else known


def run(folder, kinds, searches=SEARCHES, searches_only=False):
    folder.mkdir(parents=True, exist_ok=True)
    k = lambda *x: json.dumps(x)
    with multiprocessing.Pool(2) as pool:
        found = stage(pool, "find", find, [(kind, a, i) for i in range(searches) for kind in kinds for a in GROUPS], folder)
        if searches_only:
            return
        old = old_best()

        def starts(kind, against):
            piles = [p for i in range(searches) for p in found[k(kind, against, i)]["piles"]]
            count = collections.Counter(map(tuple, piles))
            before = old.get((kind[0], kind[1] != "no land", kind[2]))
            known = cousins(kind, None if against == FIELD else against if against in DECKS else None, 12)
            return [*([before] if before else []), *known, *(list(p) for p in engine.STARTER_PILES), *(list(p) for p, _ in count.most_common(140))]
        groups = stage(pool, "groups", climb, [(kind, a, starts(kind, a), ROUNDS) for kind in kinds for a in GROUPS], folder)
        every = {kind: [p for a in GROUPS for p in groups[k(kind, a)]["piles"]] for kind in kinds}
        # each deck also gets the best piles there were against it, instead of a search of its own: that would take four more hours
        known = {(kind, d): cousins(kind, d, 2, False)[:3] for kind in kinds for d in DECKS}
        finalists = {}
        for kind in kinds:
            piles = [p for a in GROUPS for p in groups[k(kind, a)]["piles"]] + [list(p) for p, _ in collections.Counter(tuple(p) for d in DECKS for p in known[kind, d]).most_common(14)]
            before = old.get((kind[0], kind[1] != "no land", kind[2]))
            finalists[kind] = [list(p) for p in dict.fromkeys(map(tuple, piles + ([before] if before else [])))]
        (folder / "finalists.json").write_text(json.dumps([[kind, p] for kind, p in finalists.items()]))
        stage(pool, "final", final, [(kind, d, finalists[kind]) for kind in kinds for d in DECKS], folder)
        from piles_report import load
        loaded = load(folder)[0]
        top = {kind: K.piles[K.rank(FIELD)[0]] for kind, K in loaded.items()}
        always = {kind for kind, K in loaded.items() if K.often[K.rank(FIELD)[0]] > 0.96}  # you can always build it, so there's no hand that needs a backup
        stage(pool, "backup", backup, [(kind, FIELD, [*starts(kind, FIELD), *starts(kind, BLUE), *finalists[kind]], top[kind]) for kind in kinds if kind not in always], folder)


if __name__ == "__main__":
    folder, only = pathlib.Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else ""
    if sys.argv[1] == "run":
        run(folder, [kind for kind in KINDS if only in f"{kind[0]}, {kind[1]}"], int(sys.argv[4]) if len(sys.argv) > 4 else SEARCHES)
    else:
        from piles_report import lands, write
        write(folder, only)
        lands()
