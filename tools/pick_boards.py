"""Works out which board each day gets, and writes the list to doomsday_bot/deals.py.

A board can be winnable and still be a bad puzzle, when even its best pile nearly always loses. So the compiled search looks
for a pile that scores at least puzzles.LEAST on each one, and puzzles.CLEVER more than any pile everyone knows (stock.py). That takes too long to do while someone waits, and every server and
browser has to agree on the day's board, so it's done here, ahead of time. (Random puzzles are checked in the browser as they're dealt.)

    python tools/pick_boards.py            # needs wasmtime. A few minutes on two cores
    python tools/pick_boards.py --check 40 # look again at 40 days

Run it after changing the board generator, the deck lists or the rules."""

import argparse
import multiprocessing
import pathlib
import random
import sys
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import compiled, engine, puzzles, stock  # noqa: E402

START, DAYS = date(2026, 12, 26), 365
SECONDS = 1.5  # how long to look before giving up on a board. Most are settled in a small part of that


def good(board: dict) -> bool:
    run, left = compiled.engine(), dict(engine.pile_choices(board))
    need = max(puzzles.LEAST, puzzles.CLEVER + compiled.best_of(board, [p for p in stock.STOCK_PILES if all(p.count(c) <= left.get(c, 0) for c in p)], run))
    if need > engine.MAX_SCORE:
        return False
    top = compiled.search(board, SECONDS, run, enough=need)
    return bool(top) and top[0]["score"]["total"] >= need


def daily(day: str) -> int:
    """Which of the day's boards to deal: the first good one."""
    return next((n for n in range(puzzles.ATTEMPTS) if good(puzzles.attempt(day, "Timeless", 0, n))), 0)


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--check", type=int, metavar="N")
    check = args.parse_args().check
    if check:
        days = [(START + timedelta(n)).isoformat() for n in random.sample(range(DAYS), min(DAYS, check))]
        bad = [d for d in days if not good(puzzles.deal(d, "Timeless"))]
        sys.exit(f"Not good enough any more: {bad}. Run tools/pick_boards.py." if bad else None)
    with multiprocessing.Pool() as pool:
        days = pool.map(daily, [(START + timedelta(n)).isoformat() for n in range(DAYS)], chunksize=8)
    lines = lambda s: "\n".join(f'    "{s[i:i + 120]}"' for i in range(0, len(s), 120))
    (ROOT / "doomsday_bot" / "deals.py").write_text(f'''"""Which board each day gets: the first with a pile that scores at least {puzzles.LEAST}, and {puzzles.CLEVER} more than any stock pile. Written by tools/pick_boards.py, don't edit by hand."""

START = "{START.isoformat()}"
# For each day from then on, which of its boards to deal, as one of 0-9 then a-z
DAILY = (
{lines("".join("0123456789abcdefghijklmnopqrstuvwxyz"[n] for n in days))}
)
''', encoding="utf-8")
    print(f"{sum(n > 0 for n in days)} of {DAYS} days don't use their first board.")


if __name__ == "__main__":
    main()
