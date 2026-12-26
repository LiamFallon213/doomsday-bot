# Daze Shredder: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 5.8 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/daze_shredder/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Daze Shredder (https://moxfield.com/decks/xYpJYX_ynECzSu3_cPI5IQ), from Metaconfluence's tier list: 3 Dauthi Voidwalker, 4 Moonshadow, 4 Nethergoyf, 4 Orcish Bowmasters, 3 Super Shredder, 4 Thoughtseize, 3 Treasure Cruise, 4 Dark Ritual, 4 Daze, 4 Fatal Push, 4 Mishra's Bauble, 4 Bloodstained Mire, 4 Polluted Delta, 4 Strip Mine, 2 Swamp, 1 Undercity Sewers, 2 Verdant Catacombs, 2 Watery Grave.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 46 26 17 10 4 1 0 0 0 0 0 0 | 91 78 68 58 49 40 31 22 18 13 10 6 |
| 1 | normal | 42 26 16 10 5 3 1 1 0 0 0 0 | 90 76 66 56 48 39 30 23 18 14 11 8 | 98 96 94 91 86 81 76 68 62 56 49 44 |
| 2 | normal | 80 65 48 33 21 13 7 4 2 1 0 0 | 98 95 92 88 82 76 68 60 52 44 36 30 | 99 99 98 97 95 94 92 89 87 84 79 76 |
| 3 | normal | 92 85 73 59 45 31 20 12 7 3 2 1 | 99 98 96 94 91 88 83 79 72 66 59 52 | 100 99 99 99 98 97 96 94 93 92 89 86 |
| 4 | normal | 94 89 80 67 54 40 28 18 11 6 3 2 | 99 99 97 96 93 91 87 84 78 73 66 61 | 100 99 99 99 98 98 97 96 95 94 92 90 |
| 0 | keeps Fatal Push up | 0 0 0 0 0 0 0 0 0 0 0 0 | 30 18 12 7 3 1 0 0 0 0 0 0 | 70 57 48 40 33 27 21 16 12 9 7 5 |
| 1 | keeps Fatal Push up | 26 17 10 6 3 2 1 0 0 0 0 0 | 67 54 45 38 31 25 20 15 12 9 7 5 | 86 80 76 71 65 59 54 47 43 38 33 29 |
| 2 | keeps Fatal Push up | 62 48 34 24 15 9 5 3 1 1 0 0 | 89 82 76 70 64 57 51 43 37 31 26 21 | 95 93 92 90 86 83 80 75 71 67 63 59 |
| 3 | keeps Fatal Push up | 84 74 61 48 35 24 16 9 5 3 1 0 | 97 95 92 88 84 80 74 68 61 55 48 42 | 99 98 98 97 95 94 93 90 88 86 82 79 |
| 4 | keeps Fatal Push up | 92 85 75 62 48 35 23 15 9 5 2 1 | 99 98 96 94 91 89 84 80 74 68 61 55 | 100 99 99 99 98 97 96 95 94 92 90 88 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 45 25 16 10 4 1 0 0 0 0 0 0 | 89 75 65 55 47 39 30 22 18 13 10 6 |
| 1 | post-board | 38 24 15 9 4 2 1 1 0 0 0 0 | 88 72 62 52 44 36 28 21 17 13 10 8 | 97 95 94 90 84 79 74 64 59 53 46 41 |
| 2 | post-board | 77 61 44 32 20 12 7 4 2 1 0 0 | 97 94 91 86 80 74 66 57 50 42 35 29 | 99 99 98 97 95 94 92 88 86 83 78 74 |
| 3 | post-board | 91 84 72 58 44 31 20 12 7 3 2 1 | 99 98 96 94 91 88 82 78 71 66 58 52 | 100 99 99 99 98 97 96 94 93 92 89 86 |
| 4 | post-board | 94 89 80 68 54 41 28 18 11 6 3 2 | 99 99 97 96 94 91 88 84 78 74 67 62 | 100 100 99 99 98 98 97 96 95 94 92 90 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 46 26 17 10 4 1 0 0 0 0 0 0 | 91 78 68 58 49 40 31 22 18 13 10 6 |
| 1 | their best creature is gone | 20 12 6 4 2 1 1 0 0 0 0 0 | 77 53 38 28 23 18 14 11 8 6 4 4 | 92 88 85 78 71 63 56 44 38 31 25 22 |
| 2 | their best creature is gone | 53 38 23 16 10 6 3 2 1 0 0 0 | 88 78 69 62 56 49 41 34 28 23 18 15 | 95 92 91 87 82 79 75 68 64 60 54 50 |
| 3 | their best creature is gone | 73 62 47 36 24 16 9 6 3 1 1 0 | 92 90 82 79 74 68 60 54 47 42 35 30 | 97 95 94 93 89 87 84 81 78 75 70 66 |
| 4 | their best creature is gone | 76 67 53 41 29 20 13 8 4 2 1 1 | 94 91 85 82 77 72 64 59 53 47 40 35 | 97 96 95 94 90 89 87 84 81 78 74 70 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 46 26 17 10 4 1 0 0 0 0 0 0 | 91 78 68 58 49 40 31 22 18 13 10 6 |
| 1 | their best two are gone | 7 4 2 1 0 0 0 0 0 0 0 0 | 67 38 22 13 8 6 4 3 2 2 1 1 | 88 81 77 68 60 51 44 30 24 17 12 9 |
| 2 | their best two are gone | 20 15 8 5 3 2 1 0 0 0 0 0 | 72 51 40 29 23 19 15 12 9 7 5 4 | 88 82 79 70 62 56 50 40 35 29 25 21 |
| 3 | their best two are gone | 39 30 18 12 8 4 2 1 1 0 0 0 | 75 66 55 48 41 36 29 24 20 16 13 11 | 90 84 81 76 68 64 59 53 48 45 39 36 |
| 4 | their best two are gone | 42 34 23 16 10 6 4 2 1 0 0 0 | 78 70 58 52 45 40 33 28 24 20 16 13 | 91 86 83 79 71 67 63 57 52 49 43 39 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 42 24 16 9 4 1 0 0 0 0 0 0 | 86 72 63 54 45 37 29 21 16 12 9 6 |
| 1 | 31 20 12 7 4 2 1 1 0 0 0 0 | 80 63 52 43 36 29 23 17 14 10 8 6 | 93 89 87 82 76 70 64 55 50 44 38 33 |
| 2 | 66 52 37 26 16 10 5 3 1 1 0 0 | 92 86 80 74 69 62 55 47 40 34 28 23 | 97 95 94 92 88 86 83 78 75 71 66 63 |
| 3 | 83 74 61 49 36 25 16 9 5 3 1 1 | 95 94 89 87 83 78 72 67 61 55 48 43 | 98 97 97 96 93 92 91 88 86 84 80 77 |
| 4 | 87 80 69 57 44 32 22 14 8 5 2 1 | 97 95 92 90 86 83 78 74 68 63 56 51 | 99 98 97 97 95 94 93 91 89 87 84 82 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 4.2, 3.5, 2.9, 2.9 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.47, 0.5, 0.55, 0.61 | 0.52, 0.55, 0.52, 0.58 | 0.61, 0.64, 0.55, 0.61 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Dauthi Voidwalker | 3, x1 | 6, x0.9 | 9, x0.9 |
| Moonshadow | 2.5, x1.35 | 4.5, x1.49 | 5.5, x1.22 |
| Nethergoyf | 2.5, x2.01 | 4.5, x1.65 | 6.5, x1.11 |
| Orcish Bowmasters | 2, x1.22 | 4, x1.11 | 6, x1 |
| Super Shredder | 2.5, x1.11 | 3.5, x2.23 | 5.5, x1.65 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.39 | 1.83 | 1.87 |
| keeps Fatal Push up | 1.0, 1.02, 1.0, 0.98 | 0.76, 0.87, 0.9, 0.92 | 0.61, 0.8, 0.89, 0.9 |
| post-board | 1.02, 1.02, 1.02, 1.0 | 1.0, 1.02, 1.02, 1.0 | 0.98, 1.0, 1.02, 1.02 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 2.4, 0.1 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 39, 46, 49, 56 | 39, 45, 50, 55, 61 | 46, 50, 56, 61, 67 | 51, 56, 62, 66, 71 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 39, 10, 9, 12, 13 | 46, 19, 20, 24, 25 | 51, 28, 30, 34, 35 |
| Kill | 0, 41, 46, 49, 54 | 39, 48, 52, 55, 60 | 47, 53, 57, 61, 66 | 52, 58, 62, 66, 70 |
| Orcish Bowmasters | 0, 0, 32, 15, 5 | 0, 16, 12, 5, 2 | 18, 8, 4, 2, 2 | 9, 5, 3, 2, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 39, 37, 37, 43 | 48, 44, 43, 44, 49 | 53, 50, 49, 50, 54 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 41, 30, 8, 10, 13 | 48, 36, 17, 21, 23 | 53, 41, 26, 30, 32 |
| Discard | 0, 0, 0, 0, 0 | 44, 14, 10, 10, 11 | 51, 21, 18, 20, 22 | 56, 29, 27, 29, 31 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 13, 22, 13, 11, 12 | 36, 30, 22, 21, 23 | 42, 38, 31, 30, 32 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 39, 45, 50, 55 | 39, 45, 50, 56, 60 | 46, 50, 56, 62, 66 | 51, 56, 62, 67, 70 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 39, 10, 9, 12, 13 | 46, 18, 20, 24, 24 | 51, 28, 31, 34, 35 |
| Surgical Extraction | 19, 22, 26, 28, 32 | 22, 27, 30, 32, 37 | 26, 30, 34, 37, 41 | 30, 34, 38, 41, 45 |
| Orcish Bowmasters | 0, 0, 34, 17, 6 | 0, 17, 13, 5, 2 | 20, 10, 5, 3, 2 | 10, 6, 3, 2, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 39, 37, 38, 44 | 48, 44, 44, 44, 49 | 53, 50, 50, 50, 54 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 30, 8, 10, 13 | 48, 36, 17, 21, 24 | 53, 42, 26, 29, 33 |
| Discard | 0, 0, 0, 0, 0 | 57, 24, 16, 14, 18 | 66, 34, 28, 29, 32 | 71, 43, 40, 41, 44 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 13, 22, 15, 11, 13 | 35, 30, 24, 21, 23 | 41, 38, 32, 30, 32 |

