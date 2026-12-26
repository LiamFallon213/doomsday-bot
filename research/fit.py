"""Fit the solver's clock weights to the saved simulation data. Nothing is simulated here: it only reads the CSV.

    python research/fit.py mardu              show Mardu Energy's weights and how far they miss
    python research/fit.py reanimator         the same for Dimir Reanimator
    python research/fit.py mardu --write      and save them where the solver reads them (doomsday_bot/clock_weights.py)

doomsday_bot/clock.py says how the weights are used. To try your own numbers, edit clock_weights.py and run this
with --check: it scores the weights in that file against the data without fitting anything.
"""
import csv
import pathlib
import pprint
import re
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import clock  # noqa: E402  (the solver's own sums)

OUT = ROOT / "doomsday_bot" / "clock_weights.py"
STUDIES = {
    "mardu": {
        "deck": "Mardu Energy",
        "cards": {"Guide": "Guide of Souls", "Ocelot": "Ocelot Pride", "Ragavan": "Ragavan, Nimble Pilferer", "Bowmasters": "Orcish Bowmasters",
                  "Peddler": "Juggernaut Peddler", "Raptor": "Amped Raptor", "Ajani": "Ajani, Nacatl Pariah", "Bombardment": "Goblin Bombardment"},
        "extra": ["Guide of Souls, each land after the first", "Goblin Bombardment, each creature", "Goblin Bombardment with Ajani",
                  "Goblin Bombardment with Orcish Bowmasters"],
        "groups": ["nothing", "one creature", "more creatures", "only Bombardment", "Bombardment and creatures"],
        "holds": "holds_swords",
        "has": {"Strip Mine": "strip_mine", "Ragavan": "ragavan", "Discard": "discard", "Exile": "swords", "Kill": "discharge", "Orcish Bowmasters": "bowmasters"},
        "not post-board": ["Kill"],  # the simulation boards Galvanic Discharge out, and nobody has checked that they really do
    },
    "reanimator": {
        "deck": "Dimir Reanimator",
        "cards": {"Deathrite": "Deathrite Shaman", "Architect": "Hydroponics Architect", "Bowmasters": "Orcish Bowmasters", "Atraxa": "Atraxa, Grand Unifier"},
        "extra": ["Deathrite Shaman, each land after the first", "Two Deathrite Shamans with one land"],
        "a turn": {"Atraxa, Grand Unifier": 7.0},  # known, and the fit can't tell: she has finds tables of her own
        "below zero": ["Two Deathrite Shamans with one land",  # only one of them has the mana to drain you
                       "post-board"],  # faster: more Bowmasters
        "groups": ["nothing", "one creature", "more creatures", "Atraxa"],
        "holds": "holds_push",
        "has": {"Strip Mine": "strip_mine", "Force of Will": "force", "Daze": "daze", "Kill": "push", "Orcish Bowmasters": "bowmasters",
                "Reanimate": "reanimate", "Stern Scolding": "scolding"},
        "not post-board": ["Kill"],  # the same for Fatal Push
        "not game 1": ["Stern Scolding"],
        "none then": {"Force of Will": "force_late", "Daze": "daze_late"},  # only games where they had neither when Doomsday resolved
    },
}
WHICH = next((s for s in STUDIES if s in sys.argv), "mardu")
STUDY = STUDIES[WHICH]
DECK, FULL, GROUPS, DATA, HAS_DATA = STUDY["deck"], STUDY["cards"], STUDY["groups"], ROOT / "research" / f"{WHICH}_clock.csv", ROOT / "research" / f"{WHICH}_cards.csv"
CARDS, EXTRA = list(FULL.values()), STUDY["extra"]
LIFE = np.arange(1, 21)
FIT = {1: slice(2, 12), 2: slice(2, 16), 3: slice(4, 20)}  # which life totals to fit (3 to 12, 3 to 16, 5 to 20)
# A judgement call: how often Doomsday resolves after 1, 2, 3 or 4 of their turns. Only for boards you don't know.
WHEN = {1: 0.20, 2: 0.35, 3: 0.30, 4: 0.15}
MOST = 18                                                   # curves run from 0 to this much more damage


