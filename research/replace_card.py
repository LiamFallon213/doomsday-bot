"""When a card leaves the deck list: find new piles for the entries in best_piles.md and best_piles_by_deck.md that used it, and leave the rest.

    python research/replace_card.py Narcomoeba      then explain_piles.py --new and tools/build_sandbox.py

Each entry is searched again from the best piles without the card (piles.py: climb), on hands dealt from the list as it is now. Between piles
less than a point apart, it takes the one with the cheapest cards (Liam)."""
import csv
import multiprocessing
import pathlib
import pickle
import re
import sys

import numpy as np

import piles as P
from doomsday_bot import engine

HERE = pathlib.Path(__file__).resolve().parent
SAVED = HERE / "replace_card.part"
TITLES = {"The best piles": P.FIELD, "Against Mardu Energy": P.MARDU, "Against Dimir Reanimator": P.REANIMATOR, "Against blue decks": P.BLUE}


def redo(job):
    kind, against, keep = job
    known = P.cousins(kind, against if against in P.DECKS else None, 12)
    found = [tuple(p) for p in P.climb((kind, against, [*map(list, keep), *known, *map(list, engine.STARTER_PILES)], 6))["piles"]]
    piles = list(dict.fromkeys([*keep, *found, *map(tuple, known[:12])]))
    rows = np.array([[np.nan if v is None else v for v in r] for r in P.grade(piles, P.hands("final", kind, against, P.FINAL))], float)
    return kind, against, piles, rows


def best(piles, rows, skip=()):
    """The best pile's number: the closest to the best one for each hand, then the cheapest of those that score the same."""
    behind = np.nanmean(np.nanmax(rows, 1, keepdims=True) - rows, 0)
    fits = (~np.isnan(rows)).mean(0)
    order = [j for j in np.argsort(behind) if fits[j] >= 0.4 and piles[j] not in skip]
    level = lambda j: abs(np.nanmean(rows[:, order[0]] - rows[:, j])) < 1 and fits[j] >= fits[order[0]] - 0.1
    return min((j for j in order if level(j)), key=lambda j: engine.pile_cost(piles[j]))


