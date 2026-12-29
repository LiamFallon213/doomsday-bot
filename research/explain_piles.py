"""Why are the best piles the best? Plays each one on the Best piles tab over many hands and writes down how it wins.

    python research/explain_piles.py [T3]    writes research/pile_ideas.json (about ten minutes a turn on two cores), for tools/build_sandbox.py

Name a turn or a land ("T3", "blue") to do just the hands with that in their name and keep the others.

Nothing is made up: Doomfish plays the pile with each hand, and explain.py reads its line. The hands are the ones the piles were
scored on. Each pile gets its most common way to win, up to two others, how fast it wins, and what costs it the most points. Each way comes with a hand and board that show it.

A card that does nothing in the most common way gets a closer look (slots): what it does with other hands, and which cards would do about
as well in its place."""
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


OTHER_LANDS = {"Swamp", "Undercity Sewers", "Cavern of Souls"}
SWAPS = 60    # hands to try other cards on
CLOSE = 1.0   # how many points behind still counts as about as good


def use(card):
    """What a card is good for in a line, or "" if it only had to leave your library, or didn't even do that."""
    did = {d[0]: d for d in card.did}
    if "answers" in did:
        return f"it counters their {did['answers'][2]}"
    if "back" in did:
        return f"{did['back'][2]} brings it back"
    if "arrives" in did:
        return "it comes into play for free, which is one more devotion"
    if "cast" in did:
        return "you cast it to win" if card.name == explain.ORACLE else "it makes mana" if card.name == explain.MOX else "you cast it"
    if "cracked" in did:
        return "you crack it, which takes two cards out of your library"
    if "fetched" in did:
        return "your fetchland finds it, which takes one more card out of your library"
    if "played" in did:
        return "you play it"
    if "imprinted" in did:
        return "you imprint it on Chrome Mox"
    if "pitched" in did:
        return f"you exile it to {did['pitched'][2]}"
    return ""


def slot(pile, i, uses, specs):
    """For a card that does nothing in the example: [[what it does with other hands, how many of them], ...] and the cards that would
    do about as well there, best first."""
    does = collections.Counter(u[i] for u in uses if u[i]).most_common(2)
    others = [c for c in P.CARDS if c != pile[i]]
    rows = P.grade([pile, *([*pile[:i], c, *pile[i + 1:]] for c in others)], specs[:SWAPS])
    behind = {}
    for j, c in enumerate(others, 1):
        both = [r[0] - r[j] for r in rows if r[0] is not None and r[j] is not None]
        if len(both) >= 0.5 * sum(r[0] is not None for r in rows):
            behind[c] = sum(both) / len(both)
    return {"does": [[u, n] for u, n in does if n >= 0.05 * len(uses)], "same": sorted((c for c in behind if behind[c] <= CLOSE), key=behind.get), "tried": len(behind)}


def way(walk, r):
    """What makes two hands the same way to win: the turn, and what happens to each card in the pile."""
    return r["score"]["turn"], tuple(tuple(d[0] for d in c.did) for c in walk.pile)


def play(job):
    kind, against, pile, stuck, text = job
    ways, turns, costs, uses, n = collections.defaultdict(list), collections.Counter(), collections.Counter(), [], P.native()
    specs = [spec for spec in P.hands("backup" if stuck else "final", kind, against, P.FINAL, stuck) if P.fits(pile, spec)]
    seen = len(specs)
    n.lib.setLimit(P.LIMIT)
    for spec in specs:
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
                uses.append([use(c) for c in walk.pile])
                ways[way(walk, r)].append((explain.idea(walk), spec["hand"], [explain.role(walk, i) for i in range(5)], explain.beats(r, walk), {k: spec[k] for k in BOARD}, uses[-1]))
    out = {"seen": seen, "turns": [turns[t] for t in range(4)], "costs": [[c, round(v / seen, 1)] for c, v in costs.most_common(4) if v / seen >= 0.5], "ways": []}
    for group in sorted(ways.values(), key=len, reverse=True)[:3]:
        if out["ways"] and len(group) < 0.1 * seen:
            break
        # the plainest hand that shows it: no lands besides the kinds it's about, then the most common wording, then the shortest
        count = collections.Counter(g[0] for g in group)
        odd = lambda hand: any(c in OTHER_LANDS for c in hand)
        idea, hand, roles, beats, board, used = min(group, key=lambda g: (odd(g[1]), -count[g[0]], len(g[0]), sum(map(len, g[2]))))
        if not out["ways"]:
            out["slots"] = {i: slot(pile, i, uses, specs) for i in range(5) if not used[i]}
        out["ways"].append({"hands": len(group), "idea": idea, "hand": hand, "board": board, "roles": roles, "beats": beats})
    return [list(kind), against, pile, bool(stuck)], out


def jobs():
    d, names = json.loads(best_piles()), None
    names = lambda pile: [d["cards"][c] for c in pile]
    out = []
    for h in d["hands"]:
        kind, done = (f"{h['turn']}, {h['with']}, {h['bs']}", h["land"], h["on"] == "play"), set()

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
        if h["backup"]:  # there's none when you can always build the best one
            add(h["backup"][0], P.FIELD, stuck=names(h["field"][0][0]))
    return out


if __name__ == "__main__":
    only, new = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[1:] == ["--new"]  # --new: just the piles it hasn't got yet
    only = "" if new else only
    asked = lambda kind: only in f"{kind[0]}, {kind[1]}"
    todo = [j for j in jobs() if asked(j[0])]
    part, name = OUT.with_suffix(".part"), lambda kind, against, pile, stuck: json.dumps([list(kind), against, pile, bool(stuck)])
    done = {name(*r[0]): r for r in map(json.loads, part.read_text(encoding="utf-8").splitlines())} if part.exists() else {}  # a stopped run carries on
    if new:  # the first one that needs the words is the one that gets them, so a pile that only had its costs worked out is done again
        words = lambda k: json.dumps([json.loads(k)[0], *json.loads(k)[2:]])
        old = {name(*r[0]): r for r in json.loads(OUT.read_text(encoding="utf-8"))}
        told = {words(k) for k, r in old.items() if r[1].get("ways")}
        has = engine.deck_counts(False)
        gone = lambda r: any(c not in has for w in r[1].get("ways", []) for c in w["hand"]) or any(c not in has for x in (r[1].get("slots") or {}).values() for c in x["same"])
        done = {**{k: r for k, r in old.items() if not gone(r)}, **done}  # an example hand, or a card that would do as well, has left the deck
        for j in todo:
            k = name(*j[:4])
            if j[4] and k in done and not done[k][1].get("ways") and words(k) not in told:
                del done[k]
    left = [j for j in todo if name(*j[:4]) not in done]
    with multiprocessing.Pool(2) as pool, part.open("a", encoding="utf-8") as f:
        for i, r in enumerate(pool.imap(play, left), 1):
            done[name(*r[0])] = r
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            if i % 60 == 0 or i == len(left):
                print(f"{i} of {len(left)}", flush=True)
    rows = [done[name(*j[:4])] for j in todo]
    if only:
        rows = sorted([r for r in json.loads(OUT.read_text(encoding="utf-8")) if not asked(r[0][0])] + rows, key=lambda r: P.KINDS.index(tuple(r[0][0])))
    OUT.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n", encoding="utf-8")
    part.unlink()