def load(path=DATA):
    out = []
    for r in csv.DictReader(open(path)):
        def num(name):
            m = re.search(rf"\b{name}=(\d+)", r["scenario"])
            return int(m.group(1)) if m else None
        row = {"family": r["family"], "scenario": r["scenario"], "k": int(r["turns"]), "n": int(r["games"]), "t": num("t"), "lands": num("lands"),
               "hand": num("hand"), "blockers": num("blockers"), "ge": np.array([float(r[f"ge{d}"]) for d in LIFE])}
        if r["family"].startswith("board"):
            name = r["scenario"].split(" lands=")[0]
            row["cards"] = [] if name == "nothing" else [FULL[c] for c in name.split(" + ")]
        out.append(row)
    return out


def features(r):
    return [r["cards"].count(x) for x in CARDS] + [clock.EXTRA[x](r["cards"], r["lands"]) for x in EXTRA]


def curve_through(need, y):
    """The kill chance at 0, 1, 2, ... more damage needed: the average of the points around each, never rising."""
    need, y = np.clip(need.ravel(), 0, MOST), y.ravel()
    i = np.minimum(need.astype(int), MOST - 1)
    f = need - i
    num = np.bincount(i, (1 - f) * y, MOST + 2) + np.bincount(i + 1, f * y, MOST + 2)
    den = np.bincount(i, 1 - f, MOST + 2) + np.bincount(i + 1, f, MOST + 2)
    out, last = [], None
    for a, b in zip(num[:MOST + 1], den[:MOST + 1]):
        # past the last point it fades out; before the first they need nothing more
        last = min(last or 1.0, a / b) if b > 1e-9 else 1.0 if last is None else last * 0.6
        out.append(last)
    return np.array(out)


def fit_boards(data, k):
    """The damage each permanent does in k turns, and the curves for what they find on top of it."""
    rows = [r for r in data if r["family"] == "board" and r["k"] == k and r["hand"] == 4 and r["blockers"] == 0]
    X, Y = np.array([features(r) for r in rows], float), np.array([r["ge"] for r in rows])
    where = {(g, l): np.array([clock.group(r["cards"]) == g and r["lands"] == l for r in rows]) for g in GROUPS for l in (1, 2, 3, 4)}
    s = FIT[k]

    def go(w):
        need, miss, curves = LIFE[None] - (X @ w)[:, None], np.zeros_like(Y), {}
        for key, m in where.items():
            curves[key] = c = curve_through(need[m], Y[m])
            miss[m] = np.abs(np.interp(np.clip(need[m], 0, MOST), np.arange(MOST + 1), c) - Y[m])
        return miss[:, s], curves

    def loss(w):
        return go(w)[0].mean() + 2e-4 * np.abs(w[len(CARDS):]).sum()

    known, below = STUDY.get("a turn", {}), [x in STUDY.get("below zero", []) for x in CARDS + EXTRA]
    w = np.array([known.get(c, 2.0) * k for c in CARDS] + [0.0] * len(EXTRA))
    best = loss(w)
    for step in (2, 1, 0.5, 0.25, 0.1):
        moved = True
        while moved:
            moved = False
            for i in range(len(w)):
                if i < len(CARDS) and CARDS[i] in known:
                    continue
                for d in (step, -step):
                    v = w.copy()
                    v[i] += d
                    if (v[i] >= 0 or below[i]) and (e := loss(v)) < best - 1e-6:
                        best, w, moved = e, v, True
                        break
    return w, go(w)[1]


def pool(rows):
    return np.average([r["ge"] for r in rows], axis=0, weights=[r["n"] * (WHEN[r["t"]] if r["family"] == "game_lands_power" else 1) for r in rows])


