# UBx Tempo: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 5.4 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/ubx_tempo/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

UBx Tempo - Chestheir (https://moxfield.com/decks/RGnbufjtwUGoHLoqHbsNEA), from Metaconfluence's tier list: 4 Deathrite Shaman, 4 Hydroponics Architect, 4 Orcish Bowmasters, 3 Psychic Frog, 2 Tamiyo, Inquisitive Student, 1 Bloodchief's Thirst, 3 Ponder, 3 Treasure Cruise, 4 Brainstorm, 4 Daze, 4 Fatal Push, 4 Force of Will, 1 Breeding Pool, 1 Island, 3 Misty Rainforest, 4 Polluted Delta, 2 Scalding Tarn, 4 Strip Mine, 1 Swamp, 1 Undercity Sewers, 3 Watery Grave.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 84 69 60 44 35 20 7 1 0 0 0 0 |
| 1 | normal | 9 8 6 5 5 4 4 2 1 1 0 0 | 84 69 58 44 33 20 10 6 6 5 4 2 | 97 94 92 86 79 72 64 53 43 32 23 16 |
| 2 | normal | 71 58 46 37 27 15 7 4 3 1 0 0 | 96 94 88 83 75 69 57 49 37 28 19 12 | 99 98 97 96 93 91 88 84 80 76 69 63 |
| 3 | normal | 89 81 70 60 52 42 29 17 8 4 2 1 | 98 97 93 92 87 85 77 74 65 60 51 44 | 100 99 99 98 96 95 94 92 90 88 83 80 |
| 4 | normal | 93 87 79 71 63 57 50 42 31 19 9 3 | 99 98 96 95 92 90 85 83 77 74 67 63 | 100 100 99 99 98 97 97 95 94 92 90 88 |
| 0 | keeps Fatal Push up | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 53 42 35 27 21 12 4 0 0 0 0 0 |
| 1 | keeps Fatal Push up | 5 4 3 3 2 2 2 1 1 0 0 0 | 53 42 35 26 19 12 6 4 3 2 2 1 | 80 72 68 61 55 47 40 33 26 19 14 9 |
| 2 | keeps Fatal Push up | 47 37 29 23 17 10 5 3 2 1 0 0 | 83 76 69 63 55 48 39 32 24 18 12 8 | 92 90 87 84 80 76 72 66 61 56 49 44 |
| 3 | keeps Fatal Push up | 78 68 57 49 41 30 20 12 6 2 1 0 | 94 91 87 84 78 75 67 62 53 47 38 32 | 98 96 95 94 91 90 88 85 82 79 74 71 |
| 4 | keeps Fatal Push up | 90 83 74 66 58 51 42 33 22 13 6 2 | 98 97 94 92 89 87 81 78 72 68 60 55 | 99 99 98 98 97 96 95 93 92 90 87 84 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 80 63 54 40 31 18 7 1 0 0 0 0 |
| 1 | post-board | 9 7 5 5 4 4 3 2 1 0 0 0 | 80 64 55 41 30 18 10 6 5 4 3 2 | 96 92 89 83 75 68 59 48 38 29 20 14 |
| 2 | post-board | 67 55 44 35 25 14 6 4 2 1 0 0 | 95 93 86 80 72 65 53 44 33 25 17 11 | 99 97 96 95 91 89 86 82 77 72 64 58 |
| 3 | post-board | 88 79 68 58 49 38 26 15 7 3 1 0 | 98 97 92 91 85 83 75 71 62 56 46 39 | 99 99 98 98 95 94 93 90 88 86 80 77 |
| 4 | post-board | 92 86 76 68 60 53 46 36 24 13 6 2 | 98 98 95 94 90 88 82 79 72 69 61 57 | 100 99 99 99 97 96 95 93 92 90 86 84 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 84 69 60 44 35 20 7 1 0 0 0 0 |
| 1 | their best creature is gone | 6 5 5 4 4 2 1 1 0 0 0 0 | 55 37 35 22 12 6 5 4 2 2 2 1 | 87 80 76 64 55 44 34 23 16 10 6 4 |
| 2 | their best creature is gone | 41 32 24 17 8 5 3 2 1 0 0 0 | 83 75 66 57 46 37 26 20 13 8 6 4 | 94 90 88 83 78 73 68 60 54 46 39 31 |
| 3 | their best creature is gone | 68 56 45 38 30 20 11 6 3 1 0 0 | 90 88 80 76 67 63 54 48 39 33 25 19 | 97 95 94 92 87 85 82 77 73 69 63 58 |
| 4 | their best creature is gone | 78 68 58 51 46 40 32 22 13 6 2 1 | 95 93 87 85 78 75 68 64 57 53 46 40 | 98 97 97 95 93 91 89 86 83 80 76 72 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 84 69 60 44 35 20 7 1 0 0 0 0 |
| 1 | their best two are gone | 2 2 1 1 1 1 1 0 0 0 0 0 | 50 32 30 18 7 2 2 1 1 1 0 0 | 86 78 73 61 51 39 29 18 11 5 3 2 |
| 2 | their best two are gone | 8 6 4 4 3 2 1 1 0 0 0 0 | 66 50 41 26 17 10 6 5 4 3 2 2 | 85 79 75 66 59 50 43 33 26 19 13 9 |
| 3 | their best two are gone | 35 27 21 18 13 8 4 2 1 0 0 0 | 76 68 58 50 41 35 27 22 17 13 9 6 | 91 86 83 78 71 66 61 55 49 43 37 32 |
| 4 | their best two are gone | 54 44 36 32 28 24 17 10 5 2 0 0 | 85 80 71 66 58 54 46 42 36 32 26 21 | 95 92 90 87 82 79 75 70 65 61 56 51 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 77 62 54 40 32 18 7 1 0 0 0 0 |
| 1 | 7 6 5 4 4 3 3 2 1 0 0 0 | 68 53 46 33 23 14 8 5 4 3 3 2 | 90 85 81 74 66 58 49 40 31 23 16 11 |
| 2 | 55 45 35 28 19 11 5 3 2 1 0 0 | 88 83 76 69 61 54 43 36 27 20 13 9 | 95 93 91 88 84 81 77 72 67 61 54 48 |
| 3 | 79 69 58 50 42 32 22 12 6 3 1 0 | 94 92 87 84 78 74 66 62 54 48 40 33 | 98 97 96 94 92 90 88 84 82 79 74 70 |
| 4 | 87 79 70 63 56 50 42 33 23 14 6 2 | 97 96 92 90 86 84 78 75 69 65 58 54 | 99 98 98 97 96 95 93 91 89 87 84 81 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 5.6, 4.7, 4.3, 4.5 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.74, 0.67, 1.05, 1.22 | 0.86, 0.64, 0.74, 0.95 | 0.82, 0.61, 0.61, 0.78 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Deathrite Shaman | 2, x0.74 | 2.5, x1.65 | 4.5, x1.11 |
| Hydroponics Architect | 1, x1 | 2, x1.11 | 3, x1.11 |
| Orcish Bowmasters | 2.5, x0.67 | 4.5, x1 | 6, x1.22 |
| Psychic Frog | 5, x0.67 | 6, x0.9 | 9, x0.67 |
| Tamiyo, Inquisitive Student | 0, x1 | 0, x1 | 0, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.32 | 1.87 | 1.87 |
| keeps Fatal Push up | 1.0, 0.98, 1.0, 0.96 | 0.74, 0.76, 0.84, 0.9 | 0.64, 0.71, 0.82, 0.89 |
| post-board | 1.0, 0.96, 0.96, 0.94 | 0.92, 0.89, 0.87, 0.85 | 0.89, 0.87, 0.84, 0.79 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 2.1, 0.3 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 35, 41, 47, 53, 60 | 47, 49, 56, 63, 71 | 51, 56, 65, 73, 80 | 57, 64, 74, 81, 86 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 20, 18, 22, 28, 33 | 28, 29, 38, 48, 55 | 37, 42, 54, 64, 71 |
| Daze | 0, 40, 48, 56, 62 | 45, 51, 58, 66, 72 | 53, 59, 67, 74, 80 | 60, 67, 75, 81, 86 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 47, 18, 20, 21, 24 | 55, 32, 36, 40, 46 | 62, 45, 52, 57, 62 |
| Kill | 0, 36, 42, 50, 57 | 38, 45, 52, 60, 67 | 47, 53, 61, 69, 76 | 54, 62, 70, 77, 83 |
| Orcish Bowmasters | 0, 0, 30, 16, 9 | 0, 32, 18, 10, 9 | 37, 20, 10, 9, 10 | 20, 12, 9, 10, 10 |
| Strip Mine | 0, 0, 0, 0, 0 | 43, 39, 34, 31, 36 | 48, 46, 42, 43, 48 | 52, 52, 52, 53, 57 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 43, 31, 10, 14, 20 | 48, 38, 22, 29, 36 | 52, 45, 34, 42, 49 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 36, 42, 49, 56, 62 | 48, 52, 59, 66, 71 | 54, 59, 67, 73, 78 | 60, 67, 74, 80, 84 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 19, 20, 23, 28, 31 | 28, 32, 39, 46, 50 | 38, 44, 52, 61, 65 |
| Daze | 0, 40, 47, 54, 60 | 42, 47, 56, 62, 68 | 51, 55, 64, 70, 75 | 57, 62, 71, 77, 82 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 45, 16, 18, 20, 22 | 53, 28, 33, 38, 39 | 60, 40, 47, 53, 56 |
| Force of Negation | 20, 23, 27, 32, 36 | 27, 30, 34, 40, 44 | 31, 36, 41, 47, 51 | 36, 42, 48, 53, 58 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 10, 10, 12, 15, 14 | 15, 17, 21, 27, 27 | 21, 25, 31, 37, 39 |
| Stern Scolding | 0, 38, 43, 49, 55 | 46, 51, 55, 60, 66 | 53, 58, 63, 69, 74 | 59, 65, 71, 76, 80 |
| Orcish Bowmasters | 0, 0, 30, 16, 7 | 0, 31, 17, 8, 6 | 35, 19, 9, 7, 6 | 19, 10, 7, 6, 7 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 38, 34, 31, 37 | 47, 45, 42, 42, 47 | 52, 52, 51, 51, 56 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 31, 10, 13, 17 | 47, 37, 21, 27, 32 | 52, 44, 33, 40, 45 |
| Discard | 0, 0, 0, 0, 0 | 12, 4, 4, 4, 5 | 18, 8, 8, 8, 10 | 20, 11, 13, 13, 15 |

They could have stopped Doomsday itself in 72% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Fatal Push, 1 Bloodchief's Thirst, 2 Treasure Cruise for 2 Force of Negation, 4 Stern Scolding, 1 Thoughtseize. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Tamiyo never flips. She has no power either way.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"UBx Tempo": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "UBx Tempo" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | all 0 | 84 69 60 44 35 20 7 1 0 0 0 0 |
| 1 | second | taps out | no | all 0 | 85 69 60 44 35 20 8 1 0 0 0 0 | 98 95 93 88 82 75 67 56 46 34 23 13 |
| 2 | second | taps out | no | 71 58 45 37 32 18 4 1 0 0 0 0 | 97 95 89 84 77 70 60 50 39 29 18 9 | 99 98 98 97 94 92 89 86 82 78 71 66 |
| 3 | second | taps out | no | 91 83 72 62 55 47 36 22 10 2 0 0 | 98 98 95 93 89 87 80 77 69 65 56 49 | 100 99 99 98 97 96 95 93 92 90 86 84 |
| 4 | second | taps out | no | 95 90 83 76 68 62 57 51 42 30 17 7 | 99 99 97 96 94 93 88 87 82 80 73 70 | 100 100 99 99 99 98 98 97 96 95 92 91 |
| 0 | first | taps out | no | all 0 | all 0 | 85 69 59 44 36 20 7 1 0 0 0 0 |
| 1 | first | taps out | no | all 0 | 80 62 51 35 19 7 1 0 0 0 0 0 | 96 92 90 82 73 65 54 42 30 19 10 5 |
| 2 | first | taps out | no | 64 51 38 29 15 4 1 0 0 0 0 0 | 94 91 83 77 68 60 45 36 25 15 7 3 | 98 97 96 94 90 87 83 79 73 68 59 52 |
| 3 | first | taps out | no | 86 76 63 54 44 32 19 8 2 0 0 0 | 97 96 91 89 83 80 72 67 58 52 41 34 | 99 98 98 97 95 94 92 89 87 84 79 75 |
| 4 | first | taps out | no | 92 85 77 68 60 54 46 37 25 14 5 1 | 98 98 95 94 90 89 83 81 74 71 63 59 | 100 99 99 98 97 97 96 94 92 91 88 86 |
| 0 | second | keeps Fatal Push up | no | all 0 | all 0 | 53 42 35 27 21 12 4 1 0 0 0 0 |
| 1 | second | keeps Fatal Push up | no | all 0 | 53 42 35 26 21 12 5 1 0 0 0 0 | 84 76 72 65 59 50 43 35 28 21 14 8 |
| 2 | second | keeps Fatal Push up | no | 45 34 27 22 18 10 2 0 0 0 0 0 | 84 76 70 63 57 48 39 31 24 17 11 6 | 93 90 88 85 81 77 73 68 63 57 50 44 |
| 3 | second | keeps Fatal Push up | no | 75 65 55 48 42 32 23 14 6 1 0 0 | 92 88 84 81 76 73 66 61 54 48 39 33 | 96 94 93 92 89 88 86 83 81 78 74 70 |
| 4 | second | keeps Fatal Push up | no | 87 81 73 66 59 53 46 39 29 19 10 4 | 95 94 91 89 86 84 80 78 72 69 62 58 | 98 97 96 95 94 93 92 90 89 88 85 83 |
| 0 | first | keeps Fatal Push up | no | all 0 | all 0 | 53 42 35 26 21 12 5 1 0 0 0 0 |
| 1 | first | keeps Fatal Push up | no | all 0 | 54 41 34 23 13 5 1 0 0 0 0 0 | 81 74 69 61 52 45 37 29 21 13 7 4 |
| 2 | first | keeps Fatal Push up | no | 43 33 25 19 10 3 1 0 0 0 0 0 | 80 73 66 59 49 41 31 24 16 10 5 2 | 90 87 84 81 76 72 67 61 55 49 42 36 |
| 3 | first | keeps Fatal Push up | no | 71 60 50 42 32 22 13 5 1 0 0 0 | 89 85 80 76 70 67 58 53 44 38 29 23 | 94 92 90 88 85 83 81 77 74 71 66 62 |
| 4 | first | keeps Fatal Push up | no | 82 74 65 57 50 43 35 26 17 9 3 1 | 93 91 87 85 80 78 72 69 63 59 52 47 | 96 95 94 93 91 89 88 86 84 82 78 76 |
| 0 | second | taps out | yes | all 0 | all 0 | 80 63 54 40 31 18 7 1 0 0 0 0 |
| 1 | second | taps out | yes | all 0 | 80 64 55 41 32 18 7 1 0 0 0 0 | 97 94 91 85 78 70 62 50 40 29 19 11 |
| 2 | second | taps out | yes | 66 53 42 34 28 15 4 1 0 0 0 0 | 96 93 87 81 73 66 55 45 34 24 15 8 | 99 98 97 96 92 90 87 83 79 74 67 60 |
| 3 | second | taps out | yes | 89 81 70 61 52 43 32 19 8 2 0 0 | 98 97 94 92 87 85 78 74 66 61 51 43 | 99 99 99 98 96 95 94 92 90 88 83 81 |
| 4 | second | taps out | yes | 94 89 81 73 66 60 53 46 35 23 12 5 | 99 98 96 96 93 92 87 85 79 76 69 65 | 100 99 99 99 98 97 97 95 94 93 90 89 |
| 0 | first | taps out | yes | all 0 | all 0 | 80 63 54 40 31 18 6 1 0 0 0 0 |
| 1 | first | taps out | yes | all 0 | 76 57 48 32 18 7 1 0 0 0 0 0 | 95 90 87 78 69 60 49 38 27 17 9 4 |
| 2 | first | taps out | yes | 60 47 35 27 14 4 1 0 0 0 0 0 | 93 89 80 73 63 55 41 32 22 13 6 2 | 98 96 95 93 88 85 80 75 69 62 54 46 |
| 3 | first | taps out | yes | 84 73 61 51 41 29 16 7 2 0 0 0 | 96 95 90 87 81 78 68 64 54 47 36 29 | 99 98 97 96 93 92 90 87 84 81 75 71 |
| 4 | first | taps out | yes | 91 84 74 65 57 50 41 31 19 10 4 1 | 98 97 94 93 88 87 80 77 70 66 58 53 | 99 99 98 98 96 95 94 92 91 89 84 82 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 35 18 7 0 0 0 0 0 0 0 0 0 | 79 70 58 42 28 16 9 3 1 0 0 0 |
| nothing | 2 | all 0 | 63 41 24 6 1 0 0 0 0 0 0 0 | 85 81 74 64 52 39 28 14 8 3 1 0 |
| nothing | 3 | all 0 | 70 54 38 19 5 1 0 0 0 0 0 0 | 89 85 79 71 63 52 43 30 21 11 6 2 |
| nothing | 4 | all 0 | 75 60 46 30 14 5 1 0 0 0 0 0 | 91 88 82 76 68 59 52 41 31 21 13 7 |
| Deathrite Shaman | 1 | all 0 | 98 90 64 43 20 5 0 0 0 0 0 0 | 100 100 99 96 85 77 66 53 36 21 11 4 |
| Hydroponics Architect | 1 | all 0 | 79 57 35 18 12 0 0 0 0 0 0 0 | 100 92 88 80 71 62 47 35 22 13 5 2 |
| Orcish Bowmasters | 1 | 33 17 4 0 0 0 0 0 0 0 0 0 | 100 100 82 69 45 36 15 9 2 1 0 0 | 100 100 100 100 92 90 81 76 62 54 39 27 |
| Psychic Frog | 1 | 100 100 100 13 0 0 0 0 0 0 0 0 | 100 100 100 100 100 55 30 10 1 0 0 0 | 100 100 100 100 100 100 100 90 81 63 45 26 |
| Tamiyo, Inquisitive Student | 1 | all 0 | 36 17 8 0 0 0 0 0 0 0 0 0 | 80 71 58 43 29 16 9 3 1 0 0 0 |
| Deathrite Shaman | 2 | 13 0 0 0 0 0 0 0 0 0 0 0 | 99 97 80 65 43 20 5 0 0 0 0 0 | 100 100 99 98 90 85 78 70 59 46 32 20 |
| Hydroponics Architect | 2 | all 0 | 87 77 63 41 30 8 1 0 0 0 0 0 | 100 95 92 86 81 75 65 57 46 35 21 13 |
| Orcish Bowmasters | 2 | 42 30 6 0 0 0 0 0 0 0 0 0 | 100 100 89 80 66 58 34 22 8 3 1 0 | 100 100 100 100 95 93 86 83 74 70 58 48 |
| Psychic Frog | 2 | 100 100 100 15 0 0 0 0 0 0 0 0 | 100 100 100 100 100 69 47 22 8 1 0 0 | 100 100 100 100 100 100 100 95 90 81 68 52 |
| Tamiyo, Inquisitive Student | 2 | all 0 | 64 41 24 7 1 0 0 0 0 0 0 0 | 86 82 75 65 54 40 28 16 8 3 1 0 |
| Deathrite Shaman | 3 | 29 0 0 0 0 0 0 0 0 0 0 0 | 99 97 85 74 60 39 18 5 1 0 0 0 | 100 100 99 98 93 90 84 79 71 60 48 37 |
| Hydroponics Architect | 3 | 2 0 0 0 0 0 0 0 0 0 0 0 | 91 82 70 54 42 21 8 2 0 0 0 0 | 100 96 95 90 86 80 72 66 56 48 36 27 |
| Orcish Bowmasters | 3 | 44 32 7 1 0 0 0 0 0 0 0 0 | 100 100 91 84 72 64 47 33 17 9 3 1 | 100 100 100 100 95 94 89 87 79 76 66 59 |
| Psychic Frog | 3 | 100 100 100 21 3 0 0 0 0 0 0 0 | 100 100 100 100 100 80 61 34 17 6 1 0 | 100 100 100 100 100 100 100 97 94 87 78 66 |
| Tamiyo, Inquisitive Student | 3 | all 0 | 73 55 39 18 5 1 0 0 0 0 0 0 | 90 87 81 73 65 55 45 32 22 12 6 2 |
| Deathrite Shaman | 4 | 37 1 0 0 0 0 0 0 0 0 0 0 | 99 97 88 78 67 50 30 14 4 1 0 0 | 100 100 100 99 95 92 87 83 77 68 59 49 |
| Hydroponics Architect | 4 | 5 0 0 0 0 0 0 0 0 0 0 0 | 93 86 75 61 51 33 18 8 2 0 0 0 | 100 97 96 92 89 84 78 73 64 57 46 38 |
| Orcish Bowmasters | 4 | 47 35 9 4 1 0 0 0 0 0 0 0 | 100 100 94 87 76 68 53 42 27 16 8 3 | 100 100 100 100 97 96 91 89 83 80 71 65 |
| Psychic Frog | 4 | 100 100 100 33 8 0 0 0 0 0 0 0 | 100 100 100 100 100 86 70 45 26 12 4 1 | 100 100 100 100 100 100 100 98 95 90 83 73 |
| Tamiyo, Inquisitive Student | 4 | all 0 | 76 61 47 30 15 6 1 0 0 0 0 0 | 92 89 84 77 70 61 53 42 32 22 15 8 |
| Deathrite Shaman + Deathrite Shaman | 1 | 86 19 0 0 0 0 0 0 0 0 0 0 | 100 100 99 93 75 55 31 10 1 0 0 0 | 100 100 100 100 100 99 97 92 85 75 62 48 |
| Deathrite Shaman + Hydroponics Architect | 1 | 86 0 0 0 0 0 0 0 0 0 0 0 | 100 100 98 89 63 44 25 8 0 0 0 0 | 100 100 100 100 100 99 96 86 79 69 57 42 |
| Deathrite Shaman + Orcish Bowmasters | 1 | 100 91 30 4 0 0 0 0 0 0 0 0 | 100 100 100 100 99 92 70 57 36 16 7 2 | 100 100 100 100 100 100 100 100 99 96 87 80 |
| Deathrite Shaman + Psychic Frog | 1 | 100 100 100 100 88 11 0 0 0 0 0 0 | 100 100 100 100 100 100 100 86 61 22 4 0 | 100 100 100 100 100 100 100 100 100 100 100 97 |
| Deathrite Shaman + Tamiyo, Inquisitive Student | 1 | all 0 | 98 90 64 44 20 4 0 0 0 0 0 0 | 100 100 99 96 86 77 67 54 37 21 11 4 |
| Hydroponics Architect + Hydroponics Architect | 1 | 21 0 0 0 0 0 0 0 0 0 0 0 | 100 100 76 56 35 19 12 0 0 0 0 0 | 100 100 100 100 91 87 79 71 61 46 35 22 |
| Hydroponics Architect + Orcish Bowmasters | 1 | 100 32 18 3 0 0 0 0 0 0 0 0 | 100 100 100 100 80 70 45 37 17 10 3 1 | 100 100 100 100 100 100 100 93 91 82 78 66 |
| Hydroponics Architect + Psychic Frog | 1 | 100 100 100 100 13 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 80 39 17 4 0 | 100 100 100 100 100 100 100 100 100 100 97 89 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 1 | all 0 | 80 57 36 18 11 0 0 0 0 0 0 0 | 100 92 88 81 71 62 47 34 21 12 5 2 |
| Orcish Bowmasters + Orcish Bowmasters | 1 | 100 100 42 17 5 1 0 0 0 0 0 0 | 100 100 100 100 100 100 84 72 49 40 18 12 | 100 100 100 100 100 100 100 100 100 100 93 91 |
| Orcish Bowmasters + Psychic Frog | 1 | 100 100 100 100 100 43 7 1 0 0 0 0 | 100 100 100 100 100 100 100 100 100 72 44 27 | all 100 |
| Orcish Bowmasters + Tamiyo, Inquisitive Student | 1 | 34 19 3 0 0 0 0 0 0 0 0 0 | 100 100 83 71 47 38 15 9 3 1 0 0 | 100 100 100 100 93 91 82 77 64 56 40 28 |
| Psychic Frog + Psychic Frog | 1 | 100 100 100 100 12 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 54 29 10 1 | 100 100 100 100 100 100 100 100 100 100 100 96 |
| Psychic Frog + Tamiyo, Inquisitive Student | 1 | 100 100 100 12 0 0 0 0 0 0 0 0 | 100 100 100 100 98 53 30 10 1 0 0 0 | 100 100 100 100 100 100 99 90 80 62 44 26 |
| Deathrite Shaman + Deathrite Shaman | 2 | 97 58 0 0 0 0 0 0 0 0 0 0 | 100 100 99 97 90 79 58 35 14 2 0 0 | 100 100 100 100 100 100 98 96 93 88 80 70 |
| Deathrite Shaman + Hydroponics Architect | 2 | 96 13 0 0 0 0 0 0 0 0 0 0 | 100 100 99 95 78 64 45 25 8 1 0 0 | 100 100 100 100 100 99 98 90 86 79 73 63 |
| Deathrite Shaman + Orcish Bowmasters | 2 | 100 98 42 16 2 0 0 0 0 0 0 0 | 100 100 100 100 99 97 83 71 57 36 18 9 | 100 100 100 100 100 100 100 100 99 98 91 88 |
| Deathrite Shaman + Psychic Frog | 2 | 100 100 100 100 97 14 0 0 0 0 0 0 | 100 100 100 100 100 100 100 95 81 44 19 4 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Deathrite Shaman + Tamiyo, Inquisitive Student | 2 | 14 0 0 0 0 0 0 0 0 0 0 0 | 99 96 81 66 43 21 5 0 0 0 0 0 | 100 100 99 98 91 86 79 72 60 47 33 21 |
| Hydroponics Architect + Hydroponics Architect | 2 | 38 0 0 0 0 0 0 0 0 0 0 0 | 100 100 87 77 62 41 31 8 1 0 0 0 | 100 100 100 100 94 92 87 83 75 65 58 46 |
| Hydroponics Architect + Orcish Bowmasters | 2 | 100 43 31 6 1 0 0 0 0 0 0 0 | 100 100 100 100 88 81 66 59 39 26 10 4 | 100 100 100 100 100 100 100 95 94 88 85 77 |
| Hydroponics Architect + Psychic Frog | 2 | 100 100 100 100 15 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 85 55 33 14 3 | 100 100 100 100 100 100 100 100 100 100 99 95 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 2 | all 0 | 87 77 64 43 31 8 1 0 0 0 0 0 | 100 95 92 87 83 76 67 59 47 36 22 13 |
| Orcish Bowmasters + Orcish Bowmasters | 2 | 100 100 49 25 8 1 0 0 0 0 0 0 | 100 100 100 100 100 100 89 81 66 57 36 25 | 100 100 100 100 100 100 100 100 100 100 94 93 |
| Orcish Bowmasters + Psychic Frog | 2 | 100 100 100 100 100 51 13 2 0 0 0 0 | 100 100 100 100 100 100 100 100 100 80 58 39 | all 100 |
| Orcish Bowmasters + Tamiyo, Inquisitive Student | 2 | 42 30 5 0 0 0 0 0 0 0 0 0 | 100 100 89 81 66 58 34 21 7 4 1 0 | 100 100 100 100 94 93 87 84 75 70 58 48 |
| Psychic Frog + Psychic Frog | 2 | 100 100 100 100 14 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 69 48 24 8 | 100 100 100 100 100 100 100 100 100 100 100 98 |
| Psychic Frog + Tamiyo, Inquisitive Student | 2 | 100 100 100 14 0 0 0 0 0 0 0 0 | 100 100 100 100 98 68 46 22 8 1 0 0 | 100 100 100 100 100 100 99 95 90 80 68 51 |
| Deathrite Shaman + Deathrite Shaman | 3 | 99 82 8 0 0 0 0 0 0 0 0 0 | 100 100 99 97 93 88 73 55 31 13 3 0 | 100 100 100 100 100 100 99 98 96 93 86 81 |
| Deathrite Shaman + Hydroponics Architect | 3 | 99 28 0 0 0 0 0 0 0 0 0 0 | 100 100 99 96 84 74 60 41 21 7 1 0 | 100 100 100 100 100 99 98 93 90 85 80 72 |
| Deathrite Shaman + Orcish Bowmasters | 3 | 100 99 45 26 6 1 0 0 0 0 0 0 | 100 100 100 100 99 98 87 77 65 51 31 18 | 100 100 100 100 100 100 100 100 99 99 93 91 |
| Deathrite Shaman + Psychic Frog | 3 | 100 100 100 100 99 20 2 0 0 0 0 0 | 100 100 100 100 100 100 100 98 90 61 35 14 | all 100 |
| Deathrite Shaman + Tamiyo, Inquisitive Student | 3 | 28 0 0 0 0 0 0 0 0 0 0 0 | 99 97 86 74 58 37 17 5 1 0 0 0 | 100 100 100 99 94 90 84 78 70 59 48 36 |
| Hydroponics Architect + Hydroponics Architect | 3 | 41 2 0 0 0 0 0 0 0 0 0 0 | 100 100 89 82 70 54 44 21 9 2 0 0 | 100 100 100 100 96 93 89 86 80 72 67 57 |
| Hydroponics Architect + Orcish Bowmasters | 3 | 100 45 33 7 1 0 0 0 0 0 0 0 | 100 100 100 100 90 84 72 65 49 36 19 11 | 100 100 100 100 100 100 100 96 95 89 87 80 |
| Hydroponics Architect + Psychic Frog | 3 | 100 100 100 100 19 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 92 69 48 26 10 | 100 100 100 100 100 100 100 100 100 100 99 97 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 3 | 2 0 0 0 0 0 0 0 0 0 0 0 | 91 83 72 55 43 21 9 2 0 0 0 0 | 100 96 95 91 87 82 74 67 58 50 37 28 |
| Orcish Bowmasters + Orcish Bowmasters | 3 | 100 100 49 27 8 2 0 0 0 0 0 0 | 100 100 100 100 100 100 92 85 72 64 46 34 | 100 100 100 100 100 100 100 100 100 100 96 95 |
| Orcish Bowmasters + Psychic Frog | 3 | 100 100 100 100 100 56 19 3 0 0 0 0 | 100 100 100 100 100 100 100 100 100 86 70 50 | all 100 |
| Orcish Bowmasters + Tamiyo, Inquisitive Student | 3 | 46 34 8 2 0 0 0 0 0 0 0 0 | 100 100 92 85 73 66 48 34 17 9 3 1 | 100 100 100 100 96 95 89 87 80 77 67 60 |
| Psychic Frog + Psychic Frog | 3 | 100 100 100 100 19 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 81 62 37 19 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Psychic Frog + Tamiyo, Inquisitive Student | 3 | 100 100 100 19 3 0 0 0 0 0 0 0 | 100 100 100 100 99 79 60 34 18 6 1 0 | 100 100 100 100 100 100 100 97 94 87 79 66 |
| Deathrite Shaman + Deathrite Shaman | 4 | 100 93 21 0 0 0 0 0 0 0 0 0 | 100 100 100 98 96 92 81 67 49 27 11 3 | 100 100 100 100 100 100 100 99 98 96 91 87 |
| Deathrite Shaman + Hydroponics Architect | 4 | 100 38 1 0 0 0 0 0 0 0 0 0 | 100 100 99 98 88 79 68 52 34 17 6 1 | 100 100 100 100 100 100 99 95 93 89 85 80 |
| Deathrite Shaman + Orcish Bowmasters | 4 | 100 100 48 32 8 1 0 0 0 0 0 0 | 100 100 100 100 99 98 90 82 71 61 42 27 | 100 100 100 100 100 100 100 100 100 99 95 94 |
| Deathrite Shaman + Psychic Frog | 4 | 100 100 100 100 100 32 7 0 0 0 0 0 | 100 100 100 100 100 100 100 99 96 73 49 26 | all 100 |
| Deathrite Shaman + Tamiyo, Inquisitive Student | 4 | 38 1 0 0 0 0 0 0 0 0 0 0 | 99 97 89 79 67 48 29 13 4 1 0 0 | 100 100 100 99 96 93 88 84 77 68 59 48 |
| Hydroponics Architect + Hydroponics Architect | 4 | 43 5 0 0 0 0 0 0 0 0 0 0 | 100 100 91 84 74 59 50 32 18 8 2 0 | 100 100 100 100 97 95 92 89 84 77 72 64 |
| Hydroponics Architect + Orcish Bowmasters | 4 | 100 47 36 9 3 0 0 0 0 0 0 0 | 100 100 100 100 92 87 76 69 54 44 27 18 | 100 100 100 100 100 100 100 97 96 92 91 84 |
| Hydroponics Architect + Psychic Frog | 4 | 100 100 100 100 32 8 0 0 0 0 0 0 | 100 100 100 100 100 100 100 94 78 59 37 20 | 100 100 100 100 100 100 100 100 100 100 100 98 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 4 | 5 0 0 0 0 0 0 0 0 0 0 0 | 94 86 76 62 52 34 19 8 2 0 0 0 | 100 98 96 93 90 86 79 75 66 60 49 40 |
| Orcish Bowmasters + Orcish Bowmasters | 4 | 100 100 50 29 10 2 1 0 0 0 0 0 | 100 100 100 100 100 100 93 87 75 67 52 41 | 100 100 100 100 100 100 100 100 100 100 97 96 |
| Orcish Bowmasters + Psychic Frog | 4 | 100 100 100 100 100 65 28 7 1 0 0 0 | 100 100 100 100 100 100 100 100 100 90 77 60 | all 100 |
| Orcish Bowmasters + Tamiyo, Inquisitive Student | 4 | 47 35 8 3 1 0 0 0 0 0 0 0 | 100 100 94 87 77 69 53 41 26 16 7 4 | 100 100 100 100 97 96 92 90 83 80 72 66 |
| Psychic Frog + Psychic Frog | 4 | 100 100 100 100 31 8 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 87 72 49 30 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Psychic Frog + Tamiyo, Inquisitive Student | 4 | 100 100 100 32 8 0 0 0 0 0 0 0 | 100 100 100 100 99 85 70 45 27 12 3 1 | 100 100 100 100 100 100 100 98 95 90 83 74 |
