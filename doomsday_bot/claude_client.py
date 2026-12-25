"""Optional Claude features: writing the daily board and an advisory pile walkthrough.

Everything here is best-effort. If the API key is missing, the call fails, or
the answer doesn't look right, the bot falls back to the built-in generator
(for boards) or tells the user the check couldn't run (for walkthroughs).
Claude's walkthrough is never the verdict: the rules check decides, and moderators rule on appeals.
"""

from __future__ import annotations

import json
import logging
import random

import anthropic

from . import engine, puzzles

log = logging.getLogger(__name__)

FALLBACK_BETA = "server-side-fallback-2026-07-01"

PUZZLE_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "format": {"type": "string"},
        "timing": {"type": "string"},
        "life": {"type": "integer"},
        "mana": {"type": "string"},
        "hand": {"type": "array", "items": {"type": "string"}},
        "battlefield": {"type": "array", "items": {"type": "string"}},
        "opponent": {"type": "string"},
        "twist": {"type": "string"},
        "goal": {"type": "string"},
    },
    "required": list(puzzles.PUZZLE_KEYS),
    "additionalProperties": False,
}

def puzzle_schema(fmt: str, postboard: bool = True) -> dict:
    """For Timeless, Claude picks only cards and wording the rules engine knows, so every board can be checked."""
    if fmt != "Timeless":
        return PUZZLE_SCHEMA
    props = dict(PUZZLE_SCHEMA["properties"])
    props["timing"] = {"type": "string", "enum": [t for t, _ in puzzles.TIMINGS]}
    pool = puzzles.HAND_EXTRAS[fmt] + (puzzles.SIDEBOARD_EXTRAS.get(fmt, []) if postboard else [])
    props["hand"] = {"type": "array", "items": {"type": "string", "enum": pool + ["No other cards in hand."]}}
    lands = puzzles.LANDS[fmt] + puzzles.INTENTIONAL_FETCHES.get(fmt, [])
    props["battlefield"] = {"type": "array", "items": {"type": "string", "enum": lands + ["No untapped lands."]}}
    props["twist"] = {"type": "string", "enum": puzzles.TWISTS}
    return {**PUZZLE_SCHEMA, "properties": props}


