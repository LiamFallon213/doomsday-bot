"""Daily board states for Doomsday pile puzzles.

The built-in generator needs no API key. It picks from the card pools below
with a random seed taken from the date, so every server running the bot gets
the same board on the same day. Edit the pools freely: they're plain lists.
"""

from __future__ import annotations

import itertools
import random
from datetime import date as Date

from . import clock, deals, engine, metagame
from .engine import SHAMAN

# Keys every puzzle has. Claude-made puzzles are checked against this too.
PUZZLE_KEYS = ("title", "format", "timing", "life", "mana", "hand", "battlefield", "opponent", "twist", "goal")

LANDS = {
    "Legacy": ["Underground Sea", "Volcanic Island", "Badlands", "Island", "Swamp", "Polluted Delta (uncracked)", "Ancient Tomb"],
    "Vintage": ["Underground Sea", "Volcanic Island", "Island", "Swamp", "Polluted Delta (uncracked)", "Library of Alexandria", "Ancient Tomb"],
    # Timeless boards use the lands in the Dimir Doomsday list (metagame.py), so the rules check knows them all.
    # Fetchlands were cracked before Doomsday, so none is left on the battlefield.
    "Timeless": ["Watery Grave", "Darkslick Shores", "Undercity Sewers", "Swamp", "Breeding Pool", "Cavern of Souls"],
}

# Extra cards that might be in hand after Doomsday resolves.
HAND_EXTRAS = {
    "Legacy": ["Brainstorm", "Ponder", "Dark Ritual", "Lion's Eye Diamond", "Lotus Petal", "Force of Will",
               "Daze", "Cabal Ritual", "Gitaxian Probe", "Street Wraith", "Thassa's Oracle", "Duress"],
    "Vintage": ["Brainstorm", "Ponder", "Dark Ritual", "Lion's Eye Diamond", "Black Lotus", "Force of Will",
                "Ancestral Recall", "Mox Jet", "Mox Sapphire", "Thassa's Oracle", "Mental Misstep", "Gitaxian Probe"],
    # Cards from the Dimir Doomsday list's main deck. Post-board boards add SIDEBOARD_EXTRAS.
    # A fetchland in hand is fine; one left uncracked in play only makes sense when the puzzle needs it.
    "Timeless": ["Brainstorm", "Consider", "Ponder", "Dark Ritual", "Force of Will", "Daze", "Thassa's Oracle",
                 "Mystical Tutor", "Thought Scour", "Demonic Tutor", "Unearth", "Chrome Mox", "Polluted Delta"],
}

# Uncracked fetchlands Claude may put in play when cracking one is part of the answer.
INTENTIONAL_FETCHES = {"Timeless": ["Polluted Delta (uncracked)", "Flooded Strand (uncracked)", "Scalding Tarn (uncracked)"]}

# Sideboard cards from the Dimir Doomsday list that can be in hand in a post-board game.
SIDEBOARD_EXTRAS = {"Timeless": ["Fatal Push", "Veil of Summer", "Thoughtseize", "Manamorphose"]}

PRE_BOARD = "Game 1, before sideboarding: only main-deck cards, for both players."
POST_BOARD = "A post-board game: sideboard cards are allowed in your pile, and the opponent may have theirs."

BATTLEFIELD_EXTRAS = {
    "Legacy": ["Lotus Petal", "Lion's Eye Diamond", "Mox Diamond", "Chrome Mox (imprinting a blue card)"],
    "Vintage": ["Mox Jet", "Mox Sapphire", "Sol Ring", "Mana Crypt", "Lion's Eye Diamond"],
    "Timeless": [],  # add Arena-legal mana rocks here if you want them
}

GOAL = "Find the pile most likely to win. Every turn you give them costs you."
TIMINGS = [
    ("Your first main phase. You have already played a land this turn.", GOAL),
    ("Your first main phase. Your land drop for the turn is still available.", GOAL),
    ("Your opponent's end step. You'll untap, draw a card and play a land if you have one.", GOAL),
    ("Your upkeep, before your draw step.", GOAL),
]
MAIN_TIMINGS = [t for t, _ in TIMINGS if "main phase" in t]

