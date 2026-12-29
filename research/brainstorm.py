"""Does holding Brainstorm change the best pile (Liam)? For each kind of hand and group of decks, it scores the piles we already have on hands with
and without one, and keeps the ones where a different pile is clearly better: python research/brainstorm.py (about 20 minutes on two cores).
Writes brainstorm.json, which the page's Best piles tab shows. The pile is picked on half of the hands, and what it gains is measured on the other half."""

import collections
import json
import multiprocessing
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import piles as P  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
TITLES = {"The best piles": P.FIELD, "Against Mardu Energy": P.MARDU, "Against Dimir Reanimator": P.REANIMATOR, "Against blue decks": P.BLUE}
HANDS, MOST = 200, 26         # hands of each sort, and piles to try
WORTH, SURE = 2.0, 2.0        # points it has to gain, and how many standard errors that has to be
CARD = "Brainstorm"


def known() -> tuple[dict, dict]:
    """The page's pile for each kind and group, and every pile we have for each kind."""
    kind_of = {(f"{k[0]}, {k[1]}", "play" if k[2] else "draw"): k for k in P.KINDS}
    shown, every = {}, collections.defaultdict(list)
    for name in ("best_piles.md", "best_piles_by_deck.md"):
        title = None
        for line in (HERE / name).read_text(encoding="utf-8").splitlines():
            title = line[3:].strip() if line.startswith("## ") else title
            c = [x.strip() for x in line.strip("|").split("|")]
            if line.startswith("| ") and len(c) > 2 and (c[0], c[1]) in kind_of:
                k, pile = kind_of[c[0], c[1]], tuple(c[2].replace("= ", "").split(", "))
                if len(pile) == 5:
                    every[k].append(pile)
                    if title in TITLES:
                        shown.setdefault((k, TITLES[title]), pile)
    return shown, every


def split(job) -> tuple:
    kind, against, page, piles = job
    out, pool = {}, P.hands("brainstorm", kind, against, 3 * HANDS)
    for has in (True, False):
        specs = [s for s in pool if (CARD in s["hand"]) == has][:HANDS]
        if len(specs) < 60:
            continue
        g = np.array([[np.nan if v is None else v for v in r] for r in P.grade(piles, specs)], float)
        a, b, fits = g[::2], g[1::2], (~np.isnan(g)).mean(0)
        both = lambda x, i: x[~np.isnan(x[:, i] - x[:, 0])]
        gain = [np.mean(both(a, i)[:, i] - both(a, i)[:, 0]) if fits[i] >= 0.5 and len(both(a, i)) > 20 else -99 for i in range(len(piles))]
        i = int(np.argmax(gain))
        d = both(b, i)[:, i] - both(b, i)[:, 0]
        if i and len(d) > 20 and d.mean() >= WORTH and d.mean() >= SURE * d.std() / len(d) ** .5:
            every = both(g, i)
            out["with" if has else "without"] = {"pile": list(piles[i]), "score": round(float(every[:, i].mean())), "page": round(float(every[:, 0].mean())),
                                                 "gain": round(float(d.mean()), 1), "fits": round(float(fits[i]), 2)}
    return kind, against, page, out


def main() -> None:
    shown, every = known()
    jobs = []
    for (k, a), page in shown.items():
        near = [p for p, _ in collections.Counter(every[k]).most_common(18)] + [p for p, _ in collections.Counter(every[k[0], k[1], not k[2]]).most_common(8)]
        jobs.append((k, a, page, list(dict.fromkeys([page, *near]))[:MOST]))
    found = []
    with multiprocessing.Pool() as pool:
        for n, (k, a, page, out) in enumerate(pool.imap_unordered(split, jobs), 1):
            if out:
                found.append({"hand": k[0], "land": k[1], "on_the": "play" if k[2] else "draw", "against": a, "page": list(page), **out})
            if n % 20 == 0:
                print(f"{n} of {len(jobs)}, {len(found)} where it matters", flush=True)
    found.sort(key=lambda f: (f["hand"], f["land"], f["on_the"], f["against"]))
    (HERE / "brainstorm.json").write_text("[\n" + ",\n".join(json.dumps(f) for f in found) + "\n]\n", encoding="utf-8")
    print(len(jobs), "jobs,", len(found), "where it matters")


if __name__ == "__main__":
    main()
