"""Run the simulator and keep each deck's results in its own folder, research/decks/<deck>/, with post-board games in post_board/ there.

    python research/run_decks.py                      every deck that hasn't been run yet, two at a time
    python research/run_decks.py "UBx Tempo" --again   one deck, from scratch
    python research/run_decks.py --post               only the post-board games, for every deck that hasn't got them (add --again for new ones)
    python research/run_decks.py --open               only how often each deck has mana left for removal
    python research/run_decks.py --scour              only how much two more cards in their graveyard help each deck
    python research/run_decks.py --tune                work out how much each deck wants each card first (writes tuned.h)

games.csv, boards.csv and cards.csv are described at the top of clock.cpp. Afterwards: weights.py all --write, then deck_report.py all."""
import concurrent.futures
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from doomsday_bot import metagame  # noqa: E402

GAMES = {"games": 50_000, "boards": 8_000, "cards": 50_000}  # for each case
# Post-board, more of them: they're also split by how many cards were kept, and by whether they could have countered Doomsday
POST_GAMES = {"games": 100_000, "boards": 8_000, "cards": 150_000}
FEWER = {("Simic Nadu", "boards"): 3_000}  # its turns take many times longer than any other deck's
SEED = 20261226
CLOCK = HERE / "clock"
OPEN_GAMES = 400_000  # how often they have mana left for removal: a few seconds a deck
SCOUR_GAMES = 100_000  # what two more cards in their graveyard do for them: the same games with and without


def slug(name):
    return name.lower().replace(" ", "_").replace("-", "_")


def build():
    subprocess.run(["clang++", "-O3", "-march=native", "-std=c++17", "-o", str(CLOCK), str(HERE / "clock.cpp")], check=True)


def run(name, again):
    folder = HERE / "decks" / slug(name)
    folder.mkdir(parents=True, exist_ok=True)
    for i, (job, n) in enumerate(GAMES.items()):
        path = folder / f"{job}.csv"
        if again or not path.exists():
            n = FEWER.get((name, job), n)
            out = subprocess.run([str(CLOCK), name, job, str(n), str(SEED + i), "g1"], capture_output=True, text=True, check=True).stdout
            path.write_text(out, encoding="utf-8")  # only once it's finished, so a stopped run can pick up where it left off
    print("done:", name, flush=True)


def run_post(name, again):
    """The post-board games, in a folder of their own: research/decks/<deck>/post_board/."""
    folder = HERE / "decks" / slug(name) / "post_board"
    folder.mkdir(parents=True, exist_ok=True)
    for i, (job, n) in enumerate(POST_GAMES.items()):
        path = folder / f"{job}.csv"
        if again or not path.exists():
            n = FEWER.get((name, job), n)
            out = subprocess.run([str(CLOCK), name, job, str(n), str(SEED + 100 + i), "post"], capture_output=True, text=True, check=True).stdout
            path.write_text(out, encoding="utf-8")
    print("done post-board:", name, flush=True)


def run_open(name, again):
    """How often they still have the mana for their removal after a turn spent killing you: open.csv, game 1 and post-board."""
    for post in (False, True):
        folder = HERE / "decks" / slug(name) / ("post_board" if post else "")
        path = folder / "open.csv"
        if again or not path.exists():
            out = subprocess.run([str(CLOCK), name, "open", str(OPEN_GAMES), str(SEED + 200 + post), "post" if post else "g1"], capture_output=True, text=True, check=True).stdout
            path.write_text(out, encoding="utf-8")


def run_scour(name, again):
    """How much two more cards in their graveyard help them, for when you aim Thought Scour at them: scour.csv."""
    path = HERE / "decks" / slug(name) / "scour.csv"
    if again or not path.exists():
        path.write_text(subprocess.run([str(CLOCK), name, "scour", str(SCOUR_GAMES), str(SEED + 300)], capture_output=True, text=True, check=True).stdout, encoding="utf-8")


def tune(name):
    r = subprocess.run([str(CLOCK), name, "tune", "25000"], capture_output=True, text=True, check=True)
    print(r.stderr.strip(), flush=True)
    return r.stdout.strip()


def mulligans(names):
    """What each deck keeps post-board: how often it ends up on each hand size, and with a counterspell or hate it can use."""
    rows = [subprocess.run([str(CLOCK), d, "hands", "200000", str(SEED)], capture_output=True, text=True, check=True).stdout.strip() for d in names]
    (HERE / "decks" / "mulligans.csv").write_text("deck,on_the,looks_for,seven,six,five,four,cards,has_one\n" + "\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    asked = [a for a in sys.argv[1:] if not a.startswith("--")] or [d["name"] for d in metagame.DECKS]
    build()
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        if "--tune" in sys.argv:
            rows = [r for r in pool.map(tune, asked) if r]
            (HERE / "tuned.h").write_text("/* How much each deck wants to play each card, where that differs from values(). Written by run_decks.py --tune */\n"
                                          "static const struct { int deck, card; double v; } TUNED[] = {\n" + "\n".join(rows) + "\n};\n", encoding="utf-8")
        elif "--scour" in sys.argv:
            list(pool.map(lambda d: run_scour(d, "--again" in sys.argv), asked))
        elif "--open" in sys.argv:
            list(pool.map(lambda d: run_open(d, "--again" in sys.argv), asked))
        else:
            again = "--again" in sys.argv
            list(pool.map(lambda d: run_open(d, again), asked))
            list(pool.map(lambda d: run_scour(d, again), asked))
            if "--post" not in sys.argv:
                list(pool.map(lambda d: run(d, again), asked))
            list(pool.map(lambda d: run_post(d, again), asked))
            mulligans([d["name"] for d in metagame.DECKS])
