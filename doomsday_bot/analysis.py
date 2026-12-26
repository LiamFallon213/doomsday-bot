"""Why one pile is better than another, what each card in a pile is for, and what you do if they have the card that hurts most.

Each question is a conversation. It asks for some piles to be checked, on this board or a slightly different one, and once
it has the results it asks for more or gives its answer. That way the page can do the checking with its compiled search,
and the bot and the tests can do it in Python (answer(), below)."""

from __future__ import annotations

import base64

from . import engine, fast, metagame, odds, solver

BLANK = "Doomsday"      # a card that does nothing in a pile: what's left when you take another one out
WORTH = 2               # points a difference has to be to get a mention
WHEN = ("the turn Doomsday resolved", "next turn", "in two turns", "in three turns")


# --- small words ------------------------------------------------------------------------------------------------
def _many(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def _cost(r: dict, about: str) -> int:
    """The points something costs this pile, as a positive number."""
    return -sum(p["points"] for p in r["score"]["parts"] if p.get("about") == about)


def _risk(r: dict, threat: str) -> dict | None:
    return next((k for k in r["score"]["risks"] if k["threat"] == threat), None)


def _wins(r: dict, first: int) -> str:
    n = r["score"]["turn"] - first
    return "this turn" if n <= 0 else WHEN[min(n, 3)]


def _holding(threat: str) -> str | None:
    """How the form says they're known to have this card, or None if it can't."""
    if threat == "Ragavan":
        return "Ragavan, Nimble Pilferer"
    return threat if threat in engine.COUNTERS | engine.HELD_HATE | {"Strip Mine"} else None


def _known(board: dict, threat: str) -> dict:
    return {**board, "opponent_detail": {**board["opponent_detail"], "holding": _holding(threat)}}


def _first(board: dict) -> int:
    built = engine.setup(board, [BLANK] * 5)[0]
    return built[1].first_turn if built else 0


def _worst(*results, most: int, board: dict) -> list[str]:
    """The unseen cards that cost these piles most, or cost one of them more than the other, if the form can show them."""
    if board["opponent_detail"].get("holding"):
        return []
    costs = {k["threat"]: [_cost(r, k["threat"]) for r in results] for r in results for k in r["score"]["risks"]}
    apart = lambda c: max(c) - min(c) if len(c) > 1 else max(c)
    return sorted((t for t, c in costs.items() if _holding(t) and max(c) >= WORTH), key=lambda t: (-apart(costs[t]), -max(costs[t])))[:most]


# --- comparing two ----------------------------------------------------------------------------------------------
# It doesn't guess at reasons. It takes the better pile and swaps in the other one's cards, one at a time and then together:
# what each swap costs is what that card is worth, and whatever is left over comes from the order.
def _unlike(a: list, b: list) -> tuple[list[int], list[str]]:
    """Where a has cards that b doesn't, and the cards b has instead."""
    rest, at = list(b), []
    for i, c in enumerate(a):
        if c in rest:
            rest.remove(c)
        else:
            at.append(i)
    return at, rest


def _plays(r: dict) -> list[str]:
    return [s.split("Cast ", 1)[1].split(" (")[0] for s in r["steps"] if ". Cast " in s or ": Cast " in s]


def _main(worse: dict, better: dict) -> str:
    """What most of the difference between two results comes from, in a few words."""
    about, most = max(((p, _cost(worse, p) - _cost(better, p)) for p in {q.get("about") for q in worse["score"]["parts"]} - {None}), key=lambda x: x[1], default=(None, 0))
    if most < WORTH:
        return ""
    return "a turn sooner" if about == "turns" else "less life" if about == "life" else f"against {odds.say(about)}"


def compare(spec: dict, piles: list, names=("the best pile", "this one")):
    """Why one pile is better than the other."""
    board = solver.build(spec)
    first, left = _first(board), solver.Solver(board).left
    results = yield [(board, p) for p in piles]
    order = sorted((0, 1), key=lambda i: (-results[i]["total"], results[i]["score"]["turn"] if results[i]["won"] else 9))
    (a, b), (one, two), (mine, other) = ([x[i] for i in order] for x in (results, names, piles))
    gap = a["total"] - b["total"]
    out = {"kind": "compare", "names": list(names), "totals": [r["total"] for r in results], "better": order[0] if gap else None, "why": [], "rows": []}
    rows, why = out["rows"], out["why"]
    side = lambda x, y: [x, y] if order[0] == 0 else [y, x]  # back in the order they were asked about
    at, instead = _unlike(mine, other)
    if at:
        why.append(f"{_cap(one)} has {engine._list([mine[i] for i in at])} where {two} has {engine._list(instead)}.")
    else:
        why.append("They're the same five cards in a different order.")
    if not b["won"]:
        out["head"] = f"{_cap(two)} doesn't surely win on this board." if a["won"] else "Neither pile surely wins on this board."
        if not a["won"]:
            return out

    # what each card is worth, and the order
    def swapped(places) -> list | None:
        p = list(mine)
        for i in places:
            p[i] = instead[at.index(i)]
        fine = all(p.count(c) <= left.get(c, 0) for c in p) and not engine.twist_problem(board, p)
        return p if fine else None
    singles = [(i, swapped([i])) for i in at] if len(at) <= 3 else []
    together = swapped(at) if at else mine
    tries = [p for _, p in singles if p] + ([together] if together and len(at) != 1 else [])
    got = iter((yield [(board, p) for p in tries]) if tries and gap else [])
    worth = [(i, next(got)) for i, p in singles if p] if gap else []
    whole = (worth[0][1] if len(at) == 1 and worth else next(got, None)) if gap and together else None
    moved = together is not None and together != other
    from_order = whole["total"] - b["total"] if whole and moved else 0
    if gap and b["won"]:
        out["head"] = f"{_cap(one)} is better by {_many(gap, 'point')}."
    elif not gap:
        out["head"] = f"Both score {a['total']}."
    if from_order >= WORTH:
        card = engine._list(instead) if at else ""
        if not at:
            why[0] = f"They're the same five cards. All {gap} points come from the order." if gap > 1 else why[0]
        elif from_order >= gap - 1:
            why.append(f"The points come from the order, not the {'card' if len(at) == 1 else 'cards'}: with {card} in {'its' if len(at) == 1 else 'their'} place, {one} still scores {whole['total']}.")
        else:
            why.append(f"The order is worth {_many(from_order, 'point')} of that.")
        why += _order(a, b, mine, other, one, two)
    for i, r in worth:
        lost = a["total"] - r["total"]
        card, for_ = mine[i], instead[at.index(i)]
        if not r["won"]:
            why.append(f"{one[:1].upper() + one[1:]} can't win with {for_} in place of {card}.")
        elif lost >= WORTH:
            reason = _main(r, a)
            why.append(f"{card} is worth {_many(lost, 'point')} more than {for_} there{', mostly ' + reason if reason else ''}.")

    rows.append({"what": "Score", "is": side(str(a["total"]), str(b["total"]) if b["won"] else "doesn't win")})
    if not b["won"]:
        return out
    rows.append({"what": "Wins", "is": side(_wins(a, first), _wins(b, first))})
    if _plays(a) != _plays(b):
        rows.append({"what": "Casts", "is": side(*(", ".join(_plays(r)) for r in (a, b)))})
    rows.append({"what": "Deck when Oracle resolves", "is": side(*(f"{_many(r['score']['left'], 'card')} left, needs {r['score']['devotion']} or fewer" for r in (a, b)))})

    # turns and life
    late, early = b["score"]["turn"], a["score"]["turn"]
    cost = _cost(b, "turns") - _cost(a, "turns")
    if late != early:
        slow, quick, s, q = (two, one, b, a) if late > early else (one, two, a, b)
        why.append(f"{_cap(quick)} wins {_wins(q, first)} and {slow} wins {_wins(s, first)}"
                   + (f". The extra time costs it {_many(abs(cost), 'point')}." if abs(cost) >= WORTH else ", but on this board the extra time costs it nothing."))
    if late or early:
        rows.append({"what": "Cost of the time they get", "is": side(*(_many(_cost(r, "turns"), "point") if _cost(r, "turns") else "nothing" for r in (a, b)))})
    paid = _cost(b, "life") - _cost(a, "life")
    if abs(paid) >= WORTH:
        why.append(f"{_cap(two if paid > 0 else one)} pays more life along the way, which costs it {_many(abs(paid), 'point')}.")

    # their cards, the biggest difference first
    def effect(r, t):
        k = _risk(r, t)
        return "no trouble" if k is None else "you lose" if k["stops"] else f"keeps {k['keeps']}% of your chances"
    threats = {k["threat"] for r in (a, b) for k in r["score"]["risks"]}
    for t in sorted(threats, key=lambda t: (_cost(a, t) > _cost(b, t), -abs(_cost(b, t) - _cost(a, t)), t)):  # what the better one is better at comes first
        x, y, say = _risk(a, t), _risk(b, t), odds.say(t)
        if max(_cost(a, t), _cost(b, t)) >= WORTH:
            rows.append({"what": f"If they have {say} ({max(k['percent'] for k in (x, y) if k)}%)", "is": side(effect(a, t), effect(b, t))})
        more = _cost(b, t) - _cost(a, t)
        if abs(more) < WORTH:
            continue
        but = "" if more > 0 or not gap else "On the other hand, "
        lead = (lambda text: but + text) if but else _cap
        good, bad, g, w, fine = (one, two, x, y, a) if more > 0 else (two, one, y, x, b)
        if g is None:
            after = f"{_cap(good)} beats it" if say in fine["score"]["beats"] else f"{_cap(good)} wins before it matters"
            why.append(f"{lead(say)} {'stops' if w['stops'] else 'slows down'} {bad}, and they have it {w['percent']}% of the time. {after}.")
        elif g["keeps"] != w["keeps"]:
            why.append(f"{lead('if they have ' + say)} ({w['percent']}%), {good} keeps {g['keeps']}% of its chances and {bad} keeps {w['keeps'] or 'none'}{'%' if w['keeps'] else ''}.")
        else:
            why.append(f"{lead('they')}'re likelier to have {say} by the time {bad} wins: {w['percent']}%, not {g['percent']}%.")

    if not gap:  # what if they do have the counterspell?
        t = solver.Solver(board).counter
        if t and _holding(t):
            x, y = yield [(_known(board, t), p) for p in (mine, other)]
            rows.append({"what": f"If you know they have {t}", "is": side(*(f"{h['total']}/100" if h["won"] else "doesn't surely win" for h in (x, y)))})
            if abs(x["total"] - y["total"]) >= WORTH:
                why.append(f"The tie-break: if they do have {t}, {one if x['total'] > y['total'] else two} does better, "
                           f"{max(x['total'], y['total'])} against {min(x['total'], y['total'])}.")
        if len(why) == 1:
            why.append("Nothing they might have hurts one more than the other.")
    return out


def _order(a: dict, b: dict, mine: list, other: list, one: str, two: str) -> list[str]:
    """Why the order matters: usually, a spell gets countered before you've seen your pile, and then you draw its top card."""
    k = max(b["score"]["risks"], key=lambda k: _cost(b, k["threat"]), default=None)
    if not k or k["step"] > 1 or " on " not in k["what"] or mine[0] == other[0]:
        return []
    spell = k["what"].split(" on ", 1)[1]
    return [f"The worst time for {odds.say(k['threat'])} against {two} is on {spell}, because then your next draw is {other[0]}. {_cap(one)} has {mine[0]} there."]


# --- one pile ---------------------------------------------------------------------------------------------------
def cards(spec: dict, pile: list):
    """What each card is for: how the pile does with a card that does nothing in its place."""
    board = solver.build(spec)
    search = solver.Solver(board)
    blank = next((c for c in (BLANK, "Force of Will", "Daze") if pile.count(c) < search.left.get(c, 0) and not engine.twist_problem(board, [c])), None)
    if blank is None:
        return {"kind": "cards", "cards": []}
    without = lambda i: pile[:i] + [blank] + pile[i + 1:]
    whole, *got = yield [(board, pile), *((board, without(i)) for i in range(5))]
    if not whole["won"]:
        return {"kind": "cards", "cards": []}
    # a card can be there just in case: see if it helps once you know they have the card that hurts most
    spare = [i for i, r in enumerate(got) if r["won"] and whole["total"] - r["total"] < 1]
    case, helps = next(iter(_worst(whole, most=1, board=board)), search.counter if not board["opponent_detail"].get("holding") else None), {}
    if spare and case and _holding(case):
        known = _known(board, case)
        full, *some = yield [(known, pile), *((known, without(i)) for i in spare)]
        helps = {i: full["total"] - r["total"] for i, r in zip(spare, some)}
    out = []
    for i, (c, r) in enumerate(zip(pile, got)):
        lost = whole["total"] - r["total"]
        if not r["won"]:
            text = "The pile can't win without it."
        elif lost < 1:
            text = f"Just in case: if you know they have {odds.say(case)}, it's worth {_many(helps[i], 'point')}." if helps.get(i, 0) >= WORTH else "It isn't doing anything here, so any card would do."
        else:
            text = f"Without it, the pile scores {r['total']}."
            turns = r["score"]["turn"] - whole["score"]["turn"]
            reason = max((k for k in r["score"]["risks"]), key=lambda k: _cost(r, k["threat"]) - _cost(whole, k["threat"]), default=None)
            if turns > 0:
                text += f" It wins {_many(turns, 'turn')} later."
            elif reason and _cost(r, reason["threat"]) - _cost(whole, reason["threat"]) >= WORTH:
                text += f" {_cap(odds.say(reason['threat']))} would {'beat it' if reason['stops'] else 'hurt more'}."
        out.append({"card": c, "lost": lost if r["won"] else whole["total"], "vital": not r["won"], "spare": r["won"] and lost < 1 and helps.get(i, 0) < WORTH, "text": text})
    return {"kind": "cards", "cards": out}


def backup(spec: dict, pile: list):
    """What you do if they have the card that costs this pile most."""
    board = solver.build(spec)
    r, = yield [(board, pile)]
    dig = _worst(r, most=1, board=board) if r["won"] else []
    if not dig:
        return {"kind": "backup", "card": None, "text": "Nothing they might have costs this pile much."}
    t = dig[0]
    h, = yield [(_known(board, t), pile)]
    k, say = _risk(r, t), odds.say(t)
    if not h["won"]:
        return {"kind": "backup", "card": say, "text": f"There's no sure way back. They have it {k['percent']}% of the time, and that's where this pile loses {_many(_cost(r, t), 'point')}."}
    return {"kind": "backup", "card": say, "text": f"They have it {k['percent']}% of the time. If you know about it, play it like this. You win {_wins(h, _first(board))}, and it scores {h['total']}.",
            "steps": h["steps"], "score": h["score"]}


def decks(spec: dict, piles: list, names=("the best pile", "this one")):
    """How two piles do against every deck, with the same hand and lands but nothing known about the other side."""
    ask = []
    for d in metagame.DECKS:
        ask.append(solver.build({**spec, "opp_deck": d["name"], "opp_in_play": [], "opp_holding": "", "opp_hand": "", "opp_gone": [], "opp_seen": []}))
    got = yield [(b, p, "score") for b in ask for p in piles]
    rows = [{"deck": d["name"], "tier": d["tier"], "is": [got[2 * i]["total"], got[2 * i + 1]["total"]]} for i, d in enumerate(metagame.DECKS)]
    ahead = [sum(r["is"][i] >= r["is"][1 - i] + WORTH for r in rows) for i in (0, 1)]
    weigh = [metagame.TIER_WEIGHTS.get(r["tier"], 0) for r in rows]
    mean = [round(sum(w * r["is"][i] for w, r in zip(weigh, rows)) / max(1, sum(weigh))) for i in (0, 1)]
    text = f"{_cap(names[0])} is ahead against {ahead[0]} decks, {names[1]} against {ahead[1]}, and they're level against {len(rows) - sum(ahead)}. " \
           f"Across the metagame they average {mean[0]} and {mean[1]}."
    return {"kind": "decks", "names": list(names), "text": text, "rows": sorted(rows, key=lambda r: (-abs(r["is"][0] - r["is"][1]), r["deck"]))}


# --- running them -----------------------------------------------------------------------------------------------
KINDS = {"compare": compare, "cards": cards, "backup": backup, "decks": decks}


def _tidy(r: dict) -> dict:
    won = r["verdict"] == engine.WORKS and bool(r.get("score"))
    return {**r, "won": won, "total": r["score"]["total"] if won else 0}


def answer(talk) -> dict:
    """Runs a conversation in Python."""
    try:
        jobs = next(talk)
        while True:
            jobs = talk.send([_tidy(engine.check(board, list(pile))) for board, pile, *_ in jobs])
    except StopIteration as done:
        return done.value


class Talk:
    """Runs one a step at a time for the page. ask() is what to check next: the boards, and [which board, the pile] for each. Or it's the answer."""

    def __init__(self, talk):
        self.talk, self.jobs = talk, []

    def ask(self, results: list | None = None) -> dict:
        try:
            self.jobs = next(self.talk) if results is None else self.talk.send(results)
        except StopIteration as done:
            return {"answer": done.value}
        boards, at, jobs = [], {}, []
        for board, pile, *_ in self.jobs:
            if id(board) not in at:
                at[id(board)] = len(boards)
                boards.append(base64.b64encode(fast.pack(board)).decode())
            jobs.append([at[id(board)], fast.ids(pile)])
        return {"boards": boards, "jobs": jobs}

    def hear(self, lines: list) -> dict:
        """The compiled search's answers, in order. Any it couldn't give are worked out here."""
        return self.ask([self._result(job, raw) for job, raw in zip(self.jobs, lines)])

    @staticmethod
    def _result(job, raw: str | None) -> dict:
        board, pile, *short = job
        got = fast.read(base64.b64decode(raw)) if raw else {"status": 2}
        if short and got["status"] != 2:  # only the score matters
            return {"won": got["status"] == 1, "total": got["total"]}
        if got["status"] == 1:
            try:
                return _tidy(fast.replay(board, list(pile), got["path"]))
            except fast.Mismatch as e:
                print("The compiled search is wrong about", pile, e)
        if got["status"] == 0:
            return {"verdict": engine.FAILS, "won": False, "total": 0, "steps": [], "summary": ""}
        return _tidy(engine.check(board, list(pile)))
