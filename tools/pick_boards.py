"""Picks the daily puzzles, and writes the list to doomsday_bot/deals.py.

A board can be winnable and still be a dull puzzle, so this goes through thousands of them ahead of time and keeps the ones with an idea in them
(Liam): THEMES below. The compiled search plays each one out. Every server and browser reads the same list, so they agree on the day's board.
(Random puzzles are checked in the browser as they're dealt.)

    python tools/pick_boards.py            # needs wasmtime. About an hour on two cores. It can be stopped and started again
    python tools/pick_boards.py --deal     # only deal out the boards already found
    python tools/pick_boards.py --check 40 # look again at 40 days

Run it after changing the board generator, the deck lists or the rules (delete research/boards.part first)."""

import argparse
import collections
import itertools
import json
import multiprocessing
import pathlib
import random
import sys
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import compiled, deals, engine, metagame, puzzles, stock  # noqa: E402

DAYS = 365
FOUND = ROOT / "research" / "boards.part"
PLAIN, TIGHT = 9000, 3200  # how many boards of each kind to go through
LEAST = 45     # the best pile's score. Higher than puzzles.LEAST: a good idea should also work most of the time
QUICK, SECONDS = 0.7, 3.0  # a first look, and a proper one if it might be good
ODD = {"Cauldron's Gift", "Manamorphose", "Treasure Cruise", "Demonic Tutor", "Mystical Tutor", "Dark Ritual", "Deathrite Shaman", "Thoughtseize",
       "Veil of Summer", "Fatal Push", "Ponder", "Doomsday"}
cards = lambda zone: [c for c in zone or [] if not c.startswith("No ")]
role = lambda c: metagame.ROLES.get(c.split(" (")[0], ("",))[0]


def scarce(f: dict) -> bool:
    return f["mana"] <= 1 and len(f["hand"]) == 0


# What makes a board worth a day. Each takes the facts about a board, and most boards fit none
THEMES = {
    "wins this turn": lambda f: f["turn"] == 0 and f["mana"] <= 2,
    "through hate": lambda f: f["hate"] and f["score"] >= f["stock"] + 25,
    "one answer": lambda f: f["score"] >= f["next"] + 12,
    "odd card": lambda f: f["odd"],
    "patience": lambda f: f["turn"] == 2 and f["score"] >= f["sooner"] + 15,
    "known counter": lambda f: f["counter"] and f["score"] >= f["stock"] + 20,
    "low life": lambda f: f["life"] <= 3,
    "nothing left": scarce,
}


def look(number: str) -> dict | None:
    """The facts about one board, or None if it isn't worth a day."""
    b = puzzles.pooled(number)
    if not puzzles.in_main(b):
        return None
    run, left = compiled.engine(), dict(engine.pile_choices(b))
    known = compiled.best_of(b, [p for p in stock.STOCK_PILES if all(p.count(c) <= left.get(c, 0) for c in p)], run)
    need = max(LEAST, known + (puzzles.CLEVER if number[0] == puzzles.TIGHT else 12))
    if need > engine.MAX_SCORE:
        return None
    top = compiled.search(b, QUICK, run)
    if not top or top[0]["score"]["total"] < need - 5 or number[0] == puzzles.TIGHT and top[0]["score"]["turn"] != 0:
        return None
    top = compiled.search(b, SECONDS, compiled.engine())
    pile, score = top[0]["pile"], top[0]["score"]
    if score["total"] < need:
        return None
    d, run = b["opponent_detail"], compiled.engine()
    others = [t for t in top if sorted(t["pile"]) != sorted(pile)]
    most = lambda ts: max((t["score"]["total"] for t in ts), default=0)
    close = sum(compiled.best_of(b, [list(p)], run) >= score["total"] - 8 for p in set(itertools.permutations(pile)))
    odd = [c for c in pile if c in ODD]
    f = {"n": number, "score": score["total"], "stock": known, "turn": score["turn"], "pile": pile, "next": most(others), "orders": close, "life": b["life"],
         "sooner": most([t for t in top if t["score"]["turn"] < score["turn"]]), "deck": b["opponent_deck"], "hand": cards(b["hand"]), "mana": len(cards(b["battlefield"])),
         "hate": any(role(c) in ("tax", "graveyard") for c in d["in_play"]), "counter": (d["holding"] or "").split(" (")[0] in engine.COUNTERS | {"Stifle", "Consign to Memory"},
         "odd": bool(odd) and score["total"] >= most([t for t in others if not set(odd) & set(t["pile"])]) + 5}
    f["themes"] = [t for t, fits in THEMES.items() if fits(f)]
    return f if f["themes"] else None


