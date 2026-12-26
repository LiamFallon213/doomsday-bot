# Mono-Black Scam: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 8.5 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/mono_black_scam/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Mono-Black Scam - GeckoS (https://moxfield.com/decks/tbH5g6dYUE-MNxjRc2tSWQ), from Metaconfluence's tier list: 4 Barrowgoyf, 4 Boggart Trawler, 1 Dauthi Voidwalker, 4 Grief, 4 Orcish Bowmasters, 2 Sheoldred, the Apocalypse, 4 Troll of Khazad-dûm, 1 Bloodchief's Thirst, 4 Reanimate, 2 Thoughtseize, 4 Dark Ritual, 4 Fatal Push, 1 Sheoldred's Edict, 3 Chrome Mox, 4 The One Ring, 4 Ancient Tomb, 4 Library of Alexandria, 4 Swamp, 1 Takenuma, Abandoned Mire, 1 Urborg, Tomb of Yawgmoth.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 47 19 14 10 5 3 1 0 0 0 0 0 | 86 72 68 59 47 40 30 19 16 13 10 8 |
| 1 | normal | 39 22 14 11 5 2 1 1 0 0 0 0 | 84 69 62 57 43 37 29 21 17 15 10 9 | 94 91 90 88 83 81 75 65 61 57 51 48 |
| 2 | normal | 74 59 47 37 25 17 10 6 4 2 1 1 | 95 92 89 87 79 74 68 60 54 50 42 39 | 98 98 97 97 95 95 94 90 89 87 84 82 |
| 3 | normal | 92 84 78 69 57 48 37 28 20 14 9 6 | 98 98 97 96 94 92 90 87 83 81 76 72 | 99 99 99 99 98 98 98 97 96 96 95 95 |
| 4 | normal | 97 94 91 86 78 72 63 54 45 37 28 21 | 99 99 99 98 97 97 96 95 93 92 89 87 | 100 100 100 100 99 99 99 99 98 98 98 98 |
| 0 | keeps Fatal Push up | 0 0 0 0 0 0 0 0 0 0 0 0 | 39 16 12 8 4 2 1 0 0 0 0 0 | 71 59 56 49 39 33 24 16 14 11 8 7 |
| 1 | keeps Fatal Push up | 34 19 12 9 4 2 1 1 0 0 0 0 | 70 58 52 48 36 31 24 18 14 13 9 8 | 85 80 78 75 70 67 62 53 50 47 42 39 |
| 2 | keeps Fatal Push up | 63 49 40 31 21 14 9 5 3 2 1 1 | 86 81 78 75 67 62 56 50 44 41 34 31 | 93 91 90 89 87 86 83 79 77 75 71 70 |
| 3 | keeps Fatal Push up | 82 74 67 58 48 40 30 22 16 11 7 5 | 94 91 89 88 84 82 79 75 71 69 63 60 | 97 96 96 95 94 94 93 90 90 89 87 86 |
| 4 | keeps Fatal Push up | 90 85 81 75 67 60 51 43 35 28 21 15 | 97 96 95 94 92 91 89 87 85 83 79 77 | 99 98 98 98 98 97 97 96 95 95 94 93 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 46 20 15 10 5 3 1 0 0 0 0 0 | 86 74 68 61 50 42 31 20 17 13 10 8 |
| 1 | post-board | 39 23 15 10 5 2 1 1 0 0 0 0 | 85 71 64 58 46 39 29 22 17 15 11 10 | 95 93 92 90 86 83 77 68 64 60 54 50 |
| 2 | post-board | 75 62 50 39 26 18 11 7 4 3 1 1 | 96 94 91 89 83 78 71 64 57 53 45 41 | 98 98 98 98 96 96 95 92 91 90 87 85 |
| 3 | post-board | 93 88 81 71 61 51 39 29 20 14 10 6 | 99 98 98 97 96 94 92 90 86 84 79 75 | 99 99 99 99 99 99 98 98 98 97 96 96 |
| 4 | post-board | 98 95 93 88 82 75 65 56 47 37 29 22 | 100 99 99 99 98 98 97 96 94 94 92 90 | 100 100 100 100 100 99 99 99 99 99 98 98 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 47 19 14 10 5 3 1 0 0 0 0 0 | 86 72 68 59 47 40 30 19 16 13 10 8 |
| 1 | their best creature is gone | 9 3 1 1 0 0 0 0 0 0 0 0 | 70 43 34 26 17 13 7 4 3 2 1 1 | 89 82 80 74 67 62 53 42 37 32 27 23 |
| 2 | their best creature is gone | 29 16 8 4 3 2 1 0 0 0 0 0 | 86 68 59 52 42 35 26 19 15 12 9 7 | 95 92 92 90 84 82 76 67 64 59 52 48 |
| 3 | their best creature is gone | 63 47 33 23 15 10 6 4 2 1 0 0 | 95 89 85 83 76 70 63 55 49 44 37 32 | 98 97 97 96 94 93 92 88 87 85 81 80 |
| 4 | their best creature is gone | 81 70 61 49 38 29 21 15 9 6 4 2 | 97 95 93 92 88 85 82 78 73 70 64 60 | 99 98 98 98 97 96 96 94 93 93 90 90 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 47 19 14 10 5 3 1 0 0 0 0 0 | 86 72 68 59 47 40 30 19 16 13 10 8 |
| 1 | their best two are gone | 1 0 0 0 0 0 0 0 0 0 0 0 | 66 34 27 18 12 9 4 2 1 1 0 0 | 87 78 76 70 62 57 46 36 31 26 23 19 |
| 2 | their best two are gone | 6 2 1 0 0 0 0 0 0 0 0 0 | 77 50 42 30 22 18 10 6 4 2 2 1 | 93 87 86 82 75 71 63 53 48 42 36 32 |
| 3 | their best two are gone | 23 12 6 3 2 1 0 0 0 0 0 0 | 87 71 65 56 46 40 29 22 18 14 10 8 | 96 93 93 91 86 84 79 72 69 65 59 56 |
| 4 | their best two are gone | 47 34 21 14 9 5 3 2 1 0 0 0 | 93 86 81 77 70 64 57 50 44 39 31 28 | 98 96 96 95 92 91 89 85 84 82 78 76 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 45 18 13 9 4 3 1 0 0 0 0 0 | 82 69 65 57 45 38 28 19 16 12 10 8 |
| 1 | 29 16 10 7 4 2 1 1 0 0 0 0 | 76 58 51 45 34 28 21 15 12 11 7 6 | 90 85 84 80 75 72 65 55 51 47 42 39 |
| 2 | 57 43 34 26 17 12 7 4 3 2 1 1 | 90 81 76 73 64 59 52 45 40 37 30 28 | 96 94 94 92 89 88 85 80 78 75 71 69 |
| 3 | 79 69 61 52 42 35 26 19 13 9 6 4 | 96 93 90 89 85 82 78 73 69 66 60 57 | 98 97 97 97 96 95 94 92 91 90 88 87 |
| 4 | 89 83 78 70 62 56 47 39 32 26 19 14 | 98 97 95 95 92 91 89 86 84 82 78 75 | 99 99 99 99 98 98 97 96 96 95 94 93 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 4.5, 3.6, 3.2, 3.2 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.58, 0.67, 0.82, 1.05 | 0.58, 0.7, 0.82, 1.0 | 0.64, 0.7, 0.74, 0.95 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Barrowgoyf | 2.5, x1.35 | 4.5, x2.01 | 8.5, x1.65 |
| Boggart Trawler | 3, x1 | 6, x1 | 9, x0.9 |
| Dauthi Voidwalker | 3, x1 | 6, x1 | 9, x0.9 |
| Grief | 3, x1 | 6, x1 | 9, x1 |
| Orcish Bowmasters | 2, x1.11 | 4, x1.11 | 6, x1.11 |
| Sheoldred, the Apocalypse | 6, x0.67 | 12, x0.82 | 14, x1 |
| Troll of Khazad-dûm | 6, x1 | 12, x1 | 14, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.35 | 1.67 | 1.87 |
| keeps Fatal Push up | 0.98, 1.0, 1.0, 1.0 | 0.79, 0.77, 0.74, 0.67 | 0.66, 0.55, 0.62, 0.58 |
| post-board | 0.98, 1.0, 0.98, 0.98 | 1.13, 1.15, 1.17, 1.11 | 1.3, 1.27, 1.35, 1.2 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 0.8, 0.0 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Kill | 0, 19, 31, 38, 44 | 19, 30, 37, 44, 50 | 30, 36, 42, 48, 55 | 37, 41, 47, 52, 58 |
| Orcish Bowmasters | 0, 5, 18, 17, 14 | 4, 14, 12, 12, 10 | 15, 12, 11, 12, 10 | 12, 11, 11, 12, 11 |
| Discard | 0, 0, 0, 0, 0 | 54, 37, 37, 39, 40 | 61, 47, 50, 54, 58 | 68, 58, 63, 67, 71 |
| Reanimate | 0, 0, 0, 0, 0 | 35, 31, 27, 25, 26 | 45, 38, 34, 34, 38 | 51, 44, 42, 44, 49 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 6, 5, 6, 8, 10 | 9, 9, 11, 15, 18 | 13, 14, 18, 23, 29 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 2, 6, 11, 16, 19 | 8, 15, 23, 30, 36 | 18, 26, 36, 46, 53 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 25, 17, 20, 24, 29 | 17, 20, 24, 29, 34 | 19, 24, 29, 33, 36 | 24, 28, 33, 35, 38 |
| Orcish Bowmasters | 0, 4, 18, 16, 13 | 4, 13, 12, 11, 9 | 15, 11, 10, 11, 10 | 12, 10, 11, 12, 11 |
| Discard | 0, 0, 0, 0, 0 | 53, 35, 36, 38, 40 | 60, 46, 48, 53, 57 | 67, 56, 61, 66, 71 |
| Reanimate | 0, 0, 0, 0, 0 | 35, 31, 26, 25, 25 | 44, 38, 34, 34, 37 | 51, 44, 41, 43, 48 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 5, 5, 6, 8, 10 | 9, 9, 11, 15, 19 | 13, 14, 17, 23, 29 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 2, 6, 11, 17, 20 | 8, 14, 23, 30, 36 | 17, 25, 35, 45, 53 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Fatal Push, 1 Bloodchief's Thirst, 1 Sheoldred's Edict for 3 Faerie Macabre, 3 Mai, Scornful Striker. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Sheoldred takes 2 for your draw step each turn. The solver counts the other cards you draw: with her in play, Brainstorm costs you 6 life.
- Boggart Trawler and Dauthi Voidwalker exiling your graveyard is counted as a card they have, not as damage.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Mono-Black Scam": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Mono-Black Scam" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 47 19 14 10 5 3 1 0 0 0 0 0 | 86 72 68 59 47 40 30 19 16 13 10 8 |
| 1 | second | taps out | no | 38 20 11 9 3 1 0 0 0 0 0 0 | 86 71 64 58 45 38 29 19 15 13 9 8 | 96 93 92 90 86 84 78 69 65 60 55 51 |
| 2 | second | taps out | no | 75 59 48 37 24 15 8 4 2 1 0 0 | 96 93 90 88 82 77 71 62 56 52 43 39 | 98 98 98 97 96 96 95 92 91 89 86 85 |
| 3 | second | taps out | no | 93 87 81 71 60 50 38 28 20 14 9 6 | 98 98 97 96 94 93 91 88 85 83 77 74 | 99 99 99 99 98 98 98 97 97 96 95 95 |
| 4 | second | taps out | no | 97 93 91 85 79 72 63 54 46 37 29 22 | 99 99 98 98 97 96 95 94 92 91 88 87 | 99 99 99 99 99 99 99 98 98 98 97 97 |
| 0 | first | taps out | no | all 0 | 47 19 14 10 5 3 1 0 0 0 0 0 | 86 72 68 59 47 40 29 19 16 13 10 8 |
| 1 | first | taps out | no | 29 13 7 6 2 0 0 0 0 0 0 0 | 81 62 54 48 33 26 18 11 9 8 4 4 | 93 89 88 84 79 76 68 57 53 48 42 38 |
| 2 | first | taps out | no | 67 48 36 27 15 8 4 2 1 0 0 0 | 93 88 84 82 72 65 58 49 43 39 31 28 | 97 96 96 95 93 92 90 85 83 81 76 75 |
| 3 | first | taps out | no | 87 77 69 58 46 37 26 18 12 8 4 3 | 97 96 94 94 89 87 83 79 74 72 65 61 | 99 98 98 98 97 97 96 94 93 93 91 90 |
| 4 | first | taps out | no | 94 89 86 78 70 62 53 44 36 28 21 15 | 98 98 97 97 94 93 92 90 87 86 82 79 | 99 99 99 99 98 98 98 97 97 96 95 95 |
| 0 | second | keeps Fatal Push up | no | all 0 | 39 16 12 8 4 2 1 0 0 0 0 0 | 71 59 56 49 39 33 24 16 14 11 8 7 |
| 1 | second | keeps Fatal Push up | no | 32 17 10 8 3 1 0 0 0 0 0 0 | 70 58 52 48 37 31 24 16 13 11 7 7 | 86 82 80 76 72 69 64 56 52 49 44 41 |
| 2 | second | keeps Fatal Push up | no | 63 49 39 30 20 12 7 4 2 1 0 0 | 86 81 78 76 68 63 57 50 45 42 35 31 | 94 92 91 90 88 86 84 80 78 76 73 71 |
| 3 | second | keeps Fatal Push up | no | 82 75 68 59 49 41 31 23 16 11 7 5 | 93 92 90 89 85 83 80 76 72 70 64 61 | 97 96 96 95 94 94 93 91 90 89 87 86 |
| 4 | second | keeps Fatal Push up | no | 90 85 81 75 67 60 51 43 35 28 21 15 | 96 95 94 94 92 90 88 86 84 82 78 76 | 98 98 98 97 97 97 96 95 95 94 93 92 |
| 0 | first | keeps Fatal Push up | no | all 0 | 39 17 12 9 4 2 1 0 0 0 0 0 | 70 59 56 49 39 33 25 16 14 11 9 7 |
| 1 | first | keeps Fatal Push up | no | 25 11 6 5 1 0 0 0 0 0 0 0 | 66 51 45 40 27 22 16 10 8 7 4 3 | 83 77 75 71 65 62 55 46 43 39 34 31 |
| 2 | first | keeps Fatal Push up | no | 56 40 30 22 12 7 4 2 1 0 0 0 | 83 76 72 69 59 54 47 40 34 32 25 22 | 91 88 87 86 82 81 78 73 70 68 63 62 |
| 3 | first | keeps Fatal Push up | no | 77 67 59 49 38 30 21 15 9 6 4 2 | 91 88 86 84 79 76 72 68 63 60 54 50 | 96 94 94 93 91 91 89 86 85 83 81 80 |
| 4 | first | keeps Fatal Push up | no | 87 80 75 67 58 51 42 34 27 21 15 11 | 95 93 92 91 88 86 83 80 77 75 70 67 | 97 97 96 96 95 95 94 92 91 90 89 88 |
| 0 | second | taps out | yes | all 0 | 46 20 15 10 5 3 1 0 0 0 0 0 | 86 74 69 61 50 42 31 20 17 13 10 8 |
| 1 | second | taps out | yes | 37 20 11 8 3 1 0 0 0 0 0 0 | 86 73 65 59 47 39 29 20 16 13 9 8 | 97 95 94 92 89 85 80 72 68 63 58 53 |
| 2 | second | taps out | yes | 76 63 49 38 25 15 8 4 2 1 0 0 | 97 95 92 90 84 80 73 66 59 54 46 41 | 99 98 98 98 97 97 96 94 93 91 89 87 |
| 3 | second | taps out | yes | 94 89 83 73 63 52 40 30 21 14 9 6 | 99 98 98 97 96 95 93 91 87 85 80 77 | 99 99 99 99 99 99 98 98 98 97 96 96 |
| 4 | second | taps out | yes | 97 95 93 88 82 75 65 57 47 38 29 22 | 99 99 98 98 98 97 96 96 94 93 91 89 | 99 99 99 99 99 99 99 99 98 98 98 98 |
| 0 | first | taps out | yes | all 0 | 46 20 15 10 5 3 1 0 0 0 0 0 | 86 74 68 61 50 42 31 21 17 13 11 9 |
| 1 | first | taps out | yes | 28 13 7 5 1 0 0 0 0 0 0 0 | 82 64 56 49 35 28 19 12 9 8 5 4 | 95 92 90 87 83 78 71 61 55 51 45 40 |
| 2 | first | taps out | yes | 68 52 39 28 16 9 4 2 1 0 0 0 | 94 91 86 85 76 70 61 53 46 42 34 30 | 97 97 96 96 94 93 92 88 86 85 81 78 |
| 3 | first | taps out | yes | 89 82 73 61 49 39 28 20 12 8 5 3 | 98 97 95 95 92 90 87 84 78 75 69 65 | 99 99 98 98 98 97 97 96 95 95 93 92 |
| 4 | first | taps out | yes | 95 92 88 81 73 65 55 46 37 29 22 15 | 99 98 98 97 96 95 94 92 90 88 85 82 | 99 99 99 99 99 98 98 98 98 97 96 96 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 64 28 24 19 9 7 2 1 0 0 0 0 | 86 77 75 66 56 51 40 30 27 24 18 16 |
| nothing | 2 | 1 0 0 0 0 0 0 0 0 0 0 0 | 84 49 43 36 22 19 9 4 3 1 1 1 | 96 93 92 87 80 76 67 55 51 45 39 34 |
| nothing | 3 | 2 0 0 0 0 0 0 0 0 0 0 0 | 91 70 64 57 38 33 20 12 10 5 3 2 | 98 97 96 94 90 88 83 76 73 68 61 57 |
| nothing | 4 | 6 0 0 0 0 0 0 0 0 0 0 0 | 96 86 82 78 59 53 41 29 25 16 12 9 | 99 99 98 97 95 94 93 90 88 86 81 78 |
| Barrowgoyf | 1 | 49 13 3 0 0 0 0 0 0 0 0 0 | 100 98 93 84 72 58 43 32 22 15 10 6 | 100 100 100 100 99 98 97 94 92 88 84 79 |
| Orcish Bowmasters | 1 | 37 28 4 1 0 0 0 0 0 0 0 0 | 100 100 76 76 63 44 32 24 13 12 4 3 | 100 100 100 100 90 90 87 79 77 74 58 56 |
| Boggart Trawler | 1 | 100 32 6 0 0 0 0 0 0 0 0 0 | 100 100 100 100 74 70 63 29 24 19 10 8 | 100 100 100 100 100 100 100 89 88 85 77 75 |
| Grief | 1 | 100 31 6 0 0 0 0 0 0 0 0 0 | 100 100 100 100 74 70 63 29 24 19 10 7 | 100 100 100 100 100 100 100 90 88 85 77 76 |
| Troll of Khazad-dûm | 1 | 100 100 100 100 33 6 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 74 71 | all 100 |
| Sheoldred, the Apocalypse | 1 | 100 100 100 100 29 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 72 68 | all 100 |
| Dauthi Voidwalker | 1 | 100 33 6 0 0 0 0 0 0 0 0 0 | 100 100 100 100 73 69 62 27 23 18 10 7 | 100 100 100 100 100 100 100 88 87 84 75 73 |
| Barrowgoyf | 2 | 67 31 11 3 1 0 0 0 0 0 0 0 | 100 99 98 94 88 79 69 58 48 38 28 20 | 100 100 100 100 100 100 99 98 98 97 96 94 |
| Orcish Bowmasters | 2 | 44 36 7 2 0 0 0 0 0 0 0 0 | 100 100 90 90 83 62 51 42 29 24 12 9 | 100 100 100 100 97 97 96 93 92 90 80 79 |
| Boggart Trawler | 2 | 100 43 15 1 0 0 0 0 0 0 0 0 | 100 100 100 100 90 88 83 51 44 37 22 19 | 100 100 100 100 100 100 100 96 96 95 92 91 |
| Grief | 2 | 100 42 14 1 0 0 0 0 0 0 0 0 | 100 100 100 100 90 89 83 50 44 37 22 19 | 100 100 100 100 100 100 100 96 96 95 93 92 |
| Troll of Khazad-dûm | 2 | 100 100 100 100 42 14 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 89 | all 100 |
| Sheoldred, the Apocalypse | 2 | 100 100 100 100 33 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 88 86 | all 100 |
| Dauthi Voidwalker | 2 | 100 42 14 1 0 0 0 0 0 0 0 0 | 100 100 100 100 90 88 83 49 43 36 22 20 | 100 100 100 100 100 100 100 96 96 95 92 91 |
| Barrowgoyf | 3 | 78 49 24 9 2 0 0 0 0 0 0 0 | 100 100 99 97 94 90 84 77 68 59 50 40 | 100 100 100 100 100 100 100 99 99 99 98 97 |
| Orcish Bowmasters | 3 | 49 42 8 4 0 0 0 0 0 0 0 0 | 100 100 95 95 91 76 68 61 46 39 24 19 | 100 100 100 100 99 99 98 97 96 96 90 89 |
| Boggart Trawler | 3 | 100 47 20 2 0 0 0 0 0 0 0 0 | 100 100 100 100 94 93 90 69 63 56 37 32 | 100 100 100 100 100 100 100 98 98 97 96 96 |
| Grief | 3 | 100 48 20 2 0 0 0 0 0 0 0 0 | 100 100 100 100 95 94 91 71 65 59 39 33 | 100 100 100 100 100 100 100 98 98 98 97 96 |
| Troll of Khazad-dûm | 3 | 100 100 100 100 48 21 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 94 | all 100 |
| Sheoldred, the Apocalypse | 3 | 100 100 100 100 36 4 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 93 92 | all 100 |
| Dauthi Voidwalker | 3 | 100 48 20 3 0 0 0 0 0 0 0 0 | 100 100 100 100 95 94 91 69 64 57 37 33 | 100 100 100 100 100 100 100 98 98 98 96 96 |
| Barrowgoyf | 4 | 86 63 37 16 6 1 0 0 0 0 0 0 | 100 100 100 99 98 96 93 90 84 78 71 63 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters | 4 | 54 48 12 7 1 0 0 0 0 0 0 0 | 100 100 98 98 96 88 84 79 66 58 44 36 | 100 100 100 100 99 99 99 98 98 98 95 95 |
| Boggart Trawler | 4 | 100 55 27 6 0 0 0 0 0 0 0 0 | 100 100 100 100 97 96 95 84 82 77 59 53 | 100 100 100 100 100 100 100 99 99 99 98 98 |
| Grief | 4 | 100 54 27 6 0 0 0 0 0 0 0 0 | 100 100 100 100 98 97 96 85 82 77 58 52 | 100 100 100 100 100 100 100 99 99 99 99 98 |
| Troll of Khazad-dûm | 4 | 100 100 100 100 54 27 6 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 98 97 | all 100 |
| Sheoldred, the Apocalypse | 4 | 100 100 100 100 40 6 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 97 96 | all 100 |
| Dauthi Voidwalker | 4 | 100 55 27 6 0 0 0 0 0 0 0 0 | 100 100 100 100 98 97 96 85 82 78 59 53 | 100 100 100 100 100 100 100 99 99 99 99 98 |
| Barrowgoyf + Barrowgoyf | 1 | 91 87 49 36 11 4 1 0 0 0 0 0 | 100 100 100 100 100 99 97 95 90 85 76 65 | all 100 |
| Barrowgoyf + Orcish Bowmasters | 1 | 100 91 55 27 11 2 0 0 0 0 0 0 | 100 100 100 100 100 98 94 86 76 64 51 40 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Barrowgoyf + Boggart Trawler | 1 | 100 100 90 48 13 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 98 93 84 72 57 | all 100 |
| Barrowgoyf + Grief | 1 | 100 100 90 48 14 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 98 93 85 72 58 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 1 | 100 100 100 100 100 90 48 13 3 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 90 47 10 1 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Dauthi Voidwalker | 1 | 100 100 91 49 14 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 98 93 83 70 56 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 1 | 100 100 39 22 5 1 0 0 0 0 0 0 | 100 100 100 100 100 100 76 76 61 43 32 23 | 100 100 100 100 100 100 100 100 100 100 90 90 |
| Orcish Bowmasters + Boggart Trawler | 1 | 100 100 100 36 27 4 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 74 74 61 43 | all 100 |
| Orcish Bowmasters + Grief | 1 | 100 100 100 37 28 4 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 76 76 62 44 | all 100 |
| Orcish Bowmasters + Troll of Khazad-dûm | 1 | 100 100 100 100 100 100 36 28 4 1 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 100 32 23 4 1 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Dauthi Voidwalker | 1 | 100 100 100 38 28 4 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 75 75 63 45 | all 100 |
| Boggart Trawler + Boggart Trawler | 1 | 100 100 100 100 33 7 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 74 69 | all 100 |
| Boggart Trawler + Grief | 1 | 100 100 100 100 33 7 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 75 70 | all 100 |
| Boggart Trawler + Troll of Khazad-dûm | 1 | 100 100 100 100 100 100 100 33 6 0 0 0 | all 100 | all 100 |
| Boggart Trawler + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 100 100 29 1 0 0 0 | all 100 | all 100 |
| Boggart Trawler + Dauthi Voidwalker | 1 | 100 100 100 100 33 6 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 73 69 | all 100 |
| Grief + Grief | 1 | 100 100 100 100 33 6 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 75 71 | all 100 |
| Grief + Troll of Khazad-dûm | 1 | 100 100 100 100 100 100 100 33 6 0 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 100 100 30 1 0 0 0 | all 100 | all 100 |
| Grief + Dauthi Voidwalker | 1 | 100 100 100 100 35 7 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 75 71 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 1 | 100 100 100 100 100 100 100 100 100 100 34 7 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 100 100 100 100 100 28 1 | all 100 | all 100 |
| Troll of Khazad-dûm + Dauthi Voidwalker | 1 | 100 100 100 100 100 100 100 33 7 0 0 0 | all 100 | all 100 |
| Sheoldred, the Apocalypse + Dauthi Voidwalker | 1 | 100 100 100 100 100 100 100 29 1 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Barrowgoyf | 2 | 95 91 64 52 25 16 7 4 2 1 0 0 | 100 100 100 100 100 100 99 98 96 92 88 82 | all 100 |
| Barrowgoyf + Orcish Bowmasters | 2 | 100 94 70 42 22 7 2 0 0 0 0 0 | 100 100 100 100 100 99 98 95 90 82 73 63 | all 100 |
| Barrowgoyf + Boggart Trawler | 2 | 100 100 94 65 29 10 3 1 0 0 0 0 | 100 100 100 100 100 100 100 99 98 94 87 78 | all 100 |
| Barrowgoyf + Grief | 2 | 100 100 94 67 31 11 3 1 0 0 0 0 | 100 100 100 100 100 100 100 99 98 94 88 80 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 2 | 100 100 100 100 100 94 66 30 11 3 1 0 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 94 63 24 7 1 0 0 | all 100 | all 100 |
| Barrowgoyf + Dauthi Voidwalker | 2 | 100 100 94 66 30 12 3 0 0 0 0 0 | 100 100 100 100 100 100 100 99 97 94 88 78 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 2 | 100 100 46 31 8 1 0 0 0 0 0 0 | 100 100 100 100 100 100 90 90 82 61 52 41 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Orcish Bowmasters + Boggart Trawler | 2 | 100 100 100 45 37 6 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 82 62 | all 100 |
| Orcish Bowmasters + Grief | 2 | 100 100 100 44 36 7 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 81 61 | all 100 |
| Orcish Bowmasters + Troll of Khazad-dûm | 2 | 100 100 100 100 100 100 44 36 6 2 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 100 36 26 4 1 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Dauthi Voidwalker | 2 | 100 100 100 44 36 6 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 83 62 | all 100 |
| Boggart Trawler + Boggart Trawler | 2 | 100 100 100 100 44 16 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 89 87 | all 100 |
| Boggart Trawler + Grief | 2 | 100 100 100 100 42 15 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 89 87 | all 100 |
| Boggart Trawler + Troll of Khazad-dûm | 2 | 100 100 100 100 100 100 100 42 15 1 0 0 | all 100 | all 100 |
| Boggart Trawler + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 100 100 34 2 0 0 0 | all 100 | all 100 |
| Boggart Trawler + Dauthi Voidwalker | 2 | 100 100 100 100 44 15 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 89 87 | all 100 |
| Grief + Grief | 2 | 100 100 100 100 43 15 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 89 | all 100 |
| Grief + Troll of Khazad-dûm | 2 | 100 100 100 100 100 100 100 43 15 1 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 100 100 33 2 0 0 0 | all 100 | all 100 |
| Grief + Dauthi Voidwalker | 2 | 100 100 100 100 43 14 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 88 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 2 | 100 100 100 100 100 100 100 100 100 100 43 15 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 100 100 100 100 100 34 3 | all 100 | all 100 |
| Troll of Khazad-dûm + Dauthi Voidwalker | 2 | 100 100 100 100 100 100 100 42 15 1 0 0 | all 100 | all 100 |
| Sheoldred, the Apocalypse + Dauthi Voidwalker | 2 | 100 100 100 100 100 100 100 34 3 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Barrowgoyf | 3 | 97 95 78 69 44 34 18 13 5 2 0 0 | 100 100 100 100 100 100 100 99 98 96 95 91 | all 100 |
| Barrowgoyf + Orcish Bowmasters | 3 | 100 97 81 57 35 17 7 2 0 0 0 0 | 100 100 100 100 100 100 99 98 96 91 86 80 | all 100 |
| Barrowgoyf + Boggart Trawler | 3 | 100 100 97 79 49 25 9 3 0 0 0 0 | 100 100 100 100 100 100 100 100 99 97 95 90 | all 100 |
| Barrowgoyf + Grief | 3 | 100 100 97 79 50 25 9 3 0 0 0 0 | 100 100 100 100 100 100 100 100 99 97 94 90 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 3 | 100 100 100 100 100 97 78 49 26 9 3 0 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 97 76 42 18 4 0 0 | all 100 | all 100 |
| Barrowgoyf + Dauthi Voidwalker | 3 | 100 100 97 79 49 25 9 2 0 0 0 0 | 100 100 100 100 100 100 100 100 99 97 94 90 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 3 | 100 100 50 36 10 3 0 0 0 0 0 0 | 100 100 100 100 100 100 95 95 91 76 70 61 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters + Boggart Trawler | 3 | 100 100 100 49 42 8 4 1 0 0 0 0 | 100 100 100 100 100 100 100 100 95 95 90 77 | all 100 |
| Orcish Bowmasters + Grief | 3 | 100 100 100 49 42 9 4 1 0 0 0 0 | 100 100 100 100 100 100 100 100 95 95 91 77 | all 100 |
| Orcish Bowmasters + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 50 42 9 4 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 39 30 6 2 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Dauthi Voidwalker | 3 | 100 100 100 49 42 9 4 1 0 0 0 0 | 100 100 100 100 100 100 100 100 95 95 91 77 | all 100 |
| Boggart Trawler + Boggart Trawler | 3 | 100 100 100 100 49 21 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 93 | all 100 |
| Boggart Trawler + Grief | 3 | 100 100 100 100 49 21 3 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 93 | all 100 |
| Boggart Trawler + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 100 48 21 2 0 0 | all 100 | all 100 |
| Boggart Trawler + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 100 36 4 0 0 0 | all 100 | all 100 |
| Boggart Trawler + Dauthi Voidwalker | 3 | 100 100 100 100 48 20 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 93 | all 100 |
| Grief + Grief | 3 | 100 100 100 100 49 21 3 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 94 | all 100 |
| Grief + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 100 49 21 3 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 100 37 4 0 0 0 | all 100 | all 100 |
| Grief + Dauthi Voidwalker | 3 | 100 100 100 100 49 22 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 94 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 100 100 100 100 48 21 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 100 100 100 100 37 4 | all 100 | all 100 |
| Troll of Khazad-dûm + Dauthi Voidwalker | 3 | 100 100 100 100 100 100 100 49 21 3 0 0 | all 100 | all 100 |
| Sheoldred, the Apocalypse + Dauthi Voidwalker | 3 | 100 100 100 100 100 100 100 36 4 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Barrowgoyf | 4 | 99 98 86 80 59 47 30 22 10 4 1 0 | 100 100 100 100 100 100 100 100 99 99 98 97 | all 100 |
| Barrowgoyf + Orcish Bowmasters | 4 | 100 99 88 70 48 25 13 4 2 0 0 0 | 100 100 100 100 100 100 100 99 98 97 94 91 | all 100 |
| Barrowgoyf + Boggart Trawler | 4 | 100 100 99 87 63 39 17 6 1 0 0 0 | 100 100 100 100 100 100 100 100 99 99 98 96 | all 100 |
| Barrowgoyf + Grief | 4 | 100 100 98 87 63 37 16 5 1 0 0 0 | 100 100 100 100 100 100 100 100 99 99 97 95 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 4 | 100 100 100 100 100 98 87 64 38 16 5 1 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 98 84 54 26 8 1 0 | all 100 | all 100 |
| Barrowgoyf + Dauthi Voidwalker | 4 | 100 100 98 86 63 38 17 6 1 0 0 0 | 100 100 100 100 100 100 100 100 99 99 97 95 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 4 | 100 100 55 42 13 5 1 0 0 0 0 0 | 100 100 100 100 100 100 98 98 96 88 84 79 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters + Boggart Trawler | 4 | 100 100 100 54 48 13 8 1 0 0 0 0 | 100 100 100 100 100 100 100 100 97 97 96 88 | all 100 |
| Orcish Bowmasters + Grief | 4 | 100 100 100 54 48 13 8 1 0 0 0 0 | 100 100 100 100 100 100 100 100 98 98 96 88 | all 100 |
| Orcish Bowmasters + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 55 49 13 8 1 0 | all 100 | all 100 |
| Orcish Bowmasters + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 41 32 7 3 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Dauthi Voidwalker | 4 | 100 100 100 55 48 13 8 1 0 0 0 0 | 100 100 100 100 100 100 100 100 97 97 96 88 | all 100 |
| Boggart Trawler + Boggart Trawler | 4 | 100 100 100 100 55 27 6 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 97 96 | all 100 |
| Boggart Trawler + Grief | 4 | 100 100 100 100 56 28 6 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 97 97 | all 100 |
| Boggart Trawler + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 100 55 28 6 0 0 | all 100 | all 100 |
| Boggart Trawler + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 100 41 7 0 0 0 | all 100 | all 100 |
| Boggart Trawler + Dauthi Voidwalker | 4 | 100 100 100 100 55 28 6 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 97 96 | all 100 |
| Grief + Grief | 4 | 100 100 100 100 54 27 6 1 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 97 97 | all 100 |
| Grief + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 100 55 28 6 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 100 42 7 0 0 0 | all 100 | all 100 |
| Grief + Dauthi Voidwalker | 4 | 100 100 100 100 56 28 6 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 98 97 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 100 100 100 100 54 28 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 100 100 100 100 41 7 | all 100 | all 100 |
| Troll of Khazad-dûm + Dauthi Voidwalker | 4 | 100 100 100 100 100 100 100 55 28 6 0 0 | all 100 | all 100 |
| Sheoldred, the Apocalypse + Dauthi Voidwalker | 4 | 100 100 100 100 100 100 100 41 6 0 0 0 | all 100 | all 100 |
