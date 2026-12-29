"""What the opponent might have, and how likely: the numbers behind the score out of 100.

A pile has to beat everything the board shows, or it fails. This file is about what the board doesn't
show. For each card their deck could be holding, it works out the chance they have it when it would
matter. The engine then asks whether the pile still wins through that card. If it doesn't, the score
loses that much.

Where the numbers come from:
- Copies come from the deck's list in metagame.py (Metaconfluence's tier list). Post-board, their
  sideboard counts too.
- If you don't know their deck, the odds are averaged over every deck, weighted by tier. The same goes
  for "blue", "Strip Mine" and "Lurrus" when that's all you know.
- How likely they are to kill you when you give them turns, and to have each card in their deck, comes from simulated games
  (clock.py). Counting copies is only for cards those games didn't have.
- Doomsday resolved, and they never let that happen if they can help it (Liam). So a counterspell that could have
  stopped it is one they've found since.
- The constants below are judgement calls, not data. They're gathered here so they're easy to change.
"""

from __future__ import annotations

from functools import lru_cache
from math import log1p, prod

from . import clock, metagame

# --- judgement calls ------------------------------------------------------------------
# How often giving them a turn loses you the game in ways the check can't see: they kill you, or do
# something it doesn't model. You're at about half life after Doomsday. Only for a deck with no simulated games
# behind it (clock.py), and every deck has them now.
TURN_RISK = {"fast": 0.20, "steady": 0.15, "slow": 0.10}
CLOCK = {
    "Sneak and Show": "fast", "Simic Nadu": "fast", "Izzet Affinity": "fast",
    "Misson Breach": "fast", "Dimir Doomsday": "fast",
    "Azorius Blink": "slow", "Mono-White Stompy": "slow", "Golgari Lands": "slow", "Golgari Fleshraker": "slow",
}  # every other deck is steady
LATER_TURN = 0.05       # each turn after the first is this much riskier
EARLY = {0: 0.2, 1: 0.5}  # with no land or one land yet, they rarely do anything that fast: multiply the risk
LOW_LIFE = {4: 1.5, 6: 1.2, 8: 1.0}  # up to this much life: multiply the risk (above 8: 0.8)

SPENT = 1               # cards of theirs already used and not on the board (a cantrip, a removal spell)
FRESH = 1.5             # cards that are new since they last could have played something they'd play right away
STRIP_CARDS = 3         # Strip Mine: some were held, some would have been used on you already
HAS_ISLAND = 0.9        # Daze needs an Island to return
LOOK = 3                # cards a cantrip shows them. It puts Dimir Reanimator within a few points of its simulated games
WORTH_ASKING = 0.02     # threats less likely than this are left out

