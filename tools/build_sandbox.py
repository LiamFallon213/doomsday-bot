"""Copy the bot's Python rules into the sandbox page (docs/index.html).

The page runs these exact files in the browser with Pyodide, so the sandbox
and the Discord bot share one set of rules. The compiled pile search goes in
too: if engine.py's rules change, change fast/search.cpp to match and run
tools/build_fast.py first. Run this after changing any of them:

    python tools/build_sandbox.py          # rewrite the page
    python tools/build_sandbox.py --check  # exit 1 if the page is out of date
"""

from __future__ import annotations

import base64
import gzip
import html
import re
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs" / "index.html"
BEGIN = "<!-- PYTHON:BEGIN (written by tools/build_sandbox.py, don't edit by hand) -->"
END = "<!-- PYTHON:END -->"

# Everything the sandbox needs. bot.py, claude_client.py and sim.py stay out:
# they need Discord, the Anthropic SDK or a terminal.
MODULES = [
    "__init__.py",
    "config.py",
    "scoring.py",
    "db.py",
    "metagame.py",
    "clock_weights.py",
    "deals.py",
    "clock_boards.py",
    "clock.py",
    "odds.py",
    "puzzles.py",
    "engine.py",
    "fast.py",
    "practice.py",
    "service.py",
    "solver.py",
    "explain.py",
    "analysis.py",
    "sandbox.py",
]


WASM = '<script type="application/gzip" id="search-wasm">'


def packed_wasm(page: str) -> str:
    """The compiled search, zipped. Pythons zip the same file into different bytes, so if the page already holds
    this exact search, keep its copy."""
    wasm = (ROOT / "fast" / "search.wasm").read_bytes()
    old = re.search(re.escape(WASM) + "([^<]*)", page)
    if old:
        try:
            if gzip.decompress(base64.b64decode(old[1])) == wasm:
                return old[1]
        except (OSError, EOFError, ValueError, zlib.error):
            pass  # damaged: zip it again
    return base64.b64encode(gzip.compress(wasm, 9, mtime=0)).decode()


def block(page: str) -> str:
    parts = [BEGIN]
    for name in MODULES:
        src = (ROOT / "doomsday_bot" / name).read_text(encoding="utf-8")
        if "</script" in src.lower() or "<!--" in src:
            raise SystemExit(f"{name} contains text that would break the page's script tag")
        path = html.escape(f"doomsday_bot/{name}", quote=True)
        parts.append(f'<script type="text/x-python" data-path="{path}">\n{src}</script>')
    # the compiled pile search (tools/build_fast.py)
    parts.append(f"{WASM}{packed_wasm(page)}</script>")
    parts.append(END)
    return "\n".join(parts)


def built(page: str) -> str:
    start, end = page.index(BEGIN), page.index(END) + len(END)
    return page[:start] + block(page) + page[end:]


def main(argv: list[str]) -> int:
    page = PAGE.read_text(encoding="utf-8")
    new = built(page)
    if "--check" in argv:
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_fast.py"), "--check"], check=True)
        if new != page:
            print("docs/index.html is out of date: run python tools/build_sandbox.py")
            return 1
        print("docs/index.html matches the bot's Python.")
        return 0
    PAGE.write_text(new, encoding="utf-8")
    print(f"Wrote {len(MODULES)} modules into {PAGE.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
