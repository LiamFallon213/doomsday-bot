"""Write the results of research/piles.py as something to read: best_piles.md, best_piles_by_deck.md and piles.csv.

    python research/piles.py report DIR [T3]

With a turn or a land named ("T3", "blue"), only the hands with that in their name are written. The others keep the rows they had."""
import collections
import csv
import json
import multiprocessing
import pathlib
import re
import sys

import numpy as np

import piles as P

HERE = pathlib.Path(__file__).resolve().parent
SHARE = {a: {d: P.WEIGHT[d] / sum(P.WEIGHT[x] for x in P.DECKS if a == P.FIELD or x in P.BLUES) for d in P.DECKS if a == P.FIELD or d in P.BLUES} for a in (P.BLUE, P.FIELD)}
SHARE |= {d: {d: 1.0} for d in P.DECKS}


class Kind:
    """One kind of hand: every finalist's scores on the same fresh hands, against every deck."""

    def __init__(self, kind, piles, results):
        self.kind, self.piles = kind, [tuple(p) for p in piles]
        self.scores = {d: np.array([[np.nan if v is None else v for v in row] for row in results[d]["scores"]], float) for d in P.DECKS}
        self.fits = ~np.isnan(self.scores[P.DECKS[0]])
        self.often = self.fits.mean(0)

    def rows(self, against):
        """Each hand's score with each pile, averaged over the decks in this group by tier."""
        return sum(w * self.scores[d] for d, w in SHARE[against].items())

    def behind(self, against):
        rows = self.rows(against)
        return np.nanmean(np.nanmax(rows, 1, keepdims=True) - rows, 0)

    def rank(self, against):
        """Piles from the closest to the best one for each hand, among those that fit two hands in five."""
        b = self.behind(against)
        return sorted((j for j in range(len(self.piles)) if self.often[j] >= 0.4), key=lambda j: b[j])

    def average(self, j, against):
        return float(np.nanmean(self.rows(against)[:, j]))


    def gap(self, a, b, against):
        """How much better pile a is than pile b on the hands both fit, and how far off that could be (two standard errors)."""
        rows = self.rows(against)
        d = (rows[:, a] - rows[:, b])[self.fits[:, a] & self.fits[:, b]]
        return (float(d.mean()), 2 * float(d.std(ddof=1)) / len(d) ** 0.5) if len(d) > 5 else (0.0, 99.0)

    def tied(self, a, b, against):
        g, e = self.gap(a, b, against)
        return abs(g) < max(1.0, e)


def swap(job):
    """The best pile for one kind of hand, on the hands of another."""
    kind, deck, piles = job
    return kind, deck, P.grade(piles, P.hands("final", kind, deck, P.FINAL))


def spares(folder):
    """What to use when the best pile doesn't fit: {kind: (pile, its average score, how often it fits)}."""
    out, path = {}, folder / "backup.jsonl"
    for r in map(json.loads, path.read_text().splitlines()) if path.exists() else ():
        m = np.array([[np.nan if v is None else v for v in row] for row in r["scores"]], float)
        j = int(np.nan_to_num(m).mean(0).argmax())
        out[tuple(r["job"][0])] = r["piles"][j], float(np.nanmean(m[:, j])), float((~np.isnan(m[:, j])).mean())
    return out


def table(head, body):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(str, r)) + " |" for r in body), ""]


def groups(text):
    """A table's rows by the hand they're for: {(hand, on the): [its rows]}. Rows with no hand belong to the one above."""
    out = {}
    for line in text.splitlines():
        if line.startswith("| ") and not line.startswith("| Hand |"):
            hand, on = (c.strip() for c in line.split("|")[1:3])
            key = (hand, on) if hand else key
            out.setdefault(key, []).append(line)
    return out


