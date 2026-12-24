"""Claude helper with a fake API client: no network, no key needed."""

import asyncio
import json
from types import SimpleNamespace

from doomsday_bot import puzzles
from doomsday_bot.claude_client import ClaudeHelper


class FakeMessages:
    def __init__(self, text, stop_reason="end_turn"):
        self.text, self.stop_reason, self.calls = text, stop_reason, []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(stop_reason=self.stop_reason, content=[SimpleNamespace(type="text", text=self.text)])


def helper(text, stop_reason="end_turn", model="claude-opus-5-6"):
    h = ClaudeHelper("test-key", model, "medium")
    fake = FakeMessages(text, stop_reason)
    h.client = SimpleNamespace(beta=SimpleNamespace(messages=fake))
    return h, fake


def test_generate_puzzle_ok_and_sends_fallbacks():
    board = puzzles.generate("2026-12-24", "Legacy")
    board["title"] = "Tight Squeeze"
    h, fake = helper(json.dumps(board))
    result = asyncio.run(h.generate_puzzle("2026-12-24", "Legacy"))
    assert result["title"] == "Tight Squeeze"
    sent = fake.calls[0]
    assert sent["fallbacks"] == "default" and sent["output_config"]["effort"] == "low"


def test_no_fallbacks_for_haiku():
    h, fake = helper(json.dumps(puzzles.generate("2026-12-24", "Legacy")), model="claude-haiku-5-5")
    asyncio.run(h.generate_puzzle("2026-12-24", "Legacy"))
    assert "fallbacks" not in fake.calls[0]


def test_bad_answers_return_none():
    h, _ = helper("not json")
    assert asyncio.run(h.generate_puzzle("2026-12-24", "Legacy")) is None
    h, _ = helper(json.dumps({"title": "x"}))
    assert asyncio.run(h.generate_puzzle("2026-12-24", "Legacy")) is None
    h, _ = helper("{}", stop_reason="refusal")
    assert asyncio.run(h.check_pile(puzzles.generate("2026-12-24", "Legacy"), ["a"] * 5, "")) is None


def test_check_pile():
    answer = {"steps": ["Draw Brainstorm", "Cast Oracle"], "verdict": "likely works", "concerns": []}
    h, fake = helper(json.dumps(answer))
    board = puzzles.generate("2026-12-24", "Legacy")
    result = asyncio.run(h.check_pile(board, ["a", "b", "c", "d", "e"], "line"))
    assert result["verdict"] == "likely works"
    assert "1. a" in fake.calls[0]["messages"][0]["content"]
