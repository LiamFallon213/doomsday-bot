"""Puts a winning line into plain words: the idea of the pile, what each card in it does, and what goes wrong with another
card in its place. No guessing and no language model. Everything here is read off the line the rules engine played out, or
found by playing the same line again with one card changed."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import engine, odds
from .engine import _list

ORACLE, NARCO, UNEARTH, GIFT, MOX, CAVERN = "Thassa's Oracle", "Narcomoeba", "Unearth", "Cauldron's Gift", "Chrome Mox", "Cavern of Souls"
CANTRIPS = ("Brainstorm", "Ponder", "Consider", "Thought Scour", "Treasure Cruise", "Manamorphose")
LEAVES = {"Brainstorm": 1, "Ponder": 1, "Consider": 2, "Thought Scour": 3, "Treasure Cruise": 3, "Manamorphose": 1}  # cards each gets out of your library
COLOR = {"U": "blue", "B": "black", "G": "green", "R": "red", "W": "white"}
WHEN = ("this turn", "next turn", "in two turns", "in three turns")
STEP = re.compile(r"^\d+\. ")


def short(card: str) -> str:
    return "Oracle" if card == ORACLE else card


def cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def of(r: dict, board: dict, pile: list[str]) -> str:
    """The idea of a pile from its rules check, or "" if there's nothing clear to say."""
    if not r.get("score") or not r["steps"]:
        return ""
    walk = Walk(board, pile, r["steps"])
    return idea(walk) if walk.fits(r) else ""


def many(n: int, word: str) -> str:
    return f"{n or 'no'} {word}{'' if n == 1 else 's'}"


def names(text: str) -> list[str]:
    """'A, B and C' as a list."""
    return [] if text == "nothing" else [c for part in text.split(", ") for c in part.split(" and ")]


# --- following the cards -------------------------------------------------------------------------------------------
@dataclass
class Card:
    name: str
    at: int | None  # its place in the pile, or None if it was already in your hand or in play
    did: list = field(default_factory=list)  # (what, turn, more), in order