def merge(old, new, only):
    """The old file with these hands' rows from the new one, in every table that's by hand."""
    parts = lambda text: re.split(r"^(?=## )", text, flags=re.M)
    fresh = {p.splitlines()[0]: p for p in parts(new)[1:]}
    out = []
    for part in parts(old)[1:]:
        title, table = part.splitlines()[0], re.search(r"^\| Hand \|.*\n\|[-|]+\|\n(?:\|.*\n)+", part, re.M)
        if title.startswith("## What changed"):  # that was about the version before
            continue
        if table and title in fresh and title != LANDS:  # that one is redone whole, in lands()
            rows = {k: v for k, v in groups(table[0]).items() if only not in k[0]} | groups(fresh[title])
            order = sorted(rows, key=ORDER.index)
            head = "".join(table[0].splitlines(True)[:2])
            part = part.replace(table[0], head + "\n".join(line for k in order for line in rows[k]) + "\n")
        out.append(part)
    return parts(new)[0] + "".join(out)


def name(kind):
    return f"{kind[0]}, {kind[1]}", "play" if kind[2] else "draw"


ORDER = [name(k) for k in P.KINDS]


def load(folder):
    read = lambda n: [json.loads(x) for x in (folder / f"{n}.jsonl").read_text().splitlines()]
    results = collections.defaultdict(dict)
    for r in read("final"):
        results[tuple(r["job"][0])][r["job"][1]] = r
    found = collections.defaultdict(list)
    for r in read("find"):
        found[tuple(r["job"][0]), r["job"][1]].append(r["best"])
    return {tuple(k): Kind(tuple(k), p, results[tuple(k)]) for k, p in json.loads((folder / "finalists.json").read_text())}, found


