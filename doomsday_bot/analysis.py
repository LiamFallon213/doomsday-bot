"""Why one pile is better than another, what each card in a pile is for, what goes wrong with another card in its place, the smallest
change that makes a pile better, and what you do if they have the card that hurts most. The sentences come from explain.py.

Each question is a conversation. It asks for some piles to be checked, on this board or a slightly different one, and once
it has the results it asks for more or gives its answer. That way the page can do the checking with its compiled search,
and the bot and the tests can do it in Python (answer(), below)."""

from __future__ import annotations

import base64

from . import engine, explain, fast, metagame, odds, solver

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


_holding = solver.held_card


def _known(board: dict, threat: str) -> dict:
    return {**board, "opponent_detail": {**board["opponent_detail"], "holding": _holding(threat, board)}}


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
def _unlike(a: list, b: list) -> tuple[list[int], list[int]]:
    """Where a has cards that b doesn't, and where b has the ones it plays instead, lined up by place as far as they go."""
    mine, theirs = [i for i in range(len(a)) if a[i] != b[i]], [i for i in range(len(b)) if a[i] != b[i]]
    for i in list(mine):  # the same card in a different place isn't a difference
        j = next((j for j in theirs if b[j] == a[i]), None)
        if j is not None:
            mine.remove(i)
            theirs.remove(j)
    rest = [j for j in theirs if j not in mine]
    return mine, [i if i in theirs else rest.pop(0) for i in mine]


def _plays(r: dict) -> list[str]:
    return [s.split("Cast ", 1)[1].split(" (")[0] for s in r["steps"] if ". Cast " in s or ": Cast " in s]


def _main(worse: dict, better: dict) -> str:
    """What most of the difference between two results comes from, in a few words."""
    about, most = max(((p, _cost(worse, p) - _cost(better, p)) for p in {q.get("about") for q in worse["score"]["parts"]} - {None}), key=lambda x: x[1], default=(None, 0))
    if most < WORTH:
        return ""
    return "a turn sooner" if about == "turns" else "less life" if about == "life" else "without filling their graveyard" if about == "graveyard" else f"against {odds.say(about)}"