# --- the threats ------------------------------------------------------------------------
# Held until you act. card: (mana it takes, color of card they must also exile, or "")
HELD = {
    "Force of Will": {"Force of Will": (0, "U")},
    "Daze": {"Daze": (0, "")},
    "Force of Negation": {"Force of Negation": (0, "U")},
    "Spell Pierce": {"Spell Pierce": (1, "")},
    "Flusterstorm": {"Flusterstorm": (1, "")},
    "Stern Scolding": {"Stern Scolding": (1, "")},
    "Stifle": {"Stifle": (1, "")},
    "Consign to Memory": {"Consign to Memory": (1, "")},
    "Surgical Extraction": {"Surgical Extraction": (0, "")},
    "Faerie Macabre": {"Faerie Macabre": (0, "")},
    "Endurance": {"Endurance": (0, "G")},      # evoked for free, by exiling a green card
    "Brain Freeze": {"Brain Freeze": (2, "")},  # on you, on your turn: it mills three, plus three for each spell before it
    # Instant-speed ways to get a 1/3 Thassa's Oracle off the table with its trigger on the stack. Where it goes
    # matters (Liam): from the graveyard, Unearth brings it back; from your hand, you can cast it again.
    "Kill": {
        "Fatal Push": (1, ""), "Lightning Bolt": (1, ""), "Galvanic Discharge": (1, ""), "Galvanic Blast": (1, ""),
        "Dismember": (1, ""), "Pyrokinesis": (0, "R"), "Snuff Out": (0, ""), "Abrade": (2, ""), "Abrupt Decay": (2, ""),
        "Assassin's Trophy": (2, ""), "Sheoldred's Edict": (2, ""),
    },
    "Exile": {
        "Swords to Plowshares": (1, ""), "Fragment Reality": (1, ""), "Solitude": (0, "W"), "Warping Wail": (2, ""),
        "Kozilek's Command": (4, ""),
    },
    "Bounce": {"Into the Flood Maw": (1, ""), "Sink into Stupor": (3, ""), "Repeal": (3, "")},
    "Orcish Bowmasters": {"Orcish Bowmasters": (2, "")},
}
# Played on their own turn, usually as soon as they can.
PLAYED = {
    "Strip Mine": {"Strip Mine": (0, "")},
    "Ragavan": {"Ragavan, Nimble Pilferer": (2, "")},
    "Discard": {"Thoughtseize": (1, ""), "Inquisition of Kozilek": (1, ""), "Duress": (1, ""), "Grief": (0, "B"),
                "Juggernaut Peddler": (2, ""), "Thought-Knot Seer": (4, "")},
    "Reanimate": {"Reanimate": (1, "")},  # on a creature in your graveyard: the Oracle you were going to Unearth
    "Chalice of the Void": {"Chalice of the Void": (2, "")},
    "Blood Moon": {"Blood Moon": (3, ""), "Magus of the Moon": (3, "")},
    "Harbinger of the Seas": {"Harbinger of the Seas": (3, "")},
    "Thalia, Guardian of Thraben": {"Thalia, Guardian of Thraben": (2, "")},
    "Dauthi Voidwalker": {"Dauthi Voidwalker": (2, "")},
    "Containment Priest": {"Containment Priest": (2, "")},
    "Disruptor Flute": {"Disruptor Flute": (2, "")},
    "Anointed Peacekeeper": {"Anointed Peacekeeper": (3, "")},
    "Sheoldred, the Apocalypse": {"Sheoldred, the Apocalypse": (4, "")},
    "Graveyard artifact": {"Tormod's Crypt": (0, ""), "Soul-Guide Lantern": (1, ""), "Ghost Vacuum": (1, "")},
}
THREATS = {**HELD, **PLAYED}
THREAT_OF = {card: threat for threat, cards in THREATS.items() for card in cards}
HARD_CAST = {"Solitude": 5, "Pyrokinesis": 6, "Grief": 4}  # with nothing to exile. Force of Will and the like are in engine.py
REMOVAL = ("Kill", "Exile", "Bounce")
# What could have countered Doomsday itself, and the mana you'd need left to pay for it (0: you can't)
STOPS_DOOMSDAY = {"Force of Will": 0, "Force of Negation": 0, "Daze": 1, "Spell Pierce": 2, "Flusterstorm": 2}
CANTRIPS = {"Brainstorm", "Ponder", "Consider", "Thought Scour", "Mystical Tutor", "Treasure Cruise", "Stock Up"}

# How to say each one: "loses to ...", "beats ..."
SAY = {
    "Kill": "a kill spell on Oracle", "Exile": "exile removal on Oracle", "Bounce": "a bounce spell on Oracle", "Discard": "discard", "Ragavan": "Ragavan",
    "Graveyard artifact": "Tormod's Crypt and the like",
    "Thalia, Guardian of Thraben": "Thalia", "Blood Moon": "a Blood Moon effect", "Sheoldred, the Apocalypse": "Sheoldred",
}

