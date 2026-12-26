"""Run the simulator and keep each deck's results in its own folder, research/decks/<deck>/.

    python research/run_decks.py                      every deck that hasn't been run yet, two at a time
    python research/run_decks.py "UBx Tempo" --again   one deck, from scratch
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
FEWER = {("Simic Nadu", "boards"): 3_000}  # its turns take many times longer than any other deck's
SEED = 20261226
CLOCK = HERE / "clock"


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
            out = subprocess.run([str(CLOCK), name, job, str(n), str(SEED + i)], capture_output=True, text=True, check=True).stdout
            path.write_text(out, encoding="utf-8")  # only once it's finished, so a stopped run can pick up where it left off
    print("done:", name, flush=True)


def tune(name):
    r = subprocess.run([str(CLOCK), name, "tune", "25000"], capture_output=True, text=True, check=True)
    print(r.stderr.strip(), flush=True)
    return r.stdout.strip()


if __name__ == "__main__":
    asked = [a for a in sys.argv[1:] if not a.startswith("--")] or [d["name"] for d in metagame.DECKS]
    build()
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        if "--tune" in sys.argv:
            rows = [r for r in pool.map(tune, asked) if r]
            (HERE / "tuned.h").write_text("/* How much each deck wants to play each card, where that differs from values(). Written by run_decks.py --tune */\n"
                                          "static const struct { int deck, card; double v; } TUNED[] = {\n" + "\n".join(rows) + "\n};\n", encoding="utf-8")
        else:
            list(pool.map(lambda d: run(d, "--again" in sys.argv), asked))
