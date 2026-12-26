# Dimir Doomsday: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 1.3 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/dimir_doomsday/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Dimir Doomsday - afailedturingtest (https://moxfield.com/decks/on_tlGI94ke813tdwk6yWA), from Metaconfluence's tier list: 4 Deathrite Shaman, 1 Narcomoeba, 2 Thassa's Oracle, 1 Demonic Tutor, 4 Doomsday, 3 Ponder, 1 Treasure Cruise, 1 Unearth, 4 Brainstorm, 1 Consider, 4 Dark Ritual, 4 Daze, 4 Force of Will, 4 Mystical Tutor, 1 Thought Scour, 1 Chrome Mox, 1 Breeding Pool, 1 Cavern of Souls, 4 Darkslick Shores, 2 Flooded Strand, 4 Polluted Delta, 2 Scalding Tarn, 1 Swamp, 1 Undercity Sewers, 4 Watery Grave.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 4 3 2 2 2 2 2 2 2 2 2 2 | 66 60 51 48 47 47 47 47 47 47 47 47 |
| 1 | normal | 3 2 0 0 0 0 0 0 0 0 0 0 | 58 48 38 34 32 32 31 31 31 31 31 31 | 88 87 82 80 76 75 73 72 72 71 71 71 |
| 2 | normal | 15 14 2 2 1 1 1 1 1 1 1 1 | 84 82 73 72 70 68 65 65 64 64 64 64 | 94 94 93 93 88 88 87 87 86 85 84 84 |
| 3 | normal | 22 22 6 5 2 2 2 2 2 2 2 2 | 81 80 64 63 61 60 52 52 52 51 50 50 | 92 92 91 91 80 80 79 79 78 77 72 72 |
| 4 | normal | 29 29 7 7 2 2 2 2 2 2 2 2 | 84 84 61 61 58 58 44 44 42 42 39 39 | 92 92 90 90 76 76 74 74 72 72 62 62 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 2 2 2 2 2 2 2 2 2 2 2 | 40 40 40 40 40 40 40 40 40 40 40 40 |
| 1 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 24 24 24 24 24 24 24 24 24 24 24 24 | 64 64 64 64 64 64 64 64 64 64 64 64 |
| 2 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 59 59 59 59 59 59 59 59 59 59 59 59 | 81 81 81 81 81 81 81 81 81 81 81 81 |
| 3 | post-board | 3 3 3 3 3 3 3 3 3 3 3 3 | 55 55 55 55 55 55 55 55 55 55 55 55 | 78 78 78 78 78 78 78 78 78 78 78 78 |
| 4 | post-board | 3 3 3 3 3 3 3 3 3 3 3 3 | 53 53 53 53 53 53 53 53 53 53 53 53 | 68 68 68 68 68 68 68 68 68 68 68 68 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 4 3 2 2 2 2 2 2 2 2 2 2 | 66 60 51 48 47 47 47 47 47 47 47 47 |
| 1 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 27 26 24 24 24 24 24 24 24 24 24 24 | 75 74 70 69 68 68 68 68 68 68 68 68 |
| 2 | their best creature is gone | 2 2 0 0 0 0 0 0 0 0 0 0 | 66 65 60 60 59 59 59 59 59 59 59 59 | 86 86 84 84 82 82 81 81 81 81 80 80 |
| 3 | their best creature is gone | 6 6 2 2 2 2 2 2 2 2 2 2 | 59 58 48 48 47 47 45 45 45 45 45 45 | 80 80 77 77 71 71 70 70 70 69 68 68 |
| 4 | their best creature is gone | 6 6 2 2 2 2 2 2 2 2 2 2 | 57 57 42 42 41 41 38 38 38 38 38 38 | 74 74 70 70 61 61 60 60 59 59 57 57 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 4 3 2 2 2 2 2 2 2 2 2 2 | 66 60 51 48 47 47 47 47 47 47 47 47 |
| 1 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 25 25 24 24 24 24 24 24 24 24 24 24 | 74 72 68 68 67 67 67 67 67 67 67 67 |
| 2 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 59 58 58 58 58 58 57 57 57 57 57 57 | 83 82 81 80 80 80 80 80 80 80 80 80 |
| 3 | their best two are gone | 2 2 2 2 2 2 2 2 2 2 2 2 | 48 48 46 46 46 46 46 46 46 46 46 46 | 73 73 70 70 68 68 68 68 68 68 68 68 |
| 4 | their best two are gone | 2 2 2 2 2 2 2 2 2 2 2 2 | 42 42 38 38 38 38 38 38 38 38 38 38 | 64 64 60 60 57 57 57 57 57 57 57 57 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 4 3 2 2 2 2 2 2 2 2 2 2 | 66 60 51 48 47 47 47 47 47 47 47 47 |
| 1 | 2 1 0 0 0 0 0 0 0 0 0 0 | 48 41 34 31 30 29 29 29 29 29 29 29 | 84 83 78 77 74 73 72 71 70 70 70 70 |
| 2 | 11 10 1 1 1 1 1 1 1 1 1 1 | 78 77 69 68 67 65 63 63 63 62 62 62 | 92 92 91 90 86 86 85 85 84 84 83 83 |
| 3 | 17 17 5 4 2 2 2 2 2 2 2 2 | 74 73 59 59 57 56 50 50 50 49 48 48 | 88 88 86 86 77 77 76 76 75 75 71 71 |
| 4 | 22 22 5 5 2 2 2 2 2 2 2 2 | 75 75 55 55 53 52 42 42 41 41 39 39 | 86 86 84 84 71 71 69 69 68 68 61 60 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 5.3, 4.8, 4.9, 5.0 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.45, 0.52, 0.61, 0.37 | 0.86, 0.86, 0.86, 0.86 | 1.0, 0.82, 0.78, 0.74 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Deathrite Shaman | 2, x1.49 | 3.5, x1.11 | 5.5, x1 |
| Narcomoeba | 1, x1.11 | 2, x1 | 3, x1.11 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.87 | 1.54 | 1.6 |
| post-board | 1.0, 1.0, 0.8, 1.06 | 1.0, 1.0, 0.96, 0.98 | 0.71, 0.76, 0.89, 1.0 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 0.4, 0.4 and 0.1 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 35, 39, 45, 58, 66 | 39, 43, 49, 62, 70 | 42, 48, 56, 67, 74 | 48, 52, 57, 69, 76 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 11, 12, 13, 16, 13 | 20, 21, 25, 29, 28 | 28, 27, 28, 34, 34 |
| Daze | 0, 31, 42, 58, 67 | 33, 42, 52, 64, 71 | 43, 50, 59, 68, 74 | 52, 55, 60, 70, 75 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 34, 16, 16, 13, 11 | 44, 29, 27, 24, 19 | 53, 36, 30, 29, 24 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 36, 40, 45, 55, 64 | 40, 44, 50, 60, 68 | 44, 49, 57, 66, 73 | 50, 54, 59, 68, 75 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 12, 12, 15, 16, 15 | 21, 22, 27, 29, 31 | 30, 29, 30, 34, 36 |
| Daze | 0, 32, 43, 56, 65 | 35, 42, 52, 62, 69 | 45, 51, 59, 67, 73 | 53, 56, 61, 69, 75 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 36, 16, 16, 14, 13 | 46, 28, 28, 24, 23 | 54, 36, 32, 27, 26 |
| Consign to Memory | 0, 18, 18, 24, 32 | 17, 18, 22, 28, 35 | 17, 20, 25, 31, 37 | 20, 22, 26, 32, 38 |
| Discard | 0, 0, 0, 0, 0 | 32, 12, 8, 7, 6 | 40, 20, 15, 13, 12 | 46, 27, 22, 20, 17 |

