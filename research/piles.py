"""Which piles are best in the usual Doomsday hands?

    pypy3 research/piles.py find 3                                              search a few hands of each kind for good piles
    pypy3 research/piles.py score 14 main "Mardu Energy+Blue" /tmp/main.csv     score /tmp/candidates.json on 14 hands of each kind
    pypy3 research/piles.py improve 0 /tmp/improved.json /tmp/main.csv          improve the best, and score them on fresh hands
    pypy3 research/piles.py cross 0 /tmp/improved.json /tmp/all.json            and against every opponent, the whole metagame too
    python research/piles.py report 0 /tmp/all.json                             write best_piles.md and piles.csv

The classes are Liam's: turn 1 or turn 2 with a land, Dark Ritual and Doomsday, with or without a Force of Will or Daze
to back it up, and with or without another land in hand. The rest of each hand is random cards from the real
60 (game 1), and you're on the play half the time. The scores are the solver's: its chance of winning, out of 100.
"""
import collections
import csv
import json
import multiprocessing
import pathlib
import random
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import engine, puzzles, solver  # noqa: E402

FOUND, SCORES = pathlib.Path("/tmp/piles_found.json"), ROOT / "research" / "piles.csv"
CLASSES = {  # name: (the turn Doomsday is cast, interaction, a land left in hand)
    f"T{t}, {'interaction' if i else 'no interaction'}, {'land' if l else 'no land'}": (t, i, l)
    for t in (1, 2) for i in (True, False) for l in (True, False)}
# The hands with a land again, by what kind of land it is: it changes which pile is best
SPLIT = {f"T{t}, {'interaction' if i else 'no interaction'}, {kind}": (t, i, kind) for t in (1, 2) for i in (True, False) for kind in ("blue land", "only fetches")}
AGAINST = ("Mardu Energy", "Blue", "")          # "" is the whole metagame, by tier
BLACK = {"Watery Grave": 4, "Darkslick Shores": 4, "Swamp": 1, "fetch": 8}      # lands that cast Dark Ritual, by copies
SECOND = {**BLACK, "Breeding Pool": 1, "Undercity Sewers": 1}
LOOK = 2000   # positions per pile when scoring: on average within half a point of the solver's longer look, and much faster
FAR = 15
PATIENT = True  # win slower when that's safer. The solver's own scores always take the fastest win
FETCHES = ("Polluted Delta", "Flooded Strand", "Scalding Tarn")
FORCE, DAZE = "Force of Will", "Daze"


def spare_land(hand):
    """The kind of land left in hand: a blue one that can come in untapped, only fetches (or a fetch and an off-color land), or neither."""
    if any(c in ("Watery Grave", "Darkslick Shores", "Breeding Pool") for c in hand):
        return "blue land"
    return "only fetches" if any(c in FETCHES for c in hand) else ""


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


def deal(rng, cls, against):
    """A random board of this class, as the Solver tab's form."""
    turn, interaction, want_land = {**CLASSES, **SPLIT}[cls]
    while True:
        deck = collections.Counter(engine.deck_counts(False))
        deck["Doomsday"] -= 1
        deck["Dark Ritual"] -= 1
        play = rng.random() < 0.5
        if turn == 1:
            lands = [land(rng, deck, BLACK, True)]
        else:  # the first land came in tapped if it could, unless it had something to cast
            lands = [land(rng, deck, SECOND, rng.random() < 0.5), land(rng, deck, SECOND, True)]
        names = [n for n, _ in lands]
        black = sorted((n for n in names if "B" in engine.LANDS[n]["colors"]), key=lambda n: "U" in engine.LANDS[n]["colors"])
        if not black or turn == 2 and lands[1][0] == "Undercity Sewers":
            continue
        cards = [c for c, n in deck.items() for _ in range(n)]
        hand = rng.sample(cards, 4 if play else 5)
        force = FORCE in hand and any(engine.is_blue(c) for c in hand if c != FORCE) or hand.count(FORCE) > 1
        if (force or DAZE in hand) != interaction or not interaction and FORCE in hand:
            continue
        if spare_land(hand) != want_land if isinstance(want_land, str) else any(c in engine.LANDS for c in hand) != want_land:
            continue
        theirs = turn - 1 if play else turn                      # the turns they've had, a land each
        hits = rng.choice([1, 2, 3]) if against == "Mardu Energy" and theirs == 2 else 0
        total = 20 - sum(c for _, c in lands) - hits
        names.remove(black[0])                                   # it cast Dark Ritual
        return {"timing": puzzles.TIMINGS[0][0], "life": total // 2, "storm": 2, "hand": sorted(hand), "battlefield": names, "tapped": [black[0]],
                "graveyard": ["Doomsday"], "opp_deck": against, "opp_in_play": [], "opp_holding": "", "opp_lands": theirs,
                "opp_untapped": rng.choice([0, theirs]), "opp_gy_lands": 0, "postboard": False, "twist": "", "play": play}


