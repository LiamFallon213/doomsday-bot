"""Run with: python -m doomsday_bot            (start the bot)
          python -m doomsday_bot --check    (test the setup without starting it)"""

import logging
import sys

from dotenv import load_dotenv

from .config import Config


def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if "--check" in sys.argv[1:]:
        from .preflight import run
        sys.exit(run())
    try:
        cfg = Config.from_env()
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Something in .env isn't right: {e}")
    if not cfg.discord_token:
        sys.exit("DISCORD_TOKEN is missing. Copy .env.example to .env and add your bot token.")
    import discord

    from .bot import DoomsdayBot

    bot = DoomsdayBot(cfg)
    if not cfg.claude_enabled:
        logging.info("No ANTHROPIC_API_KEY set: using the built-in puzzle generator, Claude checks off")
    try:
        bot.run(cfg.discord_token, log_handler=None)
    except discord.LoginFailure:
        sys.exit("Discord didn't accept DISCORD_TOKEN. Press Reset Token on the Bot tab of the Developer Portal and paste the new one into .env.")


if __name__ == "__main__":
    main()