def write(folder, only=""):
    kinds, found = load(folder)
    old, best, spare = P.old_best(), {k: K.rank(P.FIELD) for k, K in kinds.items()}, spares(folder)
    out = []
    say = lambda *x: out.extend(x)
    cards = lambda p: ", ".join(p)
    say("# The best Doomsday piles for common hands", "",
        "Game 1 with Dimir Doomsday, cast off a land and a Dark Ritual. T1, T2 and T3 are the turn you cast it. On T2 you have one more land, untapped, and on T3 two more.", "",
        "- **Interaction** means Daze, or Force of Will with a blue card to exile.",
        "- **Brainstorm** means you're holding one. Those hands want very different piles, so each side was searched by itself. A pile for hands with no Brainstorm can still have one in it.",
        "- **The land** is what's left in your hand: **no land**, **only fetches**, **blue only**, or **blue and fetch** for both. A blue land is one that can come in untapped: Watery Grave, Darkslick Shores or Breeding Pool.",
        "- The rest of each hand is random cards from the real 60: four on the play, five on the draw.",
        f"- **Scores** are Doomfish's chance of winning, out of 100, averaged over {P.FINAL} hands that weren't used to pick the piles. Like the Doomfish tab, it scores a pile on its fastest win.",
        "- **Metagame** is the average over all 21 decks, weighted by tier. **Blue** is the same over the decks with counterspells in the main deck.",
        "- **Fits** is how often you can build it. You can't if you're already holding one of its cards.",
        "- A pile marked **=** is a tie with the one at the top of its group: the gap is under a point, or less than the scores vary from hand to hand.", "")

    # what changed
    rows, kept = [], 0
    for k, K in kinds.items():
        before = old.get((k[0], k[1] != "no land", k[2]))
        if before and tuple(before) in K.piles:
            j, top = K.piles.index(tuple(before)), best[k][0]
            g, _ = K.gap(top, j, P.FIELD)
            if K.tied(top, j, P.FIELD):
                kept += 1
            else:
                rows.append((g, [*name(k), cards(before), f"{K.average(j, P.FIELD):.0f}", cards(K.piles[top]), f"{K.average(top, P.FIELD):.0f}"]))
    CHANGED = len(out)

    # the main table
    say("## The best piles", "", "Against the whole metagame, with their scores against the biggest groups. **Backup** is for when you're holding a card the best pile needs, "
        "so its numbers are only from hands like that.", "")
    body, groups = [], (P.FIELD, P.MARDU, P.REANIMATOR, P.BLUE)
    for k, K in kinds.items():
        for n, j in enumerate(best[k][:2]):
            body.append([*(("", "") if n else name(k)), ("= " if n and K.tied(best[k][0], j, P.FIELD) else "") + cards(K.piles[j]),
                         *(f"{K.average(j, a):.0f}" for a in groups), f"{100 * K.often[j]:.0f}%"])
        if k in spare:
            p, score, often = spare[k]
            body.append(["", "", "**Backup:** " + cards(p), f"{score:.0f}", "", "", "", f"{100 * often:.0f}%"])
    say(*table(["Hand", "On the", "Pile, top card first", "Metagame", "Mardu", "Reanimator", "Blue", "Fits"], body))

    say(LANDS, "", "")  # worked out last: see lands()

    for against, title in ((P.MARDU, "Mardu Energy"), (P.REANIMATOR, "Dimir Reanimator"), (P.BLUE, "blue decks")):
        say(f"## Against {title}", "")
        body = []
        for k, K in kinds.items():
            r = K.rank(against)
            for n, j in enumerate(r[:3]):
                body.append([*(("", "") if n else name(k)), ("= " if n and K.tied(r[0], j, against) else "") + cards(K.piles[j]), f"{K.average(j, against):.0f}", f"{100 * K.often[j]:.0f}%"])
        say(*table(["Hand", "On the", "Pile, top card first", "Score", "Fits"], body))

    change = ["## What changed since the last version", "",
              "The last one was scored before every deck was simulated, and it could wait a turn to be safer. Now giving a deck two turns costs a lot more, life you pay on the turn you win counts, and a pile is scored on its fastest win.", "",
              f"The old best pile is still the best, or tied, in {kept} of the {kept + len(rows)} kinds of hand it covered. It's beaten in the others, scored on the same hands against the whole metagame:", "",
              *table(["Hand", "On the", "Old pile", "Score now", "New pile", "Score"], [r for _, r in sorted(rows, key=lambda x: -x[0])])]
    if kept or rows:
        out[CHANGED:CHANGED] = change

    ideal = {k: np.average([np.mean(found[k, a]) for a in (P.FIELD,)]) for k in kinds}
    short = {k: ideal[k] - K.average(best[k][0], P.FIELD) for k, K in kinds.items()}
    lost = {t: float(np.mean([v for k, v in short.items() if k[0].startswith(t)])) for t in dict.fromkeys(k[0][:2] for k in kinds)}  # by turn
    say("## How they were found", "",
        f"1. Doomfish searched {P.SEARCHES} random hands of each kind against Mardu Energy, Dimir Reanimator, blue decks and the whole metagame, {P.SECONDS} seconds each.",
        f"2. Up to 150 of the piles that found for each kind, with the best ones from earlier studies, were scored on {P.TRAIN} other hands. Then the best ones were improved: every one-card change and every swap of two cards, up to {P.ROUNDS} times over.",
        f"3. The finalists, with the piles that used to be best against single decks, were scored on {P.FINAL} fresh hands against all 21 decks. Those are the scores above.",
        f"4. The backups went through the same steps, on {P.TRAIN} hands where you can't build the best pile, and were scored on {P.FINAL} more.", "",
        "## What to keep in mind", "",
        f"- One pile can't fit every hand. The best pile for each exact hand scores more on average: about {', '.join(f"{v:.0f} points on {t}" for t, v in lost.items())}. So use the Doomfish tab when you have time.",
        "- A pile that fits less often is only scored on the hands where it fits.",
        "- Doomfish knew which deck it was against each time. If you don't know theirs yet, use the metagame pile.",
        "- You've taken the damage their deck has usually done by then, and nothing else is in play: no Deathrite Shaman, and any turn-one cantrip is taken to have replaced itself.",
        "- Hands where the only lands left are Swamp, Undercity Sewers or Cavern of Souls aren't in any group.",
        "- What Doomfish leaves out is left out here too: each deck's data file lists it.", "",
        "Every average is in `research/piles.csv`, and the best pile against each deck is in `best_piles_by_deck.md`. `python research/piles.py` says how to run it again.", "")
    save = lambda path, text: path.write_text(merge(path.read_text(encoding="utf-8"), text, only) if only else text, encoding="utf-8")
    save(HERE / "best_piles.md", "\n".join(out))

    # by deck
    out = ["# The best piles against each deck", "", "For common game 1 hands. best_piles.md explains the kinds of hand and the scores.", "",
           "**Gain** is how many points this pile scores over the best one for the whole metagame on the same hands. When that's a tie, it's the metagame pile that's listed, so there's less to remember.", ""]
    special = 0
    for d in P.DECKS:
        body = []
        for k, K in kinds.items():
            r, usual = K.rank(d), best[k][0]
            j = usual if K.tied(r[0], usual, d) else r[0]
            special += j != usual
            body.append([*name(k), cards(K.piles[j]), f"{K.average(j, d):.0f}", f"+{K.gap(j, usual, d)[0]:.0f}" if j != usual else "", f"{100 * K.often[j]:.0f}%"])
        out += [f"## {d}", "", *table(["Hand", "On the", "Pile, top card first", "Score", "Gain", "Fits"], body)]
    save(HERE / "best_piles_by_deck.md", "\n".join(out))

    before = list(csv.reader((HERE / "piles.csv").open(newline="", encoding="utf-8")))[1:] if only else []
    with open(HERE / "piles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hand", "land", "on_the", "pile", "fits", *P.DECKS])
        w.writerows(r for r in before if only not in f"{r[0]}, {r[1]}")
        for k, K in kinds.items():
            for j, p in enumerate(K.piles):
                w.writerow([k[0], k[1], "play" if k[2] else "draw", " / ".join(p), round(float(K.often[j]), 2), *(round(K.average(j, d), 1) if K.often[j] else "" for d in P.DECKS)])
    print(f"kept {kept} of {kept + len(rows)}; {special} of {len(kinds) * len(P.DECKS)} matchups have a pile of their own; behind the best for each hand by {({t: round(v, 1) for t, v in lost.items()})}")