class Walk:
    """Follows every card through a line, step by step."""

    def __init__(self, board: dict, pile: list[str], steps: list[str]):
        self.pile = [Card(c, i) for i, c in enumerate(pile)]
        self.lib = list(self.pile)
        own = lambda zone: [Card(engine.canonical(c) or c, None) for c in board.get(zone) or [] if not c.startswith("No ")]
        self.hand, self.field, self.yard = own("hand"), own("battlefield") + own("tapped"), own("graveyard")
        timing = board.get("timing", "").lower()
        self.turn = -1 if "end step" in timing else 0
        self.last = None        # the spell that's resolving
        self.casts = []         # each spell you cast: {"card", "turn", "lands", "got", ...}
        self.end = None         # (cards left, devotion)
        self.back = []          # what came back from the graveyard, and with what
        self.land = None        # the last land you put into play
        self.due = 0            # cards the last spell draws without a step of its own
        self.loose = []         # cards the last shuffle left in an order you don't know
        self.seen = 0           # how many cards this step shows you
        self.lucky = set()      # id() of the cards the shown order gives a part to: another order might not
        self.placed = None      # the card a tutor just put on top
        for step in steps:
            self.step(STEP.sub("", step))
        self.settle("")
        if self.lucky:
            self.lucky |= {id(c) for c in self.lib if any(c is x for x in self.loose)}

    def guess(self, c: Card) -> None:
        """This card is leaving your library. Was it there only because of how the shuffle went?"""
        loose = [x for x in self.lib if any(x is y for y in self.loose)]
        if any(c is x for x in loose):
            if len(loose) > max(1, self.seen) and len({x.name for x in loose}) > 1:
                self.lucky.add(id(c))
            self.loose = [x for x in self.loose if x is not c]

    def settle(self, then: str) -> None:
        """Treasure Cruise and Veil of Summer draw without a step of their own, unless they get countered."""
        by = self.last["card"].name if self.last else ""
        if self.due and not then.startswith("They cast ") and not then.endswith(" is countered") and not then.startswith("Counter their"):
            for c in [c.name for c in self.lib[:self.due]]:
                self.draw(c, by)
            self.due = 0
        elif then.startswith(f"{by} is countered"):
            self.due = 0

    def fits(self, r: dict) -> bool:
        """Did it end up with the same cards as the engine? If not, it's better to say nothing."""
        return self.end is not None and self.end[0] == len(self.lib) == r["score"]["left"] and self.end[1] == r["score"]["devotion"]

    @staticmethod
    def take(zone: list, name: str) -> Card:
        c = next((c for c in zone if c.name == name), None)
        if c is None:
            return Card(name, None)
        zone.remove(c)
        return c

    def lib_card(self, name: str) -> Card:
        return next((c for c in self.lib if c.name == name), None) or Card(name, None)

    def draw(self, name: str, by: str) -> None:
        if name in ("nothing", ""):
            return
        self.guess(self.lib_card(name))
        c = self.take(self.lib, name)
        c.did.append(("drawn", self.turn, by))
        self.hand.append(c)
        if self.last and by == self.last["card"].name:
            self.last["drew"].append(c)

    def bin(self, name: str, by: str) -> None:
        self.guess(self.lib_card(name))
        c = self.take(self.lib, name)
        c.did.append(("binned", self.turn, by))
        if name == NARCO:
            c.did.append(("arrives", self.turn, by))
        self.yard.append(c)
        if self.last and by == self.last["card"].name:
            self.last["binned"].append(c)

    def cast(self, name: str, how: str) -> None:
        c = self.take(self.hand, name)
        lands = names(how.split("tap ", 1)[1].split(", ")[0]) if how.startswith("tap ") and not how.startswith("tap " + MOX) else []
        lands += [MOX] if MOX in how else []
        floating = re.search(r"using (\d+) floating", how)
        self.last = {"card": c, "turn": self.turn, "lands": lands, "floating": int(floating[1]) if floating else 0, "drew": [], "binned": [], "back": None, "met": ""}
        c.did.append(("cast", self.turn, self.last))
        self.casts.append(self.last)

    def step(self, s: str) -> None:
        s = s.removeprefix("On their turn: ")
        self.settle(s)
        by = self.last["card"].name if self.last else ""
        self.seen = sum(len(names(x)) for x in re.findall(r"(?:Draw|draw|Mill|Put|top cards) ([^;]+?)(?:;|, then|$)", s))
        if s.startswith("Shuffle your library"):
            self.loose = [c for c in self.lib if c is not self.placed]
        self.placed = None

        def is_(pattern):
            return re.match(pattern + "$", s)
        if m := is_(r"(?:Pass to your turn, untap, and draw|Go to your draw step and draw) (.+)"):
            self.turn += s.startswith("Pass")
            self.last = None
            self.draw(m[1], "your draw step")
        elif m := is_(r"Cast (.+?)(?: in response)?(?: \((.*)\))?(?:, so .*)?"):
            self.cast(m[1], m[2] or "")
            self.due = {"Treasure Cruise": 3, "Veil of Summer": "in response" in s}.get(m[1], 0)
        elif m := is_(r"Cycle Unearth \((.*)\) and draw (.+)"):
            self.cast(UNEARTH, m[1])
            self.last["cycled"] = True
            self.draw(m[2], UNEARTH)
        elif m := is_(r"Draw (.+); put back (.+), then (.+) on top"):
            for c in names(m[1]):
                self.draw(c, by)
            for name in (m[2], m[3]):
                c = next((c for c in reversed(self.hand) if c.name == name), None) or Card(name, None)
                if c in self.hand:
                    self.hand.remove(c)
                c.did.append(("put back", self.turn, by))
                self.lib.insert(0, c)
        elif m := is_(r"Make .. and draw (.+)"):
            self.draw(m[1], by)
        elif m := is_(r"Mill (.+), then return (.+)"):
            for c in names(m[1]):
                self.bin(c, by)
            self.step(f"Return {m[2]}")
        elif m := is_(r"Mill (.+), then draw (.+)"):
            for c in names(m[1]):
                self.bin(c, by)
            self.draw(m[2], by)
        elif m := is_(r"Target the opponent, then draw (.+)"):
            self.draw(m[1], by)
        elif m := is_(r"Put (.+) in the graveyard, then draw (.+)"):
            self.bin(m[1], by)
            self.draw(m[2], by)
        elif m := is_(r"Keep (.+) on top and draw it"):
            self.draw(m[1], by)
        elif m := is_(r"Order the top cards (.+), then draw (.+)"):
            order = [self.take(self.lib, c) for c in names(m[1])]
            self.lib[:0] = order
            self.draw(m[2], by)
        elif m := is_(r"(Play|Fetch) (.+?)( \(enters tapped\)| tapped|, paying 2 life to have it untapped)?(?: and surveil (and keep )?(.+?)(?: on top| to the graveyard))?"):
            land = self.take(self.hand if m[1] == "Play" else self.lib, m[2])
            land.did.append(("played" if m[1] == "Play" else "fetched", self.turn, "tapped" in (m[3] or "") and "untapped" not in (m[3] or "")))
            self.field.append(land)
            self.land = land
            if m[5] and not m[4]:
                land.did.append(("surveils", self.turn, self.lib_card(m[5])))
                self.bin(m[5], m[2])
        elif m := is_(r"Crack (.+) \(1 life\)"):
            c = self.take(self.field, m[1])
            c.did.append(("cracked", self.turn, None))
            self.yard.append(c)
        elif m := is_(r"Surveil (.+) to the graveyard"):
            if self.land:
                self.land.did.append(("surveils", self.turn, self.lib_card(m[1])))
            self.bin(m[1], self.land.name if self.land else "surveil")
        elif m := is_(r"(?:Target|Return) (.+)"):
            c = self.take(self.yard, m[1])
            c.did.append(("back", self.turn, by))
            self.field.append(c)
            self.back.append((c, by))
            if self.last:
                self.last["back"] = c
        elif m := is_(r"Imprint (.+)"):
            c = self.take(self.hand, m[1]) if m[1] != "nothing" else None
            if c:
                c.did.append(("imprinted", self.turn, None))
            if self.last:
                self.last["imprint"] = c
        elif m := is_(r"(?:Find|Put) (.+?)(?: on top)?"):
            c = self.take(self.lib, m[1]) if m[1] != "nothing" else None
            if c:
                c.did.append(("found", self.turn, by))
                (self.lib.insert(0, c) if s.startswith("Put") else self.hand.append(c))
                self.placed = c if s.startswith("Put") else None
                if self.last:
                    self.last["drew"].append(c)
        elif m := is_(r"They take (.+)"):
            c = self.take(self.hand, m[1])
            c.did.append(("taken", self.turn, None))
        elif s.endswith("exiles Narcomoeba before it comes into play"):
            for c in self.yard:
                c.did = [d for d in c.did if d[0] != "arrives"]
        elif m := re.search(r"exile (.+) from the top of your library", s):
            c = self.take(self.lib, m[1])
            c.did.append(("exiled", self.turn, "Ragavan"))
        elif m := is_(r"They cast (.+) on (.+)"):
            if self.last:
                self.last["met"] = m[1]
        elif m := is_(r"(.+) is countered"):
            if self.last:
                self.last["countered"] = True
        elif m := is_(r"Counter their (.+) with (.+?) \((?:exiling (.+) and 1 life|returning .*|tap .*)\)"):
            c = self.take(self.hand, m[2])
            c.did.append(("answers", self.turn, m[1]))
            if m[3]:
                self.take(self.hand, m[3]).did.append(("pitched", self.turn, m[2]))
        elif m := re.match(r"Thassa's Oracle's trigger sees (no|\d+) cards? in your library with devotion (\d+)", s):
            self.end = (0 if m[1] == "no" else int(m[1]), int(m[2]))