# Used for Legacy and Vintage. Timeless opponents come from metagame.py.
OPPONENTS = {
    "any": [
        "Your opponent has no cards in hand and no relevant permanents.",
        "Your opponent has one untapped Island and a card in hand. Assume it's Spell Pierce.",
        "Your opponent holds Force of Will with a blue card to pitch. Assume they counter the first spell that would win.",
        "Your opponent has Thalia, Guardian of Thraben in play (noncreature spells cost 1 more).",
        "Your opponent has an untapped Swamp and Surgical Extraction in hand.",
        "Your opponent has Chalice of the Void in play with one counter on it.",
    ],
    "Legacy": [
        "Your opponent has Orcish Bowmasters in play.",
        "Your opponent has Mindbreak Trap in hand and three untapped lands.",
        "Your opponent has Stifle in hand and one untapped Island.",
    ],
    "Vintage": [
        "Your opponent has Mental Misstep in hand.",
        "Your opponent has Mindbreak Trap in hand and three untapped lands.",
        "Your opponent has Null Rod in play.",
    ],
    "Timeless": [
        "Your opponent has Tishana's Tidebinder in hand and three untapped lands.",
        "Your opponent has Orcish Bowmasters in play.",
    ],
}

# What makes a board different from the usual one. It's always something that could really happen in a game, never a made-up
# rule (Liam). Each comes with how often it's dealt.
SITUATIONS = {
    "hate": 5,       # they have something in play that gets in the way: Chalice, Blood Moon, a Deathrite Shaman, Strip Mine...
    "known card": 3,  # you know about a counterspell or removal in their hand
    "low life": 3,   # you can't spend life, and every turn counts
    "odd hand": 5,   # cards you'd rather have had in the pile, or don't often see
    "mox": 2,        # a Chrome Mox already in play
}
ODD_CARDS = ["Deathrite Shaman", "Treasure Cruise", "Unearth", "Thassa's Oracle", "Demonic Tutor", "Mystical Tutor", "Thought Scour", "Dark Ritual",
             "Chrome Mox", "Doomsday", "Undercity Sewers", "Cavern of Souls", "Swamp"]
ODD_SIDE_CARDS = ["Cauldron's Gift", "Manamorphose", "Veil of Summer", "Thoughtseize"]


# For puzzles where the best answer wins on the spot with next to nothing (Liam). Ordinary boards almost never allow it, so these get
# their own hands: something that draws, and a card or two that could make it work.
TIGHT = "t"  # marks these in deals.py
TIGHT_DRAWS = {"Brainstorm": 5, "Ponder": 3, "Consider": 2, "Thought Scour": 3, "Treasure Cruise": 1}
TIGHT_HELP = {"Dark Ritual": 4, "Chrome Mox": 4, "Unearth": 3, "Thassa's Oracle": 3, "Thought Scour": 2, "Consider": 2, "Brainstorm": 1, "Daze": 2, "Force of Will": 2,
              "Demonic Tutor": 1, "Deathrite Shaman": 1, "Polluted Delta": 2, "Watery Grave": 1, "Cavern of Souls": 1}
TIGHT_SIDE = {"Manamorphose": 3, "Veil of Summer": 1, "Cauldron's Gift": 1}


def tight_hand(rng: random.Random, postboard: bool) -> list[str]:
    hand = [_weighted(rng, list(TIGHT_DRAWS), list(TIGHT_DRAWS.values()))]
    pool = TIGHT_HELP | (TIGHT_SIDE if postboard else {})
    for _ in range(rng.choice([1, 1, 2])):
        rest = {c: w for c, w in pool.items() if c not in hand}
        hand.append(_weighted(rng, list(rest), list(rest.values())))
    return hand


def _pick_lands(rng: random.Random, fmt: str, count: int) -> list[str]:
    pool = LANDS[fmt]
    lands = rng.sample(pool, k=min(count, len(pool)))
    return lands


def _weighted(rng: random.Random, items: list, weights: list):
    total = sum(weights)
    pick = rng.random() * total
    for item, w in zip(items, weights):
        pick -= w
        if pick < 0:
            return item
    return items[-1]


def count_cards(n: int) -> str:
    return f"{n or 'no'} card{'' if n == 1 else 's'}"


def role_of(card: str) -> str:
    """What a card of theirs does to you, in a few words."""
    if card.startswith(SHAMAN + " ("):
        return "summoning sick, so it can't exile anything this turn"
    return metagame.ROLES[card.split(" (")[0]][1]


ALONE = "it's their only card, so they have nothing to exile to it until they draw one"
FREE_COUNTERS = ("Force of Will", "Force of Negation")  # they exile a second blue card
ALONE_CHANCE = 0.3  # how often one of those is the only card in their hand


