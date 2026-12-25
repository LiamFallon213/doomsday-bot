"""The compiled search as a normal library, for the tests (the page uses the WebAssembly build of the same file)."""

import ctypes
import pathlib

from doomsday_bot import fast

LIBRARY = pathlib.Path(__file__).resolve().parent.parent / "fast" / "search.so"


class Native:
    def __init__(self, library: pathlib.Path | None = None):
        lib = self.lib = ctypes.CDLL(str(library or LIBRARY))
        lib.buffer.restype = ctypes.POINTER(ctypes.c_uint8)
        lib.triedSoFar.restype = ctypes.c_double
        lib.step.argtypes = [ctypes.c_double, ctypes.c_double]
        self.at = ctypes.addressof(lib.buffer().contents)

    def put(self, data: bytes) -> None:
        ctypes.memmove(self.at, data, len(data))

    def load(self, board: dict, which: int = 0, last: int | None = None) -> None:
        self.put(fast.pack(board, last))
        self.lib.load(which)

    def check(self, pile: list[str], which: int = 0, tidy: bool = True) -> dict:
        """The compiled engine's verdict on a pile, with the line it chose as fast.replay() reads it."""
        self.put(bytes(fast.ids(pile)))
        self.lib.check(which, int(tidy))
        return fast.read(ctypes.string_at(self.at, 1 << 14))