# --- the sentences -------------------------------------------------------------------------------------------------
def when(turn: int) -> str:
    return WHEN[max(0, min(3, turn))]


def mana_for(spell: str, sources: int) -> str:
    """'the blue for Consider', from one of the lands that paid for it."""
    colored = [p for p in engine.pips(spell) if p != "*"]
    if len(colored) == len(engine.pips(spell)) and len(set(colored)) == 1 and colored[0] in COLOR:
        return f"{'the' if sources == 1 else 'a'} {COLOR[colored[0]]} mana for {short(spell)}"
    return f"mana for {short(spell)}"


def effect(cast: dict) -> str:
    """What a spell did, starting with a verb: 'mills Oracle and Narcomoeba and draws Unearth'."""
    name, drew, binned = cast["card"].name, [short(c.name) for c in cast["drew"]], [short(c.name) for c in cast["binned"]]
    if cast.get("countered"):
        return f"gets hit by {cast['met'] or 'their counterspell'}"
    if name in (UNEARTH, GIFT) and cast["back"]:
        return f"brings back {short(cast['back'].name)}"
    if name == ORACLE:
        return "wins"
    if name == MOX:
        return f"comes in with {short(cast['imprint'].name)} imprinted" if cast.get("imprint") else "comes in"
    if name == "Dark Ritual":
        return "makes three black mana"
    if name == NARCO:
        return "gives you one more devotion"
    bits = ([f"{'mills' if len(binned) > 1 or name == 'Thought Scour' else 'puts'} {_list(binned)}{'' if len(binned) > 1 or name == 'Thought Scour' else ' in your graveyard'}"] if binned else [])
    bits += [f"{'finds' if name.endswith('Tutor') else 'draws'} {_list(drew)}"] if drew else []
    return " and ".join(bits) or "resolves"