They could have stopped Doomsday itself in 63% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Deathrite Shaman, 1 Narcomoeba, 1 Unearth for 3 Thoughtseize, 2 Consign to Memory, 1 Veil of Summer. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- When their own Doomsday resolves, they win on their next turn if they have two mana, or the same turn with three blue mana and a card that draws.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Dimir Doomsday": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Dimir Doomsday" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 4 3 2 2 2 2 2 2 2 2 2 2 | 66 60 51 48 47 47 47 47 47 47 47 47 |
| 1 | second | taps out | no | 2 1 0 0 0 0 0 0 0 0 0 0 | 61 53 42 39 37 37 37 37 37 37 37 37 | 91 90 86 84 81 80 78 78 77 77 77 77 |
| 2 | second | taps out | no | 17 16 2 2 1 1 1 1 1 1 1 1 | 86 83 74 73 70 68 65 65 64 64 64 64 | 95 95 94 93 89 89 87 87 86 86 84 84 |
| 3 | second | taps out | no | 26 25 7 6 3 2 2 2 2 2 2 2 | 83 82 67 66 63 62 54 54 53 52 51 51 | 93 93 92 91 82 82 81 80 79 78 73 73 |
| 4 | second | taps out | no | 33 32 8 8 2 2 2 2 2 2 2 2 | 86 85 63 63 60 59 44 44 43 42 39 39 | 93 93 92 91 78 78 76 75 74 73 64 64 |
| 0 | first | taps out | no | all 0 | 4 3 2 2 2 2 2 2 2 2 2 2 | 67 60 52 48 47 47 47 47 47 47 47 47 |
| 1 | first | taps out | no | 1 1 0 0 0 0 0 0 0 0 0 0 | 53 45 34 31 30 29 29 29 29 29 29 29 | 86 85 80 78 74 73 71 70 70 70 70 70 |
| 2 | first | taps out | no | 13 11 1 1 0 0 0 0 0 0 0 0 | 80 77 67 65 63 61 59 58 58 58 58 58 | 92 92 90 90 85 84 83 82 82 81 79 79 |
| 3 | first | taps out | no | 21 20 4 4 2 2 2 2 2 2 2 2 | 78 77 61 60 57 55 49 48 48 47 46 46 | 91 91 89 88 79 79 77 77 75 74 70 70 |
| 4 | first | taps out | no | 28 27 6 6 2 1 1 1 1 1 1 1 | 81 80 60 59 57 56 43 43 42 41 39 39 | 90 90 89 88 76 75 74 73 72 71 63 63 |
| 0 | second | taps out | yes | all 0 | all 2 | all 40 |
| 1 | second | taps out | yes | all 0 | all 29 | all 71 |
| 2 | second | taps out | yes | all 0 | all 59 | all 81 |
| 3 | second | taps out | yes | all 3 | all 56 | all 78 |
| 4 | second | taps out | yes | all 3 | all 53 | all 71 |
| 0 | first | taps out | yes | all 0 | all 2 | all 41 |
| 1 | first | taps out | yes | all 0 | all 24 | all 63 |
| 2 | first | taps out | yes | all 0 | all 52 | all 76 |
| 3 | first | taps out | yes | all 1 | all 50 | all 73 |
| 4 | first | taps out | yes | all 2 | all 48 | all 68 |

