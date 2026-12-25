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
        assert {c.name for c in dd.commands} == {"setup", "post_now", "today", "leaderboard", "points", "rule", "pending", "check", "rules", "card"}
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