def idea(walk: Walk, start: int = 0) -> str:
    """The whole line in a sentence or two, or what comes after this many spells."""
    out, turn = [], walk.casts[start - 1]["turn"] if start else None
    for c in walk.casts[start:]:
        lead = "" if c["turn"] == turn or (turn is None and c["turn"] <= 0) else cap(when(c["turn"])) + ", "
        turn = c["turn"]
        name = short(c["card"].name)
        if c["card"].name == ORACLE and not c.get("countered"):
            say = "you cast Oracle"
        elif effect(c) == "resolves":
            say = f"you cast {name}"
        else:
            say = ("cycling " if c.get("cycled") else "") + f"{name} {effect(c)}" + (" for the win" if c["back"] and c["back"].name == ORACLE and c is walk.casts[-1] else "")
        out.append(lead + (say if lead else cap(say)))
    if walk.end and out:
        left, devotion = walk.end
        out[-1] += f", with {many(left, 'card')} left in your library" + (f" and {devotion} devotion" if devotion != 2 else "")
    return ". ".join(out) + "." + (" That's one order after you shuffle, and you win in any other." if any(id(x) in walk.lucky for c in walk.casts[start:] for x in c["drew"] + c["binned"]) else "") if out else ""


def fallback(board: dict, pile: list[str], found: dict) -> str:
    """What you do once they've used a card that sets the pile back, from fast.fallback(): 'If they use it on Brainstorm, ...'"""
    before, walk = (Walk(board, pile, steps) for steps in (found["steps"][:found["at"]], found["steps"]))
    if walk.end != found["end"] or walk.end[0] != len(walk.lib):
        return ""  # it lost track of a card, so it's better to say nothing
    answer = found["steps"][found["at"]]
    pays = "You pay for it. " if answer.startswith("Pay ") else f"You counter it with {answer.split(' with ', 1)[1].split(' (')[0]}. " if answer.startswith("Counter their ") else ""
    rest = idea(walk, len(before.casts))
    lead = f"If they use it on {found['what'].split(' on ')[-1].replace(ORACLE, 'Oracle')}" if " on " in found["what"] else "If they do"
    return f"{lead}, you can still win. {pays}{rest}{' ' if rest else ''}That keeps about {found['keeps']}% of your chances."


def role(walk: Walk, i: int) -> str:
    """What the card in this place does in the line. After a shuffle nobody knows which card comes next, so it says when."""
    c, said = walk.pile[i], _role(walk, i)
    if id(c) not in walk.lucky or not said:
        return said
    what = c.did[0][0] if c.did else ""
    if not what:
        return "If the shuffle leaves it on the bottom, " + said[:1].lower() + said[1:]
    if what == "binned":
        said = said.replace(" All it has to do is leave your library.", " You win wherever it ends up.")
    return ("If the shuffle puts it on top, " if what == "binned" else "If it's the next card after the shuffle, ") + (said[:1].lower() + said[1:] if said.startswith("You ") else said)


