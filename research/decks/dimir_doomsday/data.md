# Dimir Doomsday: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 0.8 million simulated games. This is game 1: post-board games, where they mulligan for hate or a counterspell, are in `post_board/data.md`. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/dimir_doomsday/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Timeless Dimir Doomsday w Primer - afailedturingtest (https://moxfield.com/decks/EEC2ujtZhU-UTp2kmPdfJQ), from Metaconfluence's tier list: 4 Deathrite Shaman, 2 Thassa's Oracle, 1 Demonic Tutor, 4 Doomsday, 3 Ponder, 1 Treasure Cruise, 1 Unearth, 4 Brainstorm, 1 Consider, 4 Dark Ritual, 4 Daze, 4 Force of Will, 4 Mystical Tutor, 1 Thought Scour, 2 Chrome Mox, 1 Breeding Pool, 1 Cavern of Souls, 4 Darkslick Shores, 2 Flooded Strand, 4 Polluted Delta, 2 Scalding Tarn, 1 Swamp, 1 Undercity Sewers, 4 Watery Grave.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. Doomfish reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 6 5 4 4 4 4 4 4 4 4 4 4 | 69 63 54 51 50 50 50 50 50 50 50 50 |
| 1 | normal | 3 2 0 0 0 0 0 0 0 0 0 0 | 60 51 40 36 35 34 34 34 33 33 33 33 | 89 87 83 81 77 76 74 73 73 72 72 72 |
| 2 | normal | 15 14 2 2 1 1 1 1 1 1 1 1 | 84 82 72 71 69 68 64 64 64 64 63 63 | 94 94 93 92 87 87 86 86 85 84 83 82 |
| 3 | normal | 23 22 6 5 2 2 2 2 2 2 2 2 | 80 80 62 62 60 58 50 49 49 48 47 47 | 92 92 90 90 79 79 78 77 76 76 70 70 |
| 4 | normal | 28 28 7 7 2 2 2 2 2 2 2 2 | 85 85 61 60 58 57 43 43 42 42 39 39 | 92 92 90 90 75 75 73 72 70 70 61 61 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 6 5 4 4 4 4 4 4 4 4 4 4 | 69 63 54 51 50 50 50 50 50 50 50 50 |
| 1 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 29 28 26 26 26 26 26 26 26 26 26 26 | 76 75 71 70 69 69 69 69 69 69 68 68 |
| 2 | their best creature is gone | 2 2 0 0 0 0 0 0 0 0 0 0 | 65 64 60 59 59 59 58 58 58 58 58 58 | 85 85 83 83 81 80 80 80 80 80 79 79 |
| 3 | their best creature is gone | 5 5 2 2 2 2 2 2 2 2 2 2 | 56 56 47 46 46 46 44 44 44 44 44 44 | 78 78 76 76 69 69 69 68 68 68 67 67 |
| 4 | their best creature is gone | 6 6 2 2 2 2 2 2 2 2 2 2 | 56 55 41 41 40 40 37 37 37 37 37 37 | 73 73 69 69 60 60 59 59 58 58 56 56 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 6 5 4 4 4 4 4 4 4 4 4 4 | 69 63 54 51 50 50 50 50 50 50 50 50 |
| 1 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 26 26 25 25 25 25 25 25 25 25 25 25 | 74 73 69 69 68 68 68 68 68 68 68 68 |
| 2 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 58 58 57 57 57 57 57 57 57 57 57 57 | 81 81 79 79 79 79 79 79 79 79 79 79 |
| 3 | their best two are gone | 2 2 2 2 2 2 2 2 2 2 2 2 | 46 46 44 44 44 44 44 44 44 44 44 44 | 71 71 68 68 66 66 66 66 66 66 66 66 |
| 4 | their best two are gone | 2 2 2 2 2 2 2 2 2 2 2 2 | 41 41 37 37 37 37 37 37 37 37 37 37 | 64 64 59 59 57 57 57 57 57 57 56 56 |

