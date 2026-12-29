"""Turn one deck's simulated games into the weights the solver uses. Nothing is simulated here: it only reads the CSVs.

    python research/weights.py "UBx Tempo" --write    save them where the solver reads them: clock_weights.py and clock_boards.py
    python research/weights.py all --write            every deck in research/decks
    python research/weights.py all                    only show how far off the estimates for big boards are
    python research/weights.py hands                  fit FOUND in clock.py: how much each card's odds depend on how many cards they hold

doomsday_bot/clock.py says how the weights are used."""
import base64
import collections
import csv
import pathlib
import re
import sys
import zlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import clock, metagame, odds  # noqa: E402

DECKS, OUT = ROOT / "research" / "decks", ROOT / "doomsday_bot" / "clock_weights.py"
LIFE = np.arange(1, 21)
# A judgement call: how often Doomsday resolves after 1, 2, 3 or 4 of their turns.
WHEN = {1: 0.20, 2: 0.35, 3: 0.30, 4: 0.15}
CASES = {"holds up removal": ("game_lands", "holds_removal g1"), "post-board": ("game_lands", "taps_out post"),
         "their best creature is gone": ("game_lands_answered", "best creature answered"), "their best two are gone": ("game_lands_answered", "best two answered")}


def slug(name):
    return name.lower().replace(" ", "_").replace("-", "_")


def part(scenario, name):
    return next((int(x.split("=")[1]) for x in scenario.split() if x.startswith(name + "=")), None)


def read(name, job, post=False):
    """The rows of one of a deck's data files. Post-board games have their own, in post_board/, because they mulligan there. The main files
    may still have post-board rows from before that, with ordinary hands: they're only kept to compare with."""
    folder = DECKS / slug(name)
    is_post = (lambda r: r["post"] == "1") if job == "cards" else lambda r: " post" in r["scenario"]
    with open(folder / "post_board" / f"{job}.csv" if post else folder / f"{job}.csv", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if is_post(r) == post and r.get("kept", "all") == "all" and r.get("family") not in ("game_over", "game_lands_kept")]


def load(name):
    out = []
    for f, post in (("games", False), ("boards", False), ("games", True), ("boards", True)):
        for r in read(name, f, post):
            s = r["scenario"]
            row = {"family": r["family"], "scenario": s, "k": int(r["turns"]), "n": int(r["games"]), "t": part(s, "t"), "lands": part(s, "lands"), "hand": part(s, "hand"),
                   "play": " play " in s, "ge": np.array([float(r[f"ge{d}"]) for d in LIFE])}
            if r["family"].startswith("board"):
                b = s.split(" lands=")[0]
                row["cards"] = [] if b == "nothing" else [c.replace(";", ",") for c in b.split(" + ")]
            out.append(row)
    return out


def pool(rows):
    return np.average([r["ge"] for r in rows], axis=0, weights=[r["n"] * WHEN[r["t"]] for r in rows])


def by_lands(data, family, text, k, lands):
    """The chance of each amount of damage with this many lands. No lands: you went first and they haven't had a turn."""
    rows = [r for r in data if r["family"] == family and r["k"] == k and r["lands"] == lands and f" {text} lands=" in r["scenario"]]
    rows = [r for r in rows if r["t"] == 0 and not r["play"]] if lands == 0 else [r for r in rows if r["t"]]
    if not rows:
        return None
    return rows[0]["ge"] if lands == 0 else pool(rows)


def short(curve):
    """Without the zeros at the end, but for one."""
    n = len(curve)
    while n > 1 and curve[n - 1] == 0:
        n -= 1
    return [int(v) if v == int(v) else v for v in curve[:n]] + [0] * (n < len(curve))


def percents(ge):
    return short([100] + [round(100 * float(v), 1) for v in ge])