def boards(kind, n, against=AGAINST, classes=tuple(CLASSES)):
    """In rounds, one hand of every class at a time, so a run that's stopped early is still balanced."""
    for i in range(n):
        for cls in classes:
            for them in against:                                 # the same hands against every deck
                yield cls, them, i, deal(random.Random(f"{kind} {cls} {i}"), cls, them)


def find(job, seconds=10):
    cls, against, i, spec = job
    s = solver.Solver(solver.build(spec))
    end = time.monotonic() + seconds
    while time.monotonic() < end and not s.finished:
        s.step(0.5)
    good = [(t, p) for t, p, _ in s.found.values() if t >= s.best - 12]
    return {"class": cls, "against": against, "spec": spec, "best": s.best, "tried": s.tried, "piles": sorted(good, reverse=True)[:150]}


def score(job):
    """Every candidate on one board. They share a checker, which remembers positions it has already worked out.
    A pile too slow to come within FAR points of the best one, even if they have nothing, only gets that rough limit."""
    cls, against, i, spec, piles = job
    board, start = solver.build(spec), time.monotonic()
    left, out, checker, todo, best = dict(engine.pile_choices(board)), [""] * len(piles), None, [], 0.0

    def ready(ctx):
        nonlocal checker
        if checker is None or len(checker.memo) + len(checker.turns) + len(checker.followed) > solver.REMEMBER:
            checker = engine.Checker(ctx)
            checker.patient = PATIENT
        checker.nodes, checker.limit, checker.rushed = 0, LOOK, False
        return checker

    for j, pile in enumerate(piles):
        if all(pile.count(c) <= left.get(c, 0) for c in pile):      # or you're already holding one of its cards
            (st, ctx), _, _ = engine.setup(board, pile)
            try:
                c = ready(ctx)
                c.limit = engine.NODE_LIMIT
                most = 100 * c.plain(("you", st), last=ctx.last)
            except engine.TooBig:
                most = 100.0
            todo.append((most, j, st, ctx))
    for most, j, st, ctx in sorted(todo, key=lambda t: (-t[0], t[1])):
        if most < best - FAR:
            out[j] = round(max(0.0, min(most, best - FAR)), 1)
            continue
        try:
            chance = 100 * ready(ctx).best_line(engine.replace(st, live=tuple(sorted(ctx.odds.names))))[0] if most else 0.0
        except engine.TooBig:
            chance = 0.0
        best = max(best, chance)
        out[j] = round(chance, 1)
    return cls, against, i, spec, out, time.monotonic() - start


SWAPS = ["Thassa's Oracle", "Brainstorm", "Thought Scour", "Consider", "Narcomoeba", "Unearth", "Ponder", "Demonic Tutor", "Mystical Tutor", "Treasure Cruise",
         "Dark Ritual", "Chrome Mox", "Deathrite Shaman", "Daze", "Force of Will", "Watery Grave", "Polluted Delta", "Cavern of Souls", "Undercity Sewers",
         "Darkslick Shores", "Swamp"]


def hands(cls, play, against, n, seed):
    """n boards of one class, all on the play or all on the draw."""
    out, i = [], 0
    while len(out) < n:
        spec = deal(random.Random(f"{seed} {cls} {i}"), cls, against)
        i += 1
        if spec["play"] == play:
            out.append(spec)
    return out