def cards_in_hand(deck: str, lands: int, postboard: bool, holding: str | None, seed: str) -> int:
    """How many cards they hold: about what the deck has with that many lands in the simulated games. It decides how likely they are
    to have the cards you haven't seen, and whether they can cast a Force of Will you have. It has its own dice."""
    dice = random.Random(f"hand:{seed}")
    n = round(dice.gauss(clock.average_hand(deck, lands, postboard), 1.2))
    if holding and holding.split(" (")[0] in FREE_COUNTERS and dice.random() < ALONE_CHANCE:
        n = 1
    return max(1 if holding else 0, min(7, n))


def meta_opponent(rng: random.Random, postboard: bool = True, situation: str = "") -> dict:
    """The day's opponent, drawn from the Timeless metagame snapshot (metagame.py).

    The deck is picked by tier weight (metagame.TIER_WEIGHTS: A 4, B 3, C 2, D and New Brew 1). What's on the table and in
    hand comes from that deck's actual list: one or two of its permanents, its
    lands, and sometimes a piece of interaction from the main deck or sideboard
    that matters against Doomsday.
    """
    decks = [d for d in metagame.DECKS if metagame.TIER_WEIGHTS.get(d["tier"], 0) > 0]
    zones = lambda d: d["main"] + (d["side"] if postboard else [])
    can = {"hate": lambda d: any(t in metagame.PERMANENT_TYPES and metagame.ROLES.get(n, ("",))[0] in ("tax", "graveyard") for _, n, t in zones(d)),
           "known card": lambda d: any(metagame.ROLES.get(n, ("",))[0] in metagame.HELD_ROLES for _, n, _ in zones(d))}.get(situation)
    decks = [d for d in decks if not can or can(d)]
    deck = _weighted(rng, decks, [metagame.TIER_WEIGHTS[d["tier"]] for d in decks])
    perms = [(c, n) for c, n, t in (zones(deck) if situation == "hate" else deck["main"]) if t in metagame.PERMANENT_TYPES]
    hate = [(c, n) for c, n in perms if metagame.ROLES.get(n, ("",))[0] in ("tax", "graveyard")]
    in_play = []
    if hate and (situation == "hate" or rng.random() < 0.5):
        in_play.append(_weighted(rng, [n for _, n in hate], [c for c, _ in hate]))
    while len(in_play) < rng.randint(1, 2):
        card = _weighted(rng, [n for _, n in perms], [c for c, _ in perms])
        if card not in in_play:
            in_play.append(card)
    if "Chalice of the Void" in in_play:
        in_play[in_play.index("Chalice of the Void")] = f"Chalice of the Void (on {rng.choice([0, 1, 1, 2])})"
    held = []
    zones = (("main deck", deck["main"]), ("sideboard", deck["side"])) if postboard else (("main deck", deck["main"]),)
    for zone, cards in zones:
        for c, n, _ in cards:
            if metagame.ROLES.get(n, ("",))[0] in metagame.HELD_ROLES:
                held.append((c, n, zone))
    holding = None
    if held and (situation == "known card" or rng.random() < 0.7):
        _, card, zone = _weighted(rng, held, [c for c, _, _ in held])
        holding = card if zone == "main deck" else f"{card} (sideboard)"
    lands = rng.randint(2, 4)
    untapped = rng.randint(0, lands)
    life = rng.randint(8, 20)
    if SHAMAN in in_play and random.Random(f"{lands} {untapped} {life}").random() < 0.4:  # its own dice, so the rest of the board stays the same
        in_play[in_play.index(SHAMAN)] = f"{SHAMAN} (summoning sick)"
    hand = cards_in_hand(deck["name"], lands, postboard, holding, f"{deck['name']} {lands} {untapped} {life} {holding}")
    text = (f"{deck['name']} ({deck['tier']} tier): {life} life, {lands} lands ({untapped} untapped), {count_cards(hand)} in hand. "
            f"In play: {', '.join(in_play)}. ")
    text += f"Holding: {holding}." if holding else "You haven't seen their hand."
    notes = [f"{n}: {role_of(n)}" for n in in_play + ([holding] if holding else [])
             if n.split(" (")[0] in metagame.ROLES]
    if holding == SHAMAN:
        notes[-1] += ", but only from the turn after they cast it"
    if holding and hand == 1 and holding.split(" (")[0] in FREE_COUNTERS:
        notes[-1] += f", but {ALONE}"
    detail = {"life": life, "lands": lands, "untapped": untapped, "hand": hand, "in_play": in_play,
              "holding": holding, "notes": notes}
    return {"deck": deck["name"], "tier": deck["tier"], "text": text, "notes": notes, "detail": detail}