def times(pairs):
    """What the odds are multiplied by to get from the first set of games to the second, over every life total where it isn't settled."""
    a = np.concatenate([x[:14] for x, _ in pairs]) if pairs else np.array([])
    b = np.concatenate([y[:14] for _, y in pairs]) if pairs else np.array([])
    open_ = (a > 0.02) & (a < 0.98)
    if open_.sum() < 5:
        return 1.0
    odds_, b = a[open_] / (1 - a[open_]), b[open_]
    return float(min(np.exp(np.arange(-2.5, 2.51, 0.02)), key=lambda m: np.abs(m * odds_ / (1 + m * odds_) - b).mean()))


def adds(boards, names):
    """What each permanent adds to a board, for boards with more than three: {card: (damage, what it multiplies the odds by)}. Most just
    attack, but some mostly make a big turn likelier, like another creature for Craterhoof Behemoth. Whichever two numbers best get
    from the boards without the card to the same boards with it."""
    out, lives, factors = {}, np.arange(4, 15), np.exp(np.arange(-0.4, 2.41, 0.1))
    for c in names:
        before, after = [], []
        for (cards, lands), ge in boards.items():
            if c in cards and len(cards) > 1:
                rest = list(cards)
                rest.remove(c)
                without = boards.get((tuple(rest), lands))
                if without is not None and ge[:14].min() < 0.97:
                    before.append(np.concatenate([[1.0], without]))
                    after.append(ge)
        if len(before) < 4:
            both = [l for l in (1, 2, 3, 4) if ((c,), l) in boards and ((), l) in boards]
            before, after = before + [np.concatenate([[1.0], boards[(), l]]) for l in both], after + [boards[(c,), l] for l in both]
        a, b, best = np.array(before), np.array(after)[:, lives - 1], (9.0, 0.0, 1.0)
        for d in np.arange(0, 20.1, 0.5):
            x = np.clip(lives - d, 0, 20)
            at = np.minimum(x.astype(int), 19)
            p = a[:, at] * (1 - x + at) + a[:, at + 1] * (x - at)
            for m in factors:
                miss = np.abs(p * m / (1 - p + p * m) - b).mean() + 0.001 * abs(np.log(m))  # a plain attacker if it's close
                if miss < best[0] - 1e-9:
                    best = (miss, d, m)
        out[c] = round(float(best[1]), 1), round(float(best[2]), 2)
    return out


def has_cards(name, post):
    """How often they have each card for you: [after 0, 1, 2, 3 turns][with 0, 1, 2, 3, 4 lands], in percent."""
    rows = [r for r in read(name, "cards", post) if r["hand"] == "all"]
    names = [c for c in rows[0] if c in odds.THREATS]

    def table(column, early, games="games"):
        out = []
        for k in range(4):
            line = []
            for l in range(5):
                use = [r for r in rows if r["turns_given"] == str(k) and r["lands"] == str(l) and r["strips_early"] == str(early) and (r["turns_had"] == "0") == (l == 0)]
                n = [int(r[games]) * WHEN.get(int(r["turns_had"]), 1) for r in use]
                line.append(round(100 * float(np.average([float(r[column]) for r in use], weights=n)), 1) if sum(n) else None)
            out.append([v if v is not None else next((x for x in line[i:] + line[::-1] if x is not None), 0.0) for i, v in enumerate(line)])
        return out
    deck = odds.counts(metagame.deck_named(name), False)
    side = {b: n for b, n in BOARDED.get(name, {}).items()}
    now = {c: deck.get(c, 0) + (side.get(c, 0) if post else 0) for c in {*deck, *side}}
    if post:  # it's sided out in some games and not in others
        now |= {c: deck[c] for c in side if c in KEPT and side[c] < 0}
    out = {}
    for t in names:
        if any(now.get(c, 0) > 0 for c in odds.THREATS[t]):
            out[t] = table(t, 0)
            if t == "Strip Mine":
                out["Strip Mine, used as soon as they can"] = table(t, 1)
            if t in odds.STOPS_DOOMSDAY:
                out[t + clock.NONE_THEN] = table(t + " late", 0, "late_games")
    return out


