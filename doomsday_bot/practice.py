"""Hand-made test puzzles, each aimed at a different part of the rules check.

They're for testers and admins: pick one on the website, load it in the terminal sim with
`practice N`, or try a pile against it in Discord with /dd practice. They never come up as a
daily board. Each one lists a pile that solves it and one that doesn't, and the tests check both.
"""

from __future__ import annotations

import copy

from . import clock, puzzles

MAIN = "Your first main phase. You have already played a land this turn."
MAIN_DROP = "Your first main phase. Your land drop for the turn is still available."
UPKEEP = "Your upkeep, before your draw step."
END = "Your opponent's end step. You'll untap, draw a card and play a land if you have one."


def _board(n: int, name: str, tests: str, *, timing: str, life: int, lands: list[str], hand: list[str],
           opp_deck: str, opp_tier: str, opp: dict, postboard: bool = False, twist: str = "",
           tapped: list[str] | None = None) -> dict:
    same_turn = timing in (MAIN, MAIN_DROP)
    detail = {"life": 20, "lands": 3, "untapped": 0, "in_play": [], "holding": None, "notes": [], **opp}
    detail.setdefault("hand", max(2 if detail["holding"] else 0, round(clock.average_hand(opp_deck, detail["lands"], postboard))))
    held = f" Holding: {detail['holding']}." if detail["holding"] else " You haven't seen their hand."
    in_play = f" In play: {', '.join(detail['in_play'])}." if detail["in_play"] else ""
    return {
        "title": f"Test puzzle {n}: {name}",
        "practice": n,
        "tests": tests,
        "format": "Timeless",
        "timing": timing,
        "goal": dict(puzzles.TIMINGS).get(timing, puzzles.GOAL),
        "life": life,
        "mana": f"{len(lands)} untapped land{'s' if len(lands) != 1 else ''}" if lands else "No untapped lands",
        "hand": hand or ["No other cards in hand."],
        "battlefield": lands or ["No untapped lands."],
        "tapped": tapped if tapped is not None else (["Swamp"] if same_turn else []),
        "graveyard": ["Doomsday"],
        "exile": "Everything else from your library and graveyard (Doomsday exiled it).",
        "storm": 2 if same_turn else 0,  # Dark Ritual and Doomsday
        "turn": "Doomsday resolved this turn." if same_turn else (
            "Doomsday resolved on your last turn." if timing == UPKEEP else "You cast Doomsday on their turn."),
        "opponent": f"{opp_deck} ({opp_tier} tier): {detail['life']} life, {detail['lands']} lands "
                    f"({detail['untapped']} untapped), {puzzles.count_cards(detail['hand'])} in hand.{in_play}{held}",
        "opponent_deck": opp_deck,
        "opponent_tier": opp_tier,
        "opponent_detail": detail,
        "twist": twist,
        "postboard": postboard,
        "game": puzzles.POST_BOARD if postboard else puzzles.PRE_BOARD,
    }


O, N = "Thassa's Oracle", "Narcomoeba"

# (board, the best pile we know, a pile that fails or scores less)
PUZZLES: list[tuple[dict, list[str], list[str]]] = []


def _add(board: dict, good: list[str], bad: list[str]) -> None:
    PUZZLES.append((board, good, bad))


_add(_board(1, "A clean board", "No interaction at all: the check has to find the highest-scoring line.",
            timing=MAIN, life=7, lands=["Watery Grave", "Watery Grave", "Swamp"], hand=["Thought Scour"],
            opp_deck="Mono-White Stompy", opp_tier="C", opp={"life": 14}),
     ["Daze", "Daze", "Consider", O, "Unearth"],
     ["Brainstorm", "Consider", "Ponder", "Daze", "Dark Ritual"])
_add(_board(2, "Perfect pile", "Draws, Thought Scour and Unearth working together to leave the library empty.",
            timing=UPKEEP, life=8, lands=["Watery Grave", "Watery Grave", "Swamp"], hand=[],
            opp_deck="Golgari Lands", opp_tier="D", opp={"life": 12}),
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"],
     [O, "Brainstorm", "Consider", "Ponder", "Daze"])
