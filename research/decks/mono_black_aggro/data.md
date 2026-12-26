# Mono-Black Aggro: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 7.2 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/mono_black_aggro/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Mono-Black Aggro - Bpro (https://moxfield.com/decks/nmovYeRf30KtFD9K4bIYlQ), from Metaconfluence's tier list: 4 Dauthi Voidwalker, 4 Deathrite Shaman, 4 Moonshadow, 4 Nethergoyf, 2 Orcish Bowmasters, 4 Super Shredder, 4 Thoughtseize, 4 Dark Ritual, 4 Fatal Push, 4 Mishra's Bauble, 4 Urza's Bauble, 3 Bloodstained Mire, 2 Marsh Flats, 1 Overgrown Tomb, 3 Polluted Delta, 4 Strip Mine, 3 Swamp, 1 Underground Mortuary, 1 Verdant Catacombs.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 45 29 20 10 4 2 0 0 0 0 0 0 | 95 87 79 69 57 45 35 28 22 16 12 8 |
| 1 | normal | 44 33 23 15 9 6 4 2 1 1 0 0 | 93 83 73 65 55 45 37 31 26 21 16 13 | 99 98 97 95 93 89 85 79 73 67 61 55 |
| 2 | normal | 88 77 62 48 34 23 14 9 5 3 1 1 | 99 98 96 94 90 87 80 74 67 60 52 45 | 100 100 99 99 98 98 97 96 94 93 90 87 |
| 3 | normal | 97 94 87 77 64 50 36 24 15 8 4 2 | 100 99 99 98 97 95 92 90 86 82 76 71 | 100 100 100 100 99 99 99 98 98 97 96 94 |
| 4 | normal | 98 95 90 82 70 57 42 30 19 11 6 3 | 100 100 99 98 97 96 94 92 88 85 80 75 | 100 100 100 100 100 99 99 98 98 98 96 96 |
| 0 | keeps Fatal Push up | 0 0 0 0 0 0 0 0 0 0 0 0 | 28 19 14 7 3 1 0 0 0 0 0 0 | 73 63 55 46 37 29 23 18 15 12 8 6 |
| 1 | keeps Fatal Push up | 27 20 14 9 5 3 2 1 1 0 0 0 | 69 59 51 43 35 29 23 19 16 13 10 8 | 88 85 82 78 72 67 61 56 51 46 41 36 |
| 2 | keeps Fatal Push up | 67 57 45 34 24 16 10 6 4 2 1 0 | 90 86 82 79 73 68 61 55 49 43 37 32 | 96 95 94 93 91 89 86 84 81 78 75 71 |
| 3 | keeps Fatal Push up | 90 83 74 64 51 39 28 19 12 7 3 2 | 98 96 95 94 91 88 85 81 76 71 65 59 | 99 99 98 98 97 97 96 95 94 93 91 89 |
| 4 | keeps Fatal Push up | 96 92 86 77 65 52 38 26 17 10 6 3 | 99 99 98 97 96 94 92 89 85 82 76 71 | 100 100 100 99 99 99 98 98 97 96 95 94 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 44 28 20 10 4 2 0 0 0 0 0 0 | 94 85 76 66 54 44 34 27 21 16 12 8 |
| 1 | post-board | 42 31 22 14 9 6 4 2 1 1 0 0 | 92 81 71 62 52 44 36 29 24 20 16 13 | 99 98 97 95 92 88 84 77 71 65 59 53 |
| 2 | post-board | 86 75 60 46 33 22 14 9 5 3 2 1 | 99 98 96 94 89 85 79 72 65 58 50 43 | 100 100 99 99 98 98 97 95 94 92 89 86 |
| 3 | post-board | 97 93 86 77 64 50 36 24 15 8 5 2 | 100 99 99 98 97 95 92 90 86 82 76 71 | 100 100 100 100 99 99 99 98 98 97 95 94 |
| 4 | post-board | 98 95 90 82 71 57 43 30 20 12 7 3 | 100 100 99 99 97 96 94 92 88 86 80 76 | 100 100 100 100 99 99 99 98 98 98 96 95 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 45 29 20 10 4 2 0 0 0 0 0 0 | 95 87 79 69 57 45 35 28 22 16 12 8 |
| 1 | their best creature is gone | 24 18 12 8 5 4 2 1 1 0 0 0 | 82 62 46 38 30 25 21 17 14 11 9 7 | 96 94 91 87 82 76 68 59 52 44 37 32 |
| 2 | their best creature is gone | 65 52 38 27 18 12 8 5 3 2 1 0 | 93 88 81 77 71 64 57 50 43 37 30 26 | 98 97 96 94 91 89 86 82 79 75 71 67 |
| 3 | their best creature is gone | 85 79 66 55 41 30 19 12 7 4 2 1 | 96 96 91 89 86 83 77 72 66 61 54 48 | 98 98 97 97 94 94 92 90 88 87 83 81 |
| 4 | their best creature is gone | 86 81 69 57 45 34 23 15 9 5 3 1 | 97 96 92 90 86 84 78 74 67 62 55 50 | 99 98 98 97 95 94 92 91 89 87 84 82 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 45 29 20 10 4 2 0 0 0 0 0 0 | 95 87 79 69 57 45 35 28 22 16 12 8 |
| 1 | their best two are gone | 10 7 5 3 2 1 1 0 0 0 0 0 | 73 48 30 20 14 11 8 6 5 4 3 3 | 93 90 85 79 72 64 56 45 36 28 22 17 |
| 2 | their best two are gone | 32 24 16 11 7 5 3 2 1 0 0 0 | 80 66 54 45 37 31 25 21 18 15 12 9 | 92 89 86 82 75 70 64 57 51 46 40 35 |
| 3 | their best two are gone | 57 48 34 25 16 11 6 4 2 1 0 0 | 84 80 69 65 59 53 45 40 34 30 24 20 | 93 90 88 85 79 76 72 68 64 60 54 51 |
| 4 | their best two are gone | 58 51 37 28 19 13 8 5 2 1 1 0 | 84 81 69 65 59 54 46 42 36 32 26 22 | 93 90 88 85 78 75 72 67 64 61 54 51 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 41 27 19 9 4 2 0 0 0 0 0 0 | 90 81 73 63 52 41 32 25 20 15 11 8 |
| 1 | 34 25 17 11 7 5 3 2 1 1 0 0 | 83 71 59 51 43 35 29 24 19 16 12 10 | 95 94 91 88 84 79 74 67 61 55 49 43 |
| 2 | 75 64 50 38 27 18 11 7 4 2 1 1 | 95 91 87 84 79 74 67 61 54 48 41 36 | 98 97 96 95 94 92 90 88 85 83 79 76 |
| 3 | 90 85 76 66 53 41 29 19 12 7 3 2 | 98 97 94 93 91 88 84 81 76 72 65 60 | 99 99 98 98 97 96 95 94 93 92 89 88 |
| 4 | 92 89 81 72 60 48 35 24 15 9 5 2 | 98 98 95 94 92 91 87 84 80 76 70 66 | 99 99 99 98 97 97 96 95 94 93 91 90 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 3.6, 2.7, 1.9, 1.7 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.45, 0.47, 0.55, 0.52 | 0.45, 0.52, 0.5, 0.47 | 0.58, 0.61, 0.47, 0.47 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Dauthi Voidwalker | 3, x1 | 6, x1 | 9, x0.9 |
| Deathrite Shaman | 2, x0.9 | 3, x1 | 4.5, x1 |
| Moonshadow | 2.5, x1.82 | 4.5, x2.23 | 5.5, x4.48 |
| Nethergoyf | 2.5, x2.23 | 3.5, x3.67 | 5.5, x3.32 |
| Orcish Bowmasters | 2, x1.11 | 4, x1 | 6, x1 |
| Super Shredder | 2.5, x1.65 | 4.5, x1.65 | 5.5, x2.46 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.38 | 1.87 | 1.87 |
| keeps Fatal Push up | 1.02, 1.0, 1.0, 1.0 | 0.79, 0.87, 0.89, 0.94 | 0.63, 0.8, 0.9, 0.96 |
| post-board | 1.02, 1.02, 1.02, 1.04 | 1.0, 1.0, 1.0, 1.0 | 0.96, 0.98, 1.02, 1.0 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 1.9, 0.2 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Kill | 0, 43, 49, 52, 56 | 41, 51, 54, 57, 60 | 50, 56, 59, 61, 64 | 55, 60, 63, 65, 67 |
| Orcish Bowmasters | 0, 0, 20, 8, 1 | 0, 10, 5, 1, 0 | 11, 4, 1, 0, 0 | 4, 2, 0, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 40, 40, 37, 43 | 50, 46, 45, 42, 47 | 56, 52, 50, 48, 52 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 41, 31, 9, 9, 9 | 50, 37, 17, 17, 18 | 55, 42, 24, 25, 27 |
| Discard | 0, 0, 0, 0, 0 | 42, 17, 11, 8, 8 | 52, 24, 18, 16, 16 | 57, 31, 25, 23, 24 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 16, 33, 22, 13, 12 | 47, 43, 31, 23, 22 | 54, 50, 40, 32, 31 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 18, 23, 27, 29, 31 | 21, 28, 30, 32, 34 | 27, 32, 34, 36, 38 | 31, 35, 37, 39, 41 |
| Orcish Bowmasters | 0, 0, 22, 10, 1 | 0, 11, 6, 1, 0 | 12, 5, 1, 0, 0 | 5, 2, 0, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 40, 40, 38, 43 | 51, 46, 45, 43, 48 | 56, 52, 50, 48, 52 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 31, 9, 9, 9 | 50, 37, 17, 18, 18 | 55, 42, 24, 25, 26 |
| Discard | 0, 0, 0, 0, 0 | 56, 32, 20, 14, 13 | 67, 41, 30, 26, 25 | 72, 49, 39, 35, 35 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 16, 33, 25, 14, 12 | 47, 43, 34, 24, 22 | 54, 51, 42, 32, 31 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Fatal Push for 2 Duress, 2 Faerie Macabre. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Super Shredder only grows from their own permanents leaving, not from your fetches.
- Dauthi Voidwalker never casts a card of yours.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Mono-Black Aggro": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Mono-Black Aggro" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 45 29 20 10 4 2 0 0 0 0 0 0 | 95 87 79 69 57 45 35 27 22 17 12 8 |
| 1 | second | taps out | no | 38 26 16 8 3 1 0 0 0 0 0 0 | 93 83 72 63 53 42 33 26 20 15 11 7 | 99 99 98 96 94 90 86 80 74 67 60 54 |
| 2 | second | taps out | no | 87 76 59 45 30 18 10 5 2 1 0 0 | 99 98 96 94 90 86 80 74 66 58 50 43 | 100 100 99 99 99 98 97 96 95 93 91 88 |
| 3 | second | taps out | no | 97 95 89 81 69 55 41 28 18 10 5 2 | 100 100 99 99 97 96 94 92 88 85 80 76 | 100 100 100 100 99 99 99 99 98 98 97 96 |
| 4 | second | taps out | no | 99 97 94 89 80 69 56 43 31 20 12 7 | 100 100 99 99 99 98 97 96 93 91 88 84 | 100 100 100 100 100 100 100 99 99 99 98 98 |
| 0 | first | taps out | no | all 0 | 45 29 21 10 4 2 1 0 0 0 0 0 | 95 87 79 69 57 45 36 28 22 17 12 8 |
| 1 | first | taps out | no | 32 19 11 4 1 0 0 0 0 0 0 0 | 90 77 65 55 43 32 24 17 12 8 5 3 | 99 98 96 93 89 84 78 70 63 56 49 42 |
| 2 | first | taps out | no | 82 68 50 34 20 10 4 2 1 0 0 0 | 98 97 94 90 84 79 71 63 54 46 37 30 | 100 99 99 99 97 96 95 93 90 88 84 80 |
| 3 | first | taps out | no | 95 91 82 70 55 41 27 16 8 4 2 1 | 99 99 98 97 95 93 89 86 81 76 69 63 | 100 100 100 99 99 99 98 97 97 96 94 92 |
| 4 | first | taps out | no | 98 95 91 83 72 59 45 31 20 12 6 3 | 100 100 99 99 98 97 95 93 89 86 81 77 | 100 100 100 100 99 99 99 99 98 98 97 96 |
| 0 | second | keeps Fatal Push up | no | all 0 | 28 19 14 7 3 1 0 0 0 0 0 0 | 73 63 55 46 37 29 23 18 15 12 9 6 |
| 1 | second | keeps Fatal Push up | no | 24 17 11 5 2 1 0 0 0 0 0 0 | 72 60 51 43 34 27 21 17 13 10 7 5 | 91 88 85 82 76 70 63 57 52 47 42 37 |
| 2 | second | keeps Fatal Push up | no | 65 54 42 31 21 13 7 4 2 1 0 0 | 90 85 81 77 72 66 59 53 47 41 35 30 | 96 95 94 93 91 89 86 83 81 78 74 71 |
| 3 | second | keeps Fatal Push up | no | 86 80 72 62 51 40 29 20 13 7 4 2 | 96 94 93 91 89 86 82 79 74 70 64 59 | 98 98 97 97 96 95 94 93 92 91 89 88 |
| 4 | second | keeps Fatal Push up | no | 92 89 84 77 68 56 44 32 23 14 9 5 | 98 97 96 95 94 93 90 88 85 82 78 74 | 99 99 99 99 98 98 97 97 96 95 94 93 |
| 0 | first | keeps Fatal Push up | no | all 0 | 28 19 14 8 3 1 0 0 0 0 0 0 | 73 63 55 46 37 29 23 19 15 12 9 6 |
| 1 | first | keeps Fatal Push up | no | 22 14 8 3 1 0 0 0 0 0 0 0 | 68 56 46 39 30 23 17 13 10 7 4 3 | 88 84 81 77 70 64 57 51 46 41 35 30 |
| 2 | first | keeps Fatal Push up | no | 61 49 36 25 15 8 4 1 1 0 0 0 | 86 82 77 73 66 60 52 46 39 33 27 22 | 93 92 91 89 86 84 81 78 74 71 67 63 |
| 3 | first | keeps Fatal Push up | no | 82 75 65 54 42 30 20 12 7 3 1 1 | 93 91 89 87 84 80 76 71 66 61 54 49 | 97 96 95 94 93 92 91 89 88 86 83 81 |
| 4 | first | keeps Fatal Push up | no | 89 85 79 70 59 47 35 23 15 9 5 2 | 96 95 94 92 90 89 85 83 78 75 69 65 | 98 98 98 97 96 96 95 94 93 92 90 89 |
| 0 | second | taps out | yes | all 0 | 44 28 19 10 4 2 1 0 0 0 0 0 | 94 85 76 66 54 44 35 27 21 16 12 8 |
| 1 | second | taps out | yes | 36 25 15 7 3 1 0 0 0 0 0 0 | 93 81 69 60 49 40 31 24 19 14 10 7 | 99 99 97 96 93 89 85 78 72 65 58 52 |
| 2 | second | taps out | yes | 85 73 57 43 29 17 10 5 2 1 0 0 | 99 98 96 93 89 85 78 71 64 56 48 41 | 100 100 99 99 99 98 97 96 94 92 89 87 |
| 3 | second | taps out | yes | 97 94 88 80 68 55 41 28 17 10 5 2 | 100 100 99 98 97 96 94 92 88 85 80 75 | 100 100 100 100 100 99 99 99 98 98 97 96 |
| 4 | second | taps out | yes | 99 97 94 89 80 69 56 43 31 20 12 7 | 100 100 99 99 99 98 97 96 93 91 87 84 | 100 100 100 100 100 100 100 99 99 99 98 98 |
| 0 | first | taps out | yes | all 0 | 44 29 20 10 5 2 1 0 0 0 0 0 | 94 85 76 66 54 44 35 27 21 16 12 9 |
| 1 | first | taps out | yes | 30 18 10 4 1 0 0 0 0 0 0 0 | 88 74 62 52 41 31 23 16 12 8 5 4 | 99 97 95 92 88 83 77 68 61 53 47 40 |
| 2 | first | taps out | yes | 80 65 47 32 19 10 4 2 1 0 0 0 | 98 96 93 89 83 77 69 61 52 44 35 28 | 99 99 99 98 97 96 95 92 90 87 83 79 |
| 3 | first | taps out | yes | 95 90 81 70 55 40 27 16 9 4 2 1 | 99 99 98 97 95 93 89 86 81 76 69 63 | 100 100 100 99 99 99 98 97 96 96 94 92 |
| 4 | first | taps out | yes | 98 95 90 83 72 59 45 32 21 12 7 3 | 100 100 99 99 98 97 95 93 89 87 82 77 | 100 100 100 100 100 99 99 99 98 98 97 96 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 67 40 22 12 6 2 1 0 0 0 0 0 | 95 91 85 79 70 60 50 38 29 21 14 10 |
| nothing | 2 | all 0 | 75 53 33 17 7 3 1 0 0 0 0 0 | 96 93 89 84 76 68 58 47 38 28 20 14 |
| nothing | 3 | all 0 | 79 63 45 28 14 7 3 1 0 0 0 0 | 96 94 90 86 79 73 65 57 48 39 30 23 |
| nothing | 4 | all 0 | 81 67 53 37 21 11 5 2 1 0 0 0 | 96 95 91 88 82 77 70 62 55 47 39 31 |
| Deathrite Shaman | 1 | 6 0 0 0 0 0 0 0 0 0 0 0 | 100 97 83 65 39 19 9 4 2 1 0 0 | 100 100 100 99 96 94 89 83 73 64 52 41 |
| Moonshadow | 1 | 66 33 13 4 1 0 0 0 0 0 0 0 | 100 99 97 93 88 77 66 52 39 28 18 11 | 100 100 100 100 99 99 98 96 95 92 89 85 |
| Nethergoyf | 1 | 79 36 5 0 0 0 0 0 0 0 0 0 | 100 99 98 94 85 73 58 39 28 18 10 6 | 100 100 100 100 99 99 98 96 93 90 84 78 |
| Dauthi Voidwalker | 1 | 100 17 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 92 87 67 41 23 12 6 3 | 100 100 100 100 100 100 100 98 97 95 91 86 |
| Super Shredder | 1 | 61 27 8 2 0 0 0 0 0 0 0 0 | 100 99 96 91 84 74 61 47 34 22 14 8 | 100 100 100 100 99 98 97 94 92 89 85 80 |
| Orcish Bowmasters | 1 | 14 9 0 0 0 0 0 0 0 0 0 0 | 100 100 92 87 67 45 24 14 7 4 1 1 | 100 100 100 100 98 97 95 91 85 79 71 61 |
| Deathrite Shaman | 2 | 14 0 0 0 0 0 0 0 0 0 0 0 | 100 99 89 79 55 33 14 5 2 1 0 0 | 100 100 100 100 97 95 92 88 81 74 64 53 |
| Moonshadow | 2 | 64 30 11 3 1 0 0 0 0 0 0 0 | 100 99 98 95 90 81 70 55 42 30 20 12 | 100 100 100 100 100 99 99 98 96 94 91 88 |
| Nethergoyf | 2 | 81 40 6 0 0 0 0 0 0 0 0 0 | 100 100 99 96 90 81 68 50 36 24 14 8 | 100 100 100 100 100 99 99 98 96 93 89 85 |
| Dauthi Voidwalker | 2 | 100 19 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 93 88 74 52 33 18 8 3 | 100 100 100 100 100 100 100 98 97 95 93 88 |
| Super Shredder | 2 | 56 23 7 2 0 0 0 0 0 0 0 0 | 100 99 97 93 87 75 64 49 36 24 15 9 | 100 100 100 100 99 99 97 96 94 91 87 83 |
| Orcish Bowmasters | 2 | 15 10 1 0 0 0 0 0 0 0 0 0 | 100 100 93 89 74 55 36 21 10 5 1 1 | 100 100 100 100 98 97 95 93 88 83 76 69 |
| Deathrite Shaman | 3 | 19 0 0 0 0 0 0 0 0 0 0 0 | 100 100 93 86 69 48 28 12 5 2 1 0 | 100 100 100 100 98 97 94 92 87 81 72 64 |
| Moonshadow | 3 | 64 31 11 3 0 0 0 0 0 0 0 0 | 100 100 99 96 92 85 76 63 50 37 26 17 | 100 100 100 100 100 100 99 98 97 95 93 90 |
| Nethergoyf | 3 | 81 42 8 1 0 0 0 0 0 0 0 0 | 100 100 99 98 93 85 74 58 44 30 18 11 | 100 100 100 100 100 100 99 99 97 95 91 87 |
| Dauthi Voidwalker | 3 | 100 19 1 0 0 0 0 0 0 0 0 0 | 100 100 100 100 94 89 77 62 45 28 14 7 | 100 100 100 100 100 100 100 98 97 95 93 89 |
| Super Shredder | 3 | 57 24 7 2 0 0 0 0 0 0 0 0 | 100 99 97 94 89 80 68 55 41 29 19 12 | 100 100 100 100 99 99 98 96 95 92 89 86 |
| Orcish Bowmasters | 3 | 15 10 0 0 0 0 0 0 0 0 0 0 | 100 100 94 90 78 64 47 30 17 8 4 2 | 100 100 100 100 98 98 96 94 89 86 80 74 |
| Deathrite Shaman | 4 | 19 0 0 0 0 0 0 0 0 0 0 0 | 100 100 94 88 74 56 36 20 9 3 1 0 | 100 100 100 100 99 98 96 93 88 83 76 69 |
| Moonshadow | 4 | 67 36 15 4 1 0 0 0 0 0 0 0 | 100 100 99 97 94 87 80 68 56 44 32 21 | 100 100 100 100 100 99 99 98 97 96 94 92 |
| Nethergoyf | 4 | 83 46 12 1 0 0 0 0 0 0 0 0 | 100 100 100 98 95 88 79 65 51 38 24 16 | 100 100 100 100 100 100 100 99 98 96 94 91 |
| Dauthi Voidwalker | 4 | 100 20 1 0 0 0 0 0 0 0 0 0 | 100 100 100 100 95 90 79 66 51 34 19 10 | 100 100 100 100 100 100 100 99 98 96 94 91 |
| Super Shredder | 4 | 56 23 7 2 0 0 0 0 0 0 0 0 | 100 99 97 94 89 80 70 56 43 31 21 13 | 100 100 100 100 99 99 98 97 95 93 89 86 |
| Orcish Bowmasters | 4 | 15 10 1 0 0 0 0 0 0 0 0 0 | 100 100 94 90 79 68 52 37 23 13 6 3 | 100 100 100 100 99 98 96 94 90 87 81 76 |
| Deathrite Shaman + Deathrite Shaman | 1 | 100 85 4 0 0 0 0 0 0 0 0 0 | 100 100 100 98 93 79 57 28 12 5 2 1 | 100 100 100 100 100 100 100 99 97 93 87 81 |
| Deathrite Shaman + Moonshadow | 1 | 100 93 64 30 10 3 1 0 0 0 0 0 | 100 100 100 99 98 97 93 87 78 66 52 39 | 100 100 100 100 100 100 100 100 99 99 98 97 |
| Deathrite Shaman + Nethergoyf | 1 | 99 90 47 13 1 0 0 0 0 0 0 0 | 100 100 100 99 97 94 85 75 58 41 27 17 | 100 100 100 100 100 100 100 99 99 98 96 93 |
| Deathrite Shaman + Dauthi Voidwalker | 1 | 100 100 100 6 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 96 83 65 39 18 | all 100 |
| Deathrite Shaman + Super Shredder | 1 | 100 91 58 24 7 2 0 0 0 0 0 0 | 100 100 100 99 98 95 91 83 73 60 47 34 | 100 100 100 100 100 100 100 100 99 98 97 95 |
| Deathrite Shaman + Orcish Bowmasters | 1 | 100 100 14 3 0 0 0 0 0 0 0 0 | 100 100 100 100 100 96 82 66 42 22 11 5 | 100 100 100 100 100 100 100 100 100 99 96 93 |
| Moonshadow + Moonshadow | 1 | 97 92 76 59 39 23 12 6 2 1 0 0 | 100 100 100 100 99 98 96 94 91 87 80 73 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Moonshadow + Nethergoyf | 1 | 99 96 87 67 41 18 6 2 0 0 0 0 | 100 100 100 100 100 99 98 96 93 88 82 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Moonshadow + Dauthi Voidwalker | 1 | 100 100 94 68 35 13 4 1 0 0 0 0 | 100 100 100 100 100 100 100 100 98 94 89 78 | all 100 |
| Moonshadow + Super Shredder | 1 | 97 92 77 59 40 24 13 6 2 1 0 0 | 100 100 100 100 99 98 96 94 90 86 79 73 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Moonshadow + Orcish Bowmasters | 1 | 100 94 67 36 16 5 2 0 0 0 0 0 | 100 100 100 100 100 99 97 94 89 78 68 54 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Nethergoyf + Nethergoyf | 1 | 97 97 79 76 37 30 5 0 0 0 0 0 | 100 100 100 99 99 98 96 94 90 84 75 68 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Nethergoyf + Dauthi Voidwalker | 1 | 100 100 98 80 37 5 0 0 0 0 0 0 | 100 100 100 100 100 100 100 99 98 94 85 74 | all 100 |
| Nethergoyf + Super Shredder | 1 | 100 97 87 68 40 17 5 1 0 0 0 0 | 100 100 100 100 100 99 98 96 93 88 82 73 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Nethergoyf + Orcish Bowmasters | 1 | 100 97 79 38 8 2 0 0 0 0 0 0 | 100 100 100 100 100 99 98 94 85 74 59 42 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Dauthi Voidwalker + Dauthi Voidwalker | 1 | 100 100 100 100 18 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 92 86 | all 100 |
| Dauthi Voidwalker + Super Shredder | 1 | 100 100 92 61 28 9 2 1 0 0 0 0 | 100 100 100 100 100 100 100 99 97 92 85 74 | all 100 |
| Dauthi Voidwalker + Orcish Bowmasters | 1 | 100 100 100 14 9 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 92 87 66 45 | all 100 |
| Super Shredder + Orcish Bowmasters | 1 | 100 92 62 29 11 4 1 0 0 0 0 0 | 100 100 100 100 99 99 96 93 86 76 65 50 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Orcish Bowmasters + Orcish Bowmasters | 1 | 100 100 10 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 92 86 64 41 23 13 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Deathrite Shaman + Deathrite Shaman | 2 | 100 97 5 0 0 0 0 0 0 0 0 0 | 100 100 100 100 98 92 74 51 26 10 3 1 | 100 100 100 100 100 100 100 100 99 98 94 90 |
| Deathrite Shaman + Moonshadow | 2 | 100 92 63 30 11 3 1 0 0 0 0 0 | 100 100 100 100 100 98 95 90 82 71 58 44 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Deathrite Shaman + Nethergoyf | 2 | 100 92 54 17 2 0 0 0 0 0 0 0 | 100 100 100 100 99 98 93 85 71 54 37 23 | 100 100 100 100 100 100 100 100 100 99 98 96 |
| Deathrite Shaman + Dauthi Voidwalker | 2 | 100 100 100 14 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 99 89 78 54 32 | all 100 |
| Deathrite Shaman + Super Shredder | 2 | 100 90 57 24 7 2 0 0 0 0 0 0 | 100 100 100 100 99 97 93 86 77 64 51 36 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Deathrite Shaman + Orcish Bowmasters | 2 | 100 100 16 8 0 0 0 0 0 0 0 0 | 100 100 100 100 100 99 90 79 57 36 19 8 | 100 100 100 100 100 100 100 100 100 100 97 96 |
| Moonshadow + Moonshadow | 2 | 96 91 74 57 37 21 10 5 2 1 0 0 | 100 100 100 100 99 98 97 95 91 87 81 75 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| Moonshadow + Nethergoyf | 2 | 99 97 87 66 39 17 6 1 0 0 0 0 | 100 100 100 100 100 99 99 97 95 91 85 77 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Moonshadow + Dauthi Voidwalker | 2 | 100 100 93 65 31 11 3 0 0 0 0 0 | 100 100 100 100 100 100 100 100 98 95 90 80 | all 100 |
| Moonshadow + Super Shredder | 2 | 97 91 75 56 36 20 10 5 2 0 0 0 | 100 100 100 100 99 98 96 94 91 87 80 74 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| Moonshadow + Orcish Bowmasters | 2 | 100 92 64 34 14 4 1 0 0 0 0 0 | 100 100 100 100 100 100 98 95 90 81 71 58 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Nethergoyf + Nethergoyf | 2 | 98 97 81 77 41 34 7 1 0 0 0 0 | 100 100 100 100 100 99 98 96 93 89 81 74 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Nethergoyf + Dauthi Voidwalker | 2 | 100 100 98 82 41 7 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 99 97 91 82 | all 100 |
| Nethergoyf + Super Shredder | 2 | 100 97 88 67 39 15 5 1 0 0 0 0 | 100 100 100 100 100 100 99 98 95 91 85 76 | all 100 |
| Nethergoyf + Orcish Bowmasters | 2 | 100 98 81 42 11 4 0 0 0 0 0 0 | 100 100 100 100 100 100 99 96 90 81 68 51 | all 100 |
| Dauthi Voidwalker + Dauthi Voidwalker | 2 | 100 100 100 100 18 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 93 87 | all 100 |
| Dauthi Voidwalker + Super Shredder | 2 | 100 100 91 58 25 8 2 0 0 0 0 0 | 100 100 100 100 100 100 100 99 97 93 87 76 | all 100 |
| Dauthi Voidwalker + Orcish Bowmasters | 2 | 100 100 100 14 10 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 93 88 72 55 | all 100 |
| Super Shredder + Orcish Bowmasters | 2 | 100 90 58 28 11 3 1 0 0 0 0 0 | 100 100 100 100 100 99 97 93 87 76 65 51 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters + Orcish Bowmasters | 2 | 100 100 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 93 88 72 52 33 18 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Deathrite Shaman + Deathrite Shaman | 3 | 100 99 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 99 97 85 70 46 24 10 4 | 100 100 100 100 100 100 100 100 100 99 97 94 |
| Deathrite Shaman + Moonshadow | 3 | 100 93 65 32 11 3 1 0 0 0 0 0 | 100 100 100 100 100 99 97 94 87 77 66 52 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Deathrite Shaman + Nethergoyf | 3 | 100 94 56 19 3 0 0 0 0 0 0 0 | 100 100 100 100 100 99 95 89 79 64 48 32 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Deathrite Shaman + Dauthi Voidwalker | 3 | 100 100 100 18 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 84 66 45 | all 100 |
| Deathrite Shaman + Super Shredder | 3 | 100 91 57 24 8 2 0 0 0 0 0 0 | 100 100 100 100 99 98 95 90 82 70 58 43 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Deathrite Shaman + Orcish Bowmasters | 3 | 100 100 15 9 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 91 84 67 48 29 15 | 100 100 100 100 100 100 100 100 100 100 98 96 |
| Moonshadow + Moonshadow | 3 | 96 90 74 56 37 21 11 5 2 1 0 0 | 100 100 100 100 100 99 98 96 93 89 84 78 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Moonshadow + Nethergoyf | 3 | 100 97 88 67 40 18 6 2 0 0 0 0 | 100 100 100 100 100 100 99 99 97 94 90 82 | all 100 |
| Moonshadow + Dauthi Voidwalker | 3 | 100 100 92 64 31 11 3 1 0 0 0 0 | 100 100 100 100 100 100 100 100 99 96 92 84 | all 100 |
| Moonshadow + Super Shredder | 3 | 97 91 76 57 37 21 10 4 2 0 0 0 | 100 100 100 100 100 99 98 96 93 89 83 77 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Moonshadow + Orcish Bowmasters | 3 | 100 92 64 33 14 5 1 0 0 0 0 0 | 100 100 100 100 100 100 99 96 92 85 76 63 | all 100 |
| Nethergoyf + Nethergoyf | 3 | 98 97 82 78 42 35 8 3 0 0 0 0 | 100 100 100 100 100 99 98 97 95 92 87 80 | all 100 |
| Nethergoyf + Dauthi Voidwalker | 3 | 100 100 98 82 42 8 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 99 97 93 85 | all 100 |
| Nethergoyf + Super Shredder | 3 | 100 98 89 69 40 17 5 1 0 0 0 0 | 100 100 100 100 100 100 99 98 96 93 88 80 | all 100 |
| Nethergoyf + Orcish Bowmasters | 3 | 100 98 81 42 12 3 1 0 0 0 0 0 | 100 100 100 100 100 100 99 97 93 86 75 59 | all 100 |
| Dauthi Voidwalker + Dauthi Voidwalker | 3 | 100 100 100 100 20 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 88 | all 100 |
| Dauthi Voidwalker + Super Shredder | 3 | 100 100 90 57 24 7 2 0 0 0 0 0 | 100 100 100 100 100 100 100 99 97 94 88 78 | all 100 |
| Dauthi Voidwalker + Orcish Bowmasters | 3 | 100 100 100 14 10 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 89 76 63 | all 100 |
| Super Shredder + Orcish Bowmasters | 3 | 100 89 57 27 10 3 1 0 0 0 0 0 | 100 100 100 100 100 99 97 94 88 79 68 55 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Orcish Bowmasters + Orcish Bowmasters | 3 | 100 100 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 94 89 76 61 43 27 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Deathrite Shaman + Deathrite Shaman | 4 | 100 100 16 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 99 89 78 58 35 18 7 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Deathrite Shaman + Moonshadow | 4 | 100 92 67 35 14 4 1 0 0 0 0 0 | 100 100 100 100 100 99 98 95 90 81 72 59 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Deathrite Shaman + Nethergoyf | 4 | 100 96 63 24 4 0 0 0 0 0 0 0 | 100 100 100 100 100 100 97 93 85 73 58 41 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Deathrite Shaman + Dauthi Voidwalker | 4 | 100 100 100 19 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 87 73 54 | all 100 |
| Deathrite Shaman + Super Shredder | 4 | 100 89 56 24 7 2 0 0 0 0 0 0 | 100 100 100 100 99 98 96 91 84 73 62 48 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Deathrite Shaman + Orcish Bowmasters | 4 | 100 100 14 10 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 93 87 72 57 38 22 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Moonshadow + Moonshadow | 4 | 95 89 73 58 39 25 14 7 3 1 0 0 | 100 100 100 100 99 99 98 96 93 90 85 80 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Moonshadow + Nethergoyf | 4 | 100 97 89 70 46 24 9 3 1 0 0 0 | 100 100 100 100 100 100 100 99 98 95 91 85 | all 100 |
| Moonshadow + Dauthi Voidwalker | 4 | 100 100 92 67 37 15 5 1 0 0 0 0 | 100 100 100 100 100 100 100 100 99 96 93 86 | all 100 |
| Moonshadow + Super Shredder | 4 | 96 90 76 58 38 23 12 5 2 1 0 0 | 100 100 100 100 100 99 98 96 93 90 85 80 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Moonshadow + Orcish Bowmasters | 4 | 100 91 67 37 16 6 2 0 0 0 0 0 | 100 100 100 100 100 100 99 97 93 87 80 69 | all 100 |
| Nethergoyf + Nethergoyf | 4 | 99 99 84 80 47 39 13 7 1 0 0 0 | 100 100 100 100 100 100 99 99 97 95 90 84 | all 100 |
| Nethergoyf + Dauthi Voidwalker | 4 | 100 100 99 84 48 13 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 98 95 88 | all 100 |
| Nethergoyf + Super Shredder | 4 | 100 98 90 70 42 17 5 1 0 0 0 0 | 100 100 100 100 100 100 99 99 97 94 90 82 | all 100 |
| Nethergoyf + Orcish Bowmasters | 4 | 100 98 82 47 15 4 1 0 0 0 0 0 | 100 100 100 100 100 100 99 98 95 89 79 65 | all 100 |
| Dauthi Voidwalker + Dauthi Voidwalker | 4 | 100 100 100 100 20 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 88 | all 100 |
| Dauthi Voidwalker + Super Shredder | 4 | 100 100 89 56 24 7 2 0 0 0 0 0 | 100 100 100 100 100 100 100 99 97 94 88 79 | all 100 |
| Dauthi Voidwalker + Orcish Bowmasters | 4 | 100 100 100 16 11 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 89 78 66 | all 100 |
| Super Shredder + Orcish Bowmasters | 4 | 100 89 56 26 10 3 1 0 0 0 0 0 | 100 100 100 100 100 99 97 94 89 81 70 58 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters + Orcish Bowmasters | 4 | 100 100 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 95 89 78 65 49 33 | 100 100 100 100 100 100 100 100 100 100 98 98 |