def compare(spec: dict, piles: list, names=("the best pile", "this one")):
    """Why one pile is better than the other."""
    board = solver.build(spec)
    first, left = _first(board), solver.Solver(board).left
    results = yield [(board, p) for p in piles]
    order = sorted((0, 1), key=lambda i: (-results[i]["total"], results[i]["score"]["turn"] if results[i]["won"] else 9))
    (a, b), (one, two), (mine, other) = ([x[i] for i in order] for x in (results, names, piles))
    gap = a["total"] - b["total"]
    walks = [_walk(board, p, r) for p, r in zip((mine, other), (a, b))]
    out = {"kind": "compare", "names": list(names), "totals": [r["total"] for r in results], "better": order[0] if gap else None, "why": [], "rows": [], "cards": []}
    rows, why = out["rows"], out["why"]
    side = lambda x, y: [x, y] if order[0] == 0 else [y, x]  # back in the order they were asked about
    out["ideas"] = side(*(explain.idea(w) if w else "" for w in walks))
    at, theirs = _unlike(mine, other)
    instead = [other[j] for j in theirs]
    if at:
        why.append(f"{_cap(one)} has {engine._list([mine[i] for i in at])} where {two} has {engine._list(instead)}.")
        role = lambda w, i: explain.role(w, i) if w else ""
        out["cards"] = [{"is": side(mine[i], other[j]), "roles": side(role(walks[0], i), role(walks[1], j)), "worth": None, "text": ""} for i, j in zip(at, theirs)]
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
    for i, r in worth:  # what goes wrong in the better pile with the other one's card
        spot = out["cards"][at.index(i)]
        spot["worth"], spot["text"] = a["total"] - r["total"], _instead(board, a, walks[0], i, instead[at.index(i)], r)
    for i, say in (yield from _saves(board, mine, a, walks[0], dict(worth))).items():
        out["cards"][at.index(i)]["roles"][order[0]] = say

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
    fed = _cost(b, "graveyard") - _cost(a, "graveyard")
    if fed:
        why.append(f"{_cap(two if fed > 0 else one)} aims Thought Scour at them. That fills their graveyard, which costs it {_many(abs(fed), 'point')}.")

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
        elif g["percent"] != w["percent"]:
            why.append(f"{lead('they')}'re likelier to have {say} by the time {bad} wins: {w['percent']}%, not {g['percent']}%.")

    if not gap:  # what if they do have the counterspell?
        breakers = solver.Solver(board).breakers
        tests = [(_known(board, t), p) for t, _ in breakers for p in (mine, other)]
        got = (yield tests) if tests else []
        ahead, split = 0, None
        for (t, weight), x, y in sorted(zip(breakers, got[::2], got[1::2]), key=lambda g: -g[0][1] * abs(g[1]["total"] - g[2]["total"])):
            if len(breakers) == 1 or x["total"] != y["total"]:
                rows.append({"what": f"If you know they have {odds.say(t)}", "is": side(*(f"{h['total']}/100" if h["won"] else "doesn't surely win" for h in (x, y)))})
            ahead += weight * (x["total"] - y["total"])
            if abs(x["total"] - y["total"]) >= WORTH:
                split = split or (t, x, y)
                up, down, high, low = (one, two, x, y) if x["total"] > y["total"] else (two, one, y, x)
                why.append(f"{'But if' if len(why) == 1 else 'If'} you know they have {odds.say(t)}, {up} " + (f"does better: {high['total']} against {low['total']}." if low["won"] else f"can still win and {down} can't."))
        if split and at and moved:  # is that the cards, or the order they're in?
            t, x, y = split
            r, = yield [(_known(board, t), together)]
            if abs(r["total"] - x["total"]) < WORTH and r["won"] == x["won"]:
                why.append(f"That's the order, not the {'card' if len(at) == 1 else 'cards'}: it's the same with {engine._list(instead)} in {one}. {_earlier(mine, other, one, two) if x['total'] > y['total'] else _earlier(other, mine, two, one)}".strip())
        elif split and not at:
            _, x, y = split
            why += [s for s in [_earlier(mine, other, one, two) if x["total"] > y["total"] else _earlier(other, mine, two, one)] if s]
        if ahead:
            out["head"] += f" {_cap(one if ahead > 0 else two)} wins the tie-break."
        elif walks[0] and walks[1] and not any(w.end[0] for w in walks):
            why.append("Your library is empty either way, so Oracle wins even if they get rid of it.")
        elif len(why) == 1:
            why.append("Nothing they might have hurts one more than the other.")
        mana = [engine.pile_cost(p) for p in (mine, other)]
        if not ahead and mana[0] != mana[1]:
            out["head"] += f" {_cap(one if mana[0] < mana[1] else two)} has the cheaper cards, so go with that one."
    return out


def _earlier(good: list, bad: list, one: str, two: str) -> str:
    """Where the better order has its first Oracle, if it's sooner."""
    x, y = (p.index(explain.ORACLE) if explain.ORACLE in p else 9 for p in (good, bad))
    nth = ("first", "second", "third", "fourth", "fifth")
    return f"{_cap(one)} has Oracle {nth[x]}, and {two} has it {nth[y]}." if x < y < 9 else ""