def main(card):
    kind_of = {(f"{k[0]}, {k[1]}", "play" if k[2] else "draw"): k for k in P.KINDS}
    files = {n: (HERE / n).read_text(encoding="utf-8").splitlines() for n in ("best_piles.md", "best_piles_by_deck.md")}
    entries, usual = [], {}  # (file, line, kind, against), and the metagame pile for each kind
    for name, lines in files.items():
        title = kind = None
        for i, line in enumerate(lines):
            if line.startswith("## "):
                title = line[3:]
            cells = [c.strip() for c in line.strip("|").split("|")]
            if line.startswith("| ") and (cells[0], cells[1]) in kind_of:
                kind = kind_of[cells[0], cells[1]]
                if title == "The best piles":
                    usual[kind] = tuple(cells[2].split(", "))
            if line.startswith("| ") and card in line and "Backup" not in line and (title in TITLES or title in P.DECKS):
                entries.append((name, i, kind, TITLES.get(title, title), "=" in cells[2] or not cells[0]))
    jobs = list(dict.fromkeys((k, a) for _, _, k, a, _ in entries))
    fresh = [(k, P.FIELD) for k, u in usual.items() if card in u]
    keep = lambda k: [usual[k]] if card not in usual[k] else []
    done = pickle.loads(SAVED.read_bytes())[1] if SAVED.exists() else {}  # a stopped run carries on
    with multiprocessing.Pool(2) as pool:
        for group in ([j for j in jobs if j in fresh], [j for j in jobs if j not in fresh]):  # the metagame piles first: the others are compared with them
            for n, (k, a, piles, rows) in enumerate(pool.imap_unordered(redo, [(k, a, keep(k)) for k, a in group if (k, a) not in done]), 1):
                done[k, a] = piles, rows
                SAVED.write_bytes(pickle.dumps((usual, done)))
                print(f"{n} of {len(group)}: {k}, {a}", flush=True)
            for k, _ in [j for j in group if j in fresh]:
                piles, rows = done[k, P.FIELD]
                usual[k] = piles[best(piles, rows)]
        backups = {tuple(r["job"][0]): r for r in pool.imap_unordered(P.backup, [(k, P.FIELD, [*P.cousins(k), *map(list, engine.STARTER_PILES)], list(usual[k])) for k, _ in fresh])}
        cross = {}
        for k, _ in fresh:  # the other columns of the main table
            piles, rows = done[k, P.FIELD]
            two = [usual[k], piles[best(piles, rows, (usual[k],))]]
            for a in (P.MARDU, P.REANIMATOR, P.BLUE):
                g = np.array([[np.nan if v is None else v for v in r] for r in P.grade(two, P.hands("final", k, a, P.FINAL))], float)
                cross[k, a] = dict(zip(two, np.nanmean(g, 0)))
    new_rows = []
    for name, i, k, a, second in entries:
        lines, (piles, rows) = files[name], done[k, a]
        cells = [c.strip() for c in lines[i].strip("|").split("|")]
        top = next(j for j in range(i, -1, -1) if not lines[j].startswith("|  |"))
        there = [tuple(c.strip() for c in lines[x].split("|")[3].replace("= ", "").split(",")) for x in range(top, min(top + 3, len(lines))) if x != i and lines[x].startswith("|") and "Backup" not in lines[x] and (x == top or lines[x].startswith("|  |"))]
        j = piles.index(usual[k]) if a == P.FIELD and not second and usual[k] in piles else best(piles, rows, there)
        score, fits, first = np.nanmean(rows[:, j]), (~np.isnan(rows[:, j])).mean(), there[0] if second and there else None
        tie = second and (first not in piles or abs(np.nanmean(rows[:, piles.index(first)] - rows[:, j])) < 1)
        cells[2] = ("= " if tie else "") + ", ".join(piles[j])
        if name == "best_piles_by_deck.md":
            u = piles.index(usual[k])
            gain = float(np.nanmean(rows[:, j] - rows[:, u]))
            if gain < 1:  # no better than the one for the whole metagame, so there's less to remember
                j, gain = u, 0
                score, fits, cells[2] = np.nanmean(rows[:, j]), (~np.isnan(rows[:, j])).mean(), ", ".join(piles[j])
            cells[3:6] = [f"{score:.0f}", f"+{gain:.0f}" if gain else "", f"{100 * fits:.0f}%"]
        elif a == P.FIELD:
            cells[3:8] = [f"{score:.0f}", *(f"{cross[k, x][piles[j]]:.0f}" for x in (P.MARDU, P.REANIMATOR, P.BLUE)), f"{100 * fits:.0f}%"]
        else:
            cells[3:5] = [f"{score:.0f}", f"{100 * fits:.0f}%"]
        lines[i] = "| " + " | ".join(cells) + " |"
        new_rows.append((k, a, piles[j], round(float(fits), 2), round(float(score), 1)))
    lines = files["best_piles.md"]
    for k, r in backups.items():
        i = next(i for i, x in enumerate(lines) if x.startswith(f"| {k[0]}, {k[1]} | {'play' if k[2] else 'draw'} |") and i > lines.index("## The best piles"))
        b = next(j for j in range(i, i + 4) if "Backup" in lines[j])
        g = np.array([[0 if v is None else v for v in row] for row in r["scores"]], float)
        w = max(range(g.shape[1]), key=lambda j: g[:, j].mean())
        col = np.array([[np.nan if v is None else v for v in row] for row in r["scores"]], float)[:, w]
        lines[b] = f"|  |  | **Backup:** {', '.join(r['piles'][w])} | {np.nanmean(col):.0f} |  |  |  | {100 * (~np.isnan(col)).mean():.0f}% |"
    for n, x in files.items():
        (HERE / n).write_text("\n".join(x) + "\n", encoding="utf-8")
    path = HERE / "piles.csv"
    old = list(csv.reader(path.open(newline="", encoding="utf-8")))
    with path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(r for r in old if card not in r[3])
    SAVED.unlink()
    for r in new_rows:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1])