FAST_MANA = {"Ancient Tomb", "Chrome Mox", "Dark Ritual", "Mox Opal"}
# The cards in these lists that can be exiled to Force of Will (U), Solitude (W), Pyrokinesis (R), Grief (B) and Endurance (G).
COLORS = {
    "U": {"Force of Will", "Daze", "Force of Negation", "Spell Pierce", "Flusterstorm", "Stern Scolding", "Stifle", "Brainstorm",
          "Ponder", "Treasure Cruise", "Mystical Tutor", "Show and Tell", "Stock Up", "Omniscience", "Atraxa, Grand Unifier",
          "Hydroponics Architect", "Psychic Frog", "Tamiyo, Inquisitive Student", "Harbinger of the Seas", "Quantum Riddler",
          "Into the Flood Maw", "Sink into Stupor", "Repeal", "Boomerang Basics", "Brain Freeze", "Thassa's Oracle", "Narcomoeba",
          "Consider", "Thought Scour", "Consign to Memory", "Unable to Scream", "Kappa Cannoneer", "Krang, Master Mind",
          "Landlore Navigator", "Pinnacle Emissary", "Anthropological Mission"},
    "W": {"Swords to Plowshares", "Solitude", "Anointed Peacekeeper", "Boromir, Warden of the Tower", "Haliya, Guided by Light",
          "Jennifer Walters", "Sage of the Skies", "Thalia, Heretic Cathar", "The Wandering Rescuer", "Witch Enchanter",
          "Fragment Reality", "Armageddon", "Containment Priest", "Invasion of Gobakhan", "Thalia, Guardian of Thraben",
          "Winds of Abandon"},
    "R": {"Dragon's Rage Channeler", "Ragavan, Nimble Pilferer", "Lightning Bolt", "Pyrokinesis", "Molten Collapse",
          "Cori-Steel Cutter", "Broadside Bombardiers", "Fury", "Hexing Squelcher", "Magus of the Moon", "Pyrogoyf",
          "Shatterskull Smashing", "Sundering Eruption", "Fable of the Mirror-Breaker", "Blood Moon", "Pinnacle Monk"},
    "B": {"Grief", "Barrowgoyf", "Sheoldred, the Apocalypse", "Troll of Khazad-dûm", "Reanimate", "Thoughtseize", "Dark Ritual",
          "Fatal Push", "Boggart Trawler", "Orcish Bowmasters", "Dauthi Voidwalker", "Bloodchief's Thirst", "Sheoldred's Edict",
          "Toxic Deluge", "Deathrite Shaman"},
    "G": {"Endurance", "Badgermole Cub", "Bristly Bill, Spine Sower", "Craterhoof Behemoth", "Deathrite Shaman", "Delighted Halfling",
          "Nadu, Winged Wisdom", "Atraxa, Grand Unifier", "Springheart Nantuko", "Green Sun's Zenith", "Natural Order",
          "Legolas's Quick Reflexes", "Once Upon a Time", "Arachnogenesis", "Carpet of Flowers", "Sowing Mycospawn"},
}
FREE = {"Force of Will", "Daze", "Force of Negation", "Surgical Extraction", "Faerie Macabre", "Strip Mine"}
SPELL_COUNTERS = {"Force of Will", "Daze", "Force of Negation", "Spell Pierce", "Flusterstorm", "Stern Scolding"}


def counts(deck: dict, postboard: bool) -> dict[str, int]:
    out: dict[str, int] = {}
    for zone in ("main", "side") if postboard else ("main",):
        for n, card, _ in deck[zone]:
            out[card] = out.get(card, 0) + n
    return out


def at_least_one(copies: float, cards: float, pool: int) -> float:
    """The chance that at least one of `copies` is among `cards` random cards out of `pool`.
    Part of a card counts as that much of the way to the next whole one."""
    if copies <= 0 or cards <= 0:
        return 0.0

    def none(k: int) -> float:
        return prod(max(0.0, (pool - copies - i) / (pool - i)) for i in range(k))
    whole = int(cards)
    a, b = none(whole), none(whole + 1)
    return 1 - (a + (b - a) * (cards - whole))


def shown_cards(board: dict) -> list[str]:
    """The cards of theirs you can see: in play, and known in their hand."""
    detail = board.get("opponent_detail") or {}
    return [c.split(" (")[0] for c in (*(detail.get("in_play") or []), detail.get("holding") or "") if c]


@lru_cache(maxsize=None)
def is_creature(card: str) -> bool:
    return any(name == card and kind == "creature" for d in metagame.DECKS for zone in ("main", "side") for _, name, kind in d[zone])


def mana_sources(permanents: list[str]) -> int:
    """Your untapped permanents that make mana."""
    from . import engine
    return sum(c in engine.LANDS or c.split(" (")[0] in ("Chrome Mox", "Deathrite Shaman") for c in permanents)


def attackers(in_play: list[str]) -> list[str]:
    """Their permanents that kill you: creatures, and others with a weight of their own, like Goblin Bombardment."""
    hurts = clock.hurts()
    return [c for c in in_play if c in hurts or is_creature(c)]