They could have stopped Doomsday itself in 46% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Fatal Push for 2 Inquisition of Kozilek, 2 Surgical Extraction. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Super Shredder only grows from their own permanents leaving, not from your fetches.
- Lurrus isn't cast.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Daze Shredder": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Daze Shredder" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 46 26 17 10 4 1 0 0 0 0 0 0 | 91 78 68 58 49 40 31 22 18 13 10 6 |
| 1 | second | taps out | no | 38 22 12 6 2 1 0 0 0 0 0 0 | 91 77 65 55 46 37 28 20 15 11 8 5 | 98 97 95 92 88 83 78 69 63 56 49 44 |
| 2 | second | taps out | no | 79 63 45 30 18 10 5 2 1 0 0 0 | 97 95 92 87 82 76 68 59 51 42 35 28 | 99 99 98 98 96 94 93 90 87 84 80 76 |
| 3 | second | taps out | no | 93 86 76 63 48 35 23 14 8 4 2 1 | 99 98 97 96 93 90 86 82 76 70 63 57 | 100 100 99 99 98 98 97 96 95 94 91 89 |
| 4 | second | taps out | no | 96 92 85 75 63 49 35 24 15 9 5 2 | 100 99 98 98 96 94 91 89 84 80 74 69 | 100 100 100 100 99 99 98 98 97 96 95 93 |
| 0 | first | taps out | no | all 0 | 47 26 17 9 4 1 0 0 0 0 0 0 | 91 78 69 58 50 40 31 22 18 13 9 6 |
| 1 | first | taps out | no | 30 16 7 3 1 0 0 0 0 0 0 0 | 86 69 57 45 36 27 19 13 9 6 4 2 | 97 94 92 87 81 74 68 57 51 44 37 31 |
| 2 | first | taps out | no | 72 53 34 21 10 5 2 1 0 0 0 0 | 96 92 87 81 74 66 56 46 38 30 23 17 | 99 98 97 96 93 91 88 84 80 76 70 65 |
| 3 | first | taps out | no | 89 79 65 50 35 22 13 7 3 1 1 0 | 98 97 94 92 87 84 77 72 64 58 50 43 | 99 99 99 98 97 96 95 92 90 88 85 82 |
| 4 | first | taps out | no | 94 88 78 66 51 38 25 15 9 4 2 1 | 99 99 97 96 93 91 87 83 77 72 64 59 | 100 99 99 99 98 98 97 96 95 94 91 90 |
| 0 | second | keeps Fatal Push up | no | all 0 | 30 18 12 7 3 1 0 0 0 0 0 0 | 70 57 48 40 33 27 21 16 12 9 7 5 |
| 1 | second | keeps Fatal Push up | no | 25 15 9 5 2 1 0 0 0 0 0 0 | 70 56 46 38 31 25 19 14 11 8 6 4 | 89 83 80 74 69 63 57 50 45 40 35 30 |
| 2 | second | keeps Fatal Push up | no | 60 46 32 22 13 7 3 2 1 0 0 0 | 89 81 76 69 63 57 50 42 36 30 25 20 | 95 94 92 90 87 84 80 75 71 67 63 59 |
| 3 | second | keeps Fatal Push up | no | 81 72 60 48 36 25 16 10 6 3 2 1 | 95 92 90 86 82 78 73 67 61 55 49 43 | 98 97 96 95 94 93 91 89 87 84 81 78 |
| 4 | second | keeps Fatal Push up | no | 89 84 75 63 51 38 27 18 11 6 3 2 | 97 96 95 93 90 87 84 80 74 70 63 58 | 99 99 98 98 97 96 96 94 93 92 89 88 |
| 0 | first | keeps Fatal Push up | no | all 0 | 30 17 12 7 3 1 0 0 0 0 0 0 | 69 57 48 40 33 26 21 15 12 9 7 5 |
| 1 | first | keeps Fatal Push up | no | 22 12 6 2 1 0 0 0 0 0 0 0 | 65 50 41 32 26 20 14 9 7 4 3 2 | 85 79 74 68 62 55 49 42 37 32 26 23 |
| 2 | first | keeps Fatal Push up | no | 55 40 26 16 8 4 2 1 0 0 0 0 | 85 77 70 64 57 49 42 35 28 22 17 13 | 92 90 88 85 81 77 74 68 64 60 54 50 |
| 3 | first | keeps Fatal Push up | no | 76 64 51 38 27 17 10 5 3 1 0 0 | 92 89 85 81 75 70 64 57 51 45 38 33 | 96 95 94 92 90 88 86 83 80 77 73 70 |
| 4 | first | keeps Fatal Push up | no | 85 77 66 54 41 29 19 11 6 3 2 1 | 95 93 91 88 85 81 76 71 65 60 52 47 | 98 97 96 96 94 93 92 90 88 86 83 81 |
| 0 | second | taps out | yes | all 0 | 45 25 17 10 4 1 0 0 0 0 0 0 | 89 75 65 55 47 39 30 22 17 13 10 7 |
| 1 | second | taps out | yes | 35 21 11 6 2 1 0 0 0 0 0 0 | 89 73 61 50 42 34 26 18 14 10 7 5 | 98 96 95 91 87 81 76 66 60 53 46 41 |
| 2 | second | taps out | yes | 76 59 41 28 17 9 5 2 1 0 0 0 | 97 94 90 86 80 73 65 56 48 40 33 27 | 99 99 98 97 95 94 92 89 87 83 79 75 |
| 3 | second | taps out | yes | 92 85 74 61 47 34 22 14 7 4 2 1 | 99 98 96 95 92 89 85 80 75 69 62 56 | 100 99 99 99 98 98 97 96 94 93 91 89 |
| 4 | second | taps out | yes | 96 92 85 75 63 49 36 24 15 9 5 2 | 99 99 98 97 96 94 91 89 84 81 75 70 | 100 100 100 99 99 99 98 98 97 96 95 94 |
| 0 | first | taps out | yes | all 0 | 45 25 17 10 4 1 0 0 0 0 0 0 | 89 75 65 55 47 39 30 22 17 13 10 7 |
| 1 | first | taps out | yes | 28 15 7 3 1 0 0 0 0 0 0 0 | 84 65 53 42 34 25 18 12 9 6 4 2 | 96 93 91 86 79 72 66 55 49 42 35 30 |
| 2 | first | taps out | yes | 69 50 32 20 10 5 2 1 0 0 0 0 | 95 91 85 78 71 63 54 44 36 29 22 17 | 98 97 97 95 92 90 87 82 78 74 68 64 |
| 3 | first | taps out | yes | 87 77 64 49 34 22 13 7 3 1 1 0 | 98 97 94 91 87 82 76 71 63 57 49 42 | 99 99 99 98 97 96 94 92 90 88 84 82 |
| 4 | first | taps out | yes | 94 87 78 65 51 38 25 16 9 5 2 1 | 99 98 97 96 93 91 86 83 77 72 64 59 | 100 99 99 99 98 98 97 96 95 94 91 90 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 63 30 16 8 3 2 1 0 0 0 0 0 | 88 82 77 67 57 46 36 25 18 12 8 5 |
| nothing | 2 | all 0 | 71 44 28 16 7 3 1 0 0 0 0 0 | 91 87 82 73 64 56 47 36 28 21 15 10 |
| nothing | 3 | all 0 | 75 55 40 27 12 6 2 1 0 0 0 0 | 93 89 85 78 70 63 55 46 39 31 23 18 |
| nothing | 4 | all 0 | 77 60 46 33 16 9 4 2 1 0 0 0 | 94 90 87 80 74 67 60 52 45 37 29 23 |
| Moonshadow | 1 | 61 27 9 2 0 0 0 0 0 0 0 0 | 99 97 93 85 78 62 49 35 23 15 8 5 | 100 100 99 99 97 96 94 90 86 82 75 70 |
| Nethergoyf | 1 | 74 33 6 0 0 0 0 0 0 0 0 0 | 100 98 94 87 75 61 47 29 20 12 6 3 | 100 100 99 99 97 95 93 88 84 78 71 63 |
| Dauthi Voidwalker | 1 | 100 31 1 0 0 0 0 0 0 0 0 0 | 100 100 100 100 86 75 62 31 17 8 3 1 | 100 100 100 100 100 100 100 94 91 87 81 76 |
| Super Shredder | 1 | 53 20 6 1 0 0 0 0 0 0 0 0 | 98 96 92 82 73 58 43 30 19 12 6 4 | 100 100 99 98 96 95 92 87 84 78 71 66 |
| Orcish Bowmasters | 1 | 33 24 4 1 0 0 0 0 0 0 0 0 | 100 100 87 79 64 46 26 16 8 4 2 1 | 100 100 100 100 95 93 89 83 77 71 60 51 |
| Moonshadow | 2 | 62 27 8 2 1 0 0 0 0 0 0 0 | 100 98 96 89 82 69 55 43 29 19 12 7 | 100 100 100 99 99 98 96 93 91 87 81 75 |
| Nethergoyf | 2 | 78 39 8 0 0 0 0 0 0 0 0 0 | 100 99 96 92 81 70 56 39 27 18 9 6 | 100 100 100 100 98 97 95 92 88 83 77 70 |
| Dauthi Voidwalker | 2 | 100 34 1 0 0 0 0 0 0 0 0 0 | 100 100 100 100 89 80 68 43 28 15 7 3 | 100 100 100 100 100 100 100 95 93 90 85 80 |
| Super Shredder | 2 | 54 20 6 1 0 0 0 0 0 0 0 0 | 99 98 94 86 78 64 50 37 25 16 9 5 | 100 100 99 99 98 96 94 90 87 83 76 70 |
| Orcish Bowmasters | 2 | 36 27 4 1 0 0 0 0 0 0 0 0 | 100 100 90 83 71 55 37 24 13 7 3 1 | 100 100 100 100 96 94 91 87 82 77 67 60 |
| Moonshadow | 3 | 63 30 11 3 1 0 0 0 0 0 0 0 | 100 99 97 92 86 75 64 52 39 28 19 12 | 100 100 100 100 99 98 97 95 93 90 86 81 |
| Nethergoyf | 3 | 81 43 10 1 0 0 0 0 0 0 0 0 | 100 99 97 93 86 77 64 50 37 26 14 9 | 100 100 100 100 99 98 96 94 91 87 83 77 |
| Dauthi Voidwalker | 3 | 100 36 3 0 0 0 0 0 0 0 0 0 | 100 100 100 100 91 83 73 53 38 25 11 6 | 100 100 100 100 100 100 100 96 95 92 88 83 |
| Super Shredder | 3 | 55 21 6 1 0 0 0 0 0 0 0 0 | 99 98 95 88 81 70 56 44 30 21 14 8 | 100 100 99 99 98 97 95 92 89 85 80 75 |
| Orcish Bowmasters | 3 | 37 28 4 2 0 0 0 0 0 0 0 0 | 100 100 92 86 76 63 46 34 22 12 6 3 | 100 100 100 100 97 96 93 90 85 81 73 66 |
| Moonshadow | 4 | 66 35 14 4 1 0 0 0 0 0 0 0 | 100 99 97 93 88 79 69 58 46 35 25 16 | 100 100 100 100 99 98 97 96 94 91 88 84 |
| Nethergoyf | 4 | 83 47 13 2 0 0 0 0 0 0 0 0 | 100 99 97 94 88 80 69 55 42 31 20 13 | 100 100 100 100 99 98 97 95 92 89 85 81 |
| Dauthi Voidwalker | 4 | 100 38 5 0 0 0 0 0 0 0 0 0 | 100 100 100 100 92 85 75 58 44 31 16 9 | 100 100 100 100 100 100 100 97 96 93 89 85 |
| Super Shredder | 4 | 57 24 7 1 0 0 0 0 0 0 0 0 | 99 98 95 89 82 72 60 49 36 25 16 10 | 100 100 99 99 98 97 95 93 90 87 82 77 |
| Orcish Bowmasters | 4 | 38 30 6 3 0 0 0 0 0 0 0 0 | 100 100 93 87 78 67 51 39 27 17 9 5 | 100 100 100 100 97 96 94 91 87 83 75 70 |
| Moonshadow + Moonshadow | 1 | 96 88 71 49 28 14 6 3 1 0 0 0 | 100 100 99 99 97 95 92 87 82 74 67 57 | 100 100 100 100 100 100 100 99 99 98 96 95 |
| Moonshadow + Nethergoyf | 1 | 99 94 79 55 29 11 3 1 0 0 0 0 | 100 100 100 100 99 97 95 90 85 76 68 56 | 100 100 100 100 100 100 100 100 99 99 98 97 |
| Moonshadow + Dauthi Voidwalker | 1 | 100 100 92 62 28 9 2 0 0 0 0 0 | 100 100 100 100 100 100 99 97 93 85 77 62 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Moonshadow + Super Shredder | 1 | 95 87 69 46 26 13 5 2 1 0 0 0 | 100 100 99 98 97 95 91 86 81 74 65 55 | 100 100 100 100 100 100 99 99 98 98 96 95 |
| Moonshadow + Orcish Bowmasters | 1 | 100 92 66 40 19 7 2 1 0 0 0 0 | 100 100 100 100 99 97 94 87 81 68 58 43 | 100 100 100 100 100 100 100 100 99 99 98 96 |
| Nethergoyf + Nethergoyf | 1 | 96 94 74 66 34 23 6 0 0 0 0 0 | 100 100 99 98 97 96 92 88 83 75 65 55 | 100 100 100 100 100 100 99 99 99 98 97 95 |
| Nethergoyf + Dauthi Voidwalker | 1 | 100 100 96 74 33 6 0 0 0 0 0 0 | 100 100 100 100 100 100 99 98 94 87 74 60 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Nethergoyf + Super Shredder | 1 | 99 94 78 52 26 9 2 0 0 0 0 0 | 100 100 100 99 99 97 94 90 83 75 65 53 | 100 100 100 100 100 100 100 100 99 99 98 96 |
| Nethergoyf + Orcish Bowmasters | 1 | 100 96 77 43 18 6 1 0 0 0 0 0 | 100 100 100 100 100 98 94 89 77 67 52 38 | 100 100 100 100 100 100 100 100 100 99 98 95 |
| Dauthi Voidwalker + Dauthi Voidwalker | 1 | 100 100 100 100 31 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 85 74 | all 100 |
| Dauthi Voidwalker + Super Shredder | 1 | 100 100 89 53 20 5 1 0 0 0 0 0 | 100 100 100 100 100 100 98 96 91 81 72 57 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Dauthi Voidwalker + Orcish Bowmasters | 1 | 100 100 100 34 24 3 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 87 79 64 47 | all 100 |
| Super Shredder + Orcish Bowmasters | 1 | 100 90 60 34 14 5 1 0 0 0 0 0 | 100 100 100 100 99 97 92 85 77 64 52 38 | 100 100 100 100 100 100 100 100 99 99 97 96 |
| Orcish Bowmasters + Orcish Bowmasters | 1 | 100 100 37 19 4 1 0 0 0 0 0 0 | 100 100 100 100 100 100 87 79 64 46 27 17 | 100 100 100 100 100 100 100 100 100 100 94 93 |
| Moonshadow + Moonshadow | 2 | 96 88 69 47 27 14 6 2 1 0 0 0 | 100 100 100 99 98 96 94 90 84 78 70 60 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Moonshadow + Nethergoyf | 2 | 99 96 82 58 31 12 4 1 0 0 0 0 | 100 100 100 100 100 99 97 94 89 82 74 63 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Moonshadow + Dauthi Voidwalker | 2 | 100 100 92 61 28 9 2 0 0 0 0 0 | 100 100 100 100 100 100 99 98 96 88 81 68 | all 100 |
| Moonshadow + Super Shredder | 2 | 96 88 69 45 26 13 5 2 1 0 0 0 | 100 100 100 99 98 96 93 89 84 77 69 60 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Moonshadow + Orcish Bowmasters | 2 | 100 92 65 39 19 7 2 1 0 0 0 0 | 100 100 100 100 99 98 96 90 83 72 61 47 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Nethergoyf + Nethergoyf | 2 | 97 96 81 72 40 26 8 1 0 0 0 0 | 100 100 100 99 99 98 95 93 89 83 74 65 | 100 100 100 100 100 100 100 100 99 99 98 97 |
| Nethergoyf + Dauthi Voidwalker | 2 | 100 100 97 79 40 9 1 0 0 0 0 0 | 100 100 100 100 100 100 100 99 96 91 82 70 | all 100 |
| Nethergoyf + Super Shredder | 2 | 100 96 81 55 28 10 3 0 0 0 0 0 | 100 100 100 100 99 98 97 93 88 80 70 59 | 100 100 100 100 100 100 100 100 99 99 99 98 |
| Nethergoyf + Orcish Bowmasters | 2 | 100 97 81 49 22 8 1 0 0 0 0 0 | 100 100 100 100 100 99 96 92 84 74 61 47 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Dauthi Voidwalker + Dauthi Voidwalker | 2 | 100 100 100 100 34 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 88 78 | all 100 |
| Dauthi Voidwalker + Super Shredder | 2 | 100 100 90 55 20 6 1 0 0 0 0 0 | 100 100 100 100 100 100 99 97 93 84 76 63 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Dauthi Voidwalker + Orcish Bowmasters | 2 | 100 100 100 37 28 3 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 89 82 69 56 | all 100 |
| Super Shredder + Orcish Bowmasters | 2 | 100 90 60 34 14 4 1 0 0 0 0 0 | 100 100 100 100 99 98 94 87 80 67 55 42 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Orcish Bowmasters + Orcish Bowmasters | 2 | 100 100 37 21 5 1 0 0 0 0 0 0 | 100 100 100 100 100 100 90 83 71 54 37 24 | 100 100 100 100 100 100 100 100 100 100 95 94 |
| Moonshadow + Moonshadow | 3 | 96 88 71 50 29 16 7 3 1 0 0 0 | 100 100 100 100 99 97 95 92 87 81 74 67 | 100 100 100 100 100 100 100 100 99 99 98 98 |
| Moonshadow + Nethergoyf | 3 | 100 96 84 61 34 15 5 1 0 0 0 0 | 100 100 100 100 100 99 98 95 92 86 79 69 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Moonshadow + Dauthi Voidwalker | 3 | 100 100 93 63 29 10 3 1 0 0 0 0 | 100 100 100 100 100 100 100 99 97 91 85 74 | all 100 |
| Moonshadow + Super Shredder | 3 | 96 87 70 48 27 13 6 2 1 0 0 0 | 100 100 100 99 99 97 95 91 86 80 72 65 | 100 100 100 100 100 100 100 100 99 99 98 98 |
| Moonshadow + Orcish Bowmasters | 3 | 100 92 68 41 20 8 3 1 0 0 0 0 | 100 100 100 100 100 99 97 92 87 78 69 56 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Nethergoyf + Nethergoyf | 3 | 98 96 82 74 43 29 10 2 0 0 0 0 | 100 100 100 100 99 99 97 95 92 88 80 72 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Nethergoyf + Dauthi Voidwalker | 3 | 100 100 98 82 44 11 1 0 0 0 0 0 | 100 100 100 100 100 100 100 99 96 93 86 76 | all 100 |
| Nethergoyf + Super Shredder | 3 | 100 96 84 59 32 12 4 1 0 0 0 0 | 100 100 100 100 100 99 97 94 89 84 75 65 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Nethergoyf + Orcish Bowmasters | 3 | 100 98 83 51 24 10 2 1 0 0 0 0 | 100 100 100 100 100 99 97 94 88 80 69 56 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Dauthi Voidwalker + Dauthi Voidwalker | 3 | 100 100 100 100 36 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 82 | all 100 |
| Dauthi Voidwalker + Super Shredder | 3 | 100 100 90 56 22 6 2 0 0 0 0 0 | 100 100 100 100 100 100 99 98 95 87 80 68 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Dauthi Voidwalker + Orcish Bowmasters | 3 | 100 100 100 38 29 5 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 85 74 62 | all 100 |
| Super Shredder + Orcish Bowmasters | 3 | 100 90 61 35 15 5 2 0 0 0 0 0 | 100 100 100 100 99 98 95 89 82 72 60 48 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Orcish Bowmasters + Orcish Bowmasters | 3 | 100 100 39 22 5 1 0 0 0 0 0 0 | 100 100 100 100 100 100 91 86 74 61 45 33 | 100 100 100 100 100 100 100 100 100 100 96 95 |
| Moonshadow + Moonshadow | 4 | 96 89 73 55 36 22 11 5 2 1 0 0 | 100 100 100 100 99 98 96 93 89 84 78 71 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Moonshadow + Nethergoyf | 4 | 99 96 86 66 41 20 8 3 1 0 0 0 | 100 100 100 100 100 99 98 96 92 87 81 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Moonshadow + Dauthi Voidwalker | 4 | 100 100 93 68 36 14 4 1 0 0 0 0 | 100 100 100 100 100 100 100 99 97 93 87 79 | all 100 |
| Moonshadow + Super Shredder | 4 | 97 89 73 53 32 18 8 3 1 0 0 0 | 100 100 100 100 99 98 96 93 88 83 77 69 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Moonshadow + Orcish Bowmasters | 4 | 100 93 72 46 24 10 4 1 0 0 0 0 | 100 100 100 100 100 99 97 94 90 81 73 62 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Nethergoyf + Nethergoyf | 4 | 98 97 83 76 47 33 13 5 1 0 0 0 | 100 100 100 100 99 99 97 96 93 90 83 76 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| Nethergoyf + Dauthi Voidwalker | 4 | 100 100 98 83 48 14 2 0 0 0 0 0 | 100 100 100 100 100 100 100 99 97 93 87 78 | all 100 |
| Nethergoyf + Super Shredder | 4 | 99 96 84 61 33 14 4 1 0 0 0 0 | 100 100 100 100 99 99 97 95 91 85 78 68 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| Nethergoyf + Orcish Bowmasters | 4 | 100 98 85 55 27 12 3 1 0 0 0 0 | 100 100 100 100 100 99 97 94 89 81 71 60 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Dauthi Voidwalker + Dauthi Voidwalker | 4 | 100 100 100 100 38 5 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 83 | all 100 |
| Dauthi Voidwalker + Super Shredder | 4 | 100 100 90 57 24 7 2 0 0 0 0 0 | 100 100 100 100 100 100 99 98 95 88 82 70 | all 100 |
| Dauthi Voidwalker + Orcish Bowmasters | 4 | 100 100 100 39 30 6 3 0 0 0 0 0 | 100 100 100 100 100 100 100 100 92 85 75 65 | all 100 |
| Super Shredder + Orcish Bowmasters | 4 | 100 90 63 37 17 6 2 1 0 0 0 0 | 100 100 100 100 99 98 95 91 84 74 64 53 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Orcish Bowmasters + Orcish Bowmasters | 4 | 100 100 40 23 6 2 0 0 0 0 0 0 | 100 100 100 100 100 100 93 87 77 65 50 38 | 100 100 100 100 100 100 100 100 100 100 97 96 |