# Lands you control (untapped plus tapped). Doomsday is a fast combo deck in a format full of Strip Mine,
# so most boards have 2 or 3, some 4, and 5 or more is rare (Liam: a bell curve around 2.5).
LANDS_IN_PLAY = {1: 10, 2: 35, 3: 33, 4: 15, 5: 5, 6: 2}


def lands_in_play(rng: random.Random) -> int:
    return rng.choices(list(LANDS_IN_PLAY), weights=list(LANDS_IN_PLAY.values()))[0]


# Brainstorm in hand right after Doomsday makes the richest puzzles, and it's the spot the deck plays
# towards, so boards have it far more often than chance would give (Liam). Raise or lower it here.
BRAINSTORM_CHANCE = 0.4


def aim_for_brainstorm(hand: list[str], seed: str) -> list[str]:
    """Put Brainstorm in hand on about BRAINSTORM_CHANCE of boards, keeping at most one other card.
    It has its own dice, so the rest of the board doesn't change."""
    if "Brainstorm" in hand or random.Random(f"brainstorm:{seed}").random() >= BRAINSTORM_CHANCE:
        return hand
    return ["Brainstorm"] + hand[:1]


LEAST = 25     # a board's best pile has to score this much for it to be dealt (Liam)
CLEVER = 8     # and this much more than any of the piles everyone knows (stock.py), so it takes some thought
ATTEMPTS = 36  # how many boards a day has to choose from


def attempt(date: str, fmt: str, salt: int | str, n: int) -> dict:
    """The nth board for a day, under the first one's title."""
    return generate(date, fmt, f"{salt}.{n}" if n else salt)


def in_main(board: dict) -> bool:
    """The board starts when Doomsday can be cast. Every puzzle does (Liam), though the line can go on through later phases and turns.
    The upkeep and end step ones are still there for /check and the test puzzles, where Doomsday was cast a turn ago."""
    return board["timing"] in MAIN_TIMINGS


def example(key: str, fmt: str) -> dict:
    """The starting board for one of Claude's: the first main phase one for this key. The request and the answer both need the same one."""
    return next(b for n in itertools.count() if in_main(b := attempt(key, fmt, 0, n)))


def pooled(number: str, date: str = "") -> dict:
    """Board number so-and-so of the pool that tools/pick_boards.py picks the daily puzzles from. Any of them can go on any day."""
    return {**generate("pool", "Timeless", number, number.startswith(TIGHT)), "title": f"Doomsday puzzle for {date}"}


def deal(date: str, fmt: str, salt: int | str = 0) -> dict:
    """The board to play for `date`: one with an idea in it, from the list in deals.py. For a day that isn't on the list, it's the first main phase one that can be won. Every server and browser gets the same one."""
    if fmt != "Timeless":  # the solver only knows the Timeless deck
        return generate(date, fmt, salt)
    try:
        day = (Date.fromisoformat(date) - Date.fromisoformat(deals.START)).days
    except ValueError:
        day = -1
    if not salt and 0 <= day < len(deals.DAILY):
        return attempt(date, fmt, salt, int(deals.DAILY[day], 36)) if day < deals.NEW else pooled(deals.DAILY[day], date)
    boards = [b for n in range(ATTEMPTS) if in_main(b := attempt(date, fmt, salt, n))]
    return next((b for b in boards if engine.winnable(b)), boards[0])


def random_number() -> int:
    """A number for random_board() that gives a main phase board."""
    return next(n for n in iter(lambda: random.randrange(10 ** 9), None) if in_main(random_board(n)))


def random_board(n: int) -> dict:
    """Random puzzle number n, good or not: whoever deals it looks for a pile that scores LEAST first."""
    return {**generate("random", "Timeless", n), "title": "Random puzzle", "random": True}