def grade(piles, specs, look, patient=(False,), far=15):
    """[[score of each pile] for each board], with the better of the two ways to play it when both are asked for."""
    global LOOK, PATIENT, FAR
    LOOK, FAR, out = look, far, []
    for spec in specs:
        got = []
        for PATIENT in patient:
            got.append(score(("", spec["opp_deck"], 0, spec, piles))[4])
        out.append([max((g[j] for g in got if g[j] != ""), default=None) for j in range(len(piles))])
    return out


def improve(job):
    """Start from the best piles for one kind of hand, and try every one-card change and swap on several hands."""
    cls, play, against, starts, rounds = job
    began, train, seen = time.monotonic(), hands(cls, play, against, 8, "train"), {}

    def value(row_scores, best):  # points behind the best known pile on each hand it can be built for
        have = [b - v for v, b in zip(row_scores, best) if v is not None]
        return sum(have) / len(have) if len(have) >= len(best) / 2 else 99.0

    def full(piles):
        new = [p for p in piles if tuple(p) not in seen]
        for p, *scores in zip(new, *grade(new, train, 12000, far=25)) if new else ():
            seen[tuple(p)] = scores

    def order():
        best = [max((v[i] or 0) for v in seen.values()) for i in range(len(train))]
        return sorted(seen, key=lambda p: value(seen[p], best))
    full(starts)
    tried = set()
    for _ in range(rounds):
        base = next((p for p in order()[:3] if p not in tried), None)
        if base is None:
            break
        tried.add(base)
        near = [[*base[:i], c, *base[i + 1:]] for i in range(5) for c in SWAPS if c != base[i]]
        for i in range(5):
            for j in range(i):
                q = list(base)
                q[i], q[j] = q[j], q[i]
                near.append(q)
        near = [p for p in near if tuple(p) not in seen]
        quick = grade(near, train[::2], 3000)
        best = [max(v or 0 for v in row) for row in quick]
        cols = list(zip(*quick))
        full([near[j] for j in sorted(range(len(near)), key=lambda j: value(cols[j], best))[:8]])
    final = [list(p) for p in order()[:6]]
    test = hands(cls, play, against, 12, "test")
    return {"class": cls, "play": play, "against": against, "piles": final, "hands": test, "scores": grade(final, test, 12000, (False, True), far=200),
            "seconds": round(time.monotonic() - began)}


def cross(job):
    """The finalists of one kind of hand from every matchup, scored against all three on the same fresh hands."""
    cls, play, piles, known = job
    began, out = time.monotonic(), []
    for against in AGAINST:
        test = hands(cls, play, against, 16 if against else 10, "test")
        have = known.get(against, {})
        todo = [p for p in piles if tuple(p) not in have]
        rows = grade(todo, test, 12000, (False, True), far=200) if against and todo else grade(todo, test, 6000, far=200) if todo else [[] for _ in test]
        col = {**have, **{tuple(p): [row[j] for row in rows] for j, p in enumerate(todo)}}
        out.append({"class": cls, "play": play, "against": against, "piles": piles, "hands": test, "scores": [[col[tuple(p)][i] for p in piles] for i in range(len(test))]})
    return out, round(time.monotonic() - began)


def rank_final(r):
    """The finalists of one kind of hand on hands they weren't chosen on: [(index, average, points behind the best, how often it fits)], best first."""
    out = []
    for j in range(len(r["piles"])):
        have = [(row[j], max(v or 0 for v in row)) for row in r["scores"] if row[j] is not None]
        if have:
            out.append((j, round(sum(v for v, _ in have) / len(have), 1), round(sum(b - v for v, b in have) / len(have), 1), round(len(have) / len(r["scores"]), 2)))
    return sorted(out, key=lambda k: (k[3] < 0.4, k[2]))


def all_round(three):
    """[(index, points behind the best on average over the matchups, how often it fits)], best first."""
    ranks = [{k[0]: k for k in rank_final(r)} for r in three]
    out = [(j, sum(k[j][2] for k in ranks) / len(ranks), ranks[0][j][3]) for j in range(len(three[0]["piles"])) if all(j in k for k in ranks)]
    return sorted(out, key=lambda k: (k[2] < 0.4, k[1]))


