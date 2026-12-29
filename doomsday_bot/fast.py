"""The compiled search: hands a board to fast/search.cpp, and turns what it finds back into steps you can read.

engine.py is still the rules. search.cpp follows it move for move, but it runs as machine code (WebAssembly in the
page), so it gets through far more piles. This file does the two ends:

- pack() writes the board, and every chance odds.py knows for it, as plain numbers.
- replay() takes the line the search picked, as a list of choices, and plays it out in engine.py to write the steps.
  Each choice has to be legal there and the line has to win, so a listed line is always one the Python agrees with.

The bot doesn't need any of this: it uses the Python search. The numbering below is shared with fast/tables.h, which
tools/build_fast.py writes from here."""

from __future__ import annotations

import struct

from . import engine, odds

CARDS = sorted([*engine.SPELLS, *engine.LANDS])
LAND_NAMES = sorted(engine.LANDS)
MOX_COLORS = sorted({engine.colors_of(c) for c in engine.SPELLS})
THREATS = sorted(odds.THREATS)
THEIRS = sorted({*engine.OPP_CREATURES, "Blood Moon", "Containment Priest", "Disruptor Flute", "Anointed Peacekeeper",
                 "Chalice of the Void on 1", "Chalice of the Void on 2"})
TURNS, MANA, PAID = 5, 6, 41  # how far the tables of chances go: turns given, their mana, life paid
SOON = engine.HORIZON + 1  # and turns you could win on

_CARD = {c: i for i, c in enumerate(CARDS)}
_THREAT = {t: i for i, t in enumerate(THREATS)}


def _tally(names, order) -> list[int]:
    return [names.count(n) for n in order]


def pack(board: dict, last: int | None = None) -> bytes | None:
    """The board as numbers, in the order search.cpp's load() reads them, or None if the check can't read this board."""
    built, _, _ = engine.setup(board, [])
    if built is None:
        return None
    st, ctx = built
    o = ctx.odds
    hand, gy = list(st.hand), list(st.gy)
    ints = [
        int(st.phase == "main"), {"": 0, "upkeep": 1, "end_step": 2}[st.pre_kind], int(st.land_drop), st.life, st.storm, st.turn,
        _THREAT[st.opp_held] + 1 if st.opp_held else 0, min(st.opp_mana, 100), int(st.opp_crypt), int(st.opp_once),
        int(st.opp_strip), int(st.opp_strip_hand), int(st.opp_ragavan), st.opp_drs, st.shaman.count("r"), st.shaman.count("t"), st.opp_gy,
        sum(1 << n for n in ctx.chalice if n < 31), int(ctx.blood_moon), int(ctx.leyline), -1 if ctx.max_spells is None else ctx.max_spells,
        ctx.last if last is None else last, ctx.max_turn, ctx.opp_lands, ctx.first_turn,
        -1 if ctx.opp_hand is None else min(ctx.opp_hand, 100), int(ctx.shaman_coming), ctx.held_cost, ctx.held_hard, sum(1 << _THREAT[t] for t in o.names), len(o.names),
        *(o.cost(t) for t in THREATS), *_tally(hand, CARDS), *_tally(gy, CARDS),
        *(st.lands.count((n, False)) for n in LAND_NAMES), *(st.lands.count((n, True)) for n in LAND_NAMES),
        *(st.mox.count((c, False)) for c in MOX_COLORS), *(st.mox.count((c, True)) for c in MOX_COLORS),
        *_tally(list(st.opp_creatures), THEIRS),
    ]
    live = set(o.names)
    floats = [*ctx.keeps]
    floats += [o.keeps(t, paid) for t in range(SOON) for paid in range(PAID)]
    floats += [o.show_gain(t, ready) if t else 1.0 for t in range(SOON) for ready in range(SOON)] + [o.most_gain]
    floats += [o.scoured(t, later) for t in range(SOON) for later in range(SOON)]
    floats += [o.chance(t, turns, mana) if t in live else 0.0 for t in THREATS for turns in range(TURNS) for mana in range(MANA)]
    for t in THREATS:
        for turns in range(TURNS):
            for mana in range(MANA):
                floats += o.again(t, turns, mana) if t in live and t in engine.COUNTERS else (0.0, 0.0)
    if len(ints) % 2:
        ints.append(0)  # keeps the doubles lined up
    return struct.pack(f"<{len(ints)}i{len(floats)}d", *ints, *floats)


def pack_search(kinds: list, left: dict, core: list, known: list, mox: list, need_oracle: bool, seed: int) -> bytes:
    """What to search through: the kinds of card (each a list of names that do the same thing here), which of them are
    core, the piles to start from, and where a Chrome Mox goes first."""
    ints = [len(kinds)]
    for k in kinds:
        ints += [len(k), *(_CARD[c] for c in k)]
    ints += [left.get(c, 0) for c in CARDS]
    ints += [int(k in core) for k in kinds]
    ints += [next((i for i, k in enumerate(kinds) if k in mox), -1), int(need_oracle), seed & 0x7FFFFFFF, len(known)]
    for p in known:
        ints += [_CARD[c] for c in p]
    return struct.pack(f"<{len(ints)}i", *ints)