Those games don't have their own Doomsday, already resolved, in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:

| Turns they'd had | They went | How often | 1 turn | 2 turns |
|---|---|---|---|---|
| 1 | second | 19% | all 12 | 92 91 91 91 91 91 91 91 91 91 91 91 |
| 2 | second | 51% | all 93 | 98 98 97 97 97 97 97 97 97 97 97 97 |
| 3 | second | 73% | 96 95 95 95 95 95 95 95 95 95 95 95 | 99 99 98 98 98 98 98 98 98 98 98 98 |
| 4 | second | 60% | 93 92 91 91 91 91 91 91 91 91 91 91 | 98 98 97 97 96 96 96 96 96 96 96 96 |
| 1 | first | 15% | all 9 | 86 85 85 85 85 85 85 85 85 85 85 85 |
| 2 | first | 44% | all 89 | 96 96 95 95 95 95 95 95 95 95 95 95 |
| 3 | first | 69% | 93 93 92 92 92 92 92 92 92 92 92 92 | 98 97 97 96 96 96 96 96 96 96 96 96 |
| 4 | first | 58% | 90 89 88 87 87 87 87 87 87 87 87 87 | 97 97 95 95 94 94 94 93 93 93 93 93 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 13 13 10 10 10 10 10 10 10 10 10 10 | 65 62 51 49 48 47 46 46 46 46 46 46 |
| nothing | 2 | all 0 | 30 30 26 26 26 26 26 26 26 26 26 26 | 79 78 67 67 66 65 63 63 63 63 63 63 |
| nothing | 3 | all 2 | 41 41 37 37 37 37 37 37 37 37 37 37 | 85 85 75 75 74 74 72 72 72 71 71 71 |
| nothing | 4 | all 6 | 52 52 47 47 47 47 47 47 47 47 47 47 | 89 89 80 80 79 79 77 77 77 77 77 77 |
| Deathrite Shaman | 1 | all 0 | 90 73 39 28 24 23 23 23 23 23 23 23 | 100 98 93 88 73 70 66 61 59 58 58 57 |
| Narcomoeba | 1 | all 0 | 45 44 14 13 11 11 11 11 11 11 11 11 | 100 73 73 67 64 51 50 49 48 47 47 47 |
| Deathrite Shaman | 2 | all 2 | 94 87 55 46 37 36 35 35 35 35 35 35 | 100 100 98 96 82 81 79 76 71 70 70 69 |
| Narcomoeba | 2 | all 0 | 59 59 31 31 26 26 26 26 26 26 26 26 | 100 83 83 79 79 68 67 66 65 63 63 63 |
| Deathrite Shaman | 3 | all 5 | 96 92 64 57 47 46 45 45 45 45 45 45 | 100 100 99 98 87 87 85 83 77 77 76 76 |
| Narcomoeba | 3 | all 2 | 67 67 43 43 38 38 38 38 38 38 38 38 | 100 89 89 87 87 78 78 77 77 74 74 74 |
| Deathrite Shaman | 4 | all 14 | 98 96 70 67 54 53 52 52 52 52 52 52 | 100 100 99 99 90 89 88 87 80 80 80 79 |
| Narcomoeba | 4 | all 7 | 75 75 55 55 50 50 50 50 50 50 50 50 | 100 92 92 90 90 82 82 80 80 78 78 78 |
| Deathrite Shaman + Deathrite Shaman | 1 | 98 77 0 0 0 0 0 0 0 0 0 0 | 100 100 98 88 66 43 27 24 24 24 24 24 | 100 100 100 100 99 97 93 88 81 73 65 62 |
| Deathrite Shaman + Narcomoeba | 1 | 98 0 0 0 0 0 0 0 0 0 0 0 | 100 100 89 72 40 28 23 23 23 23 23 23 | 100 100 100 100 98 92 87 74 71 67 63 60 |
| Deathrite Shaman + Deathrite Shaman | 2 | 100 96 3 3 3 3 3 3 3 3 3 3 | 100 100 98 96 85 68 44 41 38 38 38 38 | 100 100 100 100 100 99 98 97 94 89 77 76 |
| Deathrite Shaman + Narcomoeba | 2 | 100 2 2 2 2 2 2 2 2 2 2 2 | 100 100 95 88 57 47 38 37 37 37 37 37 | 100 100 100 100 100 98 97 83 82 79 76 71 |
| Deathrite Shaman + Deathrite Shaman | 3 | 100 99 9 9 9 9 9 9 9 9 9 9 | 100 100 99 97 90 79 55 51 47 47 47 47 | 100 100 100 100 100 100 100 99 97 94 84 83 |
| Deathrite Shaman + Narcomoeba | 3 | 100 6 6 6 6 6 6 6 6 6 6 6 | 100 100 96 92 65 58 48 47 46 46 46 46 | 100 100 100 100 100 99 98 88 88 86 84 78 |
| Deathrite Shaman + Deathrite Shaman | 4 | 100 100 19 19 19 19 19 19 19 19 19 19 | 100 100 99 98 94 89 64 61 55 55 55 55 | 100 100 100 100 100 100 100 99 99 97 87 86 |
| Deathrite Shaman + Narcomoeba | 4 | 100 14 14 14 14 14 14 14 14 14 14 14 | 100 100 98 96 71 67 56 55 53 53 53 53 | 100 100 100 100 100 99 99 90 90 88 87 81 |
