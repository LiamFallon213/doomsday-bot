"""Runs the compiled pile search (fast/search.wasm) from Python, for the bot. The page runs the same file in the browser.

It gets through about 30 times as many piles as the Python search. It needs the wasmtime package, which works on
Windows, Mac and Linux with nothing to build. Without it, engine() is None and solver.py searches in Python instead."""

from __future__ import annotations

import base64
import logging
import pathlib
import threading
import time

from . import fast, solver

log = logging.getLogger(__name__)

WASM = pathlib.Path(__file__).resolve().parent.parent / "fast" / "search.wasm"
ROOM = 131072  # the size of the buffer both sides write to

_module = None
_warned = False
REST = 0.0  # how long to pause after each bit of searching, compared with how long it took. The bot raises it
_lock = threading.Lock()


class Engine:
    """One copy of the search, with its own memory. Not for sharing between threads: they're cheap, so make another."""

    def __init__(self):
        import wasmtime
        global _module
        with _lock:
            if _module is None:
                shared = wasmtime.Engine()
                _module = (shared, wasmtime.Module.from_file(shared, str(WASM)))
        self.store = wasmtime.Store(_module[0])
        self.exports = wasmtime.Instance(self.store, _module[1], []).exports(self.store)
        self.memory, self.at = self.exports["memory"], self.call("buffer")

    def call(self, name: str, *args):
        return self.exports[name](self.store, *args)

    def put(self, data: bytes) -> None:
        self.memory.write(self.store, data, self.at)

    def read(self, size: int) -> bytes:
        return bytes(self.memory.read(self.store, self.at, self.at + size))


def engine() -> Engine | None:
    try:
        return Engine()
    except Exception as e:  # no wasmtime here, or no search.wasm
        global _warned
        if _warned:
            return None
        _warned = True
        log.warning("Searching in Python, which is slower (%s). To fix it: pip install wasmtime", e)
        return None


def best_of(board: dict, piles: list, run: Engine) -> int:
    """The best score any of these piles gets."""
    run.put(fast.pack(board))
    run.call("load", 0)
    best = 0
    for p in piles:
        run.put(bytes(fast.ids(p)))
        run.call("check", 0, 0)
        got = fast.read(run.read(8192))
        best = max(best, got["total"] if got["status"] == 1 else 0)
    return best


def search(board: dict, seconds: float, run: Engine, enough: float = 101) -> list[dict]:
    """The best piles found in about this long, best first, like Solver.top(). It stops early once one scores `enough`,
    or once the list is full of piles that can't be beaten."""
    listing = solver.Compiled(board)
    plan, end = listing.plan(), time.monotonic() + seconds
    boards = [base64.b64decode(b) for b in plan["boards"]]

    def load():
        for i, b in enumerate(boards):
            run.put(b)
            run.call("load", i)
    load()
    run.call("setTieBreak", len(boards) - 1)
    for i, w in enumerate(plan["weights"]):
        run.call("setTieWeight", i + 1, float(w))
    run.put(base64.b64decode(plan["search"]))
    run.call("plan", 0, 1)
    r, going = {"floor": 0, "best": 0, "full": False}, True
    while going and not r["full"] and r["best"] < enough and time.monotonic() < end:
        began = time.monotonic()
        until = min(end, began + (0.1 if REST else 0.25))
        while going and time.monotonic() < until:
            going = run.call("step", float(r["floor"]), float(r["best"])) != -1
        found = run.call("take")
        raw = run.read(8 * found)
        r = listing.news({"add": [list(raw[8 * i:8 * i + 8]) for i in range(found)]})
        if REST:
            time.sleep(REST * (time.monotonic() - began))
    lines = []
    while r.get("need"):  # the lines to show for the piles that made the list. Reading one can turn up another
        for ids in r["need"]:
            run.put(bytes(ids))
            run.call("check", 0, 1)
            lines.append([ids, base64.b64encode(run.read(8192)).decode()])
        r = listing.news({"lines": lines})
        lines = []
    listing.tried = int(run.call("triedSoFar"))
    return [{**t, "tried": listing.tried} for t in r.get("top", [])]
