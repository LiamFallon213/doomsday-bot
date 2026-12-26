"""Write the Arena card IDs that Read my game needs into the page (docs/index.html).

Arena's log names cards by number, and every printing has its own. This lists the numbers for our deck, the cards the
solver knows, and every deck in metagame.py. The page asks Scryfall about any others, where it can reach it.
Run it after adding a card or a deck, or when a new printing isn't recognised:

    python tools/arena_ids.py            # get the current list from Draftmancer (MIT licence) and rewrite the page
    python tools/arena_ids.py cards.json # or use a copy you already have
    python tools/arena_ids.py --check    # exit 1 if a card has no number
"""

from __future__ import annotations

import ast
import json
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs" / "index.html"
SOURCE = "https://raw.githubusercontent.com/Senryoku/Draftmancer/master/data/MTGADataDebug.json"
OPEN = '<script type="application/json" id="arena-ids">'
BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest"}  # the log says which these are, whatever the art
sys.path.insert(0, str(ROOT))


def wanted() -> set[str]:
    from doomsday_bot import engine, metagame, solver
    o = solver.options()
    names = {c for d in metagame.DECKS for part in ("main", "side") for _, c, *_ in d[part]}
    names |= {*o["cards"], *o["opp_holding"], engine.LURRUS, *(c.split(" (")[0] for c in o["opp_in_play"] if c != solver.NO_CREATURES)}
    return names - BASICS - {"Marit Lage"}  # a token: the source only has cards


def listed(page: str) -> dict[str, list[int]]:
    return json.loads(re.search(re.escape(OPEN) + "(.*?)</script>", page, re.S)[1])


def plain(name: str) -> str:
    """Without accents: the source writes Khazad-dum."""
    return "".join(c for c in unicodedata.normalize("NFD", name) if not unicodedata.combining(c))


def build(source: dict[str, int]) -> dict[str, list[int]]:
    """Keys look like "('Brainstorm', '1', 'sta')", and both faces of a card share one key."""
    ids: dict[str, set[int]] = {}
    for key, number in source.items():
        try:
            full = ast.literal_eval(key)[0]
        except (SyntaxError, ValueError):
            continue
        for name in {full, full.split(" // ")[0]}:
            ids.setdefault(plain(name.removeprefix("A-")), set()).add(number)  # A- is Arena's rebalanced version
    return {n: sorted(ids[plain(n)]) for n in sorted(wanted()) if plain(n) in ids}


def main() -> int:
    page = PAGE.read_text(encoding="utf-8")
    if "--check" in sys.argv:
        missing = sorted(wanted() - listed(page).keys())
        print("No Arena ID for: " + ", ".join(missing) if missing else "Every card has an Arena ID.")
        return bool(missing)
    if len(sys.argv) > 1:
        source = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    else:
        with urllib.request.urlopen(SOURCE, timeout=60) as r:
            source = json.load(r)
    table = build(source)
    PAGE.write_text(re.sub(re.escape(OPEN) + ".*?</script>", lambda _: OPEN + json.dumps(table, separators=(",", ":"), ensure_ascii=False) + "</script>",
                           page, count=1, flags=re.S), encoding="utf-8")
    print(f"{len(table)} cards, {sum(map(len, table.values()))} numbers. Missing: {sorted(wanted() - table.keys()) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