What Doomfish ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 6 5 4 4 4 4 4 4 4 4 4 4 | 69 63 54 51 50 50 50 50 50 50 50 50 |
| 1 | 2 1 0 0 0 0 0 0 0 0 0 0 | 51 44 36 33 32 32 31 31 31 31 31 31 | 85 83 79 78 75 74 73 72 71 71 71 71 |
| 2 | 11 10 2 1 1 1 1 1 1 1 1 1 | 78 76 68 67 66 65 62 62 62 62 62 62 | 91 91 90 89 85 85 84 84 83 83 82 81 |
| 3 | 17 17 4 4 2 2 2 2 2 2 2 2 | 73 72 57 57 55 55 48 48 47 47 46 46 | 88 88 86 85 76 76 75 75 74 73 69 69 |
| 4 | 21 21 5 5 2 2 2 2 2 2 2 2 | 75 75 55 54 52 52 41 41 40 40 38 38 | 86 86 83 83 70 70 68 68 67 66 59 59 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 5.1, 4.6, 4.5, 4.5 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.52, 0.58, 0.67, 0.55 | 0.82, 0.95, 0.95, 0.82 | 1.0, 0.95, 0.86, 0.82 |

### If you aim Thought Scour at them

It puts two more cards in their graveyard. These are the same games with and without those cards, right after Doomsday: how often they've killed you, in percent. The full data is in `scour.csv`.

| Game | Your life | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 1 | 4 | 7.5 to 7.8 | 64.0 to 64.1 | 90.0 to 90.1 |
| 1 | 6 | 1.0 to 1.4 | 50.0 to 51.8 | 85.9 to 86.6 |
| 1 | 8 | 0.5 to 0.8 | 47.4 to 49.8 | 80.0 to 81.5 |
| 1 | 11 | 0.5 to 0.8 | 45.0 to 47.8 | 77.3 to 79.2 |
| post-board | 4 | 0.1 to 0.1 | 30.9 to 31.2 | 60.4 to 61.2 |
| post-board | 6 | 0.1 to 0.1 | 30.9 to 31.2 | 60.4 to 61.2 |
| post-board | 8 | 0.1 to 0.1 | 30.9 to 31.2 | 60.4 to 61.2 |
| post-board | 11 | 0.1 to 0.1 | 30.9 to 31.2 | 60.4 to 61.2 |

## When you list their board

With three or fewer permanents that hurt you, Doomfish uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Deathrite Shaman | 2, x1.35 | 3, x1.11 | 5.5, x0.74 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.83 | 1.54 | 1.62 |

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 35, 37, 41, 53, 60 | 37, 40, 46, 58, 64 | 40, 44, 52, 63, 69 | 45, 48, 54, 65, 72 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 11, 11, 13, 14, 11 | 19, 20, 23, 26, 27 | 26, 25, 27, 31, 33 |
| Daze | 0, 30, 40, 54, 61 | 33, 40, 50, 61, 65 | 42, 49, 57, 66, 69 | 51, 54, 59, 67, 71 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 34, 15, 15, 12, 10 | 43, 27, 26, 23, 19 | 52, 34, 29, 27, 24 |

They could have stopped Doomsday itself in 59% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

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
- When their own Doomsday resolves, they win on their next turn if they have two mana, or the same turn with three blue mana and a card that draws.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Dimir Doomsday": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Dimir Doomsday" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 0 | second | taps out | all 0 | 6 5 4 4 4 4 4 4 4 4 4 4 | 69 63 54 51 50 50 50 50 50 50 50 50 |
| 1 | second | taps out | 2 2 0 0 0 0 0 0 0 0 0 0 | 63 56 45 41 40 39 39 39 39 39 39 39 | 91 90 86 85 82 80 79 78 78 78 77 77 |
| 2 | second | taps out | 17 16 3 2 1 1 1 1 1 1 1 1 | 85 83 74 73 70 68 65 65 65 64 64 64 | 95 95 93 93 88 88 87 87 86 85 84 83 |
| 3 | second | taps out | 28 26 7 6 3 3 3 3 3 3 3 3 | 82 81 65 64 62 60 51 51 50 49 48 48 | 93 93 91 91 81 81 80 79 78 77 71 71 |
| 4 | second | taps out | 32 32 9 8 3 3 2 2 2 2 2 2 | 85 85 64 63 60 59 45 45 44 43 40 40 | 93 93 91 91 78 78 76 75 73 73 64 63 |
| 0 | first | taps out | all 0 | 6 5 4 4 4 4 4 4 4 4 4 4 | 69 63 54 51 50 50 49 49 49 49 49 49 |
| 1 | first | taps out | 1 1 0 0 0 0 0 0 0 0 0 0 | 55 47 36 33 32 31 31 31 31 31 31 31 | 87 85 81 79 75 73 72 71 71 70 70 70 |
| 2 | first | taps out | 12 11 1 1 0 0 0 0 0 0 0 0 | 80 77 66 65 63 61 58 58 58 58 57 57 | 92 92 90 89 83 83 82 81 80 80 78 78 |
| 3 | first | taps out | 21 20 4 3 1 1 1 1 1 1 1 1 | 78 77 60 59 56 55 48 47 46 46 45 45 | 91 91 89 89 78 78 77 76 75 74 69 69 |
| 4 | first | taps out | 26 25 6 5 2 1 1 1 1 1 1 1 | 82 82 60 59 56 55 43 42 41 41 39 39 | 91 90 89 88 74 74 73 72 70 70 62 62 |

