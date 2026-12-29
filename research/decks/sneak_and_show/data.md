# Sneak and Show: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 1.4 million simulated games. This is game 1: post-board games, where they mulligan for hate or a counterspell, are in `post_board/data.md`. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/sneak_and_show/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Sneak and Show - Novos (https://moxfield.com/decks/Kmy0m8MjcU26FAwU-B1W_A), from Metaconfluence's tier list: 4 Atraxa, Grand Unifier, 4 Emrakul, the Aeons Torn, 4 Ponder, 4 Show and Tell, 4 Stock Up, 4 Brainstorm, 4 Force of Will, 2 Mystical Tutor, 1 Sink into Stupor, 4 Chrome Mox, 2 Vexing Bauble, 2 Omniscience, 4 Sneak Attack, 4 Ancient Tomb, 1 Island, 1 Misty Rainforest, 1 Mountain, 1 Polluted Delta, 4 Scalding Tarn, 4 Steam Vents, 1 Thundering Falls.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. Doomfish reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 49 49 49 49 49 37 37 37 37 37 37 37 |
| 1 | normal | 4 4 4 4 4 4 4 4 4 4 4 4 | 41 41 41 41 41 30 30 30 30 30 30 30 | 72 72 72 72 72 66 66 66 66 66 66 66 |
| 2 | normal | 19 19 19 19 19 15 15 15 15 15 15 15 | 66 66 66 66 66 56 56 56 56 56 56 56 | 82 82 82 82 82 79 79 79 79 79 79 79 |
| 3 | normal | 48 48 48 48 48 40 40 40 40 40 40 40 | 73 73 73 73 73 67 67 67 67 67 67 67 | 82 82 82 82 82 80 80 80 80 80 80 80 |
| 4 | normal | 46 46 46 46 46 38 38 38 38 38 38 38 | 64 64 64 64 64 58 58 58 58 58 58 58 | 75 75 75 75 75 71 71 71 71 71 71 71 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 49 49 49 49 49 37 37 37 37 37 37 37 |
| 1 | their best creature is gone | 4 4 4 4 4 4 4 4 4 4 4 4 | 41 41 41 41 41 30 30 30 30 30 30 30 | 73 73 73 73 73 66 66 66 66 66 66 66 |
| 2 | their best creature is gone | 20 20 20 20 20 15 15 15 15 15 15 15 | 67 67 67 67 67 57 57 57 57 57 57 57 | 83 83 83 83 83 80 80 80 80 80 80 80 |
| 3 | their best creature is gone | 48 48 48 48 48 40 40 40 40 40 40 40 | 73 73 73 73 73 68 68 68 68 68 68 68 | 83 83 83 83 83 80 80 80 80 80 80 80 |
| 4 | their best creature is gone | 46 46 46 46 46 39 39 39 39 39 39 39 | 64 64 64 64 64 59 59 59 59 59 59 59 | 76 76 76 76 76 72 72 72 72 72 72 72 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 49 49 49 49 49 37 37 37 37 37 37 37 |
| 1 | their best two are gone | 4 4 4 4 4 4 4 4 4 4 4 4 | 41 41 41 41 41 30 30 30 30 30 30 30 | 73 73 73 73 73 66 66 66 66 66 66 66 |
| 2 | their best two are gone | 20 20 20 20 20 15 15 15 15 15 15 15 | 67 67 67 67 67 56 56 56 56 56 56 56 | 83 83 83 83 83 79 79 79 79 79 79 79 |
| 3 | their best two are gone | 48 48 48 48 48 40 40 40 40 40 40 40 | 73 73 73 73 73 68 68 68 68 68 68 68 | 83 83 83 83 83 80 80 80 80 80 80 80 |
| 4 | their best two are gone | 46 46 46 46 46 39 39 39 39 39 39 39 | 64 64 64 64 64 59 59 59 59 59 59 59 | 75 75 75 75 75 71 71 71 71 71 71 71 |

