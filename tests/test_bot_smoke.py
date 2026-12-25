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
        assert {c.name for c in dd.commands} == {"setup", "post_now", "today", "leaderboard", "points", "rule", "pending", "check", "rules", "card", "practice"}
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
    assert names == ["Rules check (advice only, the vote decides)", "Points if accepted", "Steps"]
    assert f"= {r['score']['total']}/10" in dict(rules_fields(r))["Points if accepted"]


def test_answers_are_spoiler_tagged_and_better_pile_embed():
    from doomsday_bot import bot, engine, practice
    board, good, bad = practice.get(1)
    sub = {"id": 7, "pile": __import__("json").dumps(bad), "line": "my || line", "status": "pending",
           "decided_by": None, "author_id": 1, "date": "2027-01-01"}
    emb = bot.submission_embed(sub, 0, 0, engine.check(board, bad))
    answers = [f for f in emb.fields if f.name not in ("Votes", "Submitted by")]
    assert answers and all(f.value.startswith("||") and f.value.endswith("||") and len(f.value) <= 1024 for f in answers)
    assert "my | | line" in emb.fields[1].value and "Brainstorm" not in emb.title
    found = engine.better_pile(board, bad, 5)
    b = bot.better_embed(7, found)
    assert all(f.value.startswith("||") for f in b.fields) and "/10" in b.fields[1].value