LANDS = "## Does the land in your hand matter?"
PAIRS = (("blue only", "blue and fetch"), ("blue and fetch", "blue only"), ("blue and fetch", "only fetches"), ("only fetches", "blue and fetch"))


def lands():
    """Fill in that table in best_piles.md: each kind of hand with the best pile for another. It takes about five minutes."""
    path = HERE / "best_piles.md"
    text = path.read_text(encoding="utf-8")
    top = {k: v[0].split("|")[3].strip().split(", ") for k, v in groups(re.search(r"^## The best piles\n.*?(?=^## )", text, re.M | re.S)[0]).items()}
    held = P.LANDS[1:]
    jobs = [((head, h, play), d, [top[name((head, x, play))] for x in held]) for head in P.TURNS for play in (True, False) for h in held for d in P.DECKS]
    with multiprocessing.Pool(2) as pool:
        cross = {(k, d): s for k, d, s in pool.imap_unordered(swap, jobs)}
    body = []
    for head in P.TURNS:
        for play in (True, False):
            row = [head, "play" if play else "draw"]
            for h, other in PAIRS:
                m = sum(w * np.array([[np.nan if v is None else v for v in r] for r in cross[(head, h, play), d]], float) for d, w in SHARE[P.FIELD].items())
                own, its = m[:, held.index(h)], m[:, held.index(other)]
                both = ~np.isnan(own) & ~np.isnan(its)
                row.append(f"{round(float((own - its)[both].mean()))}" if both.sum() > 5 else "-")
            body.append(row)
    new = [LANDS, "", "Each kind of hand with the best pile for another one, against the whole metagame. The number is how many points that costs you, on the hands where both fit. Below zero, the other pile was "
           "better on those hands, but it fits fewer of them or the gap is too small to tell.", "",
           *table(["Hand", "On the", "Blue only, using the pile for both", "Both, using the blue only pile", "Both, using the only fetches pile", "Only fetches, using the pile for both"], body)]
    path.write_text(re.sub(r"^" + re.escape(LANDS) + r"\n.*?(?=^## )", lambda _: "\n".join(new) + "\n", text, flags=re.M | re.S), encoding="utf-8")
    print(*new, sep="\n")