def generate(date: str, fmt: str, salt: int | str = 0, tight: bool = False) -> dict:
    """Build the board for `date` (YYYY-MM-DD). Same date and format, same board.
    A different `salt` gives a different board for the same day (the sandbox's reroll).
    tight: little mana, and a hand that might still win this turn."""
    rng = random.Random(f"doomsday:{fmt}:{date}" + (f":{salt}" if salt else ""))
    timing, goal = rng.choice(TIMINGS[:2] if tight else TIMINGS)
    postboard = rng.random() < 0.5
    total = rng.choice([2, 2, 3]) if tight else lands_in_play(rng)
    # On the turn Doomsday resolved (or at their end step) some lands paid for it and are still tapped:
    # one if Dark Ritual helped, up to three for BBB.
    paid = rng.randint(1, min(3, total)) if any(w in timing.lower() for w in ("main phase", "end step")) else 0
    if tight:  # one land left, or two if you've got nothing else coming
        paid = total - rng.choice([1, 1, 2] if total == 3 else [0, 1, 1])
    untapped = total - paid
    lands = _pick_lands(rng, fmt, untapped)
    untapped = len(lands)
    pool = HAND_EXTRAS[fmt] + (SIDEBOARD_EXTRAS.get(fmt, []) if postboard else [])
    hand = aim_for_brainstorm(rng.sample(pool, k=rng.randint(0, 2)), f"{fmt}:{date}:{salt}")
    situation = rng.choices(list(SITUATIONS), list(SITUATIONS.values()))[0] if fmt == "Timeless" else ""
    if situation == "odd hand":
        hand = list(dict.fromkeys(hand[:1] + rng.sample(ODD_CARDS + (ODD_SIDE_CARDS if postboard else []), k=rng.randint(1, 2))))
    if tight:
        hand = tight_hand(rng, postboard)
    battlefield = list(lands) if lands else ["No untapped lands."]
    if situation == "mox":
        battlefield = lands + [f"Chrome Mox (imprinting {rng.choice(['Brainstorm', 'Dark Ritual'])})"]
    if BATTLEFIELD_EXTRAS[fmt] and rng.random() < 0.35:
        battlefield.append(rng.choice(BATTLEFIELD_EXTRAS[fmt]))
    life = rng.randint(1, 3) if situation == "low life" else rng.randint(4, 10)  # already halved by Doomsday
    mana = f"{untapped} untapped land{'s' if untapped != 1 else ''}" if untapped else "No untapped lands"
    if fmt == "Timeless":  # opponents come from the metagame snapshot
        opp = meta_opponent(rng, postboard, situation)
        opponent = opp["text"] + (" " + " ".join(f"({n})" for n in opp["notes"]) if opp["notes"] else "")
        extra = {"opponent_deck": opp["deck"], "opponent_tier": opp["tier"], "opponent_detail": opp["detail"]}
    else:
        opponent = rng.choice(OPPONENTS["any"] + OPPONENTS.get(fmt, []))
        extra = {}
    return {
        "title": f"Doomsday puzzle for {date}",
        "format": fmt,
        "timing": timing,
        "life": life,
        "mana": mana,
        "hand": hand or ["No other cards in hand."],
        "battlefield": battlefield,
        "opponent": opponent,
        "twist": "",  # only older boards have one
        "goal": goal,
        "postboard": postboard,
        "game": POST_BOARD if postboard else PRE_BOARD,
        **(starting_state(timing, fmt, list(lands), rng, paid) if fmt == "Timeless" else {}),
        **extra,
    }


BLACK_LANDS = {"Timeless": {"Watery Grave": 4, "Darkslick Shores": 4, "Undercity Sewers": 1, "Swamp": 1}}


def starting_state(timing: str, fmt: str, untapped: list[str], rng: random.Random, paid: int | None = None) -> dict:
    """The rest of your starting position, worked out from the timing: which turn it is, the lands
    that paid for Doomsday (still tapped on the turn it resolved), your graveyard and storm count.
    `paid` is how many lands are tapped; left out, it's picked so the total follows LANDS_IN_PLAY."""
    t = timing.lower()
    same_turn = "main phase" in t
    tapped = []
    if fmt in BLACK_LANDS and ("main phase" in t or "end step" in t):
        left = dict(BLACK_LANDS[fmt])
        for land in untapped:
            if land in left:
                left[land] -= 1
        pool = [land for land, n in left.items() for _ in range(max(0, n))]
        if paid is None:
            paid = min(3, max(1, lands_in_play(rng) - len(untapped)))
        tapped = sorted(rng.sample(pool, k=min(paid, len(pool))))
    if same_turn:
        turn = "Doomsday resolved this turn."
    elif "end step" in t:
        turn = "Doomsday resolved on your last turn, and it's now your opponent's end step."
    else:
        turn = "Doomsday resolved on your last turn."
    return {
        "turn": turn,
        "tapped": tapped,          # lands you control that are tapped (they paid for Doomsday)
        "graveyard": ["Doomsday"],  # Doomsday exiled the rest, then went to the graveyard itself
        "exile": "Everything else from your library and graveyard (Doomsday exiled it).",
        "storm": (1 + (len(tapped) < 3)) if same_turn else 0,  # Doomsday, plus Dark Ritual if it helped pay
    }


