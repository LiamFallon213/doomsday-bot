"""Checks the setup before launch: python -m doomsday_bot --check. It never posts anything, and never prints the token."""

from __future__ import annotations

import asyncio
import pathlib
import sqlite3
import time
from datetime import datetime

from .config import Config


async def _login(cfg: Config) -> tuple[str, list[str]]:
    """The bot's name, and the servers in GUILD_IDS it can't reach. Signs in over HTTP only, so a running bot isn't disturbed."""
    import discord

    client = discord.Client(intents=discord.Intents.default())
    try:
        await client.login(cfg.discord_token)
        missing = []
        for gid in cfg.guild_ids:
            try:
                await client.fetch_guild(gid)
            except discord.HTTPException:
                missing.append(str(gid))
        return str(client.user), missing
    finally:
        await client.close()


def checks(cfg: Config):
    """Each check as (what it is, a function that returns a note, or raises with what to fix)."""
    def database():
        folder = pathlib.Path(cfg.db_path).resolve().parent
        if not folder.is_dir():
            raise ValueError(f"the folder {folder} doesn't exist. Make it, or change DB_PATH")
        probe = folder / ".doomsday-write-test.db"
        try:
            with sqlite3.connect(probe) as con:
                con.execute("CREATE TABLE t (x)")
            con.close()
        except sqlite3.OperationalError as e:
            raise ValueError(f"can't write in {folder}: {e}") from None
        finally:
            probe.unlink(missing_ok=True)
        return str(pathlib.Path(cfg.db_path).resolve())

    def search():
        try:
            from . import compiled
            run = compiled.engine()
        except ImportError:
            run = None
        return "fast version" if run else "slow version (pip install wasmtime for the fast one). Everything still works"

    def board():
        from . import engine, puzzles, solver
        start = time.monotonic()
        b = puzzles.deal(datetime.now(cfg.tz).date().isoformat(), cfg.format)
        found = solver.find_answer(b, 10)
        if not found or engine.check(b, found["pile"])["verdict"] != engine.WORKS:
            raise ValueError("Doomfish found no winning pile for today's board")
        return f"dealt, and it can be won ({time.monotonic() - start:.0f} s)"

    def token():
        import discord
        if not cfg.discord_token:
            raise ValueError("DISCORD_TOKEN is empty. Paste your bot token into .env")
        try:
            name, missing = asyncio.run(_login(cfg))
        except discord.LoginFailure:
            raise ValueError("Discord didn't accept DISCORD_TOKEN. Press Reset Token in the Developer Portal and paste the new one") from None
        except (discord.HTTPException, OSError) as e:
            raise ValueError(f"couldn't reach Discord: {type(e).__name__}") from None
        if missing:
            raise ValueError(f"signed in as {name}, but it isn't in server {', '.join(missing)}. Invite it there, or fix GUILD_IDS")
        return f"signed in as {name}"

    return [
        ("Settings", lambda: f"posts at {cfg.post_time:%H:%M} {cfg.timezone}" + ("" if cfg.guild_ids else "; GUILD_IDS is empty, so commands can take an hour to show")),
        ("Database", database), ("Pile search", search), ("Today's board", board), ("Discord", token),
        ("Claude boards", lambda: "on" if cfg.claude_enabled and cfg.claude_generate_puzzles else "off, so days use the built-in boards"),
    ]


def run() -> int:
    """Print every check. 0 if the bot is ready to start."""
    try:
        cfg = Config.from_env()
    except (ValueError, KeyError, OSError) as e:
        print(f"FIX   Settings: something in .env isn't right: {e}")
        return 1
    bad = 0
    for name, check in checks(cfg):
        try:
            print(f"OK    {name}: {check()}")
        except Exception as e:  # show every problem at once, whatever it is
            bad += 1
            print(f"FIX   {name}: {e}")
    print("\nReady to launch." if not bad else f"\nNot ready: {bad} thing{'s' if bad > 1 else ''} to fix.")
    return int(bool(bad))