def mana_left(name, post):
    """After 1, 2 and 3 turns spent killing you, how often they still have the mana for the removal they hold: [turns][with 0 to 4 lands], in percent."""
    path = DECKS / slug(name) / ("post_board" if post else "") / "open.csv"
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for t in dict.fromkeys(r["threat"] for r in rows):
        table = []
        for k in "123":
            line = [next((round(100 * float(r["open"])) for r in rows if (r["threat"], r["turns_given"], r["lands"]) == (t, k, str(l)) and int(r["games"]) >= 200), None) for l in range(5)]
            table.append([v if v is not None else next((x for x in line[i:] + line[::-1] if x is not None), 100) for i, v in enumerate(line)])
        out[t] = table
    return out


def scoured(name, post):
    """After 1, 2 and 3 turns: what two more cards in their graveyard multiply the odds that they kill you by. The same games with
    and without them, so even a small difference is real. Pooled over 4, 6, 8 and 11 life, where it hardly changes."""
    with open(DECKS / slug(name) / "scour.csv", encoding="utf-8") as f:
        rows = {r["turns_given"]: r for r in csv.DictReader(f) if r["post"] == str(int(post))}
    out = []
    for k in "123":
        pairs = [(float(rows[k][f"life{v}"]) / 100, float(rows[k][f"milled{v}"]) / 100) for v in (4, 6, 8, 11)]
        pairs = [(a, b, a * (1 - a)) for a, b in pairs if 0.01 < a < 0.99 and 0 < b < 1]  # each counts for as much as it says
        out.append(round(float(np.exp(sum(w * np.log(b / (1 - b) * (1 - a) / a) for a, b, w in pairs) / sum(w for *_, w in pairs))), 3) if pairs else 1.0)
    return out


def average_hand(name, post):
    """How many cards they hold on average when Doomsday resolves, with 0, 1, 2, 3 and 4 lands."""
    out = []
    for l in range(5):
        rows = [r for r in read(name, "cards", post) if r["strips_early"] == "0" and r["turns_given"] == "0" and r["hand"] != "all" and r["lands"] == str(l) and (r["turns_had"] == "0") == (l == 0)]
        n = [int(r["games"]) * WHEN.get(int(r["turns_had"]), 1) for r in rows]
        out.append(round(float(np.average([int(r["hand"]) for r in rows], weights=n)), 2) if n else None)
    return [v if v is not None else next(x for x in out[i:] + out[::-1] if x is not None) for i, v in enumerate(out)]


def hand_effect(data, k, post):
    """When you don't know their board: what each card in their hand over the average multiplies the odds that they kill you by, with 1, 2, 3 and
    4 lands. It's usually less than one, because the cards that aren't in hand are in play."""
    out, steps = [], np.exp(np.arange(-1.2, 1.21, 0.05))
    for l in (1, 2, 3, 4):
        rows = [r for r in data if r["family"] == "game_lands_hand" and r["scenario"].endswith(" post") == post and r["t"] and r["k"] == k and r["lands"] == l]
        if not rows:
            out.append(None)
            continue
        mean, base, use = sum(r["hand"] * r["n"] * WHEN[r["t"]] for r in rows) / sum(r["n"] * WHEN[r["t"]] for r in rows), pool(rows)[2:14], []
        for h in range(8):
            some = [r for r in rows if r["hand"] == h]
            if sum(r["n"] for r in some) >= 1000:
                use.append((h - mean, pool(some)[2:14], min(20000, sum(r["n"] for r in some))))
        miss = lambda m: np.average([np.abs(clock.shift(base, m ** d) - p).mean() for d, p, _ in use], weights=[n for *_, n in use]) if use else 0
        out.append(round(float(min(steps, key=miss)), 2) if use else 1.0)
    return [v if v is not None else next(x for x in out[i:] + out[::-1] if x is not None) for i, v in enumerate(out)]


