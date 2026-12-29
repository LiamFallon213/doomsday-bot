"""Copies just the Discord bot into its own folder, for its own repo: python3 tools/export_bot.py ../doomsday-discord-bot
This repo stays the place to change things. Run it again after a change, then commit and push that folder."""

import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB_ONLY = {"sandbox.py", "sim.py", "__pycache__"}  # the website's and the terminal sim's
FILES = ["main.py", "requirements.txt", ".env.example", "run_bot.sh", "run_bot.bat", ".gitattributes", "fast/search.wasm"]
IGNORE = ".env\n*.db\n*.db-wal\n*.db-shm\nbackups/\n__pycache__/\n.venv/\nvenv/\n"


def section(readme: str, start: str, end: str) -> str:
    return readme[readme.index(start):readme.index(end)]


def export(out: pathlib.Path) -> None:
    shutil.rmtree(out / "doomsday_bot", ignore_errors=True)
    (out / "fast").mkdir(parents=True, exist_ok=True)
    (out / "doomsday_bot").mkdir()
    for f in sorted((ROOT / "doomsday_bot").iterdir()):
        if f.name not in WEB_ONLY:
            shutil.copy2(f, out / "doomsday_bot" / f.name)
    for f in FILES:
        shutil.copy2(ROOT / f, out / f)
    (out / ".gitignore").write_text(IGNORE, encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    text = ("# Doomsday Daily bot\n\nPosts a Magic: The Gathering Doomsday puzzle in your Discord server every day, and checks and scores the piles people send.\n\n"
            "This is a copy of the bot from [doomsday-bot](https://github.com/LiamFallon213/doomsday-bot), which also has the website, the tests and the research. "
            "Change things there, then copy them here with `tools/export_bot.py`, so the bot and the website keep the same rules.\n\n"
            + section(readme, "## Commands", "## Points") + section(readme, "## Setup", "## Settings").split("Run the tests with:")[0]
            + section(readme, "## Launch checklist", "### Claude API cost"))
    (out / "README.md").write_text(text.rstrip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    export(pathlib.Path(sys.argv[1]).resolve())
    print(f"Copied the bot to {sys.argv[1]}")
