"""What has to be right on launch day: the check, permission messages, backups and error replies."""

import asyncio
import types

import discord
import pytest

from doomsday_bot import preflight
from doomsday_bot.bot import BOT_PERMISSIONS, DoomsdayBot, DoomsdayCog, missing_permissions
from doomsday_bot.config import Config
from doomsday_bot.db import Database


def test_the_check_names_what_to_fix(tmp_path, monkeypatch, capsys):
    for k, v in {"DISCORD_TOKEN": "", "DB_PATH": str(tmp_path / "no" / "d.db"), "GUILD_IDS": ""}.items():
        monkeypatch.setenv(k, v)
    assert preflight.run() == 1
    out = capsys.readouterr().out
    assert "FIX   Database" in out and "FIX   Discord: DISCORD_TOKEN is empty" in out and "OK    Today's board" in out and "2 things to fix" in out


def test_the_check_passes_and_never_prints_the_token(tmp_path, monkeypatch, capsys):
    async def login(cfg):
        return "Doomfish#1234", []
    monkeypatch.setattr(preflight, "_login", login)
    monkeypatch.setenv("DISCORD_TOKEN", "not-a-real-token")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "d.db"))
    monkeypatch.setenv("GUILD_IDS", "5")
    assert preflight.run() == 0
    out = capsys.readouterr().out
    assert "Ready to launch" in out and "not-a-real-token" not in out and not list(tmp_path.iterdir())


def test_a_typo_in_env_is_explained(monkeypatch, capsys):
    monkeypatch.setenv("POST_TIME", "nine")
    assert preflight.run() == 1 and "in .env" in capsys.readouterr().out


def test_backups_can_be_opened_and_old_ones_go(tmp_path):
    db = Database(str(tmp_path / "d.db"))
    db.set_guild(1, 2, None)
    (tmp_path / "backups").mkdir()
    for d in range(1, 10):
        (tmp_path / "backups" / f"d-2020-01-0{d}.db").touch()
    copy = db.backup(3)
    assert Database(str(copy)).get_guild(1)["channel_id"] == 2
    assert len(list((tmp_path / "backups").glob("d-*.db"))) == 3 and copy.exists()
    assert Database(":memory:").backup() is None


@pytest.mark.parametrize("lacking,mentionable", [("create_public_threads", True), (None, True), (None, False)])
def test_setup_checks_the_channel_first(tmp_path, lacking, mentionable):
    async def go():
        bot = DoomsdayBot(Config(db_path=str(tmp_path / "s.db")))
        cog, said = DoomsdayCog(bot), []
        have = discord.Permissions(BOT_PERMISSIONS.value)
        if lacking:
            setattr(have, lacking, False)

        async def send(text, **_):
            said.append(text)
        channel = types.SimpleNamespace(id=2, mention="#puzzles", permissions_for=lambda me: have)
        role = types.SimpleNamespace(id=3, mention="@mods", mentionable=mentionable)
        inter = types.SimpleNamespace(guild_id=1, guild=types.SimpleNamespace(me=None), user=None, response=types.SimpleNamespace(send_message=send))
        bot.is_admin = lambda *a: True
        await cog.setup.callback(cog, inter, channel, role)
        await cog.cog_unload()
        await bot.close()
        return bot.db.get_guild(1), said[0]
    saved, text = asyncio.run(go())
    assert (saved is None) == bool(lacking)
    assert ("Create Public Threads" in text) == bool(lacking) and ("won't notify" in text) == (not lacking and not mentionable)
    assert missing_permissions(discord.Permissions.all()) == []


def test_a_broken_command_still_answers(tmp_path):
    async def go():
        bot, said = DoomsdayBot(Config(db_path=str(tmp_path / "s.db"))), []

        async def send(text, **_):
            said.append(text)
        inter = types.SimpleNamespace(command=None, type=discord.InteractionType.application_command,
                                      response=types.SimpleNamespace(is_done=lambda: False, send_message=send))
        await bot.on_command_error_reply(inter, discord.app_commands.AppCommandError("x"))
        await bot.close()
        return said
    assert "Something went wrong" in asyncio.run(go())[0]