def _after(a: dict, b: dict) -> str:
    """What b loses to a, in a few words: 'you win a turn later', 'Force of Will beats it'."""
    turns = b["score"]["turn"] - a["score"]["turn"]
    if turns > 0:
        return f"you win {'a turn' if turns == 1 else _many(turns, 'turn')} later"
    if turns < 0:
        return ""
    about, most = max(((p, _cost(b, p) - _cost(a, p)) for p in {q.get("about") for q in b["score"]["parts"]} - {None, "turns"}), key=lambda x: x[1], default=(None, 0))
    if most < WORTH:
        return ""
    if about == "life":
        return "it costs you more life"
    if about == "graveyard":
        return "it fills their graveyard"
    k, was = _risk(b, about), _risk(a, about)
    return "" if k is None else f"{odds.say(about)} {'beats it' if k['stops'] else 'can hurt it' if was is None else 'hurts it more'}"


def _instead(board: dict, a: dict, walk, i: int, new: str, b: dict) -> str:
    """What goes wrong (or right) with another card in this place of pile a. b is how that pile does."""
    lost = a["total"] - b["total"]
    if b["won"] and abs(lost) < WORTH:
        return f"{new} would do just as well." if not lost else f"{new} would do about as well: {b['total']} instead of {a['total']}."
    if b["won"] and lost < 0:
        reason = _main(a, b)
        return f"{new} would be better: {b['total']} instead of {a['total']}{', mostly ' + reason if reason else ''}."
    same, why = explain.broken(board, walk, i, new, a["steps"]) if walk else (False, "")
    lead = "" if why.startswith(new) else f"With {new} in its place, "
    if not b["won"]:
        return f"{lead}{why}." if "no Oracle" in why else f"{lead}{why}, so the pile doesn't surely win." if why else f"With {new} in its place, the pile doesn't surely win."
    after, score = _after(a, b), f"{b['total']} instead of {a['total']}."
    if why:
        return f"{lead}{why}. {_cap(after)}: {score}" if after else f"{lead}{why}: {score}"
    if same and after:
        return f"With {new} in its place the same line works, but {after}: {score}"
    return f"With {new} in its place, {after}: {score}" if after else f"With {new} in its place, it scores {score}"


def _walk(board: dict, pile: list, r: dict):
    """The cards followed through the pile's line, or None if that didn't work out."""
    if not r["won"]:
        return None
    walk = explain.Walk(board, pile, r["steps"])
    return walk if walk.fits(r) else None


def _order(a: dict, b: dict, mine: list, other: list, one: str, two: str) -> list[str]:
    """Why the order matters: usually, a spell gets countered before you've seen your pile, and then you draw its top card."""
    k = max(b["score"]["risks"], key=lambda k: _cost(b, k["threat"]), default=None)
    if not k or k["step"] > 1 or " on " not in k["what"] or mine[0] == other[0]:
        return []
    spell = k["what"].split(" on ", 1)[1]
    return [f"The worst time for {odds.say(k['threat'])} against {two} is on {spell}, because then your next draw is {other[0]}. {_cap(one)} has {mine[0]} there."]


# --- one pile ---------------------------------------------------------------------------------------------------
LIKE = {"Brainstorm": ("Ponder", "Consider"), "Ponder": ("Brainstorm", "Consider"), "Consider": ("Thought Scour", "Ponder"), "Thought Scour": ("Consider", "Brainstorm"),
        "Unearth": ("Thassa's Oracle", "Cavern of Souls"), "Narcomoeba": ("Thassa's Oracle", "Cavern of Souls"), "Thassa's Oracle": ("Narcomoeba", "Cavern of Souls"), "Cavern of Souls": ("Watery Grave",),
        "Chrome Mox": ("Dark Ritual", "Cavern of Souls"), "Dark Ritual": ("Chrome Mox",)}


def _case(a: dict, b: dict) -> str | None:
    """The unseen card that a pile is worse against without one of its cards."""
    k = max(b["score"]["risks"], key=lambda k: _cost(b, k["threat"]) - _cost(a, k["threat"]), default=None)
    return k["threat"] if k and _cost(b, k["threat"]) - _cost(a, k["threat"]) >= WORTH else None


