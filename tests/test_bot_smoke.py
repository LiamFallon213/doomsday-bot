"""Builds the bot without connecting to Discord, to catch wiring mistakes."""

import asyncio

from doomsday_bot.config import Config


def test_bot_builds_and_registers_commands(tmp_path):
    from doomsday_bot.bot import DoomsdayBot, DoomsdayCog, PileButton

    async def run():
        bot = DoomsdayBot(Config(db_path=str(tmp_path / "s.db")))
        cog = DoomsdayCog(bot)
        cog.daily.cancel()
        await bot.add_cog(cog)
        names = {c.name for c in bot.tree.get_commands()}
        assert {"pile", "dd"} <= names
        dd = bot.tree.get_command("dd")
        assert {c.name for c in dd.commands} == {"setup", "post_now", "today", "leaderboard", "points", "rule", "pending", "check", "rules", "card", "practice", "batch", "queue"}
        assert PileButton("yes", 5).item.custom_id == "dd:yes:5"
        pile = bot.tree.get_command("pile")
        params = [p.name for p in pile.parameters]
        assert params == ["card1", "card2", "card3", "card4", "card5", "line"]
        assert all(p.autocomplete for p in pile.parameters[:5]) and not pile.parameters[5].autocomplete
        await bot.close()

    asyncio.run(run())


def test_claude_off_without_key(tmp_path):
    from doomsday_bot.bot import DoomsdayBot

    bot = DoomsdayBot(Config(db_path=str(tmp_path / "s.db")))
    assert bot.claude is None


def test_board_and_verdict_embeds_show_each_section():
    from doomsday_bot import engine, puzzles
    from doomsday_bot.bot import puzzle_embed, rules_fields

    def fields(b):
        return {f.name: f.value for f in puzzle_embed(b, "2027-01-06").fields}

    held = next(b for b in (puzzles.generate(f"2027-01-{d:02d}", "Timeless") for d in range(1, 29))
                if b["opponent_detail"]["holding"] and b["opponent_detail"]["in_play"])
    f = fields(held)
    for name in ("Game", "Their battlefield", "Known in their hand", "You", "Your untapped lands",
                 "Your tapped lands", "Your hand", "Your graveyard", "Opponent's list", "Rules"):
        assert name in f, name
    assert any(k.startswith("Opponent: ") for k in f)
    assert held["opponent_detail"]["in_play"][0] in f["Their battlefield"]
    quiet = next(b for b in (puzzles.generate(f"2027-02-{d:02d}", "Timeless") for d in range(1, 29))
                 if not b["opponent_detail"]["holding"])
    assert "Known in their hand" not in fields(quiet)  # left out when nothing is known
    # A pile's verdict: the check, the points breakdown, then the steps.
    board = {"format": "Timeless", "timing": "Your upkeep, before your draw step.", "life": 8,
             "hand": ["No other cards in hand."], "battlefield": ["Watery Grave", "Watery Grave", "Swamp"], "twist": "",
             "opponent_detail": {"life": 20, "lands": 3, "untapped": 0, "in_play": [], "holding": None, "notes": []}}
    r = engine.check(board, ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth"])
    names = [n for n, _ in rules_fields(r)]
    assert names == ["Rules check", "Points if accepted", "Steps"]
    assert f"= {r['score']['total']}/10" in dict(rules_fields(r))["Points if accepted"]


def test_answers_are_spoiler_tagged_and_better_pile_embed():
    from doomsday_bot import bot, engine, practice, solver
    board, good, bad = practice.get(1)
    sub = {"id": 7, "pile": __import__("json").dumps(bad), "line": "my || line", "status": "pending",
           "decided_by": None, "author_id": 1, "date": "2027-01-01"}
    emb = bot.submission_embed(sub, engine.check(board, bad), [{"user_id": 2, "reason": "it misses || Daze"}])
    answers = [f for f in emb.fields if f.name != "Submitted by"]
    assert answers and all(f.value.startswith("||") and f.value.endswith("||") and len(f.value) <= 1024 for f in answers)
    assert "my | | line" in emb.fields[1].value and "Brainstorm" not in emb.title
    found = solver.better_pile(board, bad, 5)
    b = bot.better_embed(7, found)
    assert all(f.value.startswith("||") for f in b.fields) and "/10" in b.fields[1].value


def test_weekly_batch_queue_keeps_only_winnable_boards(tmp_path, monkeypatch):
    """A fake Claude: the batch returns the built-in starting boards as its answers. The bot keeps the
    ones the solver can win, queues them in its own database, and uses them before built-in boards."""
    import json as _json
    from doomsday_bot import bot as botmod, engine, puzzles
    from doomsday_bot.claude_client import ClaudeHelper

    monkeypatch.setattr(botmod, "PUZZLE_VET_SECONDS", 3.0)

    class FakeClaude(ClaudeHelper):
        def __init__(self):
            self.model, self.effort, self.started = "claude-opus-5-6", "medium", []

        async def start_puzzle_batch(self, keys, fmt):
            self.started.append(keys)
            # the request the bot would send is buildable and carries a cached system prompt
            params, _ = self.puzzle_request(keys[0], fmt)
            assert params["system"][0]["cache_control"] == {"type": "ephemeral"} and "fallbacks" not in params
            return f"msgbatch_{len(self.started)}", {}

        async def batch_results(self, batch_id):
            answers = {}
            for key in self.started[-1]:
                b = puzzles.generate(key, "Timeless")
                answers[key] = {k: b[k] for k in puzzles.PUZZLE_KEYS}
            answers["broken"] = None  # a failed request is skipped
            return answers

    async def go():
        bot = botmod.DoomsdayBot(Config(db_path=str(tmp_path / "q.db"), anthropic_api_key="sk-test", puzzle_batch_size=4))
        bot.claude = FakeClaude()
        first = await bot.tend_queue()                 # queue empty: starts a batch
        assert "Started a batch of 4" in first and bot.db.running_batch()
        second = await bot.tend_queue()                # collects it and vets each board
        first_status = bot.db.conn.execute("SELECT status FROM puzzle_batches WHERE batch_id = 'msgbatch_1'").fetchone()
        assert first_status["status"] == "done"  # (if few boards survived, a top-up batch may already be running)
        rows = bot.db.queued()
        for row in rows:
            board, answer = _json.loads(row["data"]), _json.loads(row["answer"])
            r = engine.check(board, answer["pile"])
            assert r["verdict"] == engine.WORKS and r["score"]["total"] == answer["score"]
        if rows:
            title = _json.loads(rows[0]["data"])["title"]
            assert (await bot.puzzle_for("2027-02-01"))["title"] == title
            assert len(bot.db.queued()) == len(rows) - 1
        assert "waiting" in second or "Started" in second
        await bot.close()

    asyncio.run(go())


def test_queue_empty_uses_built_in_board(tmp_path):
    from doomsday_bot.bot import DoomsdayBot

    async def go():
        bot = DoomsdayBot(Config(db_path=str(tmp_path / "e.db")))
        board = await bot.puzzle_for("2027-02-02")
        assert board["title"] == "Doomsday puzzle for 2027-02-02"
        assert "off" in await bot.tend_queue()
        await bot.close()

    asyncio.run(go())


def test_every_test_puzzle_can_be_opened_from_discord():
    from doomsday_bot import bot, practice
    number = next(p for p in bot.DoomsdayCog.practice_cmd.parameters if p.name == "number")
    assert number.max_value == len(practice.PUZZLES)