def shift(base, other, lives=range(3, 15)):
    """How much less damage `other` does than `base`: the slide that lines the two curves up best."""
    b = np.concatenate([[1.0], base])

    def err(d):
        use = [L for L in lives if 0 <= L + d <= 20]
        return sum(abs(np.interp(L + d, np.arange(21), b) - other[L - 1]) for L in use) / len(use)
    return float(min((x / 10 for x in range(-20, 121)), key=err))


def has_cards(post):
    """How often they have each card for you: [after 0, 1, 2, 3 turns][with 1, 2, 3, 4 lands], in percent."""
    rows = [r for r in csv.DictReader(open(HAS_DATA)) if r["post"] == str(int(post))]

    def table(column, early, games="games"):
        out = []
        for k in range(4):
            line = []
            for l in (1, 2, 3, 4):
                use = [r for r in rows if r["turns_given"] == str(k) and r["lands"] == str(l) and r["strips_early"] == str(early)]
                line.append(round(100 * float(np.average([float(r[column]) for r in use], weights=[int(r[games]) * WHEN[int(r["turns_had"])] for r in use]))))
            out.append(line)
        return out
    out = {name: table(column, 0) for name, column in STUDY["has"].items()}
    out["Strip Mine, used as soon as they can"] = table("strip_mine", 1)
    out |= {name + clock.NONE_THEN: table(column, 0, "late_games") for name, column in STUDY.get("none then", {}).items()}
    for name in STUDY.get("not post-board" if post else "not game 1", []):
        del out[name]
    return out


def fit(data):
    out = {}

    def least(label):
        return -9.0 if label in STUDY.get("below zero", []) else 0.0
    for k in (1, 2, 3):
        w, curves = fit_boards(data, k)

        def game(family, t, text):
            return pool([r for r in data if r["family"] == family and r["t"] == t and r["k"] == k and r["scenario"].endswith(text)])
        slower = {}
        for label, family, text in (("holds up removal", "game", STUDY["holds"] + " g1"), ("post-board", "game", "taps_out post"),
                                    ("their best creature is gone", "game_answered", "best creature answered"),
                                    ("their best two are gone", "game_answered", "best two answered"), ("you have a blocker", "game_answered", "you have a blocker")):
            slower[label] = [max(least(label), shift(game("game", t, "taps_out g1"), game(family, t, text))) for t in (1, 2, 3, 4)]
        # the same on a board you can see. What they've already played doesn't change, so these cost them far less
        plain = {(r["scenario"].split(" hand=")[0]): r["ge"] for r in data if r["family"] == "board" and r["k"] == k and r["hand"] == 4 and r["blockers"] == 0}
        seen = {}
        for label, text in (("holds up removal", STUDY["holds"]), ("post-board", "post"), ("you have a blocker", "blocker")):
            seen[label] = []
            for lands in (1, 2, 3, 4):
                got = [shift(plain[r["scenario"].split(" hand=")[0]], r["ge"]) for r in data
                       if r["family"] == "board_variant" and r["k"] == k and r["lands"] == lands and r["scenario"].endswith(text)]
                seen[label].append(max(least(label), round(float(np.mean(got)), 1)))
        by_hand = {}
        for r in data:
            if r["family"] == "board" and r["k"] == k and r["blockers"] == 0 and len(r["cards"]) <= 2:
                by_hand.setdefault((r["scenario"].split(" lands=")[0], r["lands"]), {})[r["hand"]] = r["ge"]
        per = [shift(h[2], h[6], range(3, 13)) / -4 for h in by_hand.values() if 2 in h and 6 in h]
        typical = [pool([r for r in data if r["family"] == "game_lands_power" and r["t"] >= 1 and r["lands"] == l and r["k"] == k]) for l in (1, 2, 3, 4)]
        out[k] = {"turns": k, "damage": {c: round(float(x), 1) for c, x in zip(CARDS, w)}, "extra": {c: round(float(x), 1) for c, x in zip(EXTRA, w[len(CARDS):])},
                  "each card in hand after four": round(float(np.mean(per)), 1), "slower": slower, "slower on a board you can see": seen,
                  "finds": {g: [[round(100 * float(v)) for v in curves[g, l]] for l in (1, 2, 3, 4)] for g in GROUPS},
                  "typical": [[100] + [round(100 * float(v)) for v in c] for c in typical]}
    return out


