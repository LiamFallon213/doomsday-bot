# Doomsday Daily

A small Discord bot for a daily Magic: The Gathering Doomsday puzzle.

- Every day at a set time it posts a board state (life, mana, hand, opponent's interaction, sometimes a twist) and opens a thread for that day.
- Players send a 5-card pile with `/pile`. Each pile gets **Works / Doesn't work** buttons.
- Once a pile reaches the vote threshold it's accepted or rejected. Ties wait for an admin.
- Admins can accept, reject or reopen any pile with buttons or `/dd rule`, and that always wins.
- Accepted piles earn points: a weekly race (reset Monday) and an all-time leaderboard. On Mondays the daily post shows last week's top three.
- Optional: with an Anthropic API key, Claude writes each day's board and can walk through a pile step by step (**Ask Claude** button or `/dd check`). That walkthrough is advice only; it never decides a pile.

Built with Python and discord.py, storing everything in one SQLite file. Python because it's quick to read and change, discord.py handles slash commands and buttons that survive restarts, and SQLite means there's no database server to run.

## Commands

| Command | Who | What it does |
|---|---|---|
| `/pile` | Anyone | Opens a form for your pile (top card first) and how it wins |
| `/dd today` | Anyone | Shows the current puzzle |
| `/dd leaderboard` | Anyone | This week's race or all-time points |
| `/dd points [member]` | Anyone | Someone's weekly and all-time points |
| `/dd check <pile>` | Anyone | Claude's step-by-step walkthrough (advisory, capped per day) |
| `/dd setup <channel> [admin_role]` | Admin | Picks the puzzle channel and an optional admin role |
| `/dd post_now` | Admin | Posts today's puzzle right away |
| `/dd rule <pile> <verdict>` | Admin | Accept, reject or reopen a pile |
| `/dd pending` | Admin | Lists piles still waiting on a verdict |

"Admin" means anyone with **Manage Server**, plus the role from `/dd setup` or `ADMIN_ROLE_ID`.

## Points (all configurable in `.env`)

- `POINTS_ACCEPTED=3` for an accepted pile.
- `POINTS_FIRST_BONUS=2` extra for the first accepted pile of the day.
- `POINTS_VOTER=0` per vote on the winning side. Off by default, since it rewards piling onto votes.
- `ACCEPT_VOTES=3` / `REJECT_VOTES=3`: yes votes needed (with more yes than no) to accept, and the same for no.
- `MAX_SUBMISSIONS_PER_DAY=3` per person.

Points are recalculated for the whole day whenever a pile is decided or overruled, so an admin flip never leaves stale points or a misplaced first-pile bonus.

## Try it without Discord

The game logic doesn't depend on Discord, so you can play it in a terminal first. No bot token needed, and no API key either (it uses the built-in boards unless you add one).

```bash
cd doomsday-bot
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m doomsday_bot.sim
```

You start as `liam`, an admin, and can switch to any made-up player with `as <name>`. Type `quickstart` for an example, or `help` for every command:

| Command | What it does |
|---|---|
| `post` | Makes today's board and opens it for piles |
| `as sam` | Plays as someone else (anyone you name) |
| `submit Brainstorm \| Thassa's Oracle \| Island \| Swamp \| Dark Ritual :: how it wins` | Sends a pile as the current player (or just `submit` to type it line by line) |
| `vote 1 yes` | Votes on pile #1 |
| `admin 1 accept` / `reject` / `reopen` | Admin ruling |
| `piles` / `pending` | Lists today's piles, or everything still undecided |
| `leaderboard` / `leaderboard all` | Weekly race or all-time points |
| `check 1` | Claude's walkthrough (only with an API key) |
| `nextday` | Jumps the clock to tomorrow, to test the weekly race |
| `makeadmin <name>` | Lets another player use admin commands |

### In a browser

`docs/index.html` is the same game as a single web page: switch players, send piles, vote, rule as admin, change the settings and jump to the next day. It saves in your browser only and needs nothing installed. Open the file directly, or serve it with GitHub Pages:

1. On GitHub, open the repo's **Settings > Pages**.
2. Under **Build and deployment**, pick **Deploy from a branch**, branch `main`, folder `/docs`, and save.
3. The page appears at `https://<your-username>.github.io/doomsday-bot/` after a minute or two.

GitHub's free plan only serves Pages from public repos, so this needs either a paid plan or the repo set to public. The web page holds no keys or tokens, so making it public exposes only the code.

The web version uses the same card pools and vote and points rules as the bot. The Claude walkthrough is only in the real bot, since a web page can't keep an API key secret.

### Terminal notes

The terminal simulator saves to `sim.db`, separate from the real bot's database. Delete that file to start over. Options: `--date 2026-12-28` to start on a given day, `--no-claude` to skip Claude even if a key is set, `--db other.db` for another file.

## Setup

### 1. Create the Discord bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications) and press **New Application**. Name it (for example "Doomsday Daily").
2. Open the **Bot** tab and press **Reset Token**. Copy the token into your `.env` as `DISCORD_TOKEN`. Treat it like a password: never post it or commit it.
3. Still on the Bot tab, you can leave all three **Privileged Gateway Intents** off. The bot uses slash commands, forms and buttons, so it doesn't need Message Content or Server Members.
4. Copy the **Application ID** from the **General Information** tab.

### 2. Invite it to your server

The bot prints its invite link in the log the first time it starts. Or build it yourself, replacing `APP_ID`:

```
https://discord.com/oauth2/authorize?client_id=APP_ID&scope=bot+applications.commands&permissions=309237730304
```

That permission number covers: View Channels, Send Messages, Embed Links, Read Message History, Create Public Threads and Send Messages in Threads.

### 3. Optional: an Anthropic API key

Without a key, the bot uses its built-in random board generator and hides the Ask Claude button. Everything else works.

For Claude features, sign in at the [Claude Console](https://platform.claude.com/), create an API key under **API Keys**, add a little credit, and put the key in `.env` as `ANTHROPIC_API_KEY`. A server needs a key, since nobody is there to sign in.

### 4. Run it locally

Needs Python 3.10 or newer.

```bash
cd doomsday-bot
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then fill in DISCORD_TOKEN (and the API key if you want)
python -m doomsday_bot
```

Put your server's id in `GUILD_IDS` so slash commands appear right away (right-click the server icon > Copy Server ID, with Developer Mode on in Discord's settings). Without it, global commands can take up to an hour to show.

In Discord, run `/dd setup #your-channel`, then `/dd post_now` to post the first puzzle.

Run the tests with:

```bash
pip install -r requirements-dev.txt
pytest
```

## Settings

Everything lives in `.env` (see `.env.example`). The main ones:

- `POST_TIME=09:00` and `TIMEZONE=America/Denver`: when the daily puzzle goes up. If the bot was offline at post time, it posts as soon as it starts.
- `FORMAT=Timeless`: `Timeless` (the default), `Legacy` or `Vintage`. This picks the card pools for the built-in generator and tells Claude which format to use. The Timeless pool leaves out cards that aren't on Arena (Ponder, Preordain, Lotus Petal, Street Wraith, Gitaxian Probe).
- `CLAUDE_MODEL=claude-opus-5-6`: the model for boards and walkthroughs. See costs below.
- `CLAUDE_EFFORT=medium`: how hard Claude thinks on walkthroughs (`low`, `medium`, `high`). Boards always use `low`.
- `CLAUDE_GENERATE_PUZZLES` / `CLAUDE_CHECKS`: turn either Claude feature off.
- `CLAUDE_CHECKS_PER_DAY=15`: a hard daily cap on walkthroughs, which caps your API bill. Each pile is checked at most once; repeat requests show the saved answer.

The card pools for the built-in generator are plain lists at the top of `doomsday_bot/puzzles.py`. Add or remove cards, opponents and twists there.

## Hosting and cost

The bot is one small Python process using well under 100 MB of memory. Any of these work:

- **Free:** your own always-on PC or a Raspberry Pi; or a free-tier cloud VM such as Oracle Cloud's Always Free tier.
- **About $4 to $6 a month:** a small VPS from a provider like Hetzner or DigitalOcean. Check their current prices.

To keep it running on a Linux VPS, a systemd service works well. Save this as `/etc/systemd/system/doomsday-bot.service` (adjust the user and paths):

```ini
[Unit]
Description=Doomsday Daily Discord bot
After=network-online.target

[Service]
User=doomsday
WorkingDirectory=/home/doomsday/doomsday-bot
ExecStart=/home/doomsday/doomsday-bot/.venv/bin/python -m doomsday_bot
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Then `sudo systemctl enable --now doomsday-bot` and follow the log with `journalctl -u doomsday-bot -f`.

### Claude API cost

Rough estimates at about 20 Claude calls a day (1 board plus up to 19 walkthroughs). Walkthroughs are the bigger cost because Claude thinks through each step.

| Model | Per walkthrough | 20 calls a day, per month |
|---|---|---|
| `claude-opus-5-6` (default, best at rules) | about 6 to 7 cents | about $30 to $40 |
| `claude-sonnet-5-6` | about 3 cents | about $15 to $20 |
| `claude-haiku-5-5` | well under 1 cent | about $1 |

Most days will use far fewer than 20, and `CLAUDE_CHECKS_PER_DAY` sets the ceiling. Claude Opus 5.6 needs your Console organization to allow 30-day data retention; if yours uses zero data retention, set `CLAUDE_MODEL=claude-opus-5-5`.

## Project layout

```
doomsday_bot/
  __main__.py       start-up: python -m doomsday_bot
  bot.py            Discord: daily post, threads, buttons, slash commands
  sim.py            terminal simulator: play without Discord
docs/index.html     browser sandbox, ready for GitHub Pages
  service.py        game logic: submissions, votes, admin rulings, points
  scoring.py        pure vote and points rules
  puzzles.py        built-in board generator and card pools
  claude_client.py  optional Claude board writer and walkthrough
  db.py             SQLite storage
  config.py         settings from .env
tests/              pytest tests (no Discord or API key needed)
```