Those games don't have their own Doomsday, already resolved, in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:

| Turns they'd had | They went | How often | 1 turn | 2 turns |
|---|---|---|---|---|
| 1 | second | 19% | 23 23 22 22 22 22 22 22 22 22 22 22 | 93 93 93 93 93 92 92 92 92 92 92 92 |
| 2 | second | 52% | all 95 | all 98 |
| 3 | second | 72% | 96 96 95 95 95 95 95 95 95 95 95 95 | 99 99 98 98 98 98 98 98 98 98 98 98 |
| 4 | second | 56% | 94 93 92 92 92 92 92 92 92 92 92 92 | 99 98 98 97 97 97 97 97 97 97 97 97 |
| 1 | first | 15% | all 17 | all 88 |
| 2 | first | 45% | all 91 | 97 97 96 96 96 96 96 96 96 96 96 96 |
| 3 | first | 67% | 94 93 93 93 93 93 93 93 93 93 93 93 | 98 98 97 97 97 97 97 97 97 97 97 97 |
| 4 | first | 55% | 92 91 90 89 89 89 89 89 89 89 89 89 | 98 97 96 96 95 95 95 94 94 94 94 94 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 14 14 11 11 11 11 11 11 11 11 11 11 | 66 64 51 50 49 48 47 47 47 47 47 47 |
| nothing | 2 | all 0 | 32 31 27 27 26 26 26 26 26 26 26 26 | 80 79 68 68 67 66 64 64 64 64 64 64 |
| nothing | 3 | all 3 | 44 44 39 39 39 39 39 39 39 39 39 39 | 86 86 77 77 76 75 73 73 73 73 73 73 |
| nothing | 4 | all 8 | 54 54 50 50 49 49 49 49 49 49 49 49 | 89 89 81 81 80 80 78 78 78 78 78 78 |
| Deathrite Shaman | 1 | all 0 | 90 76 41 30 25 24 24 24 24 24 24 24 | 100 98 94 89 74 72 67 63 60 60 59 59 |
| Deathrite Shaman | 2 | all 2 | 95 88 57 48 39 38 37 37 37 37 37 37 | 100 100 98 96 83 82 80 77 72 71 70 70 |
| Deathrite Shaman | 3 | all 7 | 97 93 64 58 48 46 46 46 46 46 46 46 | 100 100 99 98 87 87 85 83 77 77 76 76 |
| Deathrite Shaman | 4 | all 15 | 98 96 71 68 55 55 53 53 53 53 53 53 | 100 100 100 99 90 89 88 87 81 81 80 80 |
| Deathrite Shaman + Deathrite Shaman | 1 | 98 80 0 0 0 0 0 0 0 0 0 0 | 100 100 98 90 70 47 28 25 25 25 25 25 | 100 100 100 100 99 97 94 89 83 75 66 63 |
| Deathrite Shaman + Deathrite Shaman | 2 | 100 96 4 4 4 4 4 4 4 4 4 4 | 100 100 99 96 86 70 47 43 40 40 40 40 | 100 100 100 100 100 100 99 97 94 89 78 77 |
| Deathrite Shaman + Deathrite Shaman | 3 | 100 99 10 10 10 10 10 10 10 10 10 10 | 100 100 99 98 92 82 57 54 50 50 50 50 | 100 100 100 100 100 100 100 99 98 95 85 84 |
| Deathrite Shaman + Deathrite Shaman | 4 | 100 100 19 19 19 19 19 19 19 19 19 19 | 100 100 99 98 95 90 65 62 56 55 55 55 | 100 100 100 100 100 100 100 100 99 98 87 86 |