def check(data, weights):
    """How far the weights miss the simulated boards, using the solver's own sums. In points out of 100."""
    print("Miss in points, at 4 to 12 life:")
    for k in (1, 2, 3):
        w = weights[k]
        for n in (0, 1, 2, 3):
            miss = []
            for r in data:
                if r["family"] == "board" and r["k"] == k and r["hand"] == 4 and r["blockers"] == 0 and len(r["cards"]) == n:
                    d, c = clock.board_damage(w, r["cards"], r["lands"]), clock.finds(w, r["cards"], r["lands"])
                    miss += [(100 * abs(clock.look(c, L - d) - r["ge"][L - 1]), r["scenario"], L) for L in range(4, 13)]
            miss.sort(reverse=True)
            print(f"  {k} turn(s), {n} of their cards: average {sum(m[0] for m in miss) / len(miss):.1f}, one in twenty over {miss[len(miss) // 20][0]:.0f}, "
                  f"worst {miss[0][0]:.0f} ({miss[0][1].split(' hand')[0]}, {miss[0][2]} life)")


HEAD = '''"""The clock weights: how much damage each deck's board does, and how often it finds more. Used by clock.py.

Written by research/fit.py from the simulated games in research/ (mardu_clock.csv and mardu_cards.csv, and the same for
reanimator). You can edit the numbers by hand: `python research/fit.py mardu --check` says how far they are from the games.

For each deck and number of turns (1, 2 or 3):
- damage: what each permanent does to you over those turns by itself.
- extra: more damage for cards that work together.
- each card in hand after four: more damage for each (less with fewer than four).
- slower: damage they lose (below zero: gain), with 1, 2, 3 and 4 or more lands. "You have a blocker" isn't used in scores yet.
- finds: the percentage of games where they find 0, 1, 2, ... more damage than the board has, with 1, 2, 3 and 4 lands.
- typical: when you don't know their board, the percentage of games they've done 0, 1, 2, ... damage, with 1, 2, 3 and 4 lands.

Then, for each deck, "has" and "has post-board": the percentage of games where they have each card for you after 0, 1, 2 and 3 turns
(one row each), with 1, 2, 3 and 4 lands. "Exile" is Swords to Plowshares and "Kill" is Galvanic Discharge or Fatal Push.
"Reanimate" is on a creature in your graveyard. "If they couldn't stop Doomsday" only counts games where they had no usable
Force of Will or Daze when it resolved, and the solver uses those rows for any that could have stopped it. Dimir Reanimator's boards don't count Atraxa unless you say she's in play.
"""

WEIGHTS = '''

if __name__ == "__main__":
    rows = load()
    if "--check" in sys.argv:
        from doomsday_bot.clock_weights import WEIGHTS
        check(rows, WEIGHTS[DECK])
    else:
        found = fit(rows)
        for k in found:
            print(f"\n{k} TURN(S)")
            for part in ("damage", "extra", "slower", "slower on a board you can see"):
                print(f"  {part}:")
                for name, v in found[k][part].items():
                    print(f"    {name:44} {v}")
            print("  each card in hand after four:", found[k]["each card in hand after four"])
        print()
        check(rows, found)
        if "--write" in sys.argv:
            found |= {"has": has_cards(False), "has post-board": has_cards(True)}
            from doomsday_bot.clock_weights import WEIGHTS
            OUT.write_text(HEAD + pprint.pformat({**WEIGHTS, DECK: found}, width=150, compact=True, sort_dicts=False) + "\n", encoding="utf-8")
            print("Wrote", OUT.relative_to(ROOT))