_add(_board(3, "Through a Force of Will", "Their free counterspell: fight it with your own Force of Will, or bring an Oracle they can't counter.",
            timing=UPKEEP, life=8, lands=["Watery Grave", "Watery Grave", "Undercity Sewers"], hand=["Force of Will"],
            opp_deck="Sneak and Show", opp_tier="B", opp={"life": 18, "lands": 2, "untapped": 0, "holding": "Force of Will",
                                                       "notes": ["Force of Will: free counterspell"]}),
     ["Unearth", O, "Cavern of Souls", "Brainstorm", "Thought Scour"],
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"])
_add(_board(4, "Stifle on the Oracle", "Stifle is only tried on Thassa's Oracle's trigger, so a second Oracle wins through it.",
            timing=UPKEEP, life=8, lands=["Watery Grave", "Watery Grave", "Watery Grave", "Watery Grave"], hand=[],
            opp_deck="Azorius Blink", opp_tier="C", opp={"life": 16, "lands": 3, "untapped": 1, "holding": "Stifle",
                                                      "notes": ["Stifle: counters an activated or triggered ability, such as Thassa's Oracle's"]}),
     ["Thought Scour", O, N, "Unearth", O],
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"])
_add(_board(5, "Chalice on 1", "Chalice of the Void counters every one-mana spell, so the pile has to win without them.",
            timing=UPKEEP, life=8, lands=["Watery Grave", "Watery Grave", "Swamp"], hand=[],
            opp_deck="Mono-White Stompy", opp_tier="C", opp={"life": 15, "in_play": ["Chalice of the Void (on 1)"],
                                                          "notes": ["Chalice of the Void (on 1): counters spells with mana value equal to its counters"]}),
     ["Unearth", "Polluted Delta", O, "Flooded Strand", "Undercity Sewers"],
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"])
_add(_board(6, "Leyline of the Void", "Graveyard plans are off: milled and cast cards are exiled instead.",
            timing=UPKEEP, life=8, lands=["Watery Grave", "Watery Grave", "Undercity Sewers"], hand=[],
            opp_deck="Temur Eldrazi", opp_tier="B", opp={"life": 17, "in_play": ["Leyline of the Void"],
                                                      "notes": ["Leyline of the Void: cards going to your graveyard are exiled instead"]}),
     ["Thought Scour", "Polluted Delta", "Unearth", O, "Brainstorm"],
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"])
_add(_board(7, "Post-board Veil", "A post-board game: Veil of Summer is allowed, and stops their counterspell.",
            timing=UPKEEP, life=8, lands=["Watery Grave", "Watery Grave", "Breeding Pool"], hand=["Veil of Summer"], postboard=True,
            opp_deck="Sneak and Show", opp_tier="B", opp={"life": 18, "lands": 2, "untapped": 2, "holding": "Force of Will",
                                                       "notes": ["Force of Will: free counterspell"]}),
     ["Thought Scour", O, N, "Unearth", "Cavern of Souls"],
     [O, "Brainstorm", "Consider", "Ponder", "Daze"])
_add(_board(8, "Crack the fetch", "The fetchland is your only blue source, and fetching from the library thins it.",
            timing=MAIN_DROP, life=9, lands=["Swamp"], hand=["Thassa's Oracle", "Polluted Delta"],
            opp_deck="Mono-Red Stompy", opp_tier="B", opp={"life": 16}),
     ["Unearth", "Cavern of Souls", "Watery Grave", "Breeding Pool", "Thought Scour"],
     ["Force of Will", "Force of Will", "Force of Will", "Force of Will", "Daze"])
_add(_board(9, "Next turn only", "Everything is tapped, so the win has to come on your next turn.",
            timing=END, life=6, lands=[], hand=[], tapped=["Watery Grave", "Swamp", "Darkslick Shores"],
            opp_deck="Golgari Midrange", opp_tier="C", opp={"life": 13}),
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"],
     ["Dark Ritual", "Mystical Tutor", "Watery Grave", "Undercity Sewers", O])
_add(_board(10, "Narcomoeba from the library", "Narcomoeba put into the graveyard from the library enters play and adds to devotion.",
            timing=UPKEEP, life=7, lands=["Watery Grave", "Watery Grave", "Swamp"], hand=["Thought Scour"],
            opp_deck="Mardu Energy", opp_tier="A", opp={"life": 11}),
     ["Brainstorm", O, "Consider", "Unearth", "Polluted Delta"],
     [N, O, "Brainstorm", "Consider", "Ponder"])

_add(_board(11, "Strip Mine", "Strip Mine can destroy one of your lands before you untap, so the pile can't need every land.",
            timing=UPKEEP, life=8, lands=["Watery Grave", "Watery Grave", "Swamp"], hand=[],
            opp_deck="Dimir Reanimator", opp_tier="A", opp={"life": 14, "lands": 3, "in_play": ["Strip Mine"],
                                                         "notes": ["Strip Mine: can destroy one of your lands"]}),
     ["Thought Scour", O, "Watery Grave", "Unearth", "Cavern of Souls"],
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"])
_add(_board(12, "Ragavan", "Ragavan attacks before your next draw and exiles the top card of your library, so stack a pile that wins without it.",
            timing=MAIN, life=7, lands=["Watery Grave"], tapped=["Watery Grave", "Swamp"], hand=[],
            opp_deck="Mardu Energy", opp_tier="A", opp={"life": 11, "lands": 2, "in_play": ["Ragavan, Nimble Pilferer"],
                                                     "notes": ["Ragavan, Nimble Pilferer: exiles the top card of your library when it hits you"]}),
     ["Brainstorm", "Thought Scour", "Cavern of Souls", O, "Unearth"],
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"])

# 13 and 14 are the same spot with a different cantrip in hand. Both can win this turn with nothing left in
# the library. Brainstorm can put back a card from hand, so some piles only work with it.
_add(_board(13, "Brainstorm in hand", "Win this turn: Brainstorm draws three and sets up the top two, and a fetchland thins the library.",
            timing=MAIN_DROP, life=8, lands=["Watery Grave", "Watery Grave"], hand=["Brainstorm", "Polluted Delta"],
            opp_deck="Izzet Affinity", opp_tier="D", opp={"life": 15}),
     ["Unearth", "Thought Scour", O, "Polluted Delta", "Watery Grave"],
     ["Brainstorm", O, "Polluted Delta", "Thought Scour", "Unearth"])
_add(_board(14, "Ponder in hand", "Win this turn: the same spot as puzzle 13, but Ponder only orders the top three and draws one.",
            timing=MAIN_DROP, life=8, lands=["Watery Grave", "Watery Grave"], hand=["Ponder", "Polluted Delta"],
            opp_deck="Izzet Affinity", opp_tier="D", opp={"life": 15}),
     ["Thought Scour", O, "Watery Grave", "Unearth", "Watery Grave"],
     ["Unearth", "Thought Scour", O, "Polluted Delta", "Watery Grave"])


def get(n: int) -> tuple[dict, list[str], list[str]]:
    """Test puzzle n (1 to len(PUZZLES)): a fresh copy of its board, a pile that solves it and one that doesn't."""
    if not 1 <= n <= len(PUZZLES):
        raise ValueError(f"Test puzzles go from 1 to {len(PUZZLES)}.")
    board, good, bad = PUZZLES[n - 1]
    return copy.deepcopy(board), list(good), list(bad)


def listing() -> list[dict]:
    """Number, name and what each test puzzle checks, for the site's picker and /dd practice."""
    return [{"n": b["practice"], "name": b["title"].split(": ", 1)[1], "tests": b["tests"]} for b, _, _ in PUZZLES]