def names(pile) -> list[str]:
    return [CARDS[i] for i in pile]


def ids(pile) -> list[int]:
    return [_CARD[c] for c in pile]


class Mismatch(Exception):
    """The compiled search and the Python don't agree about a line. It shouldn't happen: the pile is left off the list."""


def read(raw: bytes) -> dict:
    """What search.cpp's check() wrote about a pile: status 0 fails, 1 works, 2 ran out of time."""
    status, total, rushed, steps, hits, turn = struct.unpack_from("<6i", raw)
    if status != 1:
        return {"status": status, "total": 0, "rushed": bool(rushed), "path": [], "hits": []}
    picks = [struct.unpack_from("<iIi", raw, 24 + 12 * i) for i in range(steps)]
    at = 24 + 12 * steps
    at += -at % 8
    chance, bound = struct.unpack_from("<2d", raw, at)
    cost = [struct.unpack_from("<3d", raw, at + 16 + 24 * i) for i in range(hits)]
    path, used = [], 0
    for pick, live, n in picks:
        path.append(["m", pick] if pick >= 0 else ["c", live, [[int(t), kept] for t, _, kept in cost[used:used + n]]])
        used += n if pick < 0 else 0
    return {"status": 1, "total": total, "rushed": bool(rushed), "turn": turn, "chance": chance, "bound": bound, "path": path, "hits": cost}


def replay(board: dict, pile: list[str], path: list, used: list | None = None) -> dict:
    """The result for a pile (like engine.check), from the line the compiled search chose.

    path is one entry for each point where something is decided: ["m", i] your move, or the opponent's, is number i;
    ["c", live, hits] is a point where they could have used an unseen card: the ones still to worry about after it (as
    bits), and the ones that cost you here, as [threat, how much of your chance is left].
    used: for fallback(), a list to add those to, as (threat, what they'd do, its chance, what's left, how many steps came first, the position then)."""
    built, reason, notes = engine.setup(board, list(pile))
    if built is None:
        raise Mismatch(reason)
    st, ctx = built
    c = engine.Checker(ctx)
    st = engine.replace(st, live=tuple(sorted(ctx.odds.names)))
    node, steps, states, hits = ("you", st), [], [], []
    for entry in path:
        if node[0] == "you":
            states.append((len(steps), node[1]))
        if entry[0] == "c":
            if node[0] != "maybe":
                raise Mismatch("they had nothing to use there")
            asks = {a[0]: a for a in node[1]}
            for t, kept in entry[2]:
                a = asks[THREATS[t]]
                hits.append((a[0], a[1], a[2], kept, len(steps)))
                if used is not None:
                    used.append((a[0], a[2], a[1], kept, len(steps), a[3]))
            node = node[2](tuple(t for i, t in enumerate(THREATS) if entry[1] >> i & 1))
            continue
        kids = c.moves(node[1]) if node[0] == "you" else node[1] if node[0] in ("and", "or") else []
        if entry[1] >= len(kids):
            raise Mismatch("there's no such move")
        label, child = kids[entry[1]]
        if len(node) > 2 and node[2] == "shuffle":
            steps.append("Shuffle your library. This works in every order; one of the worst is shown.")
        elif label:
            steps.append(label)
        node = child
    if node[0] != "you" or not node[1].won:
        raise Mismatch("the line doesn't win")
    states.append((len(steps), node[1]))
    return engine.works(ctx, steps, states, hits, notes)


def fallback(board: dict, pile: list[str], path: list, threat: str) -> dict | None:
    """What you play once they've used this card on the line, if that still wins. Returns every step, how many of them come
    first, what they'd do, how much of your chance it keeps, and the end: cards in your library and devotion."""
    used = []
    first = [s.split(". ", 1)[1] for s in replay(board, pile, path, used)["steps"]]
    hits = [u for u in used if u[0] == threat and u[3] > 0]
    if not hits:
        return None
    _, what, _, kept, at, node = max(hits, key=lambda u: u[2] * (1 - u[3]))
    c = engine.Checker(engine.setup(board, list(pile))[0][1])
    node, steps, states = c.strip(node), [], []
    try:
        c.goal = c.plain(node)
        c.line(node, steps, states)
        if not c.goal or not states[-1][1].won:
            return None
        c.enough_life, c.limit, c.nodes = states[-1][1].life, engine.TIDY_LIMIT, 0
        neat, ends = [], []
        c.line(node, neat, ends, brief=True)
        if ends[-1][1].won and ends[-1][1].turn == states[-1][1].turn:
            steps, states = neat, ends
    except engine.TooBig:
        if not states or not states[-1][1].won:
            return None
    end = states[-1][1]
    return {"steps": first[:at] + steps, "at": at, "what": what, "keeps": round(100 * kept), "end": (len(end.lib), end.devotion)}