def _saves(board: dict, pile: list, a: dict, walk, without: dict):
    """What the cards do that the line on show doesn't need, but that the pile is worse without: it plays the line for when they have
    the card in question. `without` is how the pile does with something else in each place. Gives {place: what to say}."""
    cases = {i: _case(a, r) for i, r in without.items() if walk and r["won"] and a["total"] - r["total"] >= WORTH and not explain.job(walk, i)}
    cases = {i: t for i, t in cases.items() if t}
    known = sorted({t for t in cases.values() if _holding(t)}) if not board["opponent_detail"].get("holding") else []
    boards = {t: _known(board, t) for t in known}
    lines = dict(zip(known, (yield [(boards[t], pile) for t in known]) if known else []))
    say = {}
    for i, t in cases.items():
        first = "It's your second Oracle. " if pile[i] == explain.ORACLE and pile.count(pile[i]) > 1 else "It has no part in this line. "
        then = _walk(boards[t], pile, lines[t]) if t in lines else None
        does = explain.role(then, i) if then and explain.job(then, i) else ""
        does = does[0].lower() + does[1:] if does.startswith(("You ", "It ")) else does
        say[i] = first + (f"If they have {odds.say(t)}: {does}" if does else f"You have it for when they have {odds.say(t)}.")
    return say


def _others(pile: list, i: int, left: dict, board: dict) -> list[str]:
    """The cards you'd think of first for this place instead."""
    like = ("Cavern of Souls",) if pile[i] in engine.LANDS and pile[i] != "Cavern of Souls" else LIKE.get(pile[i], ("Thought Scour",))
    fine = lambda cards: [c for c in cards if c != pile[i] and _legal(_put(pile, i, c), left, board)]
    return fine(like) or fine(("Cavern of Souls", "Ponder", "Chrome Mox"))[:1]


def _put(pile: list, i: int, card: str) -> list:
    return pile[:i] + [card] + pile[i + 1:]


def _legal(pile: list, left: dict, board: dict) -> bool:
    return all(pile.count(c) <= left.get(c, 0) for c in pile) and not engine.twist_problem(board, pile)


def cards(spec: dict, pile: list):
    """What each card does in the line, what it's worth (how the pile does with a card that does nothing in its place), and what goes
    wrong with the card you'd think of first instead."""
    board = solver.build(spec)
    search = solver.Solver(board)
    left = search.left
    blank = next((c for c in (BLANK, "Force of Will", "Daze") if pile.count(c) < left.get(c, 0) and not engine.twist_problem(board, [c])), None)
    if blank is None:
        return {"kind": "cards", "cards": []}
    without = [_put(pile, i, blank) for i in range(5)]
    whole, *got = yield [(board, pile), *((board, p) for p in without)]
    if not whole["won"]:
        return {"kind": "cards", "cards": []}
    walk = _walk(board, pile, whole)
    # a card can be there just in case: see if it helps once you know they have the card that hurts most
    spare = [i for i, r in enumerate(got) if r["won"] and whole["total"] - r["total"] < 1]
    case, helps = next(iter(_worst(whole, most=1, board=board)), search.counter if not board["opponent_detail"].get("holding") else None), {}
    if spare and case and _holding(case):
        known = _known(board, case)
        full, *some = yield [(known, pile), *((known, without[i]) for i in spare)]
        helps = {i: full["total"] - r["total"] for i, r in zip(spare, some)}
    tries = [(i, c) for i in range(5) if i not in spare for c in _others(pile, i, left, board)]
    also = {}
    for (i, c), r in zip(tries, (yield [(board, _put(pile, i, c)) for i, c in tries]) if tries else []):
        if i not in also or (r["total"], -engine.mana_value(c)) > (also[i][1]["total"], -engine.mana_value(also[i][0])):
            also[i] = c, r
    saves = yield from _saves(board, pile, whole, walk, dict(enumerate(got)))
    out = []
    for i, (c, r) in enumerate(zip(pile, got)):
        lost, useful = whole["total"] - r["total"], helps.get(i, 0) >= WORTH
        role = saves[i] if i in saves else explain.role(walk, i) if walk else "The pile can't win without it." if not r["won"] else f"Without it, the pile scores {r['total']}." if lost >= 1 else ""
        text = f"It's there just in case: if you know they have {odds.say(case)}, it's worth {_many(helps[i], 'point')}." if useful else \
            "Any card would do as well here." if i in spare else _instead(board, whole, walk, i, *also[i]) if i in also else ""
        out.append({"card": c, "lost": lost if r["won"] else whole["total"], "vital": not r["won"], "spare": i in spare and not useful, "role": role, "text": text})
    return {"kind": "cards", "cards": out, "idea": explain.idea(walk) if walk else "", "safe": explain.beats(whole, walk) if walk else [],
            "can": [c for c in engine.core_first(sorted(left)) if left[c] and c not in engine.NOT_CAST]}


