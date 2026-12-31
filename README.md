<img src="docs/logo.webp" alt="Doomfish" width="180" align="right">

# Doomsday Daily

A small Discord bot for a daily Magic: The Gathering Doomsday puzzle.

- Every day at a set time it posts a board state (life, mana, hand, opponent's interaction) in the channel you pick. Piles go in the same channel.
- Players send a 5-card pile with `/pile`, picking each card from an autocomplete list of the Dimir Doomsday deck (see below). On the website they tap card pictures into the five slots. The core cards (Thassa's Oracle, Brainstorm, Thought Scour, Consider, Unearth) are pinned at the top of the grid and listed first in autocomplete, whenever the board leaves a copy. Each pile gets an **Appeal** button.
- In Discord the daily puzzle is open to everyone, and every answer is spoiler tagged: the pile, how it wins, the rules check, points and steps.
- After each submit, the rules check spends a few seconds looking for a higher-scoring pile (well-known piles first, then one change at a time). If it finds one, it shows it under the player's pile (in Discord as a spoilered reply, on the site and in the sim right away). If the player's pile is already as good, nothing extra shows.
- A built-in rules engine plays each pile out against the board and the opponent's interaction, and its verdict decides the pile as soon as it's sent: **works** means accepted (scored out of 100), **fails** means rejected (it says where), and **can't tell** pings the moderators to decide.
- Anyone who thinks the check got a pile wrong taps **Appeal** and says why. That pings the moderator role picked in `/df setup` (or `ADMIN_ROLE_ID` in `.env`; with neither, the server owner), with the reason under a spoiler. Moderators accept or reject over the check, or reopen the pile so the check decides again. `/df pending` lists everything waiting on a moderator.
- The website has four tabs: **Play** (the game state, the card picker, and your piles), **Practice** (random puzzles, the test puzzles, and a button for the next day's board), **Doomfish** (set up any board and it looks for the highest-scoring piles, or checks one of yours) and **Help** (scoring, how piles are checked, and Discord commands). The leaderboard and pretend players are off the website for now; the Discord bot and the terminal sim still have them.
- Admins can accept, reject or reopen any pile with buttons or `/df rule`, and that always wins.
- Accepted piles earn points from the rules check: a score out of 100, roughly your chance of winning with that pile (see [Points](#points)). There's a weekly race (reset Monday) and an all-time leaderboard, with ties going to whoever submitted first. On Mondays the daily post shows last week's top three.
- Optional: with an Anthropic API key, Claude writes the boards a week at a time, in one discounted batch. Doomfish checks each one, and only boards it can win are queued for the coming days. A Claude walkthrough of a pile (the **Ask Claude** button) is also there, but off unless you turn it on, since the rules engine already checks piles for free.
- Card pictures and rules text come from [Scryfall](https://scryfall.com): the daily post shows the opponent's key card, and `/df card` looks any card up.

Built with Python and discord.py, storing everything in one SQLite file. Python because it's quick to read and change, discord.py handles slash commands and buttons that survive restarts, and SQLite means there's no database server to run.

## Commands

| Command | Who | What it does |
|---|---|---|
| `/pile card1 … card5 line` | Anyone | Your pile, top card first. `line` (how it wins) is optional. Each card option autocompletes from the Dimir Doomsday list, offering only cards still left after the board and your other picks (sideboard cards only post-board) |
| `/df today` | Anyone | Shows the current puzzle |
| `/df leaderboard` | Anyone | This week's race or all-time points |
| `/df points [member]` | Anyone | Someone's weekly and all-time points |
| `/df rules <pile>` | Anyone | Every step of the rules engine's check (advice only) |
| `/df card <name>` | Anyone | A card's picture and rules text, from Scryfall |
| `/check card1 … card5` | Anyone | Doomfish in Discord. Give it a pile, set up any board in a private form, and it checks the pile or finds the best one. The result is posted for everyone, behind spoilers |
| `/df checks [member]` | Admin | Who used `/check`. ⚠️ marks a check on a day's puzzle, and 🚨 means they then sent the pile they checked or were shown |
| `/df setup <channel> [admin_role] [ping_role]` | Admin | Picks the puzzle channel, an optional admin role, and an optional role to ping when each day's puzzle goes up. Running it again replaces all three |
| `/df post_now` | Admin | Posts today's puzzle right away |
| `/df repost [ping]` | Admin | Posts the current puzzle's message again and removes the old one. The puzzle, piles and points stay the same |
| `/df rule <pile> <verdict>` | Admin | Accept, reject or reopen a pile |
| `/df pending` | Admin | Lists piles that need a moderator: ones the check couldn't decide, and appeals |
| `/df queue` | Admin | Shows the Claude boards waiting for the coming days, with Doomfish's best score for each (no piles) |
| `/df batch` | Admin | Has Claude write a batch of boards now (default 10), for a new card or a bad batch |
| `/df practice [number] [card1 … card5]` | Anyone | Lists the 14 test puzzles, shows one privately, or checks a pile against it (posted for everyone, behind spoilers). Never the daily board, and no points |

"Admin" means anyone with **Manage Server**, plus the role from `/df setup` or `ADMIN_ROLE_ID`.

## Points

Every pile that works gets a score out of 100: roughly your chance of winning with it from that board. An accepted pile earns that many points.

It starts at 100 for beating everything the board shows. A pile that can't do that fails. Then it loses points for two things:

- **Each turn it gives them.** The cost is how often they kill you in that many turns, from simulated games of their deck: it depends on your life, their lands and what they have in play. If you don't know their deck, it's the average over the metagame, weighted by tier. The Doomfish tab can narrow that down to the decks that play blue counterspells, Strip Mine, or Lurrus as their companion, which before their first turn is often all you know.
- **Each card they might have that would beat it**, by how likely they are to have it. For example: "-17 loses to Strip Mine (20% to have it)".

Life the line costs you counts too, and shows up as its own cost: fetches, shocks, Force of Will, and cards you draw with Sheoldred or Bowmasters in play. That includes the turn you win on, because at 1 life you can't crack a fetchland. While a line costs life, the check looks for one that wins just as fast and pays less.

Aiming Thought Scour at them costs a little too, as "fills their graveyard", because plenty of decks use one. Two more cards there makes the ones that do kill you up to 5% more often in the simulated games. Even for the rest it's never free, since Consider draws you the same card without it. If milling yourself works just as well, the line does that instead.

So an uncounterable Oracle, a line that shrugs off removal and one that survives Strip Mine all score more, because they lose to less, and how much more depends on the deck across the table. A pile is always scored on its fastest win: waiting a turn just to play safer doesn't raise it.

| Played when you act | Played on their own turn |
|---|---|
| Force of Will, Daze, Force of Negation, Spell Pierce, Flusterstorm, Stern Scolding | Strip Mine, Ragavan |
| Stifle, Consign to Memory (on Oracle's trigger) | Discard: Thoughtseize, Inquisition of Kozilek, Duress, Grief, Juggernaut Peddler, Thought-Knot Seer |
| Instant-speed removal on Thassa's Oracle: killed (Unearth can bring it back), exiled, or bounced to hand; Orcish Bowmasters on Narcomoeba | Chalice of the Void, Blood Moon effects, Harbinger of the Seas, Thalia, Disruptor Flute, Anointed Peacekeeper, Sheoldred (2 life for each card you draw) |
| Surgical Extraction, Faerie Macabre, Endurance, Brain Freeze (it mills your pile while you cast a spell, or in your upkeep) | Reanimate on a creature in your graveyard, Dauthi Voidwalker, Containment Priest, Tormod's Crypt, Soul-Guide Lantern, Ghost Vacuum |

**Where the odds come from** (`doomsday_bot/odds.py`): the number of copies in their deck's list, how many cards they have that you haven't seen, and whether they have the mana (and, for Force of Will and the like, a card to exile). Sideboard cards count only post-board. The chances of the cards in their deck come from the simulated games, which also know what they'd have cast by then and what their cantrips dig up. Counting is only for cards the simulation didn't have. If you don't know their deck, the odds are averaged over every deck in the metagame snapshot, weighted by tier.

**How many cards they hold.** Every board says, and Doomfish's Cards in hand box is optional. Blank means an average hand for their deck. With a number, an emptier hand is less likely to have each card, and with no board listed it usually means more of their hand is already in play, so they kill you sooner. Both come from the simulated games: `FOUND` in `clock.py`, and "each card in hand over the average" in `clock_weights.py`.

**Removal needs mana left over.** After a turn of theirs, they can only use Swords to Plowshares or Fatal Push on Thassa's Oracle if they still have the mana. A quarter of the time (`HOLDS_UP` in `clock.py`) they keep it up for you, and otherwise it's how often they have some left after a turn spent killing you, from the simulated games (`python research/run_decks.py --open`). Mardu Energy normally just kills you, so it only holds back one time in ten (`TAPS_OUT`).

**Force of Will takes two cards.** So do Force of Negation, Endurance and Solitude. If it's the only card in their hand, they can't cast it for free until they've drawn another, and the odds of having one count both cards. When you know they hold it and they have others, the check takes it that one of those is the right color.

**Their graveyard and exile.** Cards you've seen there aren't in their hand, so the odds count only the copies that are left, out of fewer cards. If you don't know their deck, every card they've shown also counts towards which one it is: each of the lists is weighed by how common it is and how many copies it plays of those cards.

**A card you know they hold** is played whenever it hurts most: counterspells on your spells, removal with Thassa's Oracle's trigger on the stack, Orcish Bowmasters when you draw, and permanents, discard and Reanimate on their own turn, once they have the mana.

**Show and Tell.** With Thassa's Oracle in your hand and few enough cards in your library, their Show and Tell would put it in and win you the game. So on those turns the check counts it as a dead card for Sneak and Show, which slows it down a lot.

**How soon they kill you** (`doomsday_bot/clock.py`, with the weights in `clock_weights.py`): all 21 decks have been simulated, millions of games each, playing their real lists against someone who doesn't interact.

- **If you list their board**, it looks up games that started from that very board, with the lands they have. That covers every board of up to three permanents that hurt you, tokens and counters included. A bigger one starts from three of them and adds what the others do, which is usually within a couple of points. In the Doomfish tab, list all their creatures and anything else that helps them kill you, like Goblin Bombardment.
- **If you don't**, it reads the chance from whole games with that many lands, or before they've had a turn if you went first. "No creatures" means they really have none. Those games never have Atraxa, Emrakul, Omniscience or Marit Lage already out, so list them if they are.

To make a deck faster or slower, add it to `ADJUST` in `clock.py`. Every result is saved, so nothing needs simulating again:

| File in `research/` | What it is |
|---|---|
| `decks/<deck>/data.md` | One deck's results and weights in readable tables, with the judgement calls and what its simulation leaves out |
| `decks/<deck>/games.csv`, `boards.csv` | Every result: the chance of each amount of damage in whole games and from set boards |
| `decks/<deck>/cards.csv` | How often they have each card for you, by lands, turns and cards in hand |
| `decks/<deck>/scour.csv` | How much more often they kill you with two more cards in their graveyard, from the same games with and without them |
| `decks/sneak_and_show/show_and_tell.csv` | How much slower Sneak and Show is when Show and Tell is a dead card |
| `weights.py` | Turns those into what Doomfish reads: `python research/weights.py "UBx Tempo" --write` |
| `clock.cpp` | The simulator. The top of the file says how to run it. `watch` prints games turn by turn |
| `duel.cpp` | Real games with both sides playing, against all 21 decks: your main deck in game 1, or your post-board deck. For questions about cards, such as Vexing Bauble or Veil of Summer, or how many Daze to play |
| `playbook.txt` | What `duel.cpp` has learned about how each deck should play against you. It reads this by itself |
| `run.cpp` | Plays a list of `duel` jobs on every core, with a live scoreboard and a page where you can pick which changes to play. It carries on where it stopped |
| `run_decks.py`, `gen_decks.py`, `tuned.h`, `deck_report.py` | Runs every deck, writes the card facts and deck lists it uses (`decks.h`), how much each deck wants each card, and writes `data.md` |
| `best_piles.md`, `best_piles_by_deck.md`, `piles.csv` | The best piles for common hands (turn 1, 2 or 3, with or without interaction, and by the land in hand), overall and against each deck (`piles.py`, which can also redo a single turn). The website's Best piles tab shows these: run `python research/explain_piles.py`, then `python tools/build_sandbox.py`, after changing them |
| `pile_ideas.json` | How each of those piles wins, what each card does and what costs it points, read off lines played with the same hands (`explain_piles.py`) |
| `piles.py`, `piles_report.py` | Deals those hands, finds piles for them, improves them over many hands and scores them on fresh ones, then writes those files |
| `pick_boards.py`, `cover.cpp` | Picks the boards that test the compiled search against the Python |
| `mardu_*`, `dimir_*`, `reanimator_*`, `fit.py`, `merge.py`, `report.py` | The first two simulations, written separately. Doomfish doesn't use them now, but they're a check on the new one: it agrees with them within a few points |

**Counterspells they'd have used on Doomsday.** They never let Doomsday resolve if they can help it. So once it has, Force of Will, Daze and the other counterspells only count if they've been found since: 0% on the turn Doomsday resolved, then about 25% for Force of Will after a turn, because blue decks dig with cantrips. A counterspell that couldn't have stopped it still counts in full: Daze when you had a land left to pay for it, or Spell Pierce when they had no mana open. A counterspell the board shows always counts.

**Post-board, they mulligan.** In game 1 they keep ordinary hands, because Lurrus makes you look like a fair deck. After that they know, so the simulated decks look for something that stops you (Liam's rules, above `keep()` in `research/clock.cpp`). Decks with Force of Will or Daze want a free counterspell: they ship a seven and a six without one, but keep any five. The rest want hate they can cast early (Chalice of the Void, Blood Moon, Thalia, discard and so on): they ship a seven and a six too, one five in four, and never a four. Strip Mine counts for Mardu Energy and Golgari Lands. So post-board they have what they need more often, but fewer cards and a slower clock. Those games are kept apart in each deck's `post_board` folder, split by the size of hand they kept, so the mix can be changed without simulating again.

**What's a judgement call.** How often they keep mana up for removal, how often you've dealt with a creature of theirs, when Doomsday usually resolves, and what they bring in from the sideboard. The first two are at the top of `clock.py`, and each deck's `data.md` lists them all. A deck with no simulated games would fall back on the estimates at the top of `odds.py`. To change one, edit the file, raise `SCORING` in `engine.py`, and run `python tools/build_sandbox.py`. The bot and the site then count saved points again.

**What it leaves out.** It tries unseen cards one at a time, so it doesn't count two of them working together, except a second counterspell: after one, a backup line loses the chance they have another, unless it beats that too (an uncounterable Oracle, or a spare mana for Daze). It also assumes they'd use a card at the first point where it beats you. When an unseen card slows the pile down, it looks one turn past the turn after next for a way back. Lurrus is taken to be in the companion zone. Your own Force of Will and Daze can stop their counterspells, removal on Oracle, discard and anything else they play on their turn (Daze only when they're out of mana), but they aren't counted as slowing down how soon they kill you. Your own Thoughtseize only takes cards the board shows, so it scores a bit less than it's worth. On a board with a very large number of lines, the check stops after a set amount of work and gives the best score it has proved, so the real one can be a little higher, never lower.

The score is earned when the check accepts the pile (or a moderator does, on appeal). Each pile's post shows how it was worked out. When two piles score the same, Doomfish scores each again as if they're holding a counterspell (Force of Will if their deck could have it) and lists the sturdier one first, then the sooner win, then the one with the cheaper cards. Against a deck without counterspells, it uses the four cards they're likeliest to have, each counted by how likely it is, so a pile that can still win through Faerie Macabre beats one that can't. It also lists close variants of each pile: another order, or one card different. Leaderboard ties go to whoever submitted first.

**Comparing piles.** Open any pile under **Next best** in the Doomfish tab to see why the best one beats it, or put your own in under **What would you have picked?**, right below the best pile. If you put it in before you start the search, the comparison is there when the search ends. You can compare it with the other piles too. Doomfish finds the reasons by trying it: it swaps the different cards over one at a time and scores each version, so it can tell what a card is worth from what the order is worth. It also shows what each card in a pile is for, the line if they have the card that hurts it most, and both piles' scores against every deck. It looks at one unseen card at a time, so it doesn't know about them having two at once.

**Explanations.** They're for training, and there's no language model in them. `explain.py` follows each card through the winning line, step by step, and says what it does: *"Thought Scour puts it in your graveyard, and Unearth brings it back for the win."* Then it plays the same line again with another card in its place and reports the first step that stops working: *"With Cavern of Souls in its place, you can't cast Consider: Cavern of Souls only makes colored mana for Oracle."* A card the line doesn't need is explained by the line you'd play if they had the card it's there for. The same boxes are under every pile you send on the Play and Practice tabs.

Settings in `.env`:

- `POINTS_ACCEPTED=50` for an accepted pile the check can't score (for example one the check said "can't tell" about).
- `POINTS_FIRST_BONUS=0` extra for the first accepted pile of the day. Off by default.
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
| `submit Brainstorm \| Thassa's Oracle \| Island \| Swamp \| Dark Ritual :: how it wins` | Sends a pile as the current player (or just `submit` to type it line by line). The `:: how it wins` part is optional |
| `appeal 1 why` | Appeals the rules check's verdict on pile #1 |
| `admin 1 accept` / `reject` / `reopen` | Admin ruling |
| `piles` / `pending` | Lists today's piles, or everything still undecided |
| `leaderboard` / `leaderboard all` | Weekly race or all-time points |
| `check 1` | Claude's walkthrough (only with an API key) |
| `rules 1` | The rules engine's step-by-step check of pile #1 |
| `nextday` | Jumps the clock to tomorrow, to test the weekly race |
| `makeadmin <name>` | Lets another player use admin commands |

### In a browser

Open **https://liamfallon213.github.io/doomsday-bot/** (or `docs/index.html` on your own computer). It's the same game as a web page: the day's board laid out like a playmat, five library slots to build a pile, playing as any pretend player, admin rulings, the leaderboards, the server settings and a Next day button. A **Bot help** tab lists the slash commands, how points work and the metagame decks. It saves in your browser only and needs nothing installed.

GitHub Pages serves the repo's root folder, so the `index.html` there just sends visitors on to `docs/`. If you'd rather point Pages at `/docs` directly (**Settings > Pages > Deploy from a branch**, branch `main`, folder `/docs`), that works too.

The Claude walkthrough is only in the real bot, since a web page can't keep an API key secret.

### Test puzzles

`practice.py` holds fourteen hand-made boards, each aimed at one part of the rules check: a clean board, a perfect pile, a Force of Will fight, Stifle against two Oracles, Chalice on 1, Leyline of the Void, a post-board Veil of Summer, cracking a fetchland on purpose, a win that has to wait a turn, Chrome Mox coming off the library, Strip Mine, Ragavan, and same-turn wins with Brainstorm or Ponder in hand. Each one lists the best pile we know and a pile that does worse, and `tests/test_practice.py` checks both. They never come up as a daily board. Testers pick them on the website under **Test puzzles**; in the terminal sim, `practice` lists them and `practice 3` loads one (`practice off` goes back); in Discord, admins use `/df practice`.

On the website each pile has a **Copy** button that copies the pile, its line and the rules check, so testers can paste it to you as feedback. Everything a tester does stays in their own browser.

The Discord daily post is a plain embed (no generated pictures): game 1 or post-board, the opponent's deck, their battlefield and any card known in their hand, then your life, mana, lands (untapped and tapped), hand, graveyard and exile. A pile's post shows the rules check, its points breakdown and the steps.

### One set of rules for the bot and both sandboxes

The Discord bot, the terminal simulator and the web page all run the same Python files: `puzzles.py` and `metagame.py` make the boards, `engine.py` checks piles, and `service.py` and `scoring.py` decide piles, appeals, moderator rulings and points. The web page runs those files in the browser with [Pyodide](https://pyodide.org) (Python for the browser, loaded from cdn.jsdelivr.net on first visit). `sandbox.py` adds the pretend players and the movable clock that both sandboxes share. Only the way you interact differs: Discord buttons and slash commands, terminal commands, or the page. Board lands follow a bell curve: most boards have 2 or 3 lands in play (untapped plus tapped), some 4, and 5 or more rarely, since it's a fast combo deck in a format full of Strip Mine (`puzzles.LANDS_IN_PLAY`). Picking cards works the same way everywhere: `engine.pile_choices` decides which cards are still legal (the deck list, the sideboard only post-board, minus copies on the board and already picked). The page shows them as a grid of card pictures you tap into five slots (drag or tap two slots to reorder, × to clear), and Discord's `/pile` offers them as autocomplete.

The page carries a copy of those files, so after changing any of them run:

```bash
python tools/build_sandbox.py
```

`pytest` fails (`tests/test_page.py`) if the page's copy doesn't match the package, or if the Bot help tab is missing a slash command.

### The compiled pile search

The Doomfish tab searches with a compiled copy of the rules, `fast/search.cpp`, that runs as WebAssembly on every spare core. It gets through about 30 times as many piles as the Python. The Python is still the rules: it sets up the board, keeps the list, and plays out the line for every pile the page shows, so a line it doesn't agree with never appears. The bot runs the same file through the `wasmtime` package (`compiled.py`) when it looks for a higher-scoring pile or checks that a new board can be won. Without that package it does both in Python, which is slower.

After changing the rules in `engine.py` or the chances in `odds.py`, make the same change in `fast/search.cpp`, then:

```bash
python tools/build_fast.py      # needs clang and wasm-ld (Ubuntu: apt install clang lld)
python tools/build_sandbox.py
pytest tests/test_fast.py
```

`tests/test_fast.py` compares the two on a few hundred boards (`tests/boards.json`). They were picked so that each one runs a part of the code the others don't, and both engines have to agree on the score, everything that costs points, and every step. After adding a rule, pick the boards again with `research/pick_boards.py`.

### Terminal notes

The terminal simulator saves to `sim.db`, separate from the real bot's database. Delete that file to start over. Options: `--date 2026-12-28` to start on a given day, `--no-claude` to skip Claude even if a key is set, `--db other.db` for another file.

## The rules check

Every pile is played out by a small rules engine (`doomsday_bot/engine.py`), and its verdict appears on the pile's post, in the terminal sim and on the web page. Its verdict decides the pile: works is accepted, fails is rejected, and can't tell goes to a moderator. Appeals go to a moderator, who can override it.

**Your cards.** Piles may only use cards from the [Dimir Doomsday list](https://moxfield.com/decks/EEC2ujtZhU-UTp2kmPdfJQ) by afailedturingtest, no more copies than the list has (counting copies already in hand or play). Each puzzle says whether it's **game 1** (main deck only) or **post-board** (sideboard cards allowed). The same goes for the opponent: their held card comes from their sideboard only in a post-board game. Fetchlands are cracked before Doomsday unless cracking one is part of the answer: the built-in boards never leave one in play (one can be in your hand), and Claude may leave one only when the puzzle needs it.

**Your starting position.** Every Timeless board states it in full: hand, untapped lands, the tapped lands that paid for Doomsday, graveyard (Doomsday itself), storm count and which turn it is relative to Doomsday. Timeless boards are built from the same list, so every card on the board is one the engine knows. The engine knows what each of those cards does: Brainstorm, Ponder, Consider, Thought Scour, Mystical and Demonic Tutor (with the shuffle tried in every order), Dark Ritual, Chrome Mox, Manamorphose, the fetchlands (shuffled in every order too, before a fetched Undercity Sewers surveils), shocklands, Darkslick Shores, Undercity Sewers, Cavern of Souls (Thassa's Oracle cast with it can't be countered), Unearth, Cauldron's Gift, Treasure Cruise with delve, Narcomoeba, Deathrite Shaman (a mana of any color for each land it can exile from a graveyard, from the turn after it comes down; it can also block Ragavan), Thoughtseize, Fatal Push, Veil of Summer, and Force of Will and Daze to protect the line.

**Winning.** It tries every order of plays the pile and the board allow, up to the turn after next, looking for Thassa's Oracle's trigger resolving with no more cards in your library than your devotion to blue. Drawing from an empty library or going to 0 life loses. It then picks the line with the best chance against the cards the board doesn't show (see [Points](#points)). On the turns it plays forward, the opponent untaps their lands.

**The opponent.** Their held card is tried at every point where they could use it: Force of Will, Force of Negation, Daze, Spell Pierce, Flusterstorm, Stern Scolding, Stifle and Consign to Memory (only on Thassa's Oracle's trigger, each one if the pile has two Oracles; they're never spent on a fetchland or Narcomoeba, since holding them for the Oracle is almost always right; a stifled trigger loses unless another Oracle follows), Surgical Extraction, Faerie Macabre and Endurance. Strip Mine, in play or held, can destroy one of your lands before you untap. Ragavan, in play or held with two lands to dash it, attacks on their turn: you take 2 and it exiles the top card of your library, unless you have a creature to block (Narcomoeba or Thassa's Oracle). Their permanents change what you can do: Chalice of the Void, Thalia, Blood Moon and Magus of the Moon, Harbinger of the Seas, Leyline of the Void and Dauthi Voidwalker, Orcish Bowmasters, Tormod's Crypt and Deathrite Shaman. A pile **works** only if it wins whatever they do with all of that. When it fails because of their card, the check says at which step they stop it, including where Strip Mine or Ragavan breaks the line.

**Not modelled yet.** A second Doomsday, Lurrus, Carpet of Flowers, your own Consign to Memory, Pithing Needle (assumed to name nothing) and anything outside these lists. When one of these could matter, the verdict is "can't tell". Legacy and Vintage are hidden for now, since they aren't checked. Ponder's shuffle option isn't tried (keeping the order is always at least as good here).

`/df rules <pile>` in Discord and `rules <pile>` in the terminal sim show every step.

## Card pictures and rules text

Card pictures and rules text come from the [Scryfall API](https://scryfall.com/docs/api). Nothing is saved: the bot asks Scryfall when it needs a card (the opponent's key card on the daily post, or `/df card`) and keeps each answer in memory for a day, as Scryfall asks apps to. The web page asks Scryfall from your browser for the cards in the pile picker (one batch request for the whole grid) and when you tap a card, and remembers each for a week in your browser. If Scryfall can't be reached, the pictures are simply left out. (The copy of the sandbox on claude.ai can't reach Scryfall, so it shows card names only. It can't reach the Pyodide CDN either, so that artifact carries its own copy of Pyodide 0.27.2 in `pyodide/`: `pyodide.js`, `pyodide.asm.js`, `pyodide.asm.wasm`, `python_stdlib.zip`, `pyodide-lock.json` and the `sqlite3` wheel. Those files aren't in this repo.)

## The metagame snapshot

In Timeless (the default format), the opponent on each board is a real deck from the current metagame. The snapshot is **[Metaconfluence's Timeless tier list](https://metaconfluence.com/tier-lists/timeless-tier-list/)**, updated Dec 5, 2026: all 21 decks, A through D tier plus the two New Brews. Each deck's list is the Moxfield list that its Metaconfluence page shows, read Dec 24, 2026, and is credited to the player named on it.

What the opponent has in play comes from that deck's permanents, and what they hold comes from its counters and graveyard hate, main deck or sideboard. Higher tiers come up more often: A 4, B 3, C 2, D 1, New Brew 1.

Every board credits the deck it uses. The Discord post has an "Opponent's list" line with the deck's Moxfield list, its author and the tier list; the web page shows the same links under the board, and its Bot help tab lists every deck.

| Deck | Tier | List |
|---|---|---|
| [Mardu Energy](https://metaconfluence.com/timeless-deck-list/mardu-energy/) | A | [Moxfield list by Korae](https://moxfield.com/decks/fl8yBkIyv0inRz487qpELQ) |
| [Dimir Reanimator](https://metaconfluence.com/timeless-deck-list/dimir-reanimator/) | A | [Moxfield list by Muxus](https://moxfield.com/decks/75nm6ymfAUWONYNjhmjCjw), with 2 Force of Negation instead of 2 Stern Scolding in the sideboard |
| [Sneak and Show](https://metaconfluence.com/timeless-deck-list/sneak-and-show/) | B | [Moxfield list by Novos](https://moxfield.com/decks/Kmy0m8MjcU26FAwU-B1W_A) |
| [Temur Eldrazi](https://metaconfluence.com/timeless-deck-list/temur-eldrazi/) | B | [Moxfield list by Eldritch](https://moxfield.com/decks/Kc1W-meuj0KleK3h-_0HTw) |
| [UBx Tempo](https://metaconfluence.com/timeless-deck-list/ubx-tempo/) | B | [Moxfield list by Chestheir](https://moxfield.com/decks/RGnbufjtwUGoHLoqHbsNEA) |
| [Mono-Red Stompy](https://metaconfluence.com/timeless-deck-list/mono-red-stompy/) | B | [Moxfield list by Dem](https://moxfield.com/decks/fHL77GAS9ku9-IoYSg8Qew) |
| [Izzet Lurrus](https://metaconfluence.com/timeless-deck-list/izzet-lurrus/) | C | [Moxfield list by Numby](https://moxfield.com/decks/iVlVg6xsOEKaolC2DrgN8Q) |
| [Azorius Blink](https://metaconfluence.com/timeless-deck-list/azorius-blink/) | C | [Moxfield list](https://moxfield.com/decks/BH7HvUPpnUCekYgHQC7kOw) |
| [Mono-White Stompy](https://metaconfluence.com/timeless-deck-list/mono-white-stompy/) | C | [Moxfield list by Dem](https://moxfield.com/decks/Oxyuh2pi3kyxyf1HbTP0Iw) |
| [Simic Nadu](https://metaconfluence.com/timeless-deck-list/simic-nadu/) | C | [Moxfield list by Trail](https://moxfield.com/decks/5B0NSpLlDEi-rucZCRsoKw) |
| [Golgari Midrange](https://metaconfluence.com/timeless-deck-list/golgari-midrange/) | C | [Moxfield list by GeckoS](https://moxfield.com/decks/mvt-TmfhdUaVVkZmqqFIqA) |
| [Mono-Black Scam](https://metaconfluence.com/timeless-deck-list/mono-black-scam-2/) | C | [Moxfield list by GeckoS](https://moxfield.com/decks/tbH5g6dYUE-MNxjRc2tSWQ) |
| [Golgari Lands](https://metaconfluence.com/timeless-deck-list/golgari-lands/) | D | [Moxfield list by Untapped](https://moxfield.com/decks/3mKX0GyXm0GrnwdBNgbzpw) |
| [Izzet Affinity](https://metaconfluence.com/timeless-deck-list/izzet-affinity/) | D | [Moxfield list](https://moxfield.com/decks/bvdZFKlx1Ua3FBnXvTIrnA) |
| [Dimir Doomsday](https://metaconfluence.com/timeless-deck-list/dimir-doomsday/) | D | [Moxfield list by afailedturingtest](https://moxfield.com/decks/EEC2ujtZhU-UTp2kmPdfJQ) |
| [Izzet Tempo](https://metaconfluence.com/timeless-deck-list/izzet-tempo/) | D | [Moxfield list](https://moxfield.com/decks/JPxdKCfWnUCkWuSuQlTI0w) |
| [Jund Midrange](https://metaconfluence.com/timeless-deck-list/jund-midrange-2/) | D | [Moxfield list](https://moxfield.com/decks/8gLw5oZMIEyjpd0dnrc-dA) |
| [Mono-Black Aggro](https://metaconfluence.com/timeless-deck-list/mono-black-aggro/) | D | [Moxfield list by Bpro](https://moxfield.com/decks/nmovYeRf30KtFD9K4bIYlQ) |
| [Daze Shredder](https://metaconfluence.com/timeless-deck-list/daze-shredder/) | D | [Moxfield list](https://moxfield.com/decks/xYpJYX_ynECzSu3_cPI5IQ) |
| [Golgari Fleshraker](https://metaconfluence.com/timeless-deck-list/golgari-fleshraker/) | New Brew | [Moxfield list](https://moxfield.com/decks/bVLxvXN1pkeHL4Ydb7j39g) |
| [Misson Breach](https://metaconfluence.com/timeless-deck-list/misson-breach-2/) | New Brew | [Moxfield list by Dem](https://moxfield.com/decks/kUaiAY5myHuI25wtV39AlA) |

The snapshot is a fixed record in `doomsday_bot/metagame.py`. Nothing fetches Metaconfluence while the bot runs.

### Updating the metagame

When the tier list changes:

1. Read the new tier list on metaconfluence.com and open each deck's page for its list.
2. In `doomsday_bot/metagame.py`, set `SNAPSHOT_DATE` (the tier list's "last updated" date) and `READ_ON` (the day you read the lists), and add, remove or edit entries in `DECKS`. Each entry keeps its tier, its Metaconfluence page, its Moxfield link and title (the name after the dash is the credited player) and its main deck and sideboard with card types.
3. Run `python tools/arena_ids.py` for the new cards' numbers, then `python tools/build_sandbox.py` and `pytest`. The tests check every main deck is 60 cards and every sideboard 0 or 15.
4. Update the table above.

## Card pictures on the claude.ai copy

claude.ai doesn't let a page load pictures from other sites. They come from a file instead, `doomsday-cards.json`, which you pick once under **Card pictures** on the claude.ai copy's Doomfish tab. They're kept in that browser. They aren't part of the page or this repo.

## Setup

### 1. Create the Discord bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications) and press **New Application**. Name it (for example "Doomsday Daily").
2. Open the **Bot** tab and press **Reset Token**. Copy the token into your `.env` as `DISCORD_TOKEN`. Treat it like a password: never post it or commit it.
3. Still on the Bot tab, you can leave all three **Privileged Gateway Intents** off. The bot uses slash commands, forms and buttons, so it doesn't need Message Content or Server Members.
4. Copy the **Application ID** from the **General Information** tab.

### 2. Invite it to your server

The bot prints its invite link in the log the first time it starts. Or build it yourself, replacing `APP_ID`:

```
https://discord.com/oauth2/authorize?client_id=APP_ID&scope=bot+applications.commands&permissions=84992
```

That permission number covers: View Channels, Send Messages, Embed Links and Read Message History.

### 3. Optional: an Anthropic API key

Without a key, the bot uses its built-in board generator. Everything else works, including the rules check of every pile.

For Claude features, sign in at the [Claude Console](https://platform.claude.com/), create an API key under **API Keys**, add a little credit, and put the key in `.env` as `ANTHROPIC_API_KEY`. A server needs a key, since nobody is there to sign in.

### 4. Run it

Needs [Python](https://www.python.org/downloads/) 3.10 or newer. On Windows, double-click `run_bot.bat`. On a Mac or Linux, run `./run_bot.sh`. The first time, it installs what the bot needs and makes a `.env` file for your token. After that it checks everything, starts the bot, and starts it again if it crashes. The bot is only online while that window is open.

Or do it by hand:

```bash
cd doomsday-bot
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then fill in DISCORD_TOKEN (and the API key if you want)
python -m doomsday_bot --check     # tests the settings, database, today's board and your token. Posts nothing
python -m doomsday_bot
```

Put your server's id in `GUILD_IDS` so slash commands appear right away (right-click the server icon > Copy Server ID, with Developer Mode on in Discord's settings). Without it, global commands can take up to an hour to show.

In Discord, run `/df setup #your-channel`, then `/df post_now` to post the first puzzle. `/df setup` tells you if the bot is missing a permission in that channel. If you pick a moderator role or a role to ping, turn on **Allow anyone to @mention this role** in its settings, or its pings won't notify anyone.

Run the tests with:

```bash
pip install -r requirements-dev.txt
pytest
```

## Settings

Everything lives in `.env` (see `.env.example`). The main ones:

- `POST_TIME=09:00` and `TIMEZONE=America/Denver`: when the daily puzzle goes up. If the bot was offline at post time, it posts as soon as it starts.
- `FORMAT=Timeless`: the only format offered for now. Legacy and Vintage boards are still in the code (`config.FORMATS`) but hidden (`config.SHOWN_FORMATS`), since the rules check and the card picker only know the Timeless Dimir Doomsday list.
- `CLAUDE_GENERATE_PUZZLES=true`: with a key, Claude writes boards in weekly batches. When fewer than `PUZZLE_QUEUE_LOW` (default 4) boards are waiting, the bot sends one Message Batches request for `PUZZLE_BATCH_SIZE` (default 10) boards. Batches cost half price and usually finish within an hour. The instructions every board shares sit in a cached system prompt. When the batch is done, the bot turns each answer into a board, has Doomfish look for a winning pile (about 30 seconds each), and queues only boards it can win, with the pile it found. Each day takes the oldest waiting board. If the queue is empty, the day gets a built-in board and the bot starts a top-up batch. Claude can only pick cards and timings the rules engine knows. The queue and Doomfish's answers live only in the bot's database on your server (`puzzle_queue` in `doomsday.db`), never in this repo or on the website.
- `CLAUDE_CHECKS=false`: Claude's pile walkthrough. Off by default because the rules engine checks every pile for free. Set it to `true` for a second opinion.
- `CLAUDE_MODEL=claude-opus-5-6`: the model for boards (and walkthroughs, if on). See costs below.
- `CLAUDE_EFFORT=medium`: how hard Claude thinks on walkthroughs. Boards always use `low`.
- `CLAUDE_CHECKS_PER_DAY=15`: a hard daily cap on walkthroughs if you turn them on. Each pile is checked at most once.

The daily puzzles are picked for having an idea in them. `tools/pick_boards.py` plays thousands of boards out with the compiled search and keeps the ones where the best pile scores at least 45, clearly beats every well-known pile (`stock.py`), and fits a theme:

| Theme | What makes it one |
|---|---|
| Wins this turn | The best pile wins on the spot, with two mana or less |
| Through hate | Something in play stops the usual piles |
| One answer | Nothing else comes within 12 points |
| Odd card | The best pile needs a card you rarely put in one, like Cauldron's Gift or Manamorphose |
| Patience | Waiting a turn longer beats going fast |
| Known counter | You know which counterspell they hold |
| Low life | You're at 3 or less |
| Nothing left | An empty hand, and one mana at most |

Every puzzle starts in a main phase, when Doomsday can be cast, and the line can go on from there through later phases and turns. That goes for random puzzles and Claude's boards too.

The themes take turns in no fixed pattern, with no opponent two days in a row and no answer again within two weeks. The list is in `deals.py`, about a year of it, so every server and browser agrees on the day's board. The post doesn't say which theme it is, because that would give a lot away. Run the tool again after changing the board generator, the deck lists or the rules. A day past the end of the list gets the first board that can be won. Random puzzles, and boards Claude writes, only have to reach `LEAST` (25) in `puzzles.py`; random ones must also beat the stock piles by `CLEVER` (8).

The card pools for the built-in generator are plain lists at the top of `doomsday_bot/puzzles.py`. Add or remove cards and opponents there. About 4 in 10 boards have Brainstorm in hand, on purpose: it's the spot the deck plays towards and makes the richest puzzles. `BRAINSTORM_CHANCE` in the same file sets how often, for Claude's boards too, since each one starts from a built-in board.

## Launch checklist

1. `python -m doomsday_bot --check` ends with "Ready to launch."
2. `/df setup #channel @moderators @puzzles` in your server says where the puzzles will go.
3. `/df post_now` posts the board.
4. Send a pile with `/pile`. It should show up in the channel, spoilered, with a verdict.
5. Tap **Appeal** on it, and check that a moderator gets the ping.
6. Restart the bot, and check that the buttons on that pile still work.

The bot copies its database to `backups/` every day and keeps the last seven. To go back to one, stop the bot and copy it over `doomsday.db` (delete `doomsday.db-wal` and `doomsday.db-shm` if they're there).

## Hosting and cost

The bot is one small Python process using about 150 MB of memory at its busiest, so give it 256 MB. Any of these work:

- **Free:** your own always-on PC or a Raspberry Pi; or a free-tier cloud VM such as Oracle Cloud's Always Free tier.
- **About $4 to $6 a month:** a small VPS from a provider like Hetzner or DigitalOcean. Check their current prices.

On a host that deploys from GitHub, the install command is `pip install -r requirements.txt` and the start command is `python main.py`. It needs no port or domain. Put `DISCORD_TOKEN` and `GUILD_IDS` in the host's environment variables. Give it storage that survives a redeploy and point `DB_PATH` at a file there (for example `/data/doomsday.db`), or every update wipes the points.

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

With the defaults, the bot sends one batch of about 10 board requests a week. Each request is roughly 3,000 tokens in and 1,000 out (including Claude's thinking at low effort). At the batch price for Claude Opus 5.6 ($2 in and $10 out per million tokens) that's about 1 to 2 cents a board, so roughly 15 cents a week, or well under $1 a month. Sonnet or Haiku cost less. The shared prompt is short, so caching saves little: the batch discount does most of the work. Without a key it costs nothing.

If you turn on Claude walkthroughs (`CLAUDE_CHECKS=true`), each one costs more because Claude thinks through every step. Rough figures:

| Model | Per walkthrough | 1 board plus 19 walkthroughs a day, per month |
|---|---|---|
| `claude-opus-5-6` (default) | about 6 to 7 cents | about $30 to $40 |
| `claude-sonnet-5-6` | about 3 cents | about $15 to $20 |
| `claude-haiku-5-5` | well under 1 cent | about $1 |

`CLAUDE_CHECKS_PER_DAY` sets the ceiling. Claude Opus 5.6 needs your Console organization to allow 30-day data retention; if yours uses zero data retention, set `CLAUDE_MODEL=claude-opus-5-5`.

## Project layout

```
doomsday_bot/
  __main__.py       start-up: python -m doomsday_bot
  bot.py            Discord: daily post, piles, buttons, slash commands
  service.py        game logic: submissions, the rules check's verdicts, appeals, moderator rulings, points
  clock.py          how soon a deck kills you when a pile gives it turns, from simulated games
  deals.py          which board each day gets, written by tools/pick_boards.py
  clock_weights.py  the numbers for that, written by research/weights.py
  clock_boards.py   the same for every board that was simulated, squeezed small
  odds.py           what the opponent might have, and how likely: the numbers behind the score
  scoring.py        pure vote and points rules
  solver.py         the website's Doomfish tab: boards from the form, and the search for the best piles (known good piles first, then every kind
                    of pile once, core cards first, dead cards counted as one). The page searches with fast/ instead, and this keeps the list
  analysis.py       why one pile is better than another, what each card is worth, the smallest change that helps, and the plan if they have an answer
  explain.py        puts a winning line into plain words: what each card does in it, and what breaks with another card there
  compiled.py       runs the compiled search for the bot
  fast.py           hands a board to the compiled search and turns the lines it finds back into steps
  puzzles.py        board generator and card pools
  engine.py         rules engine that checks piles (advice only)
  scryfall.py       card pictures and rules text from Scryfall
  metagame.py       Timeless metagame snapshot, decklists and credits
  sandbox.py        pretend server shared by the terminal sim and the web page
  sim.py            terminal simulator
  claude_client.py  optional Claude board writer and walkthrough
  db.py             SQLite storage
  config.py         settings from .env
fast/               the compiled pile search: search.cpp, the card tables made from the Python, and search.wasm for the page
docs/index.html     web sandbox (runs the Python above in the browser)
index.html          sends GitHub Pages visitors to docs/
tools/build_sandbox.py  copies the Python and the compiled search into the web page
tools/build_fast.py     builds the compiled search
tools/pick_boards.py    works out which board each day gets
tools/arena_ids.py      writes Arena's card numbers into the web page
tests/              pytest tests (no Discord or API key needed)
```