CHECK_SCHEMA = {
    "type": "object",
    "properties": {
        "steps": {"type": "array", "items": {"type": "string"}},
        "verdict": {"type": "string", "enum": ["likely works", "likely fails", "unsure"]},
        "concerns": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["steps", "verdict", "concerns"],
    "additionalProperties": False,
}

PUZZLE_SYSTEM = (
    "You write daily Magic: The Gathering Doomsday puzzles for a small Discord community of "
    "competitive players. Each puzzle is a board state right after Doomsday resolves. Players "
    "must find a 5-card pile (top to bottom) that wins under the stated conditions. "
    "Use only real cards legal in the named format. Keep the board solvable but not trivial: "
    "limited mana, a realistic piece of opposing interaction, and sometimes a twist. "
    "Life is the total after Doomsday's life loss. Keep every field short: one sentence or a short list."
)

# Shared by every Timeless board request, so it lives in the cached system prompt.
TIMELESS_RULES = (
    "Format: Timeless. Keep the opponent from the starting board: it comes from the current Timeless "
    "metagame snapshot. The player is on the Dimir Doomsday list, so the hand and lands come from that deck. "
    "Choose the timing, life, untapped lands, hand and twist so that a winning pile exists but takes some "
    "thought. Use no more lands than the mana text says. It's a fast combo deck in a format full of Strip "
    "Mine, so keep lands in play low: most boards have 2 or 3 in total (untapped plus tapped), some 4, and "
    "5 or more only rarely. Brainstorm in hand is the spot this deck plays towards and makes the most "
    "interesting puzzles, so it should come up much more often than chance: whenever the starting board has "
    "Brainstorm in hand, keep it there and build the puzzle around it. Fetchlands are cracked before Doomsday: leave one uncracked on the battlefield "
    "only if cracking it is part of the intended answer (one in hand is fine). Set format to \"Timeless\" "
    "and title to a short catchy name.\n\n" + puzzles.RULES_REMINDER
)

CHECK_SYSTEM = (
    "You are an experienced Magic: The Gathering judge and Doomsday player. Walk through a "
    "submitted Doomsday pile one step at a time against the given board. Track mana, life, "
    "cards in library, cards in hand and the stack at each step, and apply the comprehensive "
    "rules carefully (Thassa's Oracle checks devotion against library size on resolution, "
    "Doomsday exiles the graveyard, and so on). If the line depends on an assumption, say so. "
    "You may be wrong, and the community has the final say, so put any rule you're unsure "
    "of in concerns. Keep each step to one or two sentences."
)


def _supports_fallbacks(model: str) -> bool:
    return model.startswith(("claude-opus-5", "claude-sonnet-5", "claude-fable"))


class ClaudeHelper:
    def __init__(self, api_key: str, model: str, effort: str):
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.model = model
        self.effort = effort

    async def _json_call(self, system: str | list, prompt: str, schema: dict, effort: str, max_tokens: int) -> dict | None:
        kwargs: dict = {
            "model": self.model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": prompt}],
            "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": schema}},
        }
        if _supports_fallbacks(self.model):
            kwargs["betas"] = [FALLBACK_BETA]
            kwargs["fallbacks"] = "default"
        try:
            response = await self.client.beta.messages.create(**kwargs)
        except anthropic.AuthenticationError:
            log.error("Anthropic API key was rejected; check ANTHROPIC_API_KEY")
            return None
        except anthropic.RateLimitError:
            log.warning("Anthropic rate limit hit after retries")
            return None
        except anthropic.APIStatusError as e:
            log.warning("Anthropic API error %s: %s", e.status_code, e.message)
            return None
        except anthropic.APIConnectionError:
            log.warning("Could not reach the Anthropic API")
            return None

        if response.stop_reason != "end_turn":
            log.warning("Claude stopped with %s; ignoring the answer", response.stop_reason)
            return None
        text = "".join(b.text for b in response.content if getattr(b, "type", None) == "text")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            log.warning("Claude's answer wasn't valid JSON")
            return None

    # --- writing boards ----------------------------------------------------
    def puzzle_request(self, key: str, fmt: str) -> tuple[dict, dict]:
        """The request that asks Claude for one board, and the built-in starting board it's based on.
        `key` seeds the starting board (a date, or a batch slot like 'batch-2027-01-04-3')."""
        example = puzzles.generate(key, fmt)
        prompt = (
            f"Here is a randomly generated board you may use as a starting point, or replace entirely:\n"
            f"{json.dumps(example, indent=2)}\n"
            f"Keep the starting board's game: {example.get('game', '')}"
        )
        params = {
            "model": self.model,
            "max_tokens": 4000,
            # The instructions are the same for every board, so they sit in a cached system block.
            "system": [{"type": "text", "text": PUZZLE_SYSTEM + ("\n\n" + TIMELESS_RULES if fmt == "Timeless" else ""),
                        "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": prompt}],
            "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": puzzle_schema(fmt, example.get("postboard", True))}},
        }
        return params, example

    def finish_puzzle(self, result: dict | None, example: dict, key: str, fmt: str) -> dict | None:
        """Turn Claude's answer into a full board, or None if it doesn't fit what the bot can use."""
        if result is None or not puzzles.is_valid(result):
            return None
        result["format"] = fmt
        if fmt != "Timeless":
            return result
        for k in ("opponent", "opponent_deck", "opponent_tier", "opponent_detail", "postboard", "game"):
            if k in example:
                result[k] = example[k]
        result["goal"] = dict(puzzles.TIMINGS).get(result["timing"], result["goal"])
        untapped_lands = [c for c in result["battlefield"] if not c.startswith("No ")]
        result.update(puzzles.starting_state(result["timing"], fmt, untapped_lands, random.Random(f"state:{key}")))
        result["mana"] = f"{len(untapped_lands)} untapped land{'s' if len(untapped_lands) != 1 else ''}" if untapped_lands else "No untapped lands"
        result["twist"] = puzzles.fit_twist(result.get("twist", ""), result.get("hand", []))
        # Claude picks cards one at a time, so it can ask for more copies than the deck has
        cards = [c.split(" (")[0] for zone in ("hand", "battlefield", "tapped") for c in result.get(zone) or [] if not c.startswith("No ")]
        deck = engine.deck_counts(bool(result.get("postboard")))
        if any(cards.count(c) > deck.get(c, 0) for c in cards):
            log.warning("Claude's board uses more copies of a card than the deck has; skipping it")
            return None
        built, reason, _ = engine.setup(result, [])
        if built is None:
            log.warning("Claude's board can't be checked (%s); skipping it", reason)
            return None
        return result

    async def generate_puzzle(self, date: str, fmt: str) -> dict | None:
        """One board right away (used only when there's no queue to draw from)."""
        params, example = self.puzzle_request(date, fmt)
        result = await self._json_call(params["system"], params["messages"][0]["content"],
                                       params["output_config"]["format"]["schema"], effort="low", max_tokens=4000)
        return self.finish_puzzle(result, example, date, fmt)

    async def start_puzzle_batch(self, keys: list[str], fmt: str) -> tuple[str, dict[str, dict]] | None:
        """Ask for several boards in one Message Batch (half price). Returns the batch id and the
        starting board for each request, or None if the batch couldn't be created."""
        requests, examples = [], {}
        for key in keys:
            params, example = self.puzzle_request(key, fmt)
            requests.append({"custom_id": key, "params": params})
            examples[key] = example
        try:
            batch = await self.client.messages.batches.create(requests=requests)
        except anthropic.APIError as e:
            log.warning("Couldn't start a puzzle batch: %s", e)
            return None
        return batch.id, examples

    async def batch_results(self, batch_id: str) -> dict[str, dict | None] | None:
        """Claude's answers from a finished batch, by request key (None for a failed request),
        or None while the batch is still running or can't be read."""
        try:
            batch = await self.client.messages.batches.retrieve(batch_id)
            if batch.processing_status != "ended":
                return None
            out: dict[str, dict | None] = {}
            async for item in await self.client.messages.batches.results(batch_id):
                answer = None
                if item.result.type == "succeeded" and item.result.message.stop_reason == "end_turn":
                    text = "".join(b.text for b in item.result.message.content if getattr(b, "type", None) == "text")
                    try:
                        answer = json.loads(text)
                    except json.JSONDecodeError:
                        answer = None
                out[item.custom_id] = answer
            return out
        except anthropic.APIError as e:
            log.warning("Couldn't read puzzle batch %s: %s", batch_id, e)
            return None

    async def check_pile(self, puzzle: dict, pile: list[str], line: str) -> dict | None:
        numbered = "\n".join(f"{i}. {card}" for i, card in enumerate(pile, start=1))
        prompt = (
            f"Board:\n{puzzles.describe(puzzle)}\n\n"
            f"Submitted pile, top of library first:\n{numbered}\n\n"
            f"The player's explanation of the line:\n{line or '(none given)'}\n\n"
            "Walk through the line step by step and give your verdict."
        )
        result = await self._json_call(CHECK_SYSTEM, prompt, CHECK_SCHEMA, effort=self.effort, max_tokens=16000)
        if not isinstance(result, dict) or not isinstance(result.get("steps"), list):
            return None
        return result