def _role(walk: Walk, i: int) -> str:
    c = walk.pile[i]
    did = {d[0]: d for d in c.did}
    left, devotion = walk.end or (0, 0)
    if not c.did:
        return "It never leaves your library" + (f", and it doesn't have to: you win with up to {many(devotion, 'card')} left there." if 0 < left <= devotion else ".")
    what, drawn, by = c.did[0]
    got = f"{by} finds it" if what == "found" else "" if what != "drawn" else f"You draw it {when(drawn)}" if by == "your draw step" else f"{'Cycling Unearth' if by == UNEARTH else by} draws it"

    def then(verb: str, turn: int, rest: str) -> str:
        """'You draw it next turn and cast it: it draws Oracle.'"""
        later = f" {when(turn)}" if turn != drawn or not got else ""
        you = "" if got.startswith("You") else "you "
        return f"{got}{' and ' if you == '' and got else ', and ' if got else ''}{you}{verb}{later}{rest}" if got else f"You {verb}{later}{rest}"
    if "answers" in did:
        return f"{got}{', and it' if got else 'It'} counters their {did['answers'][2]}."
    if "back" in did:
        _, turn, spell = did["back"]
        yard = f"{cap(did['binned'][2])} puts it in your graveyard" if "binned" in did else "It ends up in your graveyard"
        last = c.name == ORACLE and walk.back and walk.back[-1][0] is c and not any(x["card"].name == ORACLE and x["turn"] >= turn and not x.get("countered") for x in walk.casts)
        return f"{yard}, and {spell} brings it back{' for the win' if last else ''}."
    if "arrives" in did:
        need = left > devotion - 1
        return (f"{cap(did['arrives'][2])} puts it in your graveyard, so it comes into play for free. That's one more devotion, "
                + (f"and you need it, with {many(left, 'card')} left in your library." if need else "so you still have one if they get rid of Oracle." if left else "but your library is empty, so Oracle wins without it."))
    if "cast" in did:
        _, turn, cast = did["cast"]
        if cast.get("countered"):
            return then("cast it", turn, f", and {cast['met'] or 'their counterspell'} hits it. So that's one less thing to stop the rest of your pile.")
        paid = _list([f"two {n}" if cast["lands"].count(n) == 2 else n for n in dict.fromkeys(cast["lands"])]) if cast["lands"] else ""
        if c.name == ORACLE:
            return then("cast it", turn, f"{' with ' + paid if paid else ''}, and its trigger wins.")
        if c.name == MOX:
            fed = _fed(walk, MOX, turn)
            return f"{got}. With {short(cast['imprint'].name)} imprinted, it makes {fed}." if cast.get("imprint") and fed else f"{got}. It's free to cast."
        return then("cycle it" if cast.get("cycled") else "cast it", turn, "." if effect(cast) == "resolves" else f": it {effect(cast)}.")
    if "played" in did or "fetched" in did:
        kind, turn, _ = did.get("played") or did["fetched"]
        lead = f"{got}. " if kind == "played" and got else "Your fetchland finds it, so that's one more card out of your library. " if kind == "fetched" else ""
        if "cracked" in did:
            found = next((x.name for x in walk.pile if any(d[0] == "fetched" for d in x.did)), None)
            return lead + (f"You crack it for {found}, so it takes two cards out of your library, not one." if found else "You crack it.")
        fed = _fed(walk, c.name, turn, new=True)
        if "surveils" in did:
            if id(did["surveils"][2]) in walk.lucky:
                return lead + "You shuffle before you surveil, so you can't know which card you'll see. You win whichever it is." + (f" It makes {fed}." if fed else "")
            lead += f"It puts {short(did['surveils'][2].name)} in your graveyard" + (f" and makes {fed}." if fed else ".")
            return lead
        safe = ", so they can't counter it" if c.name == CAVERN and any(x["card"].name == ORACLE and CAVERN in x["lands"] and x["turn"] >= turn for x in walk.casts) else ""
        return lead + (f"It makes {fed}{safe}." if fed else "The line doesn't need its mana.").strip()
    if "imprinted" in did:
        return f"{got}, and you imprint it on Chrome Mox."
    if "pitched" in did:
        return f"{got}, and you exile it to cast {did['pitched'][2]}."
    if "taken" in did:
        return f"{got}, and they make you discard it. Better this than something you need."
    if "exiled" in did:
        return "Ragavan exiles it. Better this than something you need."
    if c.did[-1][0] == "put back":
        return f"{got}. You put it back, and it stays in your library."
    if "binned" in did:
        return (f"{got}. You put it back, and {did['binned'][2]} puts it in your graveyard." if "put back" in did else f"{cap(did['binned'][2])} puts it in your graveyard.") + " All it has to do is leave your library."
    return f"{got}. You don't need to cast it: all it has to do is leave your library."


