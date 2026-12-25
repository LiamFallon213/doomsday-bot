"""Builds the compiled search (fast/search.cpp): the card tables from the bot's own Python, then the program itself.

    python3 tools/build_fast.py            # fast/tables.h, fast/search.wasm (the page) and fast/search.so (the tests)
    python3 tools/build_fast.py --check    # is it up to date with the Python and the C++?

It needs clang and wasm-ld (Ubuntu: apt install clang lld). The page only needs search.wasm, which is kept in the repo."""
import hashlib
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import engine, fast, odds  # noqa: E402

FAST = ROOT / "fast"
COLOR = {"W": 1, "U": 2, "B": 4, "R": 8, "G": 16, "C": 32}
TYPES = ("Island", "Swamp", "Plains", "Mountain", "Forest")
KINDS = ("land", "creature", "instant", "sorcery", "artifact", "enchantment")
LAND_KINDS = ("basic", "shock", "tapped", "fast", "cavern", "fetch")


def ident(name: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in name.replace("'", "").replace(",", ""))


def types(names) -> int:
    return sum(1 << TYPES.index(t) for t in names)


def tables() -> str:
    cards, lands, moxes, threats, theirs = fast.CARDS, fast.LAND_NAMES, fast.MOX_COLORS, fast.THREATS, fast.THEIRS
    out = ["// Made by tools/build_fast.py from doomsday_bot/engine.py and odds.py. Don't edit it by hand.", "#pragma once", "// clang-format off"]
    out.append(f"enum {{ NC = {len(cards)}, NL = {len(lands)}, NM = {len(moxes)}, NT = {len(threats)}, NO = {len(theirs)}, "
               f"TURNS = {fast.TURNS}, MANA = {fast.MANA}, PAID = {fast.PAID}, HORIZON = {engine.HORIZON}, CAREFUL = {engine.CAREFUL}, "
               f"NODE_LIMIT = {engine.NODE_LIMIT} }};")
    out.append("enum Card { " + ", ".join(f"C_{ident(c)} = {i}" for i, c in enumerate(cards)) + " };")
    out.append("enum Threat { " + ", ".join(f"T_{ident(t)} = {i}" for i, t in enumerate(threats)) + " };")
    out.append("enum Their { " + ", ".join(f"O_{ident(o)} = {i}" for i, o in enumerate(theirs)) + " };")
    out.append("enum CardKind { " + ", ".join(f"K_{k}" for k in KINDS) + " };")
    out.append("enum LandKind { " + ", ".join(f"L_{k}" for k in LAND_KINDS) + " };")

    def row(kind, name, values):
        name, sub = (name.split("[")[0], "[" + name.split("[")[1]) if "[" in name else (name, "")
        out.append(f"static constexpr {kind} {name}[]{sub} = {{{', '.join(str(v) for v in values)}}};")

    row("u8", "CKIND", (KINDS.index(engine.kind_of(c)) for c in cards))
    row("u8", "CMV", (engine.mana_value(c) for c in cards))
    row("u8", "CBLUE", (int(engine.is_blue(c)) for c in cards))
    row("u8", "CNOCAST", (int(c in engine.NOT_CAST or c in engine.COUNTERS) for c in cards))
    row("u8", "CDEV", (engine.DEVOTION.get(c, 0) for c in cards))
    row("i8", "CLAND", (lands.index(c) if c in lands else -1 for c in cards))
    row("i8", "CMOX", (moxes.index(engine.colors_of(c)) if engine.colors_of(c) else -1 for c in cards))
    # a symbol is the colors that pay for it, 255 for any; colored symbols first, the way Checker.pay() takes them
    pips = [[255 if p == "*" else sum(COLOR[x] for x in p) for p in sorted(engine.pips(c), key=lambda p: p == "*")] for c in cards]
    row("u8", "CPIPS[8]", ("{" + ", ".join(map(str, p + [0] * (8 - len(p)))) + "}" for p in pips))
    row("u8", "LCARD", (cards.index(n) for n in lands))
    row("u8", "LKIND", (LAND_KINDS.index(engine.LANDS[n]["kind"]) for n in lands))
    row("u8", "LTYPES", (types(engine.LANDS[n]["types"]) for n in lands))
    row("u8", "LFINDS", (types(engine.LANDS[n].get("finds", ())) for n in lands))
    # the colors a source makes, in the order the Python tries them
    order = lambda s: "{" + ", ".join(str(COLOR[x]) for x in s) + ("" if len(s) == 3 else ", 0" * (3 - len(s))).lstrip(", " if not s else "") + "}"
    row("u8", "LCOLORS[3]", (order(engine.LANDS[n]["colors"]) for n in lands))
    row("u8", "MCOLORS[3]", (order(m) for m in moxes))
    row("u8", "OCOST", (engine.OPP_CREATURES.get(o, 9) for o in theirs))
    held = sum(1 << i for i, t in enumerate(threats) if t in odds.HELD)
    counters = sum(1 << i for i, t in enumerate(threats) if t in engine.COUNTERS)
    out.append(f"static constexpr u32 HELD_MASK = {held}u, COUNTER_MASK = {counters}u;")
    row("u8", "TPLAYS", (theirs.index(t) if t in theirs and t in odds.PLAYED else 255 for t in threats))
    return "\n".join(out) + "\n"


def source() -> str:
    """Which source search.wasm was made from."""
    return hashlib.sha256((FAST / "search.cpp").read_bytes() + (FAST / "tables.h").read_bytes()).hexdigest() + "\n"


def main() -> int:
    text, path = tables(), FAST / "tables.h"
    if "--check" in sys.argv:
        same = path.read_text(encoding="utf-8") == text and (FAST / "built_from.txt").read_text() == source()
        print("The compiled search is up to date." if same else "The compiled search is out of date: run python3 tools/build_fast.py")
        return 0 if same else 1
    path.write_text(text, encoding="utf-8")
    flags = ["-std=c++20", "-O3", "-fno-exceptions", "-fno-rtti", "-Wall", "-Wextra", "-Wno-unused-parameter", "-ffp-contract=off", str(FAST / "search.cpp")]
    if "--test-only" not in sys.argv:
        web(flags)
    subprocess.run(["clang++", "-shared", "-fPIC", "-march=native", "-o", str(FAST / "search.so"), *flags], check=True)
    return 0


def web(flags: list[str]) -> None:
    subprocess.run(["clang++", "--target=wasm32", "-ffreestanding", "-nostdlib", "-mbulk-memory", "-msign-ext", "-mnontrapping-fptoint", "-flto",
                    "-Wl,--no-entry", "-Wl,--export-dynamic", "-Wl,--lto-O3", "-Wl,-z,stack-size=4194304", "-Wl,--strip-all", "-o", str(FAST / "search.wasm"), *flags], check=True)
    (FAST / "built_from.txt").write_text(source())
    print(f"fast/search.wasm is {(FAST / 'search.wasm').stat().st_size:,} bytes.")


if __name__ == "__main__":
    raise SystemExit(main())
