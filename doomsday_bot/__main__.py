"""Run with: python -m doomsday_bot"""

import logging
import sys

from dotenv import load_dotenv

from .config import Config


def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    cfg = Config.from_env()
    if not cfg.discord_token:
        sys.exit("DISCORD_TOKEN is missing. Copy .env.example to .env and add your bot token.")
    from .bot import DoomsdayBot

    bot = DoomsdayBot(cfg)
    if not cfg.claude_enabled:
        logging.info("No ANTHROPIC_API_KEY set: using the built-in puzzle generator, Claude checks off")
    bot.run(cfg.discord_token, log_handler=None)


if __name__ == "__main__":
    main()