def swap(spec: dict, pile: list, at: int, card: str):
    """What happens with a card of your choice in one place."""
    board = solver.build(spec)
    left = dict(engine.pile_choices(board))
    other = _put(pile, at, card)
    if card == pile[at]:
        return {"kind": "swap", "text": "That's the card that's there now."}
    if not _legal(other, left, board):
        n = left.get(card, 0)
        return {"kind": "swap", "text": f"{card} isn't allowed here." if pile.count(card) < n else f"There's no {card} left for Doomsday to find." if not n else
                f"Doomsday can only find {n} {card}, and {'it is' if n == 1 else 'they are'} in this pile already.".replace("it is", "it's").replace("they are", "they're")}
    a, b = yield [(board, pile), (board, other)]
    if not a["won"]:
        return {"kind": "swap", "text": f"With {card} there, it scores {b['total']}." if b["won"] else f"With {card} there, it still doesn't surely win."}
    walk = _walk(board, other, b)
    return {"kind": "swap", "text": _instead(board, a, _walk(board, pile, a), at, card, b), "idea": explain.idea(walk) if walk else "", "total": b["total"] if b["won"] else None}


def fix(spec: dict, pile: list):
    """The one change that helps a pile most: another card in one place, or two cards trading places."""
    board = solver.build(spec)
    left = dict(engine.pile_choices(board))
    trades = [list(pile) for _ in range(10)]
    for p, (i, j) in zip(trades, ((i, j) for i in range(5) for j in range(i + 1, 5))):
        p[i], p[j] = p[j], p[i]
    tries = [p for p in trades if p != pile] + [p for i in range(5) for c in engine.core_first(sorted(left)) if c != pile[i] and c not in engine.NOT_CAST and _legal(p := _put(pile, i, c), left, board)]
    now, *got = yield [(board, p, "score") for p in [pile, *tries]]
    best = max(range(len(tries)), key=lambda n: (got[n]["total"], -engine.pile_cost(tries[n])), default=None)
    if best is None or got[best]["total"] - now["total"] < WORTH or not got[best]["won"]:
        return {"kind": "fix", "text": "No single change makes it better." if now["won"] else "No single change makes it win.", "pile": None}
    p = tries[best]
    r, = yield [(board, p)]
    at = [i for i in range(5) if p[i] != pile[i]]
    what = f"Swap the places of {pile[at[0]]} and {pile[at[1]]}" if len(at) == 2 else f"Put {p[at[0]]} in place {at[0] + 1} instead of {pile[at[0]]}"
    walk = _walk(board, p, r)
    return {"kind": "fix", "text": f"{what}. " + (f"It scores {r['total']} instead of {now['total']}." if now["won"] else f"That wins, and it scores {r['total']}."), "pile": p, "at": at, "idea": explain.idea(walk) if walk else ""}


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
KINDS = {"compare": compare, "cards": cards, "backup": backup, "decks": decks, "swap": swap, "fix": fix}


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
