"""Daily board states for Doomsday pile puzzles.

The built-in generator needs no API key. It picks from the card pools below
with a random seed taken from the date, so every server running the bot gets
the same board on the same day. Edit the pools freely: they're plain lists.
"""

from __future__ import annotations

import random

# Keys every puzzle has. Claude-made puzzles are checked against this too.
PUZZLE_KEYS = ("title", "format", "timing", "life", "mana", "hand", "battlefield", "opponent", "twist", "goal")

LANDS = {
    "Legacy": ["Underground Sea", "Volcanic Island", "Badlands", "Island", "Swamp", "Polluted Delta (uncracked)", "Ancient Tomb"],
    "Vintage": ["Underground Sea", "Volcanic Island", "Island", "Swamp", "Polluted Delta (uncracked)", "Library of Alexandria", "Ancient Tomb"],
    "Timeless": ["Underground Sea", "Volcanic Island", "Watery Grave", "Island", "Swamp", "Polluted Delta (uncracked)", "Ancient Tomb"],
}

# Extra cards that might be in hand after Doomsday resolves.
HAND_EXTRAS = {
    "Legacy": ["Brainstorm", "Ponder", "Dark Ritual", "Lion's Eye Diamond", "Lotus Petal", "Force of Will",
               "Daze", "Cabal Ritual", "Gitaxian Probe", "Street Wraith", "Thassa's Oracle", "Duress"],
    "Vintage": ["Brainstorm", "Ponder", "Dark Ritual", "Lion's Eye Diamond", "Black Lotus", "Force of Will",
                "Ancestral Recall", "Mox Jet", "Mox Sapphire", "Thassa's Oracle", "Mental Misstep", "Gitaxian Probe"],
    "Timeless": ["Brainstorm", "Consider", "Opt", "Dark Ritual", "Force of Will", "Thassa's Oracle",
                 "Spell Pierce", "Fatal Push", "Strategic Planning", "Duress"],
}

BATTLEFIELD_EXTRAS = {
    "Legacy": ["Lotus Petal", "Lion's Eye Diamond", "Mox Diamond", "Chrome Mox (imprinting a blue card)"],
    "Vintage": ["Mox Jet", "Mox Sapphire", "Sol Ring", "Mana Crypt", "Lion's Eye Diamond"],
    "Timeless": [],  # add Arena-legal mana rocks here if you want them
}

TIMINGS = [
    ("Your first main phase. You have already played a land this turn.", "Win this turn."),
    ("Your first main phase. Your land drop for the turn is still available.", "Win this turn."),
    ("Your opponent's end step. You'll untap, draw a card and play a land if you have one.", "Win on your next turn."),
    ("Your upkeep, before your draw step.", "Win this turn."),
]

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

TWISTS = [
    "",
    "",
    "Your pile may not contain Thassa's Oracle. Find another way to win.",
    "Your pile may not contain a land.",
    "You may cast at most two spells after Doomsday resolves.",
    "Your pile must win even if your opponent removes one card from your graveyard at instant speed.",
    "Your pile must not use any card that's already in your hand.",
    "Your pile can't include any card costing more than 2 mana.",
]


def _pick_lands(rng: random.Random, fmt: str, count: int) -> list[str]:
    pool = LANDS[fmt]
    lands = rng.sample(pool, k=min(count, len(pool)))
    return lands


def generate(date: str, fmt: str) -> dict:
    """Build the board for `date` (YYYY-MM-DD). Same date and format, same board."""
    rng = random.Random(f"doomsday:{fmt}:{date}")
    timing, goal = rng.choice(TIMINGS)
    untapped = rng.randint(0, 4)
    lands = _pick_lands(rng, fmt, untapped)
    hand = rng.sample(HAND_EXTRAS[fmt], k=rng.randint(0, 2))
    battlefield = list(lands) if lands else ["No untapped lands."]
    if BATTLEFIELD_EXTRAS[fmt] and rng.random() < 0.35:
        battlefield.append(rng.choice(BATTLEFIELD_EXTRAS[fmt]))
    opponents = OPPONENTS["any"] + OPPONENTS.get(fmt, [])
    life = rng.randint(4, 10)  # already halved by Doomsday
    mana = f"{untapped} untapped land{'s' if untapped != 1 else ''}" if untapped else "No untapped lands"
    return {
        "title": f"Doomsday puzzle for {date}",
        "format": fmt,
        "timing": timing,
        "life": life,
        "mana": mana,
        "hand": hand or ["No other cards in hand."],
        "battlefield": battlefield,
        "opponent": rng.choice(opponents),
        "twist": rng.choice(TWISTS),
        "goal": goal,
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
    if puzzle.get("twist"):
        lines.append(f"Twist: {puzzle['twist']}")
    lines.append(RULES_REMINDER)
    return "\n".join(lines)