What Doomfish ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 49 49 49 49 49 37 37 37 37 37 37 37 |
| 1 | 4 4 4 4 4 4 4 4 4 4 4 4 | 41 41 41 41 41 30 30 30 30 30 30 30 | 73 73 73 73 73 66 66 66 66 66 66 66 |
| 2 | 19 19 19 19 19 15 15 15 15 15 15 15 | 67 67 67 67 67 57 57 57 57 57 57 57 | 83 83 83 83 83 79 79 79 79 79 79 79 |
| 3 | 48 48 48 48 48 40 40 40 40 40 40 40 | 73 73 73 73 73 67 67 67 67 67 67 67 | 83 83 83 83 83 80 80 80 80 80 80 80 |
| 4 | 46 46 46 46 46 39 39 39 39 39 39 39 | 64 64 64 64 64 59 59 59 59 59 59 59 | 75 75 75 75 75 71 71 71 71 71 71 71 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.7, 5.6, 5.1, 4.5, 4.1 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.28, 0.78, 1.16, 1.42 | 0.9, 1.05, 1.35, 1.42 | 1.0, 1.22, 1.42, 1.35 |

### If you aim Thought Scour at them

It puts two more cards in their graveyard. These are the same games with and without those cards, right after Doomsday: how often they've killed you, in percent. The full data is in `scour.csv`.

| Game | Your life | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 1 | 4 | 16.6 to 16.6 | 55.2 to 55.3 | 77.9 to 78.1 |
| 1 | 6 | 16.6 to 16.6 | 55.2 to 55.3 | 77.9 to 78.1 |
| 1 | 8 | 13.3 to 13.4 | 45.2 to 45.4 | 72.9 to 73.1 |
| 1 | 11 | 13.3 to 13.4 | 45.2 to 45.4 | 72.9 to 73.1 |
| post-board | 4 | 12.8 to 12.8 | 46.1 to 46.1 | 68.1 to 68.1 |
| post-board | 6 | 12.8 to 12.8 | 46.1 to 46.1 | 68.1 to 68.1 |
| post-board | 8 | 10.3 to 10.3 | 37.1 to 37.1 | 62.9 to 62.9 |
| post-board | 11 | 10.3 to 10.3 | 37.1 to 37.1 | 62.9 to 62.9 |

### If Show and Tell is a dead card for them

With a Thassa's Oracle in your hand and two cards or fewer in your library (one more for each Narcomoeba you have), their Show and Tell wins you the game. This is how much of their chance of killing you is left when that's so for the last one, two or three of the turns you give them. The full data is in `show_and_tell.csv`.

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 1 | 3% | 82%, 21% | 95%, 75%, 50% |
| 2 | 51% | 94%, 60% | 98%, 90%, 71% |
| 3 or more | 87% | 98%, 85% | 100%, 95%, 86% |

## When you list their board

With three or fewer permanents that hurt you, Doomfish uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Atraxa, Grand Unifier | 7, x0.67 | 14, x1 | 14, x1 |
| Emrakul, the Aeons Torn | 14, x1 | 14, x1 | 14, x1 |
| Sneak Attack | 0, x1 | 0, x1 | 0, x1.11 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.36 | 1.68 | 1.74 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 0.2, 0.0 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 33, 38, 44, 50, 53 | 42, 47, 53, 60, 64 | 50, 53, 60, 68, 70 | 55, 58, 66, 73, 75 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 18, 20, 22, 29, 31 | 33, 33, 38, 47, 47 | 42, 43, 50, 58, 57 |
| Bounce | 0, 0, 5, 8, 10 | 1, 5, 6, 10, 12 | 6, 6, 7, 12, 14 | 7, 7, 9, 14, 16 |


And how often they can still cast that removal after a turn spent killing you as fast as they can (`open.csv`):

| Card | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|
| Bounce | 0, 4, 12, 27, 47 | 4, 11, 22, 43, 62 | 10, 23, 38, 60, 72 |