def hunt() -> None:
    done = {json.loads(line)["n"] for line in FOUND.read_text().splitlines()} if FOUND.exists() else set()
    todo = [f"{i}" for i in range(1, PLAIN + 1)] + [f"{puzzles.TIGHT}{i}" for i in range(1, TIGHT + 1)]
    random.Random(1).shuffle(todo)  # so there's a bit of everything if it's stopped early
    todo = [n for n in todo if n not in done]
    with multiprocessing.Pool() as pool, FOUND.open("a") as out:
        for i, (n, f) in enumerate(zip(todo, pool.imap(look, todo, chunksize=4)), 1):
            out.write(json.dumps(f or {"n": n}) + "\n")
            out.flush()
            if i % 200 == 0:
                print(f"{i} of {len(todo)}", flush=True)


def order(found: list[dict], days: int) -> list[dict]:
    """A puzzle for each day: the themes take turns in no fixed pattern, with no opponent twice in a row and no answer again within two weeks."""
    rng, left, out = random.Random(7), sorted(found, key=lambda f: int(f["n"].strip(puzzles.TIGHT))), []
    rng.shuffle(left)
    count = lambda t: sum(t in f["themes"] for f in left)
    used = collections.Counter()
    while len(out) < days and left:
        week = [f["pick"] for f in out[-4:]]
        themes = sorted((t for t in THEMES if count(t)), key=lambda t: (t in week, used[t] + rng.random()))
        pick = None
        for strict in (True, False):
            for t in themes:
                fits = [f for f in left if t in f["themes"] and (not out or f["deck"] != out[-1]["deck"])
                        and not (strict and any(sorted(f["pile"]) == sorted(o["pile"]) for o in out[-14:]))]
                if fits:
                    pick = min(fits, key=lambda f: len(f["themes"])) | {"pick": t}  # boards that fit several can wait for a theme that's short
                    break
            if pick:
                break
        if not pick:
            break
        used[pick["pick"]] += 1
        left = [f for f in left if f["n"] != pick["n"]]
        out.append(pick)
    return out


def write(old: list[str], new: list[str]) -> None:
    rows, line = [], "   "
    for n in old + new:
        if len(line) + len(n) > 150:
            rows.append(line)
            line = "   "
        line += " " + n
    (ROOT / "doomsday_bot" / "deals.py").write_text(f'''"""Which board each day gets, picked for having an idea in it. Written by tools/pick_boards.py, don't edit by hand."""

START = "{deals.START}"
# For each day from then on, which board to deal (puzzles.pooled). The ones before NEW are from the day's own boards instead
NEW = {min(len(old), deals.NEW)}
DAILY = """
{chr(10).join(rows + [line])}
""".split()
''', encoding="utf-8")


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--check", type=int, metavar="N")
    args.add_argument("--deal", action="store_true")
    args.add_argument("--start", default=(date.today() + timedelta(1)).isoformat(), help="the first day to change. Days that have been played keep their boards")
    args = args.parse_args()
    if args.check:
        bad = [n for n in random.sample(deals.DAILY[deals.NEW:], args.check) if not look(n)]
        sys.exit(f"Not good enough any more: {bad}. Run tools/pick_boards.py." if bad else None)
    if not args.deal:
        hunt()
    found = [f | {"themes": [t for t, fits in THEMES.items() if fits(f)]} for f in map(json.loads, FOUND.read_text().splitlines()) if "score" in f]
    found = [f for f in found if f["themes"]]  # sorted again here, so THEMES can change without another search
    print(len(found), "good boards:", dict(collections.Counter(t for f in found for t in f["themes"])))
    keep = max(0, (date.fromisoformat(args.start) - date.fromisoformat(deals.START)).days)
    out = order(found, DAYS - keep)
    write(list(deals.DAILY[:keep]), [f["n"] for f in out])
    print(f"Dealt {len(out)} days from {args.start}:", dict(collections.Counter(f["pick"] for f in out)))


if __name__ == "__main__":
    main()
