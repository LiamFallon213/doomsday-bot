"""Why are the best piles the best? Plays each one on the Best piles tab over many hands and writes down how it wins.

    python research/explain_piles.py [T3]    writes research/pile_ideas.json (about five minutes a turn on two cores), for tools/build_sandbox.py

Name a turn to do just that one and keep the others.

Nothing is made up: Doomfish plays the pile with each hand, and explain.py reads its line. The hands are the ones the piles were
scored on. Each pile gets its most common way to win, up to two others, how fast it wins, and what costs it the most points. Each way comes with a hand and board that show it."""
import collections
import json
import multiprocessing
import pathlib
import re
import sys

import piles as P

sys.path.insert(0, str(P.ROOT / "tools"))
from build_sandbox import best_piles  # noqa: E402
from doomsday_bot import engine, explain, fast, solver  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "pile_ideas.json"
BOARD = ("life", "battlefield", "tapped", "opp_lands", "opp_untapped")  # what's different from board to board, besides the hand


def way(walk, r):
    """What makes two hands the same way to win: the turn, and what happens to each card in the pile."""
    return r["score"]["turn"], tuple(tuple(d[0] for d in c.did) for c in walk.pile)


def play(job):
    kind, against, pile, stuck, text = job
    ways, turns, costs, seen, n = collections.defaultdict(list), collections.Counter(), collections.Counter(), 0, P.native()
    for spec in P.hands("backup" if stuck else "final", kind, against, P.FINAL, stuck):
        if not P.fits(pile, spec):
            continue
        seen += 1
        board = solver.build(spec)
        n.load(board)
        got = n.check(pile)
        if got["status"] != 1:
            costs["never wins"] += 100
            continue
        r = fast.replay(board, pile, got["path"])
        turns[r["score"]["turn"]] += 1
        for p in r["score"]["parts"]:
            if p["points"] < 0:
                costs[p.get("about") or re.sub(r" \(.*", "", p["reason"])] -= p["points"]
        if text:
            walk = explain.Walk(board, pile, r["steps"])
            if walk.fits(r):
                ways[way(walk, r)].append((explain.idea(walk), spec["hand"], [explain.role(walk, i) for i in range(5)], explain.beats(r, walk), {k: spec[k] for k in BOARD}))
    out = {"seen": seen, "turns": [turns[t] for t in range(4)], "costs": [[c, round(v / seen, 1)] for c, v in costs.most_common(4) if v / seen >= 0.5], "ways": []}
    for group in sorted(ways.values(), key=len, reverse=True)[:3]:
        if out["ways"] and len(group) < 0.1 * seen:
            break
        # the plainest hand that shows it: the most common wording, then the shortest
        count = collections.Counter(g[0] for g in group)
        idea, hand, roles, beats, board = min(group, key=lambda g: (-count[g[0]], len(g[0]), sum(map(len, g[2]))))
        out["ways"].append({"hands": len(group), "idea": idea, "hand": hand, "board": board, "roles": roles, "beats": beats})
    return [list(kind), against, pile, bool(stuck)], out


def jobs():
    d, names = json.loads(best_piles()), None
    names = lambda pile: [d["cards"][c] for c in pile]
    out = []
    for h in d["hands"]:
        kind, done = (f"{h['turn']}, {h['with']}", h["land"], h["on"] == "play"), set()

        def add(pile, against, text=True, stuck=None):
            key = (tuple(pile), bool(stuck))
            out.append((kind, against, names(pile), stuck, text and key not in done))
            done.add(key)
        for i, p in enumerate(h["field"]):
            add(p[0], P.FIELD)
        for p in h["blue"]:
            add(p[0], P.BLUE)
        for deck, p in zip(d["decks"], h["decks"]):
            add(p[0], deck)
        add(h["backup"][0], P.FIELD, stuck=names(h["field"][0][0]))
    return out


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    todo = [j for j in jobs() if j[0][0].startswith(only)]
    with multiprocessing.Pool(2) as pool:
        done = []
        for r in pool.imap(play, todo):
            done.append(r)
            if len(done) % 60 == 0:
                print(f"{len(done)} of {len(todo)}", flush=True)
    if only:
        done = sorted([r for r in json.loads(OUT.read_text(encoding="utf-8")) if not r[0][0][0].startswith(only)] + done, key=lambda r: r[0][0][0][:2])
    OUT.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in done) + "\n]\n", encoding="utf-8")