def _fed(walk: Walk, land: str, turn: int, new: bool = False) -> str:
    """What this land's mana went on, from the turn it came in. new: only what another land of the same name couldn't have paid for."""
    already = sum(c.name == land and c.at is None for c in walk.field) if new else 0
    fed, by_turn = [], {}
    for x in walk.casts:
        for _ in range(x["lands"].count(land)):
            by_turn[x["turn"]] = by_turn.get(x["turn"], 0) + 1
            if x["turn"] >= turn and by_turn[x["turn"]] > already:
                fed.append(mana_for(x["card"].name, len(x["lands"])))
    return _list(list(dict.fromkeys(fed))) if fed else ""


def beats(r: dict, walk: Walk) -> list[str]:
    """What the finish is safe from, and what it isn't."""
    if not walk.end:
        return []
    out, (left, devotion) = [], walk.end
    met = {k["threat"]: k for k in r["score"]["risks"] if k["threat"] in odds.REMOVAL}
    safe = [t for t in r["score"]["beats"] if t in {odds.say(x) for x in odds.REMOVAL}]
    after = max(0, devotion - 2)
    if met or safe:
        if left <= after:
            out.append(f"If they remove Oracle with its trigger on the stack, you still win: you'd have {many(after, 'devotion').replace('devotions', 'devotion')} and {many(left, 'card')} left."
                       if left else "If they remove Oracle with its trigger on the stack, you still win, because your library is empty.")
        elif met:
            out.append(f"If they remove Oracle with its trigger on the stack, you'd have {many(after, 'devotion').replace('devotions', 'devotion')} and {many(left, 'card')} left, "
                       + ("and that loses." if any(k["stops"] for k in met.values()) else "so you'd need another turn."))
    final = next((x for x in reversed(walk.casts) if x["card"].name == ORACLE), None)
    if final and CAVERN in final["lands"] and final is walk.casts[-1]:
        out.append("They can't counter Oracle, because Cavern of Souls paid for it.")
    return out


# --- the same line with another card -------------------------------------------------------------------------------
class Stuck(Exception):
    """The search for the same line got too big."""


def _parts(label: str) -> tuple:
    """A step as (its wording, its cards in order), without how it was paid for."""
    cards, text = [], re.sub(r" \((?:tap|using) .*?\)", "", STEP.sub("", label))
    for c in _CARDS:
        text = text.replace(c, f"<{_AT[c]}>")
    return re.sub(r"<\d+>(?:(?:, | and )<\d+>)*", "<>", text), tuple(_CARDS[int(x)] for x in re.findall(r"<(\d+)>", text))


_CARDS = sorted({*engine.deck_counts(True), engine.LURRUS}, key=len, reverse=True)
_AT = {c: i for i, c in enumerate(_CARDS)}


def _same(a: tuple, b: tuple, old: str, new: str) -> bool:
    """Is b the same move as a, allowing for the card that changed?"""
    if a[0].startswith(("Play <", "Fetch <")) and a[0].split(">")[0] == b[0].split(">")[0] and a[1][0] == old and b[1][0] == new:
        return True  # another land: it doesn't matter if this one can come in tapped, or surveils
    return a[0] == b[0] and len(a[1]) == len(b[1]) and all(x == y or (x == old and y == new) for x, y in zip(a[1], b[1]))


