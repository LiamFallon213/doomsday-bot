#!/bin/sh
# Sets the bot up the first time, checks everything, then runs it and starts it again if it crashes.
cd "$(dirname "$0")" || exit 1
[ -d .venv ] || python3 -m venv .venv || exit 1
.venv/bin/python -m pip install -q -r requirements.txt || exit 1
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Made .env. Open it, paste your bot token after DISCORD_TOKEN=, and run this again."
  exit 1
fi
.venv/bin/python -m doomsday_bot --check || exit 1
until .venv/bin/python -m doomsday_bot; do
  echo "The bot stopped. Starting it again in 15 seconds (Ctrl+C to quit)."
  sleep 15 || exit 1
done
