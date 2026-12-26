# Mono-Red Stompy: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 7.1 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/mono_red_stompy/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Mono-Red Stompy - Dem (https://moxfield.com/decks/fHL77GAS9ku9-IoYSg8Qew), from Metaconfluence's tier list: 4 Broadside Bombardiers, 4 Fury, 4 Hexing Squelcher, 3 Magus of the Moon, 1 Pinnacle Monk, 4 Pyrogoyf, 1 Ragavan, Nimble Pilferer, 4 Shatterskull Smashing, 4 Sundering Eruption, 4 Chalice of the Void, 4 Chrome Mox, 4 The One Ring, 1 Blood Moon, 4 Fable of the Mirror-Breaker, 4 Ancient Tomb, 2 Great Furnace, 1 Library of Alexandria, 3 Mountain, 1 Sokenzan, Crucible of Defiance, 3 Strip Mine.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 11 11 10 8 4 2 1 1 0 0 | 70 70 56 55 44 43 33 24 20 18 10 7 |
| 1 | normal | 25 24 9 9 8 6 3 1 1 0 0 0 | 65 64 51 50 41 40 30 22 17 15 8 6 | 92 92 85 84 72 72 64 60 54 53 44 38 |
| 2 | normal | 60 56 38 37 33 31 22 11 8 4 3 1 | 90 89 82 81 71 68 61 55 49 44 38 30 | 98 98 97 96 92 92 88 87 83 82 77 73 |
| 3 | normal | 85 79 68 64 58 56 49 36 29 18 14 10 | 98 98 96 95 91 89 85 83 78 75 70 64 | 100 100 99 99 98 98 98 97 96 96 94 92 |
| 4 | normal | 95 92 86 83 78 75 70 63 56 46 39 32 | 100 99 99 99 98 97 96 95 93 91 89 87 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| 0 | post-board | 6 6 0 0 0 0 0 0 0 0 0 0 | 27 27 14 14 10 9 3 1 1 1 0 0 | 70 70 56 55 43 42 30 22 19 18 9 5 |
| 1 | post-board | 26 25 12 12 8 6 3 1 1 0 0 0 | 65 63 52 50 39 38 27 19 16 14 7 5 | 91 90 83 83 70 69 61 57 51 50 40 32 |
| 2 | post-board | 60 56 40 38 30 28 21 10 8 4 3 2 | 89 87 81 79 69 66 57 51 45 41 35 27 | 97 97 95 95 90 89 86 84 80 78 71 67 |
| 3 | post-board | 84 78 66 61 52 50 44 30 26 15 13 8 | 97 96 94 93 88 86 81 78 72 69 64 57 | 99 99 98 98 96 96 95 95 93 92 89 87 |
| 4 | post-board | 92 88 80 76 68 65 57 49 43 32 28 21 | 99 98 97 96 94 93 90 89 86 83 80 76 | 99 99 99 99 98 98 97 97 96 95 94 93 |
| 0 | their best creature is gone | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 11 11 10 8 4 2 1 1 0 0 | 70 70 56 55 44 43 33 24 20 18 10 7 |
| 1 | their best creature is gone | 20 20 1 1 1 1 0 0 0 0 0 0 | 54 52 40 37 32 32 23 14 9 7 2 1 | 90 90 80 80 65 64 56 51 44 43 36 28 |
| 2 | their best creature is gone | 35 34 13 12 10 10 6 4 2 1 1 0 | 79 76 69 61 52 51 43 33 27 23 18 12 | 97 97 93 93 86 84 79 76 69 68 62 56 |
| 3 | their best creature is gone | 57 57 38 37 32 31 23 17 9 7 4 3 | 92 91 87 82 75 73 67 61 55 52 47 39 | 99 99 98 98 95 94 92 91 88 87 83 81 |
| 4 | their best creature is gone | 80 79 65 63 56 54 46 40 28 24 16 14 | 98 98 96 94 91 90 87 84 80 78 73 69 | 99 99 99 99 98 98 97 97 96 96 94 94 |
| 0 | their best two are gone | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 11 11 10 8 4 2 1 1 0 0 | 70 70 56 55 44 43 33 24 20 18 10 7 |
| 1 | their best two are gone | 19 19 0 0 0 0 0 0 0 0 0 0 | 53 51 40 36 32 31 22 13 8 6 2 0 | 90 89 80 79 64 63 55 50 43 42 35 27 |
| 2 | their best two are gone | 26 26 5 4 3 3 1 1 0 0 0 0 | 73 70 63 53 45 43 34 26 19 15 12 6 | 96 96 91 91 82 81 75 72 64 62 56 50 |
| 3 | their best two are gone | 34 33 17 16 14 13 7 6 3 2 1 1 | 85 83 78 70 60 57 49 42 36 33 29 22 | 97 97 95 95 90 90 86 85 79 77 73 70 |
| 4 | their best two are gone | 55 52 38 37 32 31 23 20 12 10 6 5 | 93 92 88 84 78 75 69 64 59 56 52 46 | 98 98 97 96 94 94 92 92 89 88 85 84 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 11 11 10 8 4 2 1 1 0 0 | 70 70 56 55 44 43 33 24 20 18 10 7 |
| 1 | 23 23 7 7 6 5 2 1 1 0 0 0 | 62 60 48 46 38 37 28 20 14 12 6 4 | 91 91 84 83 70 69 62 57 51 50 42 35 |
| 2 | 52 49 30 29 26 24 17 8 6 3 2 1 | 87 84 78 75 65 63 55 48 42 37 32 24 | 98 98 96 95 90 89 85 84 79 78 72 68 |
| 3 | 76 71 58 55 49 47 40 29 23 15 11 8 | 96 95 93 91 86 84 79 75 70 67 62 56 | 99 99 99 99 97 97 96 95 93 93 90 88 |
| 4 | 89 86 78 76 70 68 61 55 47 38 32 26 | 99 99 98 97 95 94 92 91 88 86 83 80 | 100 100 99 99 99 99 98 98 98 97 97 96 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 5.2, 4.2, 3.6, 3.3 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.61, 0.7, 0.82, 0.95 | 0.78, 0.74, 0.78, 0.95 | 0.86, 0.74, 0.78, 1.05 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Broadside Bombardiers | 8, x0.74 | 9.5, x0.9 | 8.5, x2.01 |
| Fable of the Mirror-Breaker | 2, x1.35 | 4.5, x2.01 | 10, x2.01 |
| Fury | 6, x1 | 12, x1 | 14, x1 |
| Hexing Squelcher | 2, x1 | 4, x1 | 6, x0.9 |
| Magus of the Moon | 2, x1 | 4, x0.9 | 6, x0.82 |
| Pinnacle Monk | 3, x1 | 5.5, x0.82 | 6.5, x1.49 |
| Pyrogoyf | 1, x1.11 | 3, x1.11 | 5, x1 |
| Ragavan, Nimble Pilferer | 2, x1.11 | 4, x1.49 | 6.5, x1.82 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.34 | 1.45 | 1.76 |
| post-board | 1.0, 0.98, 0.98, 0.96 | 0.96, 0.94, 0.9, 0.87 | 0.89, 0.82, 0.8, 0.74 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 2.0, 0.0 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Strip Mine | 0, 0, 0, 0, 0 | 33, 31, 30, 30, 32 | 37, 36, 35, 36, 40 | 41, 40, 41, 43, 49 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 33, 24, 6, 9, 16 | 37, 28, 13, 18, 30 | 41, 33, 20, 28, 43 |
| Ragavan | 0, 0, 0, 0, 0 | 12, 5, 6, 6, 7 | 15, 7, 8, 10, 13 | 17, 10, 11, 14, 20 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 24, 29, 16, 16, 20 | 48, 36, 25, 28, 37 | 53, 43, 35, 40, 51 |
| Blood Moon | 0, 0, 0, 0, 0 | 5, 26, 25, 17, 23 | 32, 44, 35, 31, 41 | 50, 52, 45, 44, 55 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 19, 14, 15, 18, 17 | 14, 15, 16, 18, 18 | 16, 16, 17, 18, 19 | 17, 16, 17, 18, 20 |
| Strip Mine | 0, 0, 0, 0, 0 | 33, 31, 29, 26, 23 | 37, 35, 33, 30, 27 | 41, 39, 37, 34, 30 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 34, 24, 5, 6, 6 | 37, 28, 10, 11, 12 | 41, 31, 16, 16, 18 |
| Ragavan | 0, 0, 0, 0, 0 | 11, 5, 5, 4, 3 | 14, 8, 7, 6, 6 | 16, 10, 9, 9, 8 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 24, 29, 15, 11, 10 | 48, 35, 22, 20, 18 | 52, 42, 29, 27, 26 |
| Blood Moon | 0, 0, 0, 0, 0 | 6, 26, 23, 12, 10 | 32, 43, 31, 20, 19 | 49, 50, 38, 28, 26 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 19, 30, 29, 24, 16 | 38, 35, 33, 30, 23 | 42, 39, 38, 34, 28 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 The One Ring, 1 Pinnacle Monk for 3 Disruptor Flute, 2 Faerie Macabre. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Fury, Pyrokinesis and Shatterskull Smashing never kill your creatures here.
- The Reflection from Fable only copies their best nontoken creature.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Mono-Red Stompy": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Mono-Red Stompy" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 11 11 10 8 4 2 1 1 0 0 | 70 70 56 55 44 43 33 24 19 18 10 7 |
| 1 | second | taps out | no | 25 24 8 8 7 5 2 0 0 0 0 0 | 67 66 54 52 43 42 32 22 17 14 7 4 | 94 94 88 87 76 76 67 63 57 56 47 40 |
| 2 | second | taps out | no | 59 54 36 34 31 29 20 7 5 1 1 0 | 91 89 83 81 71 68 61 54 47 42 36 27 | 99 99 97 97 93 92 89 88 84 83 77 73 |
| 3 | second | taps out | no | 84 78 66 62 56 54 47 33 26 15 12 7 | 98 97 95 95 91 89 85 81 76 73 68 62 | 99 99 99 99 98 98 97 97 96 95 93 92 |
| 4 | second | taps out | no | 95 93 87 83 78 75 70 63 56 45 39 30 | 99 99 99 98 97 97 96 95 92 91 88 86 | 100 100 100 100 99 99 99 99 99 98 98 98 |
| 0 | first | taps out | no | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 11 11 10 9 4 2 1 1 0 0 | 71 71 57 55 44 44 33 24 20 19 10 7 |
| 1 | first | taps out | no | 19 19 5 5 5 3 1 0 0 0 0 0 | 59 57 45 44 35 34 24 16 12 10 4 3 | 91 91 82 81 67 66 58 54 48 46 38 31 |
| 2 | first | taps out | no | 51 46 29 28 25 23 14 4 3 1 0 0 | 87 85 77 75 62 60 52 45 39 34 28 20 | 97 97 95 94 89 88 83 82 77 76 69 65 |
| 3 | first | taps out | no | 78 72 58 55 49 47 39 26 20 10 7 4 | 96 96 92 92 86 83 78 75 69 65 60 54 | 99 99 98 98 97 96 95 94 93 92 89 87 |
| 4 | first | taps out | no | 92 89 80 77 70 68 62 54 47 36 30 23 | 99 99 97 97 95 94 92 91 87 86 82 79 | 99 99 99 99 99 99 98 98 97 97 96 95 |
| 0 | second | taps out | yes | 6 6 0 0 0 0 0 0 0 0 0 0 | 27 27 14 14 10 9 3 1 1 1 0 0 | 70 70 56 55 43 42 30 22 19 18 9 5 |
| 1 | second | taps out | yes | 25 24 10 10 7 5 2 0 0 0 0 0 | 67 65 53 52 41 40 28 18 16 14 6 3 | 93 93 86 85 74 73 64 60 54 52 43 34 |
| 2 | second | taps out | yes | 59 53 37 35 27 25 19 6 4 1 1 0 | 89 87 81 79 69 66 56 49 43 38 32 24 | 97 97 96 95 91 90 86 85 80 79 72 67 |
| 3 | second | taps out | yes | 82 77 64 60 51 48 42 28 23 12 10 6 | 97 96 93 93 88 85 80 77 71 67 63 55 | 99 99 98 98 96 96 95 94 93 92 89 87 |
| 4 | second | taps out | yes | 93 90 83 79 71 68 61 53 48 36 32 23 | 98 98 97 97 95 94 92 90 87 85 82 78 | 99 99 99 99 98 98 98 97 97 96 95 94 |
| 0 | first | taps out | yes | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 14 13 10 8 3 1 1 1 0 0 | 70 70 56 55 43 42 30 21 19 18 8 5 |
| 1 | first | taps out | yes | 20 19 7 7 4 3 1 0 0 0 0 0 | 59 58 46 44 33 32 21 13 11 9 3 2 | 89 89 80 80 65 64 55 51 44 43 33 26 |
| 2 | first | taps out | yes | 51 46 30 29 22 19 13 4 2 1 0 0 | 85 83 74 73 60 57 47 41 35 30 24 17 | 95 95 93 92 85 84 80 78 72 71 62 58 |
| 3 | first | taps out | yes | 76 70 55 52 43 41 34 21 17 8 6 3 | 95 93 89 88 81 78 72 69 62 58 53 45 | 98 98 97 96 93 93 91 90 88 87 82 80 |
| 4 | first | taps out | yes | 89 86 76 72 63 60 52 44 38 26 23 16 | 97 97 94 94 91 90 86 85 80 78 74 69 | 99 99 98 98 97 96 96 95 94 93 91 90 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | 15 15 0 0 0 0 0 0 0 0 0 0 | 42 38 27 25 20 19 13 9 5 3 0 0 | 83 83 68 67 50 48 38 35 30 28 22 17 |
| nothing | 2 | 25 25 6 5 3 3 0 0 0 0 0 0 | 68 60 49 45 35 34 28 22 16 9 6 4 | 95 95 88 87 75 71 63 60 54 52 45 39 |
| nothing | 3 | 31 31 16 15 12 11 4 2 1 1 0 0 | 82 75 65 60 49 47 40 35 29 22 18 14 | 98 98 94 93 87 84 79 76 70 68 63 59 |
| nothing | 4 | 40 39 31 31 27 25 13 7 4 4 1 1 | 92 88 80 75 66 63 56 53 48 43 38 32 | 99 99 97 97 95 94 91 89 86 84 80 78 |
| Magus of the Moon | 1 | 23 22 14 14 14 14 14 0 0 0 0 0 | 100 100 72 72 41 40 33 32 32 21 21 7 | 100 100 100 100 89 89 77 77 63 62 49 47 |
| Broadside Bombardiers | 1 | 88 88 61 60 37 19 8 0 0 0 0 0 | 100 100 97 97 86 86 80 73 57 45 29 22 | 100 100 100 100 99 99 95 95 92 90 85 81 |
| Hexing Squelcher | 1 | 32 27 20 20 20 20 0 0 0 0 0 0 | 100 100 76 76 45 42 34 33 25 25 15 11 | 100 100 100 100 91 91 82 81 68 67 53 52 |
| Fable of the Mirror-Breaker | 1 | 43 36 27 27 4 3 2 2 1 1 0 0 | 100 100 92 92 72 69 50 48 40 37 30 25 | 100 100 100 100 100 100 99 99 96 96 91 91 |
| Ragavan, Nimble Pilferer | 1 | 44 30 27 27 27 3 1 1 0 0 0 0 | 100 100 88 88 62 54 45 38 35 32 26 20 | 100 100 100 100 98 98 93 93 85 83 71 68 |
| Fury | 1 | 100 100 100 100 33 28 20 20 20 20 20 20 | 100 100 100 100 100 100 100 100 100 100 79 79 | all 100 |
| Pyrogoyf | 1 | 28 20 20 20 20 20 20 0 0 0 0 0 | 100 78 78 46 42 35 34 33 32 25 25 8 | 100 100 100 92 91 83 83 70 68 55 53 45 |
| Pinnacle Monk | 1 | 68 28 20 20 20 20 20 20 20 0 0 0 | 100 100 94 83 66 50 38 33 32 32 31 27 | 100 100 100 100 98 95 91 86 80 73 66 59 |
| Magus of the Moon | 2 | 51 40 32 32 32 32 32 3 0 0 0 0 | 100 100 90 90 62 56 46 43 40 39 38 21 | 100 100 100 100 96 96 93 93 83 82 70 67 |
| Broadside Bombardiers | 2 | 99 99 86 86 72 57 36 5 3 2 1 1 | 100 100 100 100 97 97 95 93 85 75 61 46 | 100 100 100 100 100 100 99 99 98 98 96 95 |
| Hexing Squelcher | 2 | 57 41 32 32 32 32 4 3 1 1 0 0 | 100 100 92 92 69 61 52 48 41 41 30 25 | 100 100 100 100 98 98 95 95 89 87 76 72 |
| Fable of the Mirror-Breaker | 2 | 64 50 38 37 12 10 7 6 3 2 1 1 | 100 100 98 98 85 81 71 66 58 54 48 42 | 100 100 100 100 100 100 100 100 99 99 97 97 |
| Ragavan, Nimble Pilferer | 2 | 55 35 32 32 32 11 7 5 3 1 0 0 | 100 100 95 95 78 70 60 54 45 43 36 31 | 100 100 100 100 99 99 98 98 94 93 86 83 |
| Fury | 2 | 100 100 100 100 58 42 32 32 32 32 32 32 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Pyrogoyf | 2 | 41 33 32 32 32 32 32 2 1 0 0 0 | 100 93 93 71 61 52 49 43 42 39 39 22 | 100 100 100 98 98 96 96 90 88 77 74 67 |
| Pinnacle Monk | 2 | 90 46 33 32 31 31 31 31 31 4 1 0 | 100 100 99 96 89 76 60 51 46 43 40 39 | 100 100 100 100 100 99 98 97 95 92 88 82 |
| Magus of the Moon | 3 | 63 46 36 35 35 35 35 10 2 1 0 0 | 100 100 95 95 78 70 61 57 50 48 44 34 | 100 100 100 100 99 99 97 97 93 92 85 81 |
| Broadside Bombardiers | 3 | 100 100 94 94 85 77 58 18 10 8 5 5 | 100 100 100 100 99 99 98 97 93 87 78 66 | 100 100 100 100 100 100 100 100 99 99 98 98 |
| Hexing Squelcher | 3 | 65 46 36 35 35 35 13 12 4 2 1 1 | 100 100 96 96 81 74 65 60 52 51 41 37 | 100 100 100 100 99 99 98 97 94 93 86 83 |
| Fable of the Mirror-Breaker | 3 | 71 59 46 44 23 23 19 16 7 5 3 3 | 100 100 99 99 92 90 82 79 70 67 61 56 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ragavan, Nimble Pilferer | 3 | 62 42 36 36 36 21 17 14 8 2 1 1 | 100 100 97 97 86 81 71 65 56 53 47 43 | 100 100 100 100 99 99 99 99 97 96 92 91 |
| Fury | 3 | 100 100 100 100 64 46 35 34 34 34 34 34 | 100 100 100 100 100 100 100 100 100 100 96 96 | all 100 |
| Pyrogoyf | 3 | 46 38 35 35 35 35 35 7 4 2 2 1 | 100 96 96 82 75 65 61 53 51 46 45 34 | 100 100 100 99 99 98 98 94 93 88 84 80 |
| Pinnacle Monk | 3 | 94 58 41 36 36 36 36 36 36 14 4 2 | 100 100 99 98 95 88 77 68 61 55 50 48 | 100 100 100 100 100 100 99 99 98 96 95 92 |
| Magus of the Moon | 4 | 71 52 42 40 40 40 40 24 8 6 3 3 | 100 100 98 98 90 86 78 74 64 62 56 51 | 100 100 100 100 99 99 99 99 97 96 94 92 |
| Broadside Bombardiers | 4 | 100 100 97 97 94 90 77 35 25 20 15 14 | 100 100 100 100 99 99 99 99 97 95 91 83 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Hexing Squelcher | 4 | 72 54 43 41 41 41 28 27 15 9 5 4 | 100 100 98 98 91 88 80 75 67 64 56 54 | 100 100 100 100 99 99 99 99 97 97 94 93 |
| Fable of the Mirror-Breaker | 4 | 76 67 53 49 39 38 35 32 19 13 8 6 | 100 100 100 100 96 96 90 88 82 78 73 69 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Ragavan, Nimble Pilferer | 4 | 67 49 41 40 40 34 31 29 20 7 5 5 | 100 100 98 98 92 89 82 77 70 67 60 57 | 100 100 100 100 100 100 99 99 98 97 96 95 |
| Fury | 4 | 100 100 100 100 72 55 43 41 40 40 40 40 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| Pyrogoyf | 4 | 54 47 42 41 41 41 41 19 10 6 5 4 | 100 98 98 92 88 81 77 69 66 60 58 52 | 100 100 100 100 100 99 99 97 97 95 94 91 |
| Pinnacle Monk | 4 | 96 72 51 42 41 41 41 41 41 28 11 6 | 100 100 100 99 98 95 89 83 77 71 64 60 | 100 100 100 100 100 100 99 99 99 98 98 96 |
| Magus of the Moon + Magus of the Moon | 1 | 100 100 24 22 15 15 15 15 15 0 0 0 | 100 100 100 100 100 100 71 71 40 39 32 32 | 100 100 100 100 100 100 100 100 100 100 89 89 |
| Magus of the Moon + Broadside Bombardiers | 1 | 100 100 100 100 100 100 100 22 21 11 11 0 | 100 100 100 100 100 100 100 100 100 100 100 72 | all 100 |
| Magus of the Moon + Hexing Squelcher | 1 | 100 100 24 23 15 15 15 15 15 0 0 0 | 100 100 100 100 100 100 69 69 40 39 32 32 | 100 100 100 100 100 100 100 100 100 100 88 88 |
| Magus of the Moon + Fable of the Mirror-Breaker | 1 | 100 100 36 32 24 24 22 22 22 2 1 1 | 100 100 100 100 100 100 91 91 69 67 51 48 | all 100 |
| Magus of the Moon + Ragavan, Nimble Pilferer | 1 | 100 100 39 28 26 26 26 26 26 0 0 0 | 100 100 100 100 100 100 86 86 57 50 42 40 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Magus of the Moon + Fury | 1 | 100 100 100 100 100 100 23 22 14 14 14 14 | all 100 | all 100 |
| Magus of the Moon + Pyrogoyf | 1 | 100 25 23 15 15 15 15 15 15 0 0 0 | 100 100 100 100 100 72 72 41 39 33 32 32 | 100 100 100 100 100 100 100 100 100 90 90 78 |
| Magus of the Moon + Pinnacle Monk | 1 | 100 100 56 22 14 14 14 14 14 14 14 0 | 100 100 100 100 100 100 91 76 58 43 35 32 | 100 100 100 100 100 100 100 100 100 100 97 93 |
| Broadside Bombardiers + Broadside Bombardiers | 1 | 100 100 88 88 72 72 46 39 28 16 8 0 | 100 100 100 100 100 100 97 97 91 91 83 80 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Broadside Bombardiers + Hexing Squelcher | 1 | 100 100 100 100 100 100 44 35 19 12 1 0 | 100 100 100 100 100 100 100 100 100 100 83 80 | all 100 |
| Broadside Bombardiers + Fable of the Mirror-Breaker | 1 | 100 100 100 100 75 75 58 42 20 6 4 4 | 100 100 100 100 100 100 100 100 98 98 97 95 | all 100 |
| Broadside Bombardiers + Ragavan, Nimble Pilferer | 1 | 100 100 100 100 100 78 65 50 39 3 3 1 | 100 100 100 100 100 100 100 100 100 98 97 93 | all 100 |
| Broadside Bombardiers + Fury | 1 | all 100 | all 100 | all 100 |
| Broadside Bombardiers + Pyrogoyf | 1 | 100 100 100 100 100 100 100 30 24 13 13 0 | 100 100 100 100 100 100 100 100 100 100 100 77 | all 100 |
| Broadside Bombardiers + Pinnacle Monk | 1 | 100 100 100 100 100 100 100 100 100 67 25 13 | 100 100 100 100 100 100 100 100 100 100 100 97 | all 100 |
| Hexing Squelcher + Hexing Squelcher | 1 | 100 100 33 28 21 21 21 21 0 0 0 0 | 100 100 100 100 100 100 75 75 45 42 35 34 | 100 100 100 100 100 100 100 100 100 100 90 90 |
| Hexing Squelcher + Fable of the Mirror-Breaker | 1 | 100 100 44 37 28 28 27 26 2 2 1 1 | 100 100 100 100 100 100 92 92 72 69 54 50 | all 100 |
| Hexing Squelcher + Ragavan, Nimble Pilferer | 1 | 100 100 43 31 28 28 28 28 1 1 0 0 | 100 100 100 100 100 100 88 88 61 54 46 43 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Hexing Squelcher + Fury | 1 | 100 100 100 100 100 100 33 28 21 21 21 21 | all 100 | all 100 |
| Hexing Squelcher + Pyrogoyf | 1 | 100 32 28 21 21 21 21 21 21 0 0 0 | 100 100 100 100 100 77 76 46 41 35 34 33 | 100 100 100 100 100 100 100 100 100 91 91 83 |
| Hexing Squelcher + Pinnacle Monk | 1 | 100 100 68 28 20 20 20 20 20 20 20 0 | 100 100 100 100 100 100 94 81 65 50 38 34 | 100 100 100 100 100 100 100 100 100 100 98 94 |
| Fable of the Mirror-Breaker + Fable of the Mirror-Breaker | 1 | 100 100 51 42 33 33 7 6 4 3 2 2 | 100 100 100 100 100 100 96 96 83 82 65 63 | all 100 |
| Fable of the Mirror-Breaker + Ragavan, Nimble Pilferer | 1 | 100 100 53 39 35 35 33 8 5 4 3 2 | 100 100 100 100 100 100 95 95 79 75 65 60 | all 100 |
| Fable of the Mirror-Breaker + Fury | 1 | 100 100 100 100 100 100 45 37 29 29 29 29 | all 100 | all 100 |
| Fable of the Mirror-Breaker + Pyrogoyf | 1 | 100 51 37 29 28 26 26 26 25 5 2 2 | 100 100 100 100 100 94 94 77 75 58 57 49 | all 100 |
| Fable of the Mirror-Breaker + Pinnacle Monk | 1 | 100 100 77 38 29 28 28 26 26 25 25 2 | 100 100 100 100 100 100 99 95 87 76 65 56 | all 100 |
| Ragavan, Nimble Pilferer + Fury | 1 | 100 100 100 100 100 100 45 31 29 29 29 29 | all 100 | all 100 |
| Ragavan, Nimble Pilferer + Pyrogoyf | 1 | 100 42 31 28 28 28 28 28 28 1 0 0 | 100 100 100 100 100 89 89 63 54 45 44 40 | 100 100 100 100 100 100 100 100 100 98 97 94 |
| Ragavan, Nimble Pilferer + Pinnacle Monk | 1 | 100 100 82 35 28 28 28 28 28 28 28 3 | 100 100 100 100 100 100 99 94 83 69 54 46 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Fury + Fury | 1 | 100 100 100 100 100 100 100 100 100 100 34 28 | all 100 | all 100 |
| Fury + Pyrogoyf | 1 | 100 100 100 100 100 33 29 21 21 21 21 21 | all 100 | all 100 |
| Fury + Pinnacle Monk | 1 | 100 100 100 100 100 100 68 29 20 20 20 20 | all 100 | all 100 |
| Pyrogoyf + Pyrogoyf | 1 | 32 29 20 20 20 20 20 20 0 0 0 0 | 100 100 100 100 78 78 45 43 35 34 33 33 | 100 100 100 100 100 100 100 100 92 92 83 83 |
| Pyrogoyf + Pinnacle Monk | 1 | 100 68 28 20 20 20 20 20 20 20 0 0 | 100 100 100 100 100 94 82 66 49 39 34 33 | 100 100 100 100 100 100 100 100 100 98 95 91 |
| Magus of the Moon + Magus of the Moon | 2 | 100 100 51 41 33 33 33 33 33 3 0 0 | 100 100 100 100 100 100 89 89 62 57 48 45 | 100 100 100 100 100 100 100 100 100 100 96 96 |
| Magus of the Moon + Broadside Bombardiers | 2 | 100 100 100 100 100 100 100 58 48 21 20 3 | 100 100 100 100 100 100 100 100 100 100 100 94 | all 100 |
| Magus of the Moon + Hexing Squelcher | 2 | 100 100 52 41 32 32 32 32 32 3 0 0 | 100 100 100 100 100 100 90 90 63 56 47 44 | 100 100 100 100 100 100 100 100 100 100 96 96 |
| Magus of the Moon + Fable of the Mirror-Breaker | 2 | 100 100 60 49 38 38 36 36 35 5 2 2 | 100 100 100 100 100 100 96 96 82 79 67 60 | all 100 |
| Magus of the Moon + Ragavan, Nimble Pilferer | 2 | 100 100 55 36 33 33 33 33 33 4 1 1 | 100 100 100 100 100 100 93 93 74 66 57 53 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Magus of the Moon + Fury | 2 | 100 100 100 100 100 100 51 40 32 32 32 32 | all 100 | all 100 |
| Magus of the Moon + Pyrogoyf | 2 | 100 51 41 32 32 32 32 32 32 1 0 0 | 100 100 100 100 100 90 90 64 56 47 45 41 | 100 100 100 100 100 100 100 100 100 96 96 93 |
| Magus of the Moon + Pinnacle Monk | 2 | 100 100 86 42 33 32 32 32 32 32 32 1 | 100 100 100 100 100 100 98 94 84 69 52 45 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Broadside Bombardiers + Broadside Bombardiers | 2 | 100 100 99 99 94 94 82 78 65 51 36 8 | 100 100 100 100 100 100 100 100 99 99 96 96 | all 100 |
| Broadside Bombardiers + Hexing Squelcher | 2 | 100 100 100 100 100 100 80 72 49 22 5 4 | 100 100 100 100 100 100 100 100 100 100 96 96 | all 100 |
| Broadside Bombardiers + Fable of the Mirror-Breaker | 2 | 100 100 100 100 94 94 85 74 50 17 9 7 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Broadside Bombardiers + Ragavan, Nimble Pilferer | 2 | 100 100 100 100 100 92 85 76 63 10 8 5 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Broadside Bombardiers + Fury | 2 | all 100 | all 100 | all 100 |
| Broadside Bombardiers + Pyrogoyf | 2 | 100 100 100 100 100 100 100 58 35 21 20 5 | 100 100 100 100 100 100 100 100 100 100 100 94 | all 100 |
| Broadside Bombardiers + Pinnacle Monk | 2 | 100 100 100 100 100 100 100 100 100 90 41 23 | all 100 | all 100 |
| Hexing Squelcher + Hexing Squelcher | 2 | 100 100 59 42 33 33 33 33 4 4 1 1 | 100 100 100 100 100 100 92 92 70 60 53 48 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Hexing Squelcher + Fable of the Mirror-Breaker | 2 | 100 100 64 51 39 39 38 37 8 7 3 3 | 100 100 100 100 100 100 97 97 85 82 72 65 | all 100 |
| Hexing Squelcher + Ragavan, Nimble Pilferer | 2 | 100 100 57 36 33 33 33 33 7 5 3 2 | 100 100 100 100 100 100 95 95 79 70 61 56 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Hexing Squelcher + Fury | 2 | 100 100 100 100 100 100 58 41 32 32 32 32 | all 100 | all 100 |
| Hexing Squelcher + Pyrogoyf | 2 | 100 57 42 33 33 33 33 33 33 2 1 0 | 100 100 100 100 100 93 92 70 61 53 49 44 | 100 100 100 100 100 100 100 100 100 98 98 95 |
| Hexing Squelcher + Pinnacle Monk | 2 | 100 100 90 47 34 32 32 32 32 32 32 5 | 100 100 100 100 100 100 99 96 89 76 61 52 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Fable of the Mirror-Breaker + Fable of the Mirror-Breaker | 2 | 100 100 68 54 43 42 18 16 12 9 5 4 | 100 100 100 100 100 100 99 99 91 89 81 78 | all 100 |
| Fable of the Mirror-Breaker + Ragavan, Nimble Pilferer | 2 | 100 100 62 45 39 38 37 17 13 10 7 3 | 100 100 100 100 100 100 98 98 89 86 77 72 | all 100 |
| Fable of the Mirror-Breaker + Fury | 2 | 100 100 100 100 100 100 65 51 39 38 38 38 | all 100 | all 100 |
| Fable of the Mirror-Breaker + Pyrogoyf | 2 | 100 70 51 44 39 38 37 37 37 12 5 3 | 100 100 100 100 100 98 98 89 86 73 72 63 | all 100 |
| Fable of the Mirror-Breaker + Pinnacle Monk | 2 | 100 100 92 57 42 38 38 38 37 36 36 9 | 100 100 100 100 100 100 100 99 96 90 81 72 | all 100 |
| Ragavan, Nimble Pilferer + Fury | 2 | 100 100 100 100 100 100 56 36 33 33 33 33 | all 100 | all 100 |
| Ragavan, Nimble Pilferer + Pyrogoyf | 2 | 100 54 36 33 33 33 33 33 33 4 2 2 | 100 100 100 100 100 95 94 79 70 60 56 47 | 100 100 100 100 100 100 100 100 100 99 99 97 |
| Ragavan, Nimble Pilferer + Pinnacle Monk | 2 | 100 100 92 48 34 33 33 33 33 33 33 12 | 100 100 100 100 100 100 99 98 94 85 72 62 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Fury + Fury | 2 | 100 100 100 100 100 100 100 100 100 100 58 42 | all 100 | all 100 |
| Fury + Pyrogoyf | 2 | 100 100 100 100 100 56 40 32 32 32 32 32 | all 100 | all 100 |
| Fury + Pinnacle Monk | 2 | 100 100 100 100 100 100 90 46 34 32 32 32 | all 100 | all 100 |
| Pyrogoyf + Pyrogoyf | 2 | 53 44 34 33 33 33 33 33 2 2 0 0 | 100 100 100 100 92 92 69 64 52 51 44 43 | 100 100 100 100 100 100 100 100 98 98 95 95 |
| Pyrogoyf + Pinnacle Monk | 2 | 100 90 49 36 33 33 33 33 33 33 5 1 | 100 100 100 100 100 99 96 89 76 62 52 48 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Magus of the Moon + Magus of the Moon | 3 | 100 100 64 47 36 36 36 36 36 10 2 1 | 100 100 100 100 100 100 95 95 79 71 63 58 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Magus of the Moon + Broadside Bombardiers | 3 | 100 100 100 100 100 100 100 80 68 29 24 11 | 100 100 100 100 100 100 100 100 100 100 100 98 | all 100 |
| Magus of the Moon + Hexing Squelcher | 3 | 100 100 64 47 37 37 37 37 37 10 2 1 | 100 100 100 100 100 100 94 94 78 70 62 57 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Magus of the Moon + Fable of the Mirror-Breaker | 3 | 100 100 69 56 44 42 41 41 40 14 5 4 | 100 100 100 100 100 100 98 98 89 87 79 73 | all 100 |
| Magus of the Moon + Ragavan, Nimble Pilferer | 3 | 100 100 61 41 36 36 36 36 36 12 4 3 | 100 100 100 100 100 100 96 96 83 76 68 63 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Magus of the Moon + Fury | 3 | 100 100 100 100 100 100 63 46 35 35 35 35 | all 100 | all 100 |
| Magus of the Moon + Pyrogoyf | 3 | 100 65 47 38 36 36 36 36 36 4 2 1 | 100 100 100 100 100 95 95 80 71 62 58 51 | 100 100 100 100 100 100 100 100 100 99 99 97 |
| Magus of the Moon + Pinnacle Monk | 3 | 100 100 94 52 39 36 36 36 36 36 36 7 | 100 100 100 100 100 100 99 98 93 84 70 61 | all 100 |
| Broadside Bombardiers + Broadside Bombardiers | 3 | 100 100 100 100 98 98 91 89 81 69 57 29 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| Broadside Bombardiers + Hexing Squelcher | 3 | 100 100 100 100 100 100 90 84 66 29 13 12 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| Broadside Bombardiers + Fable of the Mirror-Breaker | 3 | 100 100 100 100 97 97 93 87 69 34 20 15 | all 100 | all 100 |
| Broadside Bombardiers + Ragavan, Nimble Pilferer | 3 | 100 100 100 100 100 95 91 85 73 22 18 14 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Broadside Bombardiers + Fury | 3 | all 100 | all 100 | all 100 |
| Broadside Bombardiers + Pyrogoyf | 3 | 100 100 100 100 100 100 100 73 41 29 25 14 | 100 100 100 100 100 100 100 100 100 100 100 97 | all 100 |
| Broadside Bombardiers + Pinnacle Monk | 3 | 100 100 100 100 100 100 100 100 100 92 52 30 | all 100 | all 100 |
| Hexing Squelcher + Hexing Squelcher | 3 | 100 100 66 48 37 36 36 36 13 12 4 3 | 100 100 100 100 100 100 96 96 82 74 66 61 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Hexing Squelcher + Fable of the Mirror-Breaker | 3 | 100 100 70 58 45 43 42 42 20 18 9 7 | 100 100 100 100 100 100 99 99 92 90 82 76 | all 100 |
| Hexing Squelcher + Ragavan, Nimble Pilferer | 3 | 100 100 62 42 37 37 37 37 18 16 9 4 | 100 100 100 100 100 100 96 96 86 80 72 67 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Hexing Squelcher + Fury | 3 | 100 100 100 100 100 100 66 47 36 36 36 36 | all 100 | all 100 |
| Hexing Squelcher + Pyrogoyf | 3 | 100 67 48 40 37 37 37 37 37 8 4 2 | 100 100 100 100 100 96 96 83 76 67 63 55 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Hexing Squelcher + Pinnacle Monk | 3 | 100 100 94 59 41 37 36 36 36 36 36 13 | 100 100 100 100 100 100 99 98 95 87 77 68 | all 100 |
| Fable of the Mirror-Breaker + Fable of the Mirror-Breaker | 3 | 100 100 74 62 49 47 29 28 24 20 11 8 | 100 100 100 100 100 100 99 99 95 94 89 87 | all 100 |
| Fable of the Mirror-Breaker + Ragavan, Nimble Pilferer | 3 | 100 100 68 54 45 43 42 29 25 22 14 6 | 100 100 100 100 100 100 99 99 94 92 86 81 | all 100 |
| Fable of the Mirror-Breaker + Fury | 3 | 100 100 100 100 100 100 71 58 44 42 41 41 | all 100 | all 100 |
| Fable of the Mirror-Breaker + Pyrogoyf | 3 | 100 80 60 53 45 44 42 42 42 23 11 6 | 100 100 100 100 100 100 100 96 94 85 84 75 | all 100 |
| Fable of the Mirror-Breaker + Pinnacle Monk | 3 | 100 100 95 69 51 44 43 43 42 42 41 20 | 100 100 100 100 100 100 100 100 99 95 90 84 | all 100 |
| Ragavan, Nimble Pilferer + Fury | 3 | 100 100 100 100 100 100 62 42 37 36 36 36 | all 100 | all 100 |
| Ragavan, Nimble Pilferer + Pyrogoyf | 3 | 100 62 41 38 36 36 36 36 36 10 4 3 | 100 100 100 100 100 97 97 86 80 72 67 58 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Ragavan, Nimble Pilferer + Pinnacle Monk | 3 | 100 100 94 60 40 36 36 36 36 36 36 21 | 100 100 100 100 100 100 100 99 96 92 84 76 | all 100 |
| Fury + Fury | 3 | 100 100 100 100 100 100 100 100 100 100 65 47 | all 100 | all 100 |
| Fury + Pyrogoyf | 3 | 100 100 100 100 100 67 48 39 36 36 36 36 | all 100 | all 100 |
| Fury + Pinnacle Monk | 3 | 100 100 100 100 100 100 94 59 41 36 36 36 | all 100 | all 100 |
| Pyrogoyf + Pyrogoyf | 3 | 62 53 39 39 36 36 36 36 8 7 2 2 | 100 100 100 100 96 96 82 77 67 66 55 54 | 100 100 100 100 100 100 100 100 99 99 98 98 |
| Pyrogoyf + Pinnacle Monk | 3 | 100 93 61 44 37 36 36 36 36 36 15 5 | 100 100 100 100 100 99 98 95 88 78 69 62 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Magus of the Moon + Magus of the Moon | 4 | 100 100 73 54 44 43 42 42 42 25 10 7 | 100 100 100 100 100 100 98 98 91 87 79 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Magus of the Moon + Broadside Bombardiers | 4 | 100 100 100 100 100 100 100 93 83 41 32 23 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Magus of the Moon + Hexing Squelcher | 4 | 100 100 72 53 42 41 40 40 40 24 9 7 | 100 100 100 100 100 100 98 98 91 86 78 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Magus of the Moon + Fable of the Mirror-Breaker | 4 | 100 100 77 67 52 48 46 46 46 28 14 11 | 100 100 100 100 100 100 100 100 96 95 89 86 | all 100 |
| Magus of the Moon + Ragavan, Nimble Pilferer | 4 | 100 100 67 47 41 40 40 40 40 26 14 7 | 100 100 100 100 100 100 98 98 91 88 81 76 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Magus of the Moon + Fury | 4 | 100 100 100 100 100 100 72 54 43 42 42 42 | all 100 | all 100 |
| Magus of the Moon + Pyrogoyf | 4 | 100 74 53 45 41 41 41 41 41 13 8 4 | 100 100 100 100 100 98 98 91 87 79 75 66 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Magus of the Moon + Pinnacle Monk | 4 | 100 100 96 67 47 41 40 40 40 40 40 22 | 100 100 100 100 100 100 100 99 98 95 88 81 | all 100 |
| Broadside Bombardiers + Broadside Bombardiers | 4 | 100 100 100 100 99 99 97 96 92 85 78 57 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Broadside Bombardiers + Hexing Squelcher | 4 | 100 100 100 100 100 100 95 92 81 43 28 25 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Broadside Bombardiers + Fable of the Mirror-Breaker | 4 | 100 100 100 100 99 99 97 94 84 55 38 30 | all 100 | all 100 |
| Broadside Bombardiers + Ragavan, Nimble Pilferer | 4 | 100 100 100 100 100 98 95 92 82 40 31 27 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Broadside Bombardiers + Fury | 4 | all 100 | all 100 | all 100 |
| Broadside Bombardiers + Pyrogoyf | 4 | 100 100 100 100 100 100 100 84 49 38 31 26 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Broadside Bombardiers + Pinnacle Monk | 4 | 100 100 100 100 100 100 100 100 100 95 70 43 | all 100 | all 100 |
| Hexing Squelcher + Hexing Squelcher | 4 | 100 100 72 55 44 42 42 42 30 28 15 9 | 100 100 100 100 100 100 98 98 91 87 80 76 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Hexing Squelcher + Fable of the Mirror-Breaker | 4 | 100 100 78 69 54 51 49 48 36 34 21 16 | 100 100 100 100 100 100 99 99 96 96 91 88 | all 100 |
| Hexing Squelcher + Ragavan, Nimble Pilferer | 4 | 100 100 69 50 42 41 41 41 33 31 21 9 | 100 100 100 100 100 100 98 98 92 89 83 78 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Hexing Squelcher + Fury | 4 | 100 100 100 100 100 100 72 55 43 42 41 41 | all 100 | all 100 |
| Hexing Squelcher + Pyrogoyf | 4 | 100 75 55 48 42 42 41 41 41 19 11 6 | 100 100 100 100 100 98 98 92 88 81 77 69 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Hexing Squelcher + Pinnacle Monk | 4 | 100 100 96 74 52 43 41 41 41 41 41 29 | 100 100 100 100 100 100 100 99 98 95 90 84 | all 100 |
| Fable of the Mirror-Breaker + Fable of the Mirror-Breaker | 4 | 100 100 79 71 58 54 45 44 41 38 26 18 | 100 100 100 100 100 100 100 100 98 98 94 93 | all 100 |
| Fable of the Mirror-Breaker + Ragavan, Nimble Pilferer | 4 | 100 100 74 63 52 49 48 43 40 37 27 15 | 100 100 100 100 100 100 100 100 97 96 92 90 | all 100 |
| Fable of the Mirror-Breaker + Fury | 4 | 100 100 100 100 100 100 77 68 54 49 48 47 | all 100 | all 100 |
| Fable of the Mirror-Breaker + Pyrogoyf | 4 | 100 87 70 62 53 51 48 48 47 36 21 15 | 100 100 100 100 100 100 100 99 98 93 92 86 | all 100 |
| Fable of the Mirror-Breaker + Pinnacle Monk | 4 | 100 100 97 82 62 52 49 48 48 48 47 35 | 100 100 100 100 100 100 100 100 100 98 96 93 | all 100 |
| Ragavan, Nimble Pilferer + Fury | 4 | 100 100 100 100 100 100 67 50 42 41 41 41 | all 100 | all 100 |
| Ragavan, Nimble Pilferer + Pyrogoyf | 4 | 100 72 49 46 41 41 41 41 41 23 10 8 | 100 100 100 100 100 99 98 93 90 84 79 72 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Ragavan, Nimble Pilferer + Pinnacle Monk | 4 | 100 100 95 74 50 42 41 41 41 41 41 33 | 100 100 100 100 100 100 100 99 98 96 92 87 | all 100 |
| Fury + Fury | 4 | 100 100 100 100 100 100 100 100 100 100 73 56 | all 100 | all 100 |
| Fury + Pyrogoyf | 4 | 100 100 100 100 100 75 55 48 42 42 41 41 | all 100 | all 100 |
| Fury + Pinnacle Monk | 4 | 100 100 100 100 100 100 96 73 52 43 41 41 | all 100 | all 100 |
| Pyrogoyf + Pyrogoyf | 4 | 71 63 46 45 41 41 41 40 19 16 7 7 | 100 100 100 100 98 98 91 89 81 79 69 69 | 100 100 100 100 100 100 100 100 99 99 99 99 |
| Pyrogoyf + Pinnacle Monk | 4 | 100 96 76 57 47 43 42 42 42 42 31 16 | 100 100 100 100 100 100 99 98 95 91 85 78 | all 100 |