They could have stopped Doomsday itself in 44% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. Doomfish counts them if Bowmasters is already in play.
- Show and Tell also lets you put a card in. With a Thassa's Oracle in hand and few enough cards left, you'd win on their turn, so Doomfish counts Show and Tell as a dead card for them then. show_and_tell.csv has how much that slows them down.
- Casting Emrakul with Omniscience counts as a win, because they attack for 15 on the extra turn.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Sneak and Show": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Sneak and Show" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 0 | second | taps out | all 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 49 49 49 49 49 37 37 37 37 37 37 37 |
| 1 | second | taps out | 6 6 6 6 6 5 5 5 5 5 5 5 | 49 49 49 49 49 36 36 36 36 36 36 36 | 80 80 80 80 80 74 74 74 74 74 74 74 |
| 2 | second | taps out | 22 22 22 22 22 17 17 17 17 17 17 17 | 70 70 70 70 70 60 60 60 60 60 60 60 | 85 85 85 85 85 82 82 82 82 82 82 82 |
| 3 | second | taps out | 46 46 46 46 46 38 38 38 38 38 38 38 | 71 71 71 71 71 65 65 65 65 65 65 65 | 81 81 81 81 81 79 79 79 79 79 79 79 |
| 4 | second | taps out | 44 44 44 44 44 36 36 36 36 36 36 36 | 63 63 63 63 63 58 58 58 58 58 58 58 | 76 76 76 76 76 72 72 72 72 72 72 72 |
| 0 | first | taps out | all 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 50 50 50 50 50 38 38 38 38 38 38 38 |
| 1 | first | taps out | all 3 | 36 36 36 36 36 25 25 25 25 25 25 25 | 70 70 70 70 70 62 62 62 62 62 62 62 |
| 2 | first | taps out | 14 14 14 14 14 11 11 11 11 11 11 11 | 60 60 60 60 60 50 50 50 50 50 50 50 | 78 78 78 78 78 74 74 74 74 74 74 74 |
| 3 | first | taps out | 37 37 37 37 37 31 31 31 31 31 31 31 | 65 65 65 65 65 59 59 59 59 59 59 59 | 78 78 78 78 78 74 74 74 74 74 74 74 |
| 4 | first | taps out | 38 38 38 38 38 31 31 31 31 31 31 31 | 60 60 60 60 60 55 55 55 55 55 55 55 | 74 74 74 74 74 70 70 70 70 70 70 70 |

Those games don't have Atraxa, Emrakul or Omniscience in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:

| Turns they'd had | They went | How often | 1 turn | 2 turns |
|---|---|---|---|---|
| 1 | second | 2% | 100 100 100 100 100 63 63 63 63 63 63 63 | all 100 |
| 2 | second | 33% | 100 100 100 100 100 70 70 70 70 70 70 70 | all 100 |
| 3 | second | 56% | 100 100 100 100 100 84 84 84 84 84 84 84 | all 100 |
| 4 | second | 54% | 98 98 98 98 98 82 82 82 82 82 82 82 | all 98 |
| 1 | first | 1% | 100 100 100 100 100 61 61 61 61 61 61 61 | all 100 |
| 2 | first | 25% | 100 100 100 100 100 67 67 67 67 67 67 67 | all 100 |
| 3 | first | 47% | 99 99 99 99 99 80 80 80 80 80 80 80 | all 99 |
| 4 | first | 49% | 98 98 98 98 98 82 82 82 82 82 82 82 | all 98 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 1 | 14 14 14 14 14 9 9 9 9 9 9 9 | 45 45 45 45 45 36 36 36 36 36 36 36 |
| nothing | 2 | 4 4 4 4 4 3 3 3 3 3 3 3 | 39 39 39 39 39 29 29 29 29 29 29 29 | 66 66 66 66 66 59 59 59 59 59 59 59 |
| nothing | 3 | 15 15 15 15 15 10 10 10 10 10 10 10 | 56 56 56 56 56 46 46 46 46 46 46 46 | 73 73 73 73 73 69 69 69 69 69 69 69 |
| nothing | 4 | 27 27 27 27 27 19 19 19 19 19 19 19 | 64 64 64 64 64 55 55 55 55 55 55 55 | 78 78 78 78 78 75 75 75 75 75 75 75 |
| Sneak Attack | 1 | 44 44 44 44 44 29 29 29 29 29 29 29 | 68 68 68 68 68 59 59 59 59 59 59 59 | 81 81 81 81 81 76 76 76 76 76 76 76 |
| Atraxa, Grand Unifier | 1 | 100 100 100 100 100 0 0 0 0 0 0 0 | all 100 | all 100 |
| Emrakul, the Aeons Torn | 1 | all 100 | all 100 | all 100 |
| Sneak Attack | 2 | 60 60 60 60 60 43 43 43 43 43 43 43 | 77 77 77 77 77 70 70 70 70 70 70 70 | 85 85 85 85 85 81 81 81 81 81 81 81 |
| Atraxa, Grand Unifier | 2 | 100 100 100 100 100 3 3 3 3 3 3 3 | all 100 | all 100 |
| Emrakul, the Aeons Torn | 2 | all 100 | all 100 | all 100 |
| Sneak Attack | 3 | 71 71 71 71 71 56 56 56 56 56 56 56 | 83 83 83 83 83 77 77 77 77 77 77 77 | 88 88 88 88 88 84 84 84 84 84 84 84 |
| Atraxa, Grand Unifier | 3 | 100 100 100 100 100 10 10 10 10 10 10 10 | all 100 | all 100 |
| Emrakul, the Aeons Torn | 3 | all 100 | all 100 | all 100 |
| Sneak Attack | 4 | 76 76 76 76 76 65 65 65 65 65 65 65 | 84 84 84 84 84 79 79 79 79 79 79 79 | 88 88 88 88 88 85 85 85 85 85 85 85 |
| Atraxa, Grand Unifier | 4 | 100 100 100 100 100 18 18 18 18 18 18 18 | all 100 | all 100 |
| Emrakul, the Aeons Torn | 4 | all 100 | all 100 | all 100 |
| Sneak Attack + Sneak Attack | 1 | 44 44 44 44 44 29 29 29 29 29 29 29 | 68 68 68 68 68 58 58 58 58 58 58 58 | 80 80 80 80 80 76 76 76 76 76 76 76 |
| Sneak Attack + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 26 26 26 26 26 26 26 | all 100 | all 100 |
| Sneak Attack + Emrakul, the Aeons Torn | 1 | all 100 | all 100 | all 100 |
| Atraxa, Grand Unifier + Emrakul, the Aeons Torn | 1 | all 100 | all 100 | all 100 |
| Sneak Attack + Sneak Attack | 2 | 61 61 61 61 61 43 43 43 43 43 43 43 | 79 79 79 79 79 72 72 72 72 72 72 72 | 86 86 86 86 86 82 82 82 82 82 82 82 |
| Sneak Attack + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 37 37 37 37 37 37 37 | all 100 | all 100 |
| Sneak Attack + Emrakul, the Aeons Torn | 2 | all 100 | all 100 | all 100 |
| Atraxa, Grand Unifier + Emrakul, the Aeons Torn | 2 | all 100 | all 100 | all 100 |
| Sneak Attack + Sneak Attack | 3 | 72 72 72 72 72 57 57 57 57 57 57 57 | 83 83 83 83 83 78 78 78 78 78 78 78 | 88 88 88 88 88 85 85 85 85 85 85 85 |
| Sneak Attack + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 45 45 45 45 45 45 45 | all 100 | all 100 |
| Sneak Attack + Emrakul, the Aeons Torn | 3 | all 100 | all 100 | all 100 |
| Atraxa, Grand Unifier + Emrakul, the Aeons Torn | 3 | all 100 | all 100 | all 100 |
| Sneak Attack + Sneak Attack | 4 | 76 76 76 76 76 65 65 65 65 65 65 65 | 84 84 84 84 84 80 80 80 80 80 80 80 | 89 89 89 89 89 86 86 86 86 86 86 86 |
| Sneak Attack + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 51 51 51 51 51 51 51 | all 100 | all 100 |
| Sneak Attack + Emrakul, the Aeons Torn | 4 | all 100 | all 100 | all 100 |
| Atraxa, Grand Unifier + Emrakul, the Aeons Torn | 4 | all 100 | all 100 | all 100 |