TAKES = {"Brainstorm": "draws three and puts two back", "Ponder": "only draws one of the top three", "Consider": "puts at most one card in your graveyard",
         "Thought Scour": "mills two cards without letting you choose", "Treasure Cruise": "costs far more", "Manamorphose": "only draws one card"}
SLOW = ("Undercity Sewers", "Darkslick Shores")


def _useful(cards: list) -> list[str]:
    """The ones that do something later on, once each."""
    return list(dict.fromkeys(short(c.name) for c in cards if any(d[0] not in ("drawn", "binned", "put back", "found") for d in c.did)))


def job(walk: Walk, i: int) -> str:
    """What nothing would do without this card: 'brings back Oracle', 'makes the blue mana for Consider'. Or "" if it isn't needed."""
    c = walk.pile[i]
    did = {d[0]: d for d in c.did}
    if "back" in did and c.name == ORACLE or c.name == ORACLE and "cast" in did and not did["cast"][2].get("countered"):
        return "wins the game"
    if "cast" in did:
        cast = did["cast"][2]
        if cast.get("countered"):
            return "takes the counterspell"
        if c.name == MOX:
            fed = _fed(walk, MOX, did["cast"][1])
            return f"makes {fed}" if fed else ""
        if cast["drew"] or cast["binned"]:  # only what matters later
            drew, binned = _useful(cast["drew"]), _useful([c for c in cast["binned"] if c not in cast["drew"]])
            say = ([f"puts {_list(binned)} in your graveyard"] if binned else []) + ([f"{'finds' if c.name.endswith('Tutor') else 'draws'} {_list(drew)}"] if drew else [])
            return " and ".join(say) or "gets enough cards out of your library"
        return effect(cast)
    if "played" in did or "fetched" in did:
        if "cracked" in did:
            return "takes a second card out of your library"
        fed = _fed(walk, c.name, (did.get("played") or did["fetched"])[1], new=True)
        sent = _useful([did["surveils"][2]]) if "surveils" in did and id(did["surveils"][2]) not in walk.lucky else []
        return " and ".join([f"puts {c} in your graveyard" for c in sent] + ([f"makes {fed}"] if fed else []))
    if "imprinted" in did:
        return "is there to imprint on Chrome Mox"
    if "arrives" in did:
        return "gives you the extra devotion"
    if "pitched" in did:
        return f"is left to exile to {did['pitched'][2]}"
    if "answers" in did:
        return f"counters their {did['answers'][2]}"
    return ""


def follow(board: dict, pile: list[str], i: int, card: str, steps: list[str]) -> tuple[bool, str, object]:
    """Plays the pile's line again with another card in one place: (does the same line still work?, the step it stops at, where the game is then)."""
    built = engine.setup(board, pile[:i] + [card] + pile[i + 1:])[0]
    if built is None:
        return False, "", None
    st, ctx = built
    checker, want, old = engine.Checker(ctx), [_parts(s) for s in steps], pile[i]
    nodes, best = [0], [(-1, None)]

    def go(node, at, state) -> bool:
        nodes[0] += 1
        if nodes[0] > 4000:
            raise Stuck()
        kind = node[0]
        if kind == "you":
            state = node[1]
        if at > best[0][0]:
            best[0] = (at, state)
        if kind == "end":
            return False
        if kind == "you" and state.won:
            return True
        if at >= len(want):
            return False
        kids = checker.moves(state) if kind == "you" else node[1]
        if len(node) > 2 and node[2] == "shuffle":
            skip = at + want[at][0].startswith("Shuffle")
            return all(go(child, skip, state) for _, child in kids)
        fits = [child for label, child in kids if label and _same(want[at], _parts(label), old, card)]
        if fits:
            return any(go(child, at + 1, state) for child in fits)
        quiet = [child for label, child in kids if not label]
        return bool(quiet) and kind != "you" and go(quiet[0], at, state)
    try:
        if go(("you", engine.replace(st, live=())), 0, st):
            return True, "", None
    except Stuck:
        return False, "", None
    at, state = best[0]
    return False, STEP.sub("", steps[at]).removeprefix("On their turn: ") if at < len(steps) else "", state