OFF_LIST = .0005  # how likely a card is from a deck whose list doesn't have it: people change a few
UNLIKELY = .005   # leave out a deck that's less likely than this


def possible_decks(board: dict) -> list[tuple[dict, float]]:
    """The decks they could be on, with how likely each is: by how common it is, and how well it fits the cards you've seen."""
    named = metagame.deck_named(board.get("opponent_deck") or "")
    if named:
        return [(named, 1.0)]
    post = bool(board.get("postboard"))
    pool = metagame.DECKS
    if board.get("opponent_blue"):
        pool = [d for d in pool if SPELL_COUNTERS & counts(d, post).keys()]
    if board.get("opponent_lurrus"):
        pool = [d for d in pool if d["name"] in metagame.LURRUS_DECKS]
    if board.get("opponent_strip"):
        pool = [d for d in pool if "Strip Mine" in counts(d, post)] or pool
    seen = seen_cards(board)
    weights = [metagame.TIER_WEIGHTS[d["tier"]] * fit(counts(d, post), seen) for d in pool]
    total = sum(weights)
    likely = [(d, w) for d, w in zip(pool, weights) if w / total >= UNLIKELY]
    total = sum(w for _, w in likely)
    return [(d, w / total) for d, w in likely]


def seen_cards(board: dict) -> set[str]:
    """Every card of theirs you've seen: in play, in their hand, in their graveyard and exile, and any others the game log knows about."""
    detail = board.get("opponent_detail") or {}
    return {*shown_cards(board), *(detail.get("gone") or []), *(detail.get("seen") or [])}


def fit(deck: dict[str, int], seen) -> float:
    """How well a deck explains the cards they've shown: the more copies it plays of each, the better."""
    return prod(deck.get(c, 0) / 75 or OFF_LIST for c in seen)