def run_improve(pool, jobs):
    done = []
    for r in pool.imap_unordered(improve, jobs):
        done.append(r)
        pathlib.Path(sys.argv[3]).write_text(json.dumps(done))
        k = rank_final(r)[0]
        print(len(done), "of", len(jobs), r["class"], "| play" if r["play"] else "| draw", "|", r["against"], r["seconds"], "s |", ", ".join(r["piles"][k[0]]), k[1:], flush=True)


def load(path=SCORES):
    """[{class, against, hand, ..., scores: {pile: points or None if you hold one of its cards}, best}]"""
    rows = list(csv.reader(open(path)))
    head, out = rows[0], []
    for r in rows[1:]:
        if len(r) != len(head):
            continue
        d = dict(zip(head[:10], r[:10]))
        d["scores"] = {p: float(v) if v else None for p, v in zip(head[10:], r[10:])}
        d["hand"] = d["hand"].split(" / ")
        d["best"] = max(v for v in d["scores"].values() if v is not None)
        out.append(d)
    return out


def rate(pile, rows):
    """(average score, average points behind the best pile for the same hand, share of hands you can build it on)"""
    use = [r for r in rows if r["scores"][pile] is not None]
    if not use:
        return 0.0, 99.0, 0.0
    return sum(r["scores"][pile] for r in use) / len(use), sum(r["best"] - r["scores"][pile] for r in use) / len(use), len(use) / len(rows)


def ranked(rows, least=0.4):
    """Piles by how close they stay to the best one, among those you can build often enough."""
    return sorted((p for p in rows[0]["scores"] if rate(p, rows)[2] >= least), key=lambda p: rate(p, rows)[1])


def to_learn(rows, n):
    """The set of n piles that does best if you always pick the right one of them: [(pile, points behind the best so far)]."""
    out, have = [], [0.0] * len(rows)
    for _ in range(n):
        p = max(rows[0]["scores"], key=lambda p: sum(max(h, r["scores"][p] or 0) for h, r in zip(have, rows)))
        have = [max(h, r["scores"][p] or 0) for h, r in zip(have, rows)]
        out.append((p, sum(r["best"] - h for r, h in zip(rows, have)) / len(rows)))
    return out


