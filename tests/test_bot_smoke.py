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
        assert names == {"pile", "check", "dd"}
        dd = bot.tree.get_command("dd")
        assert {c.name for c in dd.commands} == {"setup", "post_now", "repost", "today", "leaderboard", "points", "rule", "pending", "checks", "rules", "card", "practice", "batch", "queue"}
        assert PileButton("yes", 5).item.custom_id == "dd:yes:5"
        pile = bot.tree.get_command("pile")
        params = [p.name for p in pile.parameters]
        assert params == ["card1", "card2", "card3", "card4", "card5", "line"]
        assert all(p.autocomplete and p.required for p in pile.parameters[:5]) and not pile.parameters[5].autocomplete
        check = bot.tree.get_command("check").parameters
        assert [p.name for p in check] == ["card1", "card2", "card3", "card4", "card5"] and all(p.required and p.autocomplete for p in check)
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
    you, them = (next(v for k, v in f.items() if k.startswith(k0)) for k0 in ("🔮 You", "⚔️ Them"))
    assert f"{held['life']} life" in next(iter(f)) and "Hand:" in you and "Untapped:" in you
    assert held["opponent_detail"]["in_play"][0] in them and held["opponent_detail"]["holding"] in them
    quiet = next(b for b in (puzzles.generate(f"2027-02-{d:02d}", "Timeless") for d in range(1, 29))
                 if not b["opponent_detail"]["holding"])
    assert "unknown" in str(fields(quiet)) or "In hand: nothing" in str(fields(quiet))
    # A pile's verdict: the check, the points breakdown, then the steps.
    board = {"format": "Timeless", "timing": "Your upkeep, before your draw step.", "life": 8,
             "hand": ["No other cards in hand."], "battlefield": ["Watery Grave", "Watery Grave", "Swamp"], "twist": "",
             "opponent_detail": {"life": 20, "lands": 3, "untapped": 0, "in_play": [], "holding": None, "notes": []}}
    r = engine.check(board, ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth"])
    names = [n for n, _ in rules_fields(r)]
    assert names == ["Rules check", "Score", "Steps"]
    assert f"= {r['score']['total']}/100" in dict(rules_fields(r))["Score"]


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


class FakeDiscord:
    """Just enough of a Discord interaction: it keeps, in order, everything the bot does with it."""

    def __init__(self, guild_id=1, user_id=5):
        from types import SimpleNamespace as N
        self.did = []

        def note(name):
            async def call(*args, **kwargs):
                self.did.append((name, args, kwargs))
                return N(id=99, jump_url="https://discord.test/99", reply=note("reply"), edit=note("edit"))
            return call
        self.guild_id, self.guild = guild_id, None
        self.user = N(id=user_id, mention=f"<@{user_id}>", display_name="Sam")
        self.response = N(defer=note("defer"), send_message=note("send_message"))
        self.followup = N(send=note("followup"))
        self.thread = N(id=11, send=note("thread"))
        self.message = None

    def names(self):
        return [n for n, _, _ in self.did]


def _bot(tmp_path, monkeypatch, thread=None):
    from doomsday_bot import bot as module, practice
    bot = module.DoomsdayBot(Config(db_path=str(tmp_path / "s.db"), timezone="UTC"))
    board, good, bad = practice.get(1)
    bot.db.save_puzzle("2027-01-04", board, "test")
    bot.db.save_post(1, "2027-01-04", 10, 11)
    monkeypatch.setattr(bot, "get_channel", lambda _id: thread)
    monkeypatch.setattr(module, "BETTER_SECONDS", 0.01)
    return bot, good, bad


def test_a_pile_is_answered_before_it_is_checked(tmp_path, monkeypatch):
    # Discord drops a command that isn't answered within 3 seconds, and a hard pile takes longer than that to check
    i = FakeDiscord()
    bot, good, _ = _bot(tmp_path, monkeypatch, i.thread)
    submit = bot.game.submit

    def checked(*args):
        assert i.names()[-1] == "defer"
        return submit(*args)
    monkeypatch.setattr(bot.game, "submit", checked)
    asyncio.run(bot.handle_submission(i, "\n".join(good), ""))
    assert i.names()[:3] == ["defer", "thread", "followup"] and "accepted" in i.did[2][1][0]
    asyncio.run(bot.handle_submission(i, "Brainstorm", ""))
    assert i.names()[-2:] == ["defer", "followup"] and "exactly 5 cards" in i.did[-1][1][0]


def test_a_pile_that_cant_be_posted_says_so(tmp_path, monkeypatch):
    import discord
    i = FakeDiscord()

    async def refuse(*_, **__):
        raise discord.DiscordException("no")
    i.thread.send = refuse
    bot, good, _ = _bot(tmp_path, monkeypatch, i.thread)
    asyncio.run(bot.handle_submission(i, "\n".join(good), ""))
    assert i.names() == ["defer", "followup"] and "couldn't post it" in i.did[-1][1][0]


def test_editing_a_pile_opens_an_archived_thread_first():
    from types import SimpleNamespace as N
    import discord
    from doomsday_bot.bot import ARCHIVED, DoomsdayBot
    did = []

    class Thread(discord.Thread):
        def __init__(self): pass
        async def edit(self, **kw): did.append(kw)

    class Message:
        channel = Thread()
        async def edit(self, **kw):
            if not did:
                e = discord.HTTPException(N(status=400, reason="Bad Request"), {"code": ARCHIVED, "message": "Thread is archived"})
                raise e
            did.append(kw)
    asyncio.run(DoomsdayBot.edit_even_archived(Message(), content="x"))
    assert did == [{"archived": False}, {"content": "x"}]


def test_a_long_list_of_waiting_piles_fits(tmp_path, monkeypatch):
    from doomsday_bot.bot import DoomsdayCog
    bot, _, bad = _bot(tmp_path, monkeypatch)
    for _ in range(30):
        sid = bot.db.add_submission(1, "2027-01-04", 5, bad, "")
        bot.db.set_submission_message(sid, 123456789012345678, 123456789012345678)
    monkeypatch.setattr(bot, "is_admin", lambda *_: True)
    i = FakeDiscord()

    async def run():
        cog = DoomsdayCog(bot)
        await cog.pending.callback(cog, i)
        await cog.cog_unload()
    asyncio.run(run())
    text = i.did[0][2]["embed"].description
    assert text.count("jump") == 20 and "And 10 more." in text and len(text) < 4096


def test_the_board_is_posted_once_and_a_bad_server_doesnt_stop_the_rest(tmp_path, monkeypatch):
    bot, _, _ = _bot(tmp_path, monkeypatch)
    for g in (7, 8):
        bot.db.set_guild(g, 70 + g, None)
    posted = []

    async def post(guild_id):
        if guild_id == 7:
            raise ValueError("broken")
        if not bot.db.get_post(guild_id, "2099-01-01"):
            await asyncio.sleep(0.01)
            posted.append(guild_id)
            bot.db.save_post(guild_id, "2099-01-01", 1, 2)
        return "ok"
    monkeypatch.setattr(bot, "_post_daily", post)
    bot.cfg.post_time = __import__("datetime").time(0, 0)

    async def both():
        await asyncio.gather(bot.post_all_if_due(), bot.post_all_if_due())
    asyncio.run(both())
    assert posted == [8]


def test_anyone_can_practice(tmp_path, monkeypatch):
    from doomsday_bot.bot import DoomsdayCog
    bot, good, _ = _bot(tmp_path, monkeypatch)

    async def run(*args):
        d = FakeDiscord()
        await DoomsdayCog.practice_cmd.callback(type("Cog", (), {"bot": bot})(), d, *args)
        return d.did[-1][2]["embed"], d.did[-1][2].get("ephemeral", False)
    embed, private = asyncio.run(run())
    assert embed.title == "Test puzzles" and private
    embed, private = asyncio.run(run(1, *good))  # everyone sees how a pile did, behind spoilers
    assert not private and all(f.value.startswith("||") for f in embed.fields)


def test_the_dropdown_lists_what_they_might_have():
    from types import SimpleNamespace as N

    from doomsday_bot import engine, odds, puzzles
    from doomsday_bot.bot import MIGHT, MightSelect, board_view, puzzle_embed
    assert set(odds.THREATS) == set(MIGHT) and all(len(t) <= 100 for t in MIGHT.values())
    said = []

    async def go():
        for i in range(40):
            b = puzzles.generate(str(i), "Timeless")
            view, listed = board_view(b), engine.danger(b)["cards"]
            assert len(puzzle_embed(b, "2027-01-04")) < 2500 and len(view.children) == bool(listed)
            if listed:
                rows = view.children[0].item.options
                assert [int(o.label.split("%")[0]) for o in rows] == [p for _, p in listed] and all(o.description for o in rows)

        async def send(text, **kw):
            said.append((text, kw["ephemeral"]))
        again = await MightSelect.from_custom_id(None, view.children[0].item if view.children else None, None)  # as after a restart
        await again.callback(N(data={"values": [again.item.options[0].value]}, response=N(send_message=send)))
    asyncio.run(go())
    assert "%" in said[0][0] and said[0][1]