def is_valid(puzzle: object) -> bool:
    """Check a puzzle (from Claude or the database) has the shape the bot expects."""
    if not isinstance(puzzle, dict):
        return False
    if any(k not in puzzle for k in PUZZLE_KEYS):
        return False
    if not isinstance(puzzle["hand"], list) or not isinstance(puzzle["battlefield"], list):
        return False
    if not isinstance(puzzle["life"], int) or puzzle["life"] < 1:
        return False
    return all(isinstance(puzzle[k], str) for k in ("title", "format", "timing", "mana", "opponent", "twist", "goal"))


RULES_REMINDER = (
    "You just resolved Doomsday: your library is exactly the 5 cards you choose, in the order you choose, "
    "and your graveyard was exiled. Life shown is after paying half."
)


def describe(puzzle: dict) -> str:
    """Plain-text version of a puzzle, for prompts and logs."""
    lines = [
        f"Format: {puzzle['format']}",
        f"Timing: {puzzle['timing']}",
        f"Goal: {puzzle['goal']}",
        f"Life: {puzzle['life']}",
        f"Mana: {puzzle['mana']}",
        f"Your battlefield: {', '.join(puzzle['battlefield'])}",
        f"Cards in hand: {', '.join(puzzle['hand'])}",
        f"Opponent: {puzzle['opponent']}",
    ]
    if puzzle.get("game"):
        lines.insert(1, f"Game: {puzzle['game']}")
    if puzzle.get("turn"):
        lines.insert(2, f"Turn: {puzzle['turn']}")
        lines.append(f"Your tapped lands: {', '.join(puzzle.get('tapped') or []) or 'none'}")
        lines.append(f"Your graveyard: {', '.join(puzzle.get('graveyard') or []) or 'empty'}")
        lines.append(f"Storm count so far this turn: {puzzle.get('storm', 0)}")
    if puzzle.get("twist"):
        lines.append(f"Twist: {puzzle['twist']}")
    lines.append(RULES_REMINDER)
    return "\n".join(lines)


def board_sections(puzzle: dict) -> list[tuple[str, str]]:
    """The board as labelled sections, opponent first, then you. Discord's daily post shows these as
    embed fields; the terminal sim prints them. Text only: no pictures are generated."""
    out: list[tuple[str, str]] = []
    real = lambda cards: [c for c in (cards or []) if not c.startswith("No ")]
    if puzzle.get("game"):
        out.append(("Game", "Post-board: sideboards are in" if puzzle.get("postboard") else "Game 1: main decks only"))
    od = puzzle.get("opponent_detail")
    if od:
        name = puzzle.get("opponent_deck") or "Opponent"
        tier = f" ({puzzle['opponent_tier']} tier)" if puzzle.get("opponent_tier") else ""
        out.append((f"Opponent: {name}{tier}", f"{od.get('life', '?')} life · {od.get('lands', 0)} lands, {od.get('untapped', 0)} untapped"
                    + (f" · {count_cards(od['hand'])} in hand" if od.get("hand") is not None else "")))
        out.append(("Their battlefield", "\n".join(od.get("in_play") or []) or "No relevant permanents"))
        if od.get("holding"):
            out.append(("Known in their hand", od["holding"]))
        if engine.threats_text(puzzle):
            out.append(("What they might have", engine.threats_text(puzzle)))
        if od.get("notes"):
            out.append(("What their cards do", "\n".join(dict.fromkeys(od["notes"]))))
    else:
        out.append(("Opponent", puzzle.get("opponent", "")))
    you = [f"{puzzle['life']} life", puzzle.get("mana", "")]
    if puzzle.get("turn"):
        you.append(puzzle["turn"])
        you.append(f"Storm so far: {puzzle.get('storm', 0)}")
    out.append(("You", " · ".join(x for x in you if x)))
    out.append(("Your untapped lands", "\n".join(real(puzzle.get("battlefield"))) or "None"))
    if puzzle.get("tapped") is not None:
        out.append(("Your tapped lands", "\n".join(puzzle.get("tapped") or []) or "None"))
    out.append(("Your hand", "\n".join(real(puzzle.get("hand"))) or "Empty"))
    if puzzle.get("graveyard") is not None:
        out.append(("Your graveyard", "\n".join(puzzle.get("graveyard") or []) or "Empty"))
    if puzzle.get("exile"):
        out.append(("Exile", puzzle["exile"]))
    return out