def broken(board: dict, walk: Walk, i: int, card: str, steps: list[str]) -> tuple[bool, str]:
    """(does the line still work with another card in this place?, if not, what goes wrong, like 'nothing draws Unearth')."""
    pile = [c.name for c in walk.pile]
    fine, step, st = follow(board, pile, i, card, steps)
    if fine or st is None:
        return fine, ""
    return False, _reason(board, walk, i, card, step, st)


def _reason(board: dict, walk: Walk, i: int, new: str, step: str, st) -> str:
    """Why this step can't be done from here."""
    old, does = walk.pile[i].name, job(walk, i)
    nothing = f"nothing {does}" if does else ""
    if does == "wins the game":
        where = "in your graveyard" if ORACLE in st.gy else "still in your library" if ORACLE in st.lib else ""
        nothing = f"your other Oracle is {where}" if where else "you have no Oracle to win with"
        if not step.startswith(("Target ", "Return ")):
            return nothing
    if m := re.match(r"(?:Target|Return) (.+)$", step):
        if m[1] == old:
            return ("there's no Oracle to bring back" if ORACLE not in st.lib + st.hand else nothing) if old == ORACLE else nothing
        where = "still in your library" if m[1] in st.lib else "in your hand" if m[1] in st.hand else ""
        return f"{short(m[1])} isn't in your graveyard" + (f": it's {where}" if where else "")
    if m := re.match(r"(?:Cast|Cycle) (.+?)(?: in response)?(?: \(.*\).*)?$", step):
        spell = m[1]
        if spell == old:
            return nothing
        if spell in st.hand:
            return _short_of_mana(board, st, spell, old, new, nothing)
        if spell in st.lib:
            return f"{short(spell)} is still in your library" if not (old in CANTRIPS and new in CANTRIPS) else f"{new} doesn't get you to {short(spell)}, because it {TAKES[new]}"
        if spell in st.gy:
            return f"{short(spell)} ends up in your graveyard, not in your hand"
        return nothing
    if step == f"Fetch {old}" or step.startswith(f"Fetch {old} "):
        return "your fetchland has nothing to find" if not any(c in engine.LANDS for c in st.lib) else ""
    if step.startswith(("Play ", "Imprint ", "Fetch ", "Crack ")):
        return nothing
    if step.startswith("Thassa's Oracle's trigger"):
        return f"there {'is' if len(st.lib) == 1 else 'are'} still {many(len(st.lib), 'card')} in your library, too many for {st.devotion or 'no'} devotion" if len(st.lib) > st.devotion else ""
    if old in CANTRIPS and new in CANTRIPS:
        return f"{new} {TAKES[new]}"
    return nothing


def _short_of_mana(board: dict, st, spell: str, old: str, new: str, nothing: str) -> str:
    ctx = engine.setup(board, [new] * 5)[0]
    checker = engine.Checker(ctx[1]) if ctx else None
    if checker is None or any(True for _ in checker.pay(engine.replace(st, hand=engine._remove(st.hand, spell)), engine.pips(spell))):
        return ""
    cost = engine.pips(spell)
    ready = [n for n, tapped in st.lands if not tapped]
    spare = [c for c, tapped in st.mox if not tapped]
    if len(ready) + len(spare) + len(st.pool) < len(cost):
        if new in SLOW and any(n == new and tapped for n, tapped in st.lands):
            return f"{new} comes in tapped, so you can't cast {short(spell)} yet"
        return nothing or f"you're short of mana for {short(spell)}"
    if new == CAVERN and CAVERN in ready and spell != ORACLE:
        return f"you can't cast {short(spell)}: Cavern of Souls only makes colored mana for Oracle"
    if new == "Swamp" and new in ready:
        return f"you can't cast {short(spell)}: Swamp doesn't make blue"
    return nothing or f"you can't make the right colors for {short(spell)}"