def hands():
    """How much each card's odds depend on how many cards they hold. If every card is as likely to be the one, holding h cards instead of the
    average a turns a chance p into 1 - (1 - p) ** ((h + new) / (a + new)), where new is the cards they've found since. This fits how many that
    is for each turn, over every deck. Prints FOUND for clock.py, with the average miss in points against ignoring their hand."""
    cells = collections.defaultdict(list)
    for d in metagame.DECKS:
        rows = [r for post in (False, True) for r in read(d["name"], "cards", post) if r["strips_early"] == "0" and r["turns_had"] != "0"]
        groups = collections.defaultdict(list)
        for r in rows:
            groups[r["post"], int(r["lands"]), r["hand"], int(r["turns_given"])].append(r)
        for post in "01":
            avg = average_hand(d["name"], int(post))
            for (p, l, h, k), some in groups.items():
                if p != post or h == "all":
                    continue
                for t in [c for c in rows[0] if c in odds.THREATS]:
                    for column, games, name in ((t, "games", t), (t + " late", "late_games", t + clock.NONE_THEN)):
                        if column not in some[0] or sum(int(r[games]) for r in some) < 1000:
                            continue
                        mean = lambda rr: float(np.average([float(r[column]) for r in rr], weights=[int(r[games]) * WHEN[int(r["turns_had"])] for r in rr]))
                        base = mean([r for r in groups[p, l, "all", k] if int(r[games])])
                        if 0 < base < 0.995:
                            cells[name].append((k, int(h), avg[l], mean([r for r in some if int(r[games])]), base, min(20000, sum(int(r[games]) for r in some))))
    for name, rows in sorted(cells.items()):
        k, h, a, p, base, n = np.array(rows).T
        miss = lambda s: np.average(np.abs(1 - (1 - base) ** ((h + s * k) / (a + s * k + 1e-9)) - p), weights=n)
        s = min([*np.arange(0, 3.01, 0.1), 4, 6, 10, 30], key=miss)
        print(f"    {name!r}: {round(float(s), 1)},  # {100 * miss(s):.1f} against {100 * np.average(np.abs(base - p), weights=n):.1f}")


def swaps():
    """The post-board guesses, from the simulator itself."""
    src, out = (ROOT / "research" / "clock.cpp").read_text(encoding="utf-8"), collections.defaultdict(dict)
    block = src[src.index("} BOARD[] = {"):]
    ident = {re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9]+", "_", c.replace("'", "").replace(",", "").replace("û", "u"))).strip("_"): c for d in metagame.DECKS for z in ("main", "side") for _, c, _ in d[z]}
    for d, c, n in re.findall(r"\{(\d+), (\w+), (-?\d+)\}", block[:block.index("};")]):
        out[metagame.DECKS[int(d)]["name"]][ident[c]] = int(n)
    return out


def kept():
    """Cheap removal they sometimes leave in for your Deathrite Shaman, from the simulator itself."""
    src = (ROOT / "research" / "clock.cpp").read_text(encoding="utf-8")
    idents = re.search(r"KEEP\[\] = \{(.*?)\};", src)[1].split(", ")
    plain = lambda c: re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9]+", "_", c.replace("'", "").replace(",", ""))).strip("_")
    return {c for d in metagame.DECKS for z in ("main", "side") for _, c, _ in d[z] if plain(c) in idents}


KEPT = kept() if (ROOT / "research" / "clock.cpp").exists() else set()
BOARDED = swaps() if (ROOT / "research" / "clock.cpp").exists() else {}


def tables(data, k):
    return {(tuple(sorted(r["cards"])), r["lands"]): r["ge"] for r in data if r["family"] == "board" and r["k"] == k and r["hand"] == 4}