class Odds:
    """The chance they have each threat on one board, by how many turns you've given them."""

    def __init__(self, board: dict):
        detail = board.get("opponent_detail") or {}
        self.lands = int(detail.get("lands", detail.get("untapped", 0)) or 0)
        self.untapped = int(detail.get("untapped", 0) or 0)
        self.shown = shown_cards(board)
        self.post = bool(board.get("postboard"))
        self.life = int(board.get("life", 8))
        # their creatures, or None if you haven't said (the Doomfish tab lets you leave them out)
        self.ready = (detail.get("in_play") or []).count("Deathrite Shaman")  # the ones that aren't summoning sick or tapped
        self.board = None if board.get("creatures_unknown") else attackers([c.split(" (")[0] for c in detail.get("in_play") or []])
        self.decks = [(d["name"], counts(d, self.post), w) for d, w in possible_decks(board)]
        self.hand = max(2, 7 - SPENT - len(self.shown))        # cards in their hand you know nothing about
        known = detail.get("hand")  # how many they hold, if you said (with the one you know about)
        self.known_card = (detail.get("holding") or "").split(" (")[0]
        self.counted = None if known is None else max(int(known), int(bool(detail.get("holding"))))
        if self.counted is not None:
            self.hand = self.counted - bool(detail.get("holding"))
        self.gone = [c for c in detail.get("gone") or []]      # what's in their graveyard and exile, so not in their hand
        self.pool = max(self.hand + 1, 60 - self.lands - len(self.shown) - len(self.gone))  # the cards those could be
        self.before = Odds({**board, "opponent_detail": {**detail, "gone": []}}) if self.gone else self  # the same, if you hadn't looked there
        # The turns they've had since Doomsday resolved, before any you give them, and the mana you had left after casting it
        timing = (board.get("timing") or "").lower()
        self.since = 0 if "main phase" in timing else 1
        spare = 0 if "upkeep" in timing else mana_sources(board.get("battlefield") or [])  # by your upkeep, you've untapped
        self.used = {t for t, pay in STOPS_DOOMSDAY.items() if min(c for c, _ in THREATS[t].values()) <= self.untapped and not 0 < pay <= spare}
        self.chance = lru_cache(maxsize=None)(self._chance)
        self._again = lru_cache(maxsize=None)(self._count_again)
        self.most_gain = max(self.show_gain(t, t) for t in (1, 2, 3))
        # A second copy of a permanent you can already see adds nothing, apart from these
        again = {"Strip Mine", "Discard", "Chalice of the Void"}
        self.names = tuple(t for t in THREATS if max(self.chance(t, 0, 9), self.chance(t, 1, 9)) >= WORTH_ASKING
                           and not (t in PLAYED and t not in again and THREATS[t].keys() & set(self.shown)))

    def again(self, threat: str, turns: int, mana: int) -> tuple[float, float]:
        """After they've used this counterspell: the chances they also have a hard one that can hit Thassa's Oracle,
        and a Daze. Using the first narrows down their deck, and it's gone from their hand with any card they exiled."""
        return self._again(threat, turns, mana)

    def _count_again(self, threat: str, turns: int, mana: int) -> tuple[float, float]:
        total = hard = daze = 0.0
        pitched = any(pitch for _, pitch in THREATS[threat].values())
        for _, deck, w in self.decks:
            w *= self._in_deck(threat, deck, turns, mana)
            if not w:
                continue
            left = {c: n - (c in THREATS[threat]) for c, n in deck.items()}
            hand = max(1 if self.counted is None else 0, self.hand - 1 - pitched)
            none = 1.0
            found = threat in self.used
            for t in ("Force of Will", "Stern Scolding"):
                none *= 1 - self._in_deck(t, left, turns, mana, hand, found)
            total += w
            hard += w * (1 - none)
            daze += w * self._in_deck("Daze", left, turns, mana, hand, found)
        return (hard / total, daze / total) if total else (0.0, 0.0)

    def _in_deck(self, threat: str, deck: dict[str, int], turns: int, mana: int, hand: int | None = None, found: int = 0) -> float:
        """hand: the cards they had when Doomsday resolved. found: cards they've used that they found after that."""
        hand = self.then(threat) if hand is None else hand
        if threat in self.used:  # they had none then, so what's the chance they do now?
            digs = at_least_one(sum(n for c, n in deck.items() if c in CANTRIPS), hand, self.pool)
            new = max(0, (self.since + turns) * (1 + LOOK * digs) - found)
            before, after = (self._holding(threat, deck, mana, hand + k) for k in (0, new))
            return max(0.0, after - before) / (1 - before) if before < 1 else 0.0
        if threat in HELD:
            return self._holding(threat, deck, mana, hand + turns)
        left = self.unseen(deck)
        fast = 1 if sum(n for c, n in deck.items() if c in FAST_MANA) >= 4 else 0
        miss = 1.0
        for card, (cost, pitch) in THREATS[threat].items():
            n = left.get(card, 0)
            if n <= 0:
                continue
            if not turns or cost > self.lands + turns + fast:  # needs a turn of theirs, and the mana
                continue
            elif threat == "Strip Mine":
                cards = STRIP_CARDS + turns - 1
            elif cost > self.lands or threat == "Reanimate":     # they couldn't have played it until now, or there was nothing to take
                cards = hand + turns
            else:
                cards = FRESH + turns - 1
            p = at_least_one(n, cards if self.counted is None else min(cards, hand + turns), self.pool)
            if pitch:
                p *= self._exile(pitch, left, hand + turns)
            miss *= 1 - p
        return 1 - miss

    def then(self, threat: str) -> int:
        """The cards they held that you know nothing about, when it matters for this: now, or for a counterspell they'd have used on
        Doomsday, back when that resolved. If they've had a turn since, they've drawn a card."""
        return self.hand if self.counted is None or threat not in self.used else max(0, self.hand - self.since)

    def _exile(self, color: str, left: dict[str, int], cards: float) -> float:
        """The chance they have another card of this color to exile."""
        if self.known_card in COLORS[color]:  # you know they do
            return 1.0
        return at_least_one(sum(n for c, n in left.items() if c in COLORS[color]) - 1, cards - 1, self.pool - 1)

    def _holding(self, threat: str, deck: dict[str, int], mana: int, cards: float) -> float:
        """The chance this many unknown cards include something they hold until you act, with the mana for it."""
        left = self.unseen(deck)
        miss = 1.0
        for card, (cost, pitch) in HELD[threat].items():
            if left.get(card, 0) > 0 and cost <= mana:
                p = at_least_one(left[card], cards, self.pool) * (self._exile(pitch, left, cards) if pitch else 1)
                miss *= 1 - p * (HAS_ISLAND if threat == "Daze" else 1)
        return 1 - miss

    def _chance(self, threat: str, turns: int, mana: int) -> float:
        """The chance they have it after you've given them `turns` turns, with `mana` untapped."""
        return sum(w * self._has(threat, name, deck, turns, mana) for name, deck, w in self.decks)

    def _has(self, threat: str, name: str, deck: dict[str, int], turns: int, mana: int) -> float:
        """The same for one deck: from its simulated games if there are any, else worked out from its list."""
        copies = {c: deck[c] for c in THREATS[threat] if deck.get(c)}
        free = self.counted is not None and any(THREATS[threat][c][1] for c in copies)  # Force of Will takes two cards, so it counts them its own way
        p = clock.has_chance(name, threat, turns + self.since * (threat in self.used), self.lands, self.post, threat in self.used,
                             None if self.counted is None or free else self.then(threat))
        if p is None:
            return self._in_deck(threat, deck, turns, mana)
        if not any(deck[c] - self.gone.count(c) > 0 for c in copies):
            return 0.0
        if free or self.gone:  # the simulated chance goes with an average hand and graveyard: move it by as much as the list says yours should
            ours = self._in_deck(threat, deck, turns, mana)
            usual = self.before._in_deck(threat, deck, turns, mana, clock.average_hand(name, self.lands, self.post) if free else None)
            if 0 < usual < 1:
                p = 1 - (1 - p) ** (log1p(-min(ours, 0.999)) / log1p(-usual))
        if threat in HELD and min(THREATS[threat][c][0] for c in copies) > mana:
            return 0.0
        p = min(1.0, p * clock.removal_ready(name, threat, turns, self.lands, self.post))
        left = sum(max(0, n - self.shown.count(c)) for c, n in copies.items())
        p *= left / sum(copies.values())  # the ones you can see are spoken for
        if self.counted is not None and threat in HELD and not any(THREATS[threat][c][1] for c in copies):
            p = max(p, at_least_one(left, turns, self.pool))  # they draw a card a turn even with an empty hand
        return p

    def unseen(self, deck: dict[str, int]) -> dict[str, int]:
        """How many copies of each card could still be in their hand or library."""
        return {c: n - self.shown.count(c) - self.gone.count(c) for c, n in deck.items()}

    def history(self, threat: str) -> str:
        """What their graveyard and Doomsday resolving say about this card, for the score's explanation."""
        used = sum(self.gone.count(c) for c in THREATS[threat])
        return (f" It counts the {used} already in their graveyard or exile." if used else "") + self._at_doomsday(threat)

    def _at_doomsday(self, threat: str) -> str:
        if threat in self.used:
            return " They'd have used one on Doomsday, so this is the chance they've found it since."
        if threat in REMOVAL:
            return " Once they've had a turn, that includes having the mana left for it."
        if threat in STOPS_DOOMSDAY:
            why = "you had the mana to pay for it" if min(c for c, _ in THREATS[threat].values()) <= self.untapped else "they had no mana open for it"
            return f" It couldn't have stopped Doomsday, because {why}, so they could have had it all along."
        return ""

    def fast_mana(self) -> int:
        """1 if every deck they could be on plays enough fast mana to be a turn ahead."""
        return int(all(sum(n for c, n in deck.items() if c in FAST_MANA) >= 4 for _, deck, _ in self.decks))

    def cost(self, threat: str) -> int:
        """The least mana they could spend on it, from the cards they might be playing."""
        return min((THREATS[threat][c][0] for _, deck, _ in self.decks for c in THREATS[threat] if deck.get(c)), default=0)

    def cards(self, threat: str) -> list[str]:
        """The cards behind a threat that their deck plays, most common first. With no known deck, the three likeliest."""
        n = {c: sum(w * deck.get(c, 0) for _, deck, w in self.decks) for c in THREATS[threat]}
        found = sorted((c for c in n if n[c] > 0), key=lambda c: -n[c])
        return found if len(self.decks) == 1 or len(found) <= 3 else [*found[:3], "similar cards"]

    def keeps(self, turns: int, paid: int = 0) -> float:
        """The chance that giving them this many turns doesn't lose you the game by itself. It falls with every turn.
        paid: life you've spent by the time the last of those turns starts."""
        if turns <= 0:
            return 1.0
        return min(self._keeps(turns, paid), 0.999 * self.keeps(turns - 1))

    def _keeps(self, turns: int, paid: int = 0, ready: int = 0) -> float:
        return max(clock.SAFEST * 0.5 ** (turns - 1), sum(w * self._survive(name, turns, max(1, self.life - paid), ready) for name, _, w in self.decks))

    def show_gain(self, turns: int, ready: int) -> float:
        """What it multiplies your chance by if their Show and Tell would win you the game on the last `ready` of these turns."""
        return max(1.0, self._keeps(turns, 0, ready) / self._keeps(turns)) if ready > 0 else 1.0

    def scoured(self, turns: int, left: int) -> float:
        """What it multiplies your chance by when Thought Scour puts two cards in their graveyard, with `left` of the turns you give them still to come."""
        left = max(0, min(left, turns))
        if left <= 0:
            return clock.SCOURED
        after = whole = 0.0
        for name, _, w in self.decks:
            before, now = self._survive(name, turns - left, self.life) if turns > left else 1.0, self._survive(name, turns, self.life)
            kill = 1 - now / before if before > 0 else 1.0
            whole += w * now
            after += w * before * (1 - clock.shift(max(0.0, kill), clock.scoured(name, left, self.post)))
        return min(clock.SCOURED, after / whole) if whole > 0 else clock.SCOURED

    def _survive(self, deck: str, turns: int, total: int, ready: int = 0) -> float:
        if deck in clock.WEIGHTS:
            kill = clock.kill_chance(deck, turns, total, self.lands, self.board, self.hand if self.counted is None else self.counted,
                                     self.post, self.untapped, self.counted is not None, self.ready)
            return 1 - kill * (clock.without_show(turns, ready, self.lands) if deck == clock.SHOW_DECK and not self.board else 1)
        life = next((m for most, m in LOW_LIFE.items() if total <= most), 0.8)
        return prod(1 - min(0.6, (TURN_RISK[CLOCK.get(deck, "steady")] + LATER_TURN * t) * life * EARLY.get(self.lands + t, 1)) for t in range(turns))

    def scoured_from(self) -> str:
        return f", in simulated {self.decks[0][0]} games" if self.simulated() else ", in simulated games of the decks they could be on" if any(d in clock.WEIGHTS for d, *_ in self.decks) else ""

    def simulated(self) -> bool:
        """Is their deck known, with simulated games behind its clock?"""
        return len(self.decks) == 1 and self.decks[0][0] in clock.WEIGHTS

    def clock_from(self) -> str:
        """Where the chance of dying comes from, for the score's explanation."""
        if len(self.decks) > 1 and all(name in clock.WEIGHTS for name, *_ in self.decks):
            likely = ", ".join(f"{name} {round(100 * w)}%" for name, _, w in sorted(self.decks, key=lambda d: -d[2])[:3])
            return f"That's from simulated games of the {len(self.decks)} decks they could be on, by how common each is ({likely}{' and so on' if len(self.decks) > 3 else ''}), against {self.life} life."
        if not self.simulated():
            return "That's an estimate from how fast their deck is and your life total."
        name = self.decks[0][0]
        lands = f"{self.lands} land{'' if self.lands == 1 else 's'}{self.holding()}"
        if self.board is None:
            return f"That's from simulated {name} games: a typical board with {lands}, against {self.life} life. Add their creatures for a closer number."
        cards = ", ".join(c.split(",")[0] for c in self.board) or "no creatures"
        return f"That's from simulated {name} games: {cards} and {lands}, against {self.life} life."

    def holding(self) -> str:
        """Their hand size, for the score's explanation, if you said."""
        return "" if self.counted is None else f" and {self.counted} card{'' if self.counted == 1 else 's'} in hand"

    def listing(self) -> list[dict]:
        """What to plan for if you give them one turn, likeliest first: [{"threat", "say", "percent"}]."""
        rows = [(self.chance(t, 1, max(self.lands, 1)), t) for t in self.names]
        return [{"threat": t, "say": say(t), "percent": round(100 * p)} for p, t in sorted(rows, reverse=True) if p >= WORTH_ASKING]


def say(threat: str) -> str:
    return SAY.get(threat, threat)