def report(done):
    out, say = [], lambda *x: out.extend(x)

    def table(head, body):
        say("| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(str, r)) + " |" for r in body), "")
    cell = {(r["class"], r["play"], r["against"]): r for r in done}
    say("# The best Doomsday piles for common hands", "",
        "Game 1 with Dimir Doomsday, cast off a land and a Dark Ritual. T1 and T2 are the turn you cast it. On T2 you have one more land, untapped.", "",
        "- **Interaction** means Daze, or Force of Will with a blue card to exile. **Land** means a land left in hand.",
        "- The rest of each hand is random cards from the real 60: four on the play, five on the draw.",
        "- **Score** is the solver's chance of winning, out of 100, averaged over 12 hands (8 against the whole field) that weren't used to pick the piles. It takes a slower win when that's safer, which the "
        "Solver tab doesn't, so a few scores are higher here.",
        "- **Behind** is how far the pile is from the best of the finalists on the same hand, on average.",
        "- **Fits** is how often you can build it. You can't if you're already holding one of its cards.", "")
    say("## The best all-round pile", "", "The one that stays closest to the best over all three opponents, counted equally, with its score against each.", "")
    body = []
    for cls in CLASSES:
        for play in (True, False):
            three = [cell[cls, play, a] for a in AGAINST if (cls, play, a) in cell]
            for n, (j, behind, fits) in enumerate(all_round(three)[:2] if len(three) == 3 else ()):
                by = {r["against"]: dict((k[0], k[1]) for k in rank_final(r)) for r in three}
                body.append(["" if n else cls, "" if n else "play" if play else "draw", ", ".join(three[0]["piles"][j]), *(f"{by[a].get(j, 0):.0f}" for a in AGAINST), f"{behind:.0f}", f"{100 * fits:.0f}%"])
    table(["Hand", "On the", "Best two piles, top card first", "Mardu", "Blue", "Whole metagame", "Behind", "Fits"], body)
    say("### Found afterwards", "",
        "**T1, interaction, land: the last card depends on the land you're holding** (Liam's question). Thought Scour, Thassa's Oracle, Cavern of Souls, Unearth, then:", "",
        "- **Thassa's Oracle if you hold a blue land that can come in untapped** (Watery Grave, Darkslick Shores, Breeding Pool). Against Mardu / blue / the whole metagame it scores 99 / 83 / 88 on the play "
        "and 86 / 72 / 75 on the draw. With Watery Grave last it's 99 / 80 / 76 and 86 / 68 / 64.",
        "- **Watery Grave if your only lands are fetches**, because the fetch needs something to find. It scores 87 / 70 / 66 on the play and 74 / 73 / 81 on the draw, against 56 / 58 / 52 and 43 / 63 / 66 with Oracle last.", "",
        "That's from 44 fresh hands on the play and 44 on the draw (24 each for the whole metagame), counting the ones where both piles fit.", "")
    for against, name in (("Mardu Energy", "Mardu Energy"), ("Blue", "blue decks"), ("", "the whole metagame")):
        say(f"## Against {name}", "")
        body = []
        for cls in CLASSES:
            for play in (True, False):
                r = cell.get((cls, play, against))
                for n, (j, avg, behind, fits) in enumerate(rank_final(r)[:3] if r else ()):
                    body.append(["" if n else cls, "" if n else "play" if play else "draw", n + 1, ", ".join(r["piles"][j]), f"{avg:.0f}", f"{behind:.0f}", f"{100 * fits:.0f}%"])
        table(["Hand", "On the", "", "Pile, top card first", "Score", "Behind", "Fits"], body)
    say("## How they were found", "",
        "1. The solver searched 78 random hands for good piles, against Mardu Energy, blue decks and the whole metagame. That gave 143 candidates.",
        "2. Every candidate was scored on 14 hands of each kind, against Mardu Energy and blue decks.",
        "3. For each kind of hand, on the play and on the draw, the best few were improved: every one-card change and every swap of two cards was tried on 8 hands, up to three times over.",
        "4. The best five from each matchup were scored again on fresh hands, against all three opponents. Those are the scores above.", "",
        "## What to keep in mind", "",
        "- With 12 hands each, piles within about 3 points of each other are a tie.",
        "- A pile that fits less often is only scored on the hands where it fits, so compare it by Behind, not by Score.",
        "- Your Force of Will and Daze can stop their discard, removal and counterspells here, but they aren't counted as slowing down how soon they kill you. That makes hands with interaction a little better than they look.",
        "- Against Mardu Energy, how soon they kill you and what they have comes from simulated games (mardu_energy_data.md). Half of the Strip Mine number is a judgement call.",
        "- Against blue decks and the whole metagame, how soon they kill you is an estimate, and what they have comes from counting cards in their lists.",
        "- Nothing else is in play: no Deathrite Shaman, and any turn-one cantrip is taken to have replaced itself.",
        "- When they stop a piece of the pile, it looks three turns ahead for another way to win.",
        "- With Daze as your only interaction, scores for piles that give them two turns are a little generous: they may be able to pay for it by then.", "",
        "Every hand and score is in `research/piles.csv`. `python research/piles.py` says how to run it again.", "")
    return "\n".join(out)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 0
    with multiprocessing.Pool(2) as pool:
        if what == "find":
            out = []
            for r in pool.imap_unordered(find, boards(*([sys.argv[3], n, ("Mardu Energy", "Blue"), [c for c in CLASSES if c.startswith("T1")]] if len(sys.argv) > 3 else ["find", n]))):
                out.append(r)
                print(len(out), r["class"], "|", r["against"] or "any", "| best", r["best"], "of", r["tried"], r["piles"][0][1] if r["piles"] else "", flush=True)
            FOUND.with_stem(sys.argv[3] if len(sys.argv) > 3 else FOUND.stem).write_text(json.dumps(out))
        elif what == "improve":
            rows = [r for p in sys.argv[4:] for r in load(p)]
            jobs = []
            for cls in CLASSES:
                for play in (True, False):
                    for against in ("Mardu Energy", "Blue"):
                        use = [r for r in rows if r["class"] == cls and r["against"] == against]
                        same = [r for r in use if (r["on_the_play"] == "1") == play]
                        starts = dict.fromkeys([*ranked(same)[:4], *ranked(use)[:3], *(p for p, _ in to_learn(same, 3)),
                                                "Undercity Sewers / Thassa's Oracle / Unearth / Thassa's Oracle / Cavern of Souls"])
                        jobs.append((cls, play, against, [p.split(" / ") for p in starts], 3))
            run_improve(pool, jobs)
        elif what == "split":                                        # from the finalists of the same hands before the split
            before = {(r["class"], r["play"], r["against"]): r for r in json.loads(pathlib.Path(sys.argv[4]).read_text())}
            jobs = []
            for cls, (t, i, _) in SPLIT.items():
                old = next(c for c, v in CLASSES.items() if v == (t, i, True))
                for play in (True, False):
                    for against in ("Blue", "Mardu Energy"):
                        r = before[old, play, against]
                        top = [r["piles"][k[0]] for k in rank_final(r)[:6]] + [p for a in AGAINST for p in [before[old, play, a]["piles"][rank_final(before[old, play, a])[0][0]]]]
                        starts = {tuple(p): None for p in top} | {(*p[:4], c): None for p in top[:2] for c in ("Thassa's Oracle", "Watery Grave", "Cavern of Souls") if (*p[:4], c).count("Thassa's Oracle") < 3}
                        jobs.append((cls, play, against, [list(p) for p in starts], 2))
            run_improve(pool, jobs)
        elif what == "score":
            piles = json.loads(pathlib.Path("/tmp/candidates.json").read_text())
            with open(sys.argv[5], "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["class", "against", "hand_number", "on_the_play", "life", "hand", "untapped", "tapped", "their_lands", "their_untapped", *(" / ".join(p) for p in piles)])
                spent = done = 0
                for cls, against, i, s, got, secs in pool.imap_unordered(score, ((*b, piles) for b in boards(sys.argv[3], n, sys.argv[4].split("+")))):
                    w.writerow([cls, against or "Any deck", i, int(s["play"]), s["life"], " / ".join(s["hand"]), " / ".join(s["battlefield"]), " / ".join(s["tapped"]),
                                s["opp_lands"], s["opp_untapped"], *got])
                    spent, done = spent + secs, done + 1
                    f.flush()
                    print(done, cls, "|", against or "any", round(secs, 1), "s", flush=True)
        elif what == "cross":
            cells = {}
            for r in json.loads(pathlib.Path(sys.argv[3]).read_text()):
                piles, known = cells.setdefault((r["class"], r["play"]), ({}, {}))
                piles.update({tuple(r["piles"][k[0]]): None for k in rank_final(r)[:5]})
                if len(sys.argv) > 5:                                # "keep": the scores from the last step still hold
                    known[r["against"]] = {tuple(p): [row[j] for row in r["scores"]] for j, p in enumerate(r["piles"])}
            done = []
            for r, seconds in pool.imap_unordered(cross, [(*c, [list(p) for p in piles], known) for c, (piles, known) in cells.items()]):
                done += r
                pathlib.Path(sys.argv[4]).write_text(json.dumps(done))
                print(len(done) // 3, "of", len(cells), r[0]["class"], "play" if r[0]["play"] else "draw", seconds, "s", flush=True)
        else:
            done = json.loads(pathlib.Path(sys.argv[3]).read_text())
            (ROOT / "research" / "best_piles.md").write_text(report(done), encoding="utf-8")
            with open(SCORES, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["class", "on_the", "against", "life", "hand", "untapped", "tapped", "their_lands", "their_untapped", "pile", "score"])
                for r in done:
                    for spec, row in zip(r["hands"], r["scores"]):
                        for pile, v in zip(r["piles"], row):
                            w.writerow([r["class"], "play" if r["play"] else "draw", r["against"] or "whole metagame", spec["life"], " / ".join(spec["hand"]), " / ".join(spec["battlefield"]),
                                        " / ".join(spec["tapped"]), spec["opp_lands"], spec["opp_untapped"], " / ".join(pile), "" if v is None else v])