def fit(name):
    """A deck's weights and its simulated boards."""
    data, out = load(name), {}
    by = {k: tables(data, k) for k in (1, 2, 3)}
    names = sorted({c for cards, _ in by[1] for c in cards})
    for k in (1, 2, 3):
        effect, seen = adds(by[k], names), {}
        for label, text in (("holds up removal", "holds_removal"), ("post-board", "post")):
            seen[label] = []
            for lands in (1, 2, 3, 4):
                seen[label].append(round(times([(by[k][tuple(sorted(r["cards"])), lands], r["ge"]) for r in data if r["family"] == "board_variant" and r["k"] == k
                                                and r["lands"] == lands and r["scenario"].endswith(text)]), 2))
        by_hand = collections.defaultdict(dict)
        for r in data:
            if r["family"] == "board" and r["k"] == k and len(r["cards"]) < 2:
                by_hand[tuple(r["cards"]), r["lands"]][r["hand"]] = r["ge"]
        per = times([(h[2], h[6]) for h in by_hand.values() if 2 in h and 6 in h]) ** 0.25
        typical, cases = [by_lands(data, "game_lands", "taps_out g1", k, l) for l in range(5)], {}
        for case, (family, text) in CASES.items():
            rows = [by_lands(data, family, text, k, l) for l in range(5)]
            if any(r is not None for r in rows[1:]):
                cases[case] = [percents(r if r is not None else typical[l]) for l, r in enumerate(rows)]
        out[k] = {"damage": {c: effect[c][0] for c in names}, "odds": {c: effect[c][1] for c in names}, "each card in hand after four": round(per, 2),
                  "each card in hand over the average": [hand_effect(data, k, post) for post in (False, True)],
                  "on a board you can see": seen, "typical": [percents(c) for c in typical], "cases": cases}
    out |= {"hand": [average_hand(name, False), average_hand(name, True)]}
    out |= {"has": has_cards(name, False), "has post-board": has_cards(name, True)}
    out |= {"mana left": mana_left(name, False), "mana left post-board": mana_left(name, True)}
    out |= {"scoured": [scoured(name, False), scoured(name, True)]}
    return out, packed(by, names)


def packed(by, names):
    """Every simulated board, small enough for the web page. clock.simulated_boards() reads it back."""
    raw = bytearray()
    for cards in sorted({c for c, _ in by[1]}, key=lambda c: (len(c), c)):
        raw += bytes([len(cards), *(names.index(c) for c in cards)])
        for k in (1, 2, 3):
            for l in (1, 2, 3, 4):
                ge = by[k].get((cards, l))
                if ge is None:
                    ge = next(by[k][cards, x] for x in (2, 3, 4, 1) if (cards, x) in by[k])
                raw += bytes(round(100 * float(v)) for v in ge)
    return base64.b85encode(zlib.compress(bytes(raw), 9)).decode()


HEAD = '''"""The clock weights: how soon each deck kills you, and which cards it has for you. Used by clock.py.

Written by research/weights.py from the simulated games in research/decks, which has a folder for each deck. You can edit the
numbers by hand, but to make a whole deck faster or slower, use ADJUST in clock.py.

Every number is a percentage of games, except those that say otherwise. For each deck and number of turns (1, 2 or 3):
- damage and odds: what each permanent adds to a board over those turns, and what it multiplies the odds that they kill you by.
  Only boards with more than three need them: the others are looked up in clock_boards.py.
- each card in hand after four: multiplies the odds that they kill you (and divides them, for each card fewer than four).
- each card in hand over the average: the same when you know how many cards they hold but not their board, with 1, 2, 3 and 4 lands:
  game 1, then post-board.
- on a board you can see: the same when they keep mana up for removal, and post-board, with 1, 2, 3 and 4 or more lands.
- typical: when you don't know their board, how often they've done 0, 1, 2, ... damage, with 0, 1, 2, 3 and 4 lands. No lands is
  when you went first and they haven't had a turn. A list stops at its first zero.
- cases: the same when they keep mana up for removal, post-board, and when you've dealt with their best creature or two.

"hand" is how many cards they hold on average when Doomsday resolves, with 0 to 4 lands: game 1, then post-board, where they mulligan
for a free counterspell or hate (Liam's rules, in research/clock.cpp) and so have fewer.

"has" and "has post-board" are how often they have each card for you after 0, 1, 2 and 3 turns (one row each), with 0 to 4 lands.
"If they couldn't stop Doomsday" only counts games where they had nothing that could, and the solver uses those rows for any
card that could have stopped it.

"mana left" and "mana left post-board" are how often they can still cast the removal they hold after 1, 2 and 3 turns (one row each) spent
killing you as fast as they can, with 0 to 4 lands. None of the games have Atraxa, Emrakul, Omniscience or Marit Lage in play already, unless you list them.

"scoured" is what two more cards in their graveyard, from your Thought Scour, multiply the odds that they kill you by after 1, 2 and 3
turns: game 1, then post-board.
"""

WEIGHTS = '''
BOARDS_HEAD = '''"""How often each deck does 1 to 20 damage in one to three turns, from every board that was simulated. Used by clock.py.

Written by research/weights.py from research/decks/*/boards.csv, where you can read the same numbers. They're squeezed small for
the web page: clock.simulated_boards() unpacks them.
"""

BOARDS = {
'''


def dump(x, depth=0):
    """Like pprint, but every table with only numbers in it goes on one line."""
    if isinstance(x, dict) and any(isinstance(v, (dict, list)) for v in x.values()):
        return "{" + ",\n".join(f"{' ' * (depth + 1) if i else ''}{k!r}: {dump(v, depth + 1)}" for i, (k, v) in enumerate(x.items())) + "}"
    return repr(x).replace(", ", ",") if isinstance(x, list) else repr(x)


def save(found):
    from doomsday_bot.clock_boards import BOARDS
    from doomsday_bot.clock_weights import WEIGHTS
    order = [d["name"] for d in metagame.DECKS]
    weights = {**WEIGHTS, **{d: w for d, (w, _) in found.items()}}
    boards = {**BOARDS, **{d: b for d, (_, b) in found.items()}}
    OUT.write_text(HEAD + dump({d: weights[d] for d in order if d in weights}) + "\n", encoding="utf-8")
    text = "".join(f"    {d!r}: (\n" + "".join(f"        {boards[d][i:i + 150]!r}\n" for i in range(0, len(boards[d]), 150)) + "    ),\n" for d in order if d in boards)
    (OUT.parent / "clock_boards.py").write_text(BOARDS_HEAD + text + "}\n", encoding="utf-8")


def misses(name):
    """How far the estimate for a big board is from the games, in points at 4 to 12 life: every board of three, worked out from two
    of its permanents plus what the third adds. [(points, board, lands, turns, life)], worst first."""
    out = []
    for r in load(name):
        if r["family"] == "board" and r["hand"] == 4 and r["k"] < 4 and len(r["cards"]) == 3:
            curve, more, up = clock.board_curve(name, r["k"], r["cards"], r["lands"], most=2)
            out += [(100 * abs(clock.shift(clock.look(curve, L - more), up) - r["ge"][L - 1]), " + ".join(r["cards"]), r["lands"], r["k"], L) for L in range(4, 13)]
    return sorted(out, reverse=True)


def check(name):
    m = misses(name)
    say = [f"{sum(x) / len(x):.1f}" if (x := [v[0] for v in m if v[3] == k]) else "-" for k in (1, 2, 3)]
    print(f"{name:20} average miss for a board that has to be estimated, after 1, 2 and 3 turns: {', '.join(say)} points", flush=True)


if __name__ == "__main__":
    asked = [a for a in sys.argv[1:] if not a.startswith("--")]
    if asked == ["hands"]:
        hands()
        sys.exit()
    asked = [d["name"] for d in metagame.DECKS if (DECKS / slug(d["name"]) / "cards.csv").exists()] if asked == ["all"] else asked
    if "--write" in sys.argv:
        save({d: fit(d) for d in asked})
        import importlib
        from doomsday_bot import clock_boards, clock_weights
        for m in (clock_weights, clock_boards, clock):
            importlib.reload(m)
    for d in asked:
        check(d)
