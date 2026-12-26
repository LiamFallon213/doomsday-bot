# Golgari Midrange: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 7.0 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/golgari_midrange/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Golgari Midrange - GeckoS (https://moxfield.com/decks/mvt-TmfhdUaVVkZmqqFIqA), from Metaconfluence's tier list: 4 Barrowgoyf, 4 Deathrite Shaman, 4 Grief, 1 Sheoldred, the Apocalypse, 3 Troll of Khazad-dûm, 4 Wary Zone Guard, 4 Reanimate, 2 Thoughtseize, 4 Dark Ritual, 4 Fatal Push, 4 Chrome Mox, 4 The One Ring, 4 Ancient Tomb, 1 Bloodstained Mire, 1 Marsh Flats, 2 Overgrown Tomb, 1 Polluted Delta, 4 Strip Mine, 2 Swamp, 1 Underground Mortuary, 1 Urborg, Tomb of Yawgmoth, 1 Verdant Catacombs.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 34 16 9 7 2 2 0 0 0 0 0 0 | 86 78 63 58 41 34 25 19 13 10 7 5 |
| 1 | normal | 34 19 13 10 4 3 2 1 1 0 0 0 | 81 73 58 53 38 32 24 20 15 13 10 8 | 94 91 88 86 81 78 74 66 62 58 52 45 |
| 2 | normal | 73 59 47 38 21 18 10 7 4 3 2 1 | 93 91 85 84 75 72 67 62 55 51 43 38 | 98 97 96 95 94 93 92 88 87 85 82 79 |
| 3 | normal | 92 85 72 64 50 42 31 24 16 11 7 5 | 98 98 96 96 92 92 90 86 83 80 74 68 | 99 99 99 99 98 98 98 96 96 95 94 94 |
| 4 | normal | 98 97 92 88 83 76 67 56 47 37 29 23 | 100 100 99 99 98 98 98 97 96 95 93 91 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| 0 | keeps Fatal Push up | 0 0 0 0 0 0 0 0 0 0 0 0 | 31 14 8 6 2 2 0 0 0 0 0 0 | 72 66 54 49 35 29 21 16 11 9 6 5 |
| 1 | keeps Fatal Push up | 31 16 12 9 4 3 2 1 1 0 0 0 | 69 63 50 46 33 28 21 18 13 11 8 7 | 86 84 78 77 71 68 64 57 53 49 44 38 |
| 2 | keeps Fatal Push up | 62 50 40 31 18 14 8 6 4 2 1 1 | 86 83 76 74 65 62 56 52 45 42 35 31 | 94 93 91 90 87 86 84 80 78 76 73 70 |
| 3 | keeps Fatal Push up | 84 76 64 56 42 35 26 20 13 9 6 4 | 95 94 90 90 85 84 81 78 74 71 65 60 | 98 98 97 97 95 95 94 93 92 91 90 88 |
| 4 | keeps Fatal Push up | 96 94 88 83 76 69 60 50 41 32 25 19 | 99 99 98 98 97 97 96 95 94 92 90 87 | 100 100 100 100 99 99 99 99 98 98 98 98 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 42 19 14 7 3 2 0 0 0 0 0 0 | 84 73 66 54 42 34 24 16 12 8 6 5 |
| 1 | post-board | 33 20 12 8 4 2 1 1 0 0 0 0 | 80 66 57 50 37 31 22 17 13 11 8 7 | 92 89 86 82 76 72 66 57 52 46 40 36 |
| 2 | post-board | 67 54 40 30 19 14 8 5 3 2 1 1 | 93 88 82 78 70 65 57 51 44 39 32 28 | 97 96 95 94 90 89 86 82 80 77 72 69 |
| 3 | post-board | 85 78 67 57 45 36 26 19 12 9 5 3 | 97 96 92 91 87 84 80 76 71 68 61 57 | 99 98 98 98 95 95 94 92 91 90 87 86 |
| 4 | post-board | 91 87 79 72 63 55 45 38 29 23 16 12 | 98 98 95 95 92 91 87 86 81 80 75 72 | 99 99 99 99 97 97 96 95 94 94 91 91 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 34 16 9 7 2 2 0 0 0 0 0 0 | 86 78 63 58 41 34 25 19 13 10 7 5 |
| 1 | their best creature is gone | 5 3 2 1 0 0 0 0 0 0 0 0 | 57 45 23 21 11 10 5 4 2 2 2 1 | 86 81 71 69 60 55 49 42 38 33 27 21 |
| 2 | their best creature is gone | 20 15 8 5 3 2 1 1 0 0 0 0 | 78 69 51 47 35 29 21 18 13 11 8 7 | 93 91 87 85 79 77 72 66 62 57 51 45 |
| 3 | their best creature is gone | 48 39 27 18 11 8 4 3 2 1 0 0 | 91 86 77 74 66 61 52 48 40 36 31 26 | 97 96 95 94 91 90 88 85 82 80 76 73 |
| 4 | their best creature is gone | 79 70 57 47 36 29 21 16 11 7 5 3 | 97 96 92 91 87 85 81 78 72 69 64 60 | 99 99 98 98 97 97 96 94 94 93 91 90 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 34 16 9 7 2 2 0 0 0 0 0 0 | 86 78 63 58 41 34 25 19 13 10 7 5 |
| 1 | their best two are gone | 1 0 0 0 0 0 0 0 0 0 0 0 | 52 39 17 15 7 6 2 1 1 0 0 0 | 83 78 66 64 55 50 44 37 33 29 23 17 |
| 2 | their best two are gone | 3 2 1 0 0 0 0 0 0 0 0 0 | 66 53 30 26 16 13 6 5 3 2 1 1 | 88 84 78 76 68 65 59 52 47 42 35 29 |
| 3 | their best two are gone | 11 9 4 2 1 1 0 0 0 0 0 0 | 80 71 53 49 38 33 21 18 13 10 7 5 | 94 92 88 87 81 80 76 70 66 63 56 52 |
| 4 | their best two are gone | 35 29 20 13 8 6 4 2 1 1 0 0 | 89 85 73 71 63 58 48 44 37 34 28 25 | 96 96 94 93 90 89 87 83 81 79 74 71 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 33 16 8 7 2 2 0 0 0 0 0 0 | 82 75 60 56 39 33 24 18 13 10 7 5 |
| 1 | 25 13 10 7 3 2 1 1 1 0 0 0 | 71 62 46 42 29 24 17 15 11 9 7 6 | 89 86 80 78 72 69 64 57 53 48 42 36 |
| 2 | 54 44 34 27 15 12 7 5 3 2 1 1 | 86 81 72 69 60 56 50 46 40 37 31 27 | 95 94 91 91 87 86 83 79 77 74 70 66 |
| 3 | 75 68 56 48 36 30 22 17 11 8 5 3 | 95 92 88 87 82 79 75 71 67 64 58 53 | 98 98 97 96 95 94 93 91 90 89 87 85 |
| 4 | 90 86 79 73 66 59 51 42 34 27 21 16 | 98 98 96 95 93 93 91 89 87 85 82 79 | 99 99 99 99 98 98 98 97 97 96 95 95 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 4.4, 3.5, 3.2, 3.0 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.55, 0.64, 0.7, 0.82 | 0.61, 0.74, 0.82, 0.82 | 0.74, 0.7, 0.82, 0.78 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Barrowgoyf | 2.5, x2.23 | 3.5, x4.48 | 7.5, x3.32 |
| Deathrite Shaman | 2, x0.74 | 3, x0.9 | 4.5, x0.82 |
| Grief | 3, x1 | 6, x1 | 9, x0.9 |
| Sheoldred, the Apocalypse | 6, x0.9 | 12, x0.9 | 14, x1 |
| Troll of Khazad-dûm | 6, x1 | 12, x0.9 | 14, x1 |
| Wary Zone Guard | 4.5, x1.22 | 9, x2.01 | 14, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.21 | 1.63 | 1.84 |
| keeps Fatal Push up | 1.0, 1.0, 1.0, 1.0 | 0.82, 0.84, 0.9, 0.9 | 0.76, 0.76, 0.87, 0.89 |
| post-board | 1.52, 1.62, 1.58, 1.62 | 1.17, 1.02, 0.94, 0.85 | 0.87, 0.7, 0.68, 0.7 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 0.5, 0.0 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Kill | 0, 18, 23, 28, 31 | 19, 22, 28, 34, 38 | 23, 27, 33, 39, 44 | 28, 32, 38, 45, 50 |
| Strip Mine | 0, 0, 0, 0, 0 | 41, 37, 38, 39, 40 | 46, 43, 44, 46, 49 | 51, 49, 51, 54, 57 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 41, 30, 9, 12, 12 | 46, 35, 20, 23, 26 | 51, 42, 30, 35, 38 |
| Discard | 0, 0, 0, 0, 0 | 55, 33, 32, 34, 36 | 62, 45, 47, 51, 55 | 68, 57, 61, 65, 69 |
| Reanimate | 0, 0, 0, 0, 0 | 39, 30, 28, 28, 30 | 46, 37, 36, 38, 42 | 52, 44, 44, 49, 53 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 1, 4, 6, 9, 10 | 6, 10, 13, 17, 19 | 12, 16, 21, 28, 33 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Orcish Bowmasters | 0, 6, 20, 14, 9 | 3, 9, 8, 8, 7 | 9, 7, 8, 8, 8 | 7, 8, 9, 10, 9 |
| Strip Mine | 0, 0, 0, 0, 0 | 40, 36, 34, 34, 41 | 45, 41, 40, 41, 48 | 49, 46, 47, 48, 55 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 40, 28, 8, 10, 12 | 45, 33, 16, 20, 24 | 49, 39, 24, 30, 35 |
| Discard | 0, 0, 0, 0, 0 | 65, 37, 36, 36, 36 | 72, 49, 51, 53, 55 | 78, 61, 64, 67, 69 |
| Reanimate | 0, 0, 0, 0, 0 | 38, 30, 28, 27, 28 | 45, 36, 35, 35, 38 | 51, 43, 42, 43, 46 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 28, 30, 20, 14, 15 | 46, 38, 28, 25, 28 | 51, 45, 37, 36, 39 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 1, 3, 6, 8, 9 | 4, 8, 12, 15, 19 | 10, 14, 20, 25, 32 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Fatal Push, 4 Wary Zone Guard, 2 The One Ring for 4 Disruptor Flute, 4 Orcish Bowmasters, 2 Thoughtseize. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Barrowgoyf counts a sorcery in your graveyard when Doomsday resolves, and an instant too after that.
- Sheoldred takes 2 for your draw step each turn. The solver counts the other cards you draw: with her in play, Brainstorm costs you 6 life.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Golgari Midrange": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Golgari Midrange" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 34 16 9 7 2 2 0 0 0 0 0 0 | 86 78 63 58 41 34 25 19 13 10 7 5 |
| 1 | second | taps out | no | 32 15 8 7 1 1 0 0 0 0 0 0 | 84 76 60 55 38 32 22 18 12 10 6 5 | 95 94 90 89 85 82 78 71 67 62 56 48 |
| 2 | second | taps out | no | 78 66 49 39 19 15 7 4 1 1 0 0 | 95 93 89 88 81 78 73 68 61 56 48 41 | 98 98 97 97 95 95 94 91 90 89 86 84 |
| 3 | second | taps out | no | 94 88 83 75 65 56 45 35 24 17 11 7 | 98 98 97 96 94 93 91 90 87 85 81 78 | 99 99 99 99 98 98 98 97 96 96 95 95 |
| 4 | second | taps out | no | 97 94 92 89 84 80 73 66 58 50 41 34 | 99 99 98 98 97 96 95 95 93 93 91 90 | 99 99 99 99 99 99 99 98 98 98 97 97 |
| 0 | first | taps out | no | all 0 | 35 17 9 7 2 2 0 0 0 0 0 0 | 86 78 63 58 41 34 25 19 13 11 7 5 |
| 1 | first | taps out | no | 22 9 5 4 0 0 0 0 0 0 0 0 | 75 66 48 43 26 21 13 10 7 5 3 2 | 92 89 84 82 75 72 67 58 53 48 41 34 |
| 2 | first | taps out | no | 68 54 37 29 11 9 3 2 1 0 0 0 | 92 88 81 80 70 66 61 54 48 43 35 28 | 97 96 94 94 91 90 89 85 83 81 77 74 |
| 3 | first | taps out | no | 89 81 73 64 52 43 32 24 15 9 5 3 | 97 96 93 93 89 88 85 82 78 76 71 67 | 98 98 98 97 96 96 96 94 93 92 91 90 |
| 4 | first | taps out | no | 94 90 87 83 76 71 62 55 47 38 31 24 | 98 98 96 96 94 94 92 91 89 88 85 84 | 99 99 99 98 98 98 98 97 96 96 95 94 |
| 0 | second | keeps Fatal Push up | no | all 0 | 31 14 7 6 2 2 0 0 0 0 0 0 | 73 66 53 49 35 29 21 16 11 9 6 5 |
| 1 | second | keeps Fatal Push up | no | 28 13 7 6 1 1 0 0 0 0 0 0 | 71 65 51 47 33 28 19 15 11 9 5 5 | 88 86 81 79 74 71 67 60 56 52 47 40 |
| 2 | second | keeps Fatal Push up | no | 67 56 42 32 17 13 6 3 1 1 0 0 | 88 86 80 78 70 67 62 57 51 47 40 33 | 95 94 92 92 89 88 87 84 82 80 77 74 |
| 3 | second | keeps Fatal Push up | no | 86 79 73 65 54 47 37 28 20 14 9 6 | 95 94 92 91 87 86 84 81 78 76 72 68 | 98 98 97 97 96 96 95 93 93 92 91 89 |
| 4 | second | keeps Fatal Push up | no | 93 89 86 81 75 70 62 55 48 40 32 26 | 98 97 96 96 94 93 92 91 88 87 85 83 | 99 99 98 98 98 98 98 97 96 96 95 95 |
| 0 | first | keeps Fatal Push up | no | all 0 | 31 15 8 6 2 2 0 0 0 0 0 0 | 73 67 53 49 35 30 21 16 11 9 6 5 |
| 1 | first | keeps Fatal Push up | no | 20 8 4 4 0 0 0 0 0 0 0 0 | 64 57 41 37 23 19 12 9 6 5 3 2 | 84 80 74 72 65 62 57 49 45 41 35 29 |
| 2 | first | keeps Fatal Push up | no | 59 46 32 24 10 8 3 2 0 0 0 0 | 84 80 72 70 61 57 52 46 40 36 29 24 | 92 91 89 88 84 83 81 76 74 72 68 65 |
| 3 | first | keeps Fatal Push up | no | 80 72 64 55 43 36 27 19 12 8 4 3 | 92 91 87 86 81 79 76 74 69 67 62 58 | 96 96 95 94 93 92 91 89 88 87 85 83 |
| 4 | first | keeps Fatal Push up | no | 89 84 80 75 67 62 53 46 38 31 25 19 | 96 95 93 93 90 89 87 86 83 82 79 76 | 98 98 97 97 96 96 95 94 94 93 92 91 |
| 0 | second | taps out | yes | all 0 | 42 19 14 7 3 2 0 0 0 0 0 0 | 85 73 66 54 42 34 24 16 12 9 6 5 |
| 1 | second | taps out | yes | 30 16 8 6 2 1 0 0 0 0 0 0 | 82 66 58 49 35 28 19 14 10 8 5 5 | 94 91 88 84 78 74 68 59 53 47 40 35 |
| 2 | second | taps out | yes | 67 53 37 26 15 10 5 3 1 0 0 0 | 94 89 83 79 71 65 57 50 42 37 30 26 | 97 96 96 94 91 90 87 83 81 78 72 69 |
| 3 | second | taps out | yes | 86 80 69 57 45 36 25 19 12 8 4 3 | 97 96 93 92 88 85 81 77 71 68 61 57 | 99 98 98 98 96 95 95 92 92 90 87 86 |
| 4 | second | taps out | yes | 93 89 82 75 66 58 48 40 31 25 18 13 | 98 98 96 95 93 92 89 87 83 81 77 74 | 99 99 99 99 98 97 97 96 95 94 92 92 |
| 0 | first | taps out | yes | all 0 | 42 19 14 7 3 2 0 0 0 0 0 0 | 84 73 66 54 41 34 24 16 12 9 6 5 |
| 1 | first | taps out | yes | 21 11 5 4 1 0 0 0 0 0 0 0 | 75 57 47 39 26 20 13 9 6 5 3 2 | 90 86 82 76 69 64 57 47 42 36 30 26 |
| 2 | first | taps out | yes | 57 43 28 19 10 6 2 1 0 0 0 0 | 90 83 75 71 61 55 46 39 32 28 21 18 | 95 93 92 90 86 84 81 75 72 68 62 59 |
| 3 | first | taps out | yes | 80 71 58 47 35 27 18 13 7 4 2 1 | 95 93 88 87 82 78 72 68 62 58 51 47 | 98 97 96 96 93 92 91 88 87 85 81 80 |
| 4 | first | taps out | yes | 89 84 75 67 57 49 39 32 24 19 13 9 | 97 96 93 93 89 88 84 81 76 74 69 66 | 99 98 98 98 96 96 95 93 92 91 89 88 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 48 33 16 13 4 4 1 0 0 0 0 0 | 83 77 65 62 50 45 38 31 26 22 16 13 |
| nothing | 2 | all 0 | 73 57 35 29 15 13 5 4 1 1 0 0 | 93 91 85 84 75 72 66 58 52 47 38 32 |
| nothing | 3 | all 0 | 84 73 56 50 30 25 14 11 5 4 2 1 | 97 95 92 92 87 84 80 75 70 66 59 53 |
| nothing | 4 | all 0 | 92 85 76 70 55 47 33 28 18 13 8 6 | 98 98 96 96 93 92 90 87 84 82 77 74 |
| Deathrite Shaman | 1 | 3 0 0 0 0 0 0 0 0 0 0 0 | 97 89 68 54 31 18 14 8 4 1 0 0 | 100 99 97 94 87 82 75 68 60 52 45 37 |
| Barrowgoyf | 1 | 57 18 2 1 0 0 0 0 0 0 0 0 | 100 99 96 88 76 62 47 36 25 16 10 6 | 100 100 100 100 100 99 98 96 93 89 85 80 |
| Wary Zone Guard | 1 | 100 100 55 21 2 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 85 85 65 58 38 | all 100 |
| Grief | 1 | 100 3 3 0 0 0 0 0 0 0 0 0 | 100 100 100 100 68 68 47 32 16 14 5 5 | 100 100 100 100 100 100 100 86 86 82 77 64 |
| Troll of Khazad-dûm | 1 | 100 100 100 100 3 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 68 68 | all 100 |
| Sheoldred, the Apocalypse | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 67 67 | all 100 |
| Deathrite Shaman | 2 | 7 3 0 0 0 0 0 0 0 0 0 0 | 99 94 84 77 58 39 29 19 12 7 4 2 | 100 100 99 98 94 93 90 87 82 76 71 64 |
| Barrowgoyf | 2 | 66 30 8 2 0 0 0 0 0 0 0 0 | 100 100 98 95 89 80 70 60 48 36 27 19 | 100 100 100 100 100 100 99 99 98 96 95 93 |
| Wary Zone Guard | 2 | 100 100 57 24 5 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 92 92 80 73 56 | all 100 |
| Grief | 2 | 100 7 7 0 0 0 0 0 0 0 0 0 | 100 100 100 100 84 84 70 56 34 29 14 13 | 100 100 100 100 100 100 100 94 94 92 90 84 |
| Troll of Khazad-dûm | 2 | 100 100 100 100 7 7 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 84 84 | all 100 |
| Sheoldred, the Apocalypse | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 84 84 | all 100 |
| Deathrite Shaman | 3 | 10 6 0 0 0 0 0 0 0 0 0 0 | 100 98 92 88 76 61 50 36 26 18 12 7 | 100 100 100 99 97 97 96 94 91 88 84 80 |
| Barrowgoyf | 3 | 77 43 16 3 1 0 0 0 0 0 0 0 | 100 100 99 97 94 89 83 76 66 55 45 36 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Wary Zone Guard | 3 | 100 100 57 26 6 2 0 0 0 0 0 0 | 100 100 100 100 100 100 100 96 96 89 83 71 | all 100 |
| Grief | 3 | 100 9 9 0 0 0 0 0 0 0 0 0 | 100 100 100 100 91 91 83 73 56 50 30 26 | 100 100 100 100 100 100 100 97 97 96 95 92 |
| Troll of Khazad-dûm | 3 | 100 100 100 100 9 9 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 91 | all 100 |
| Sheoldred, the Apocalypse | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 91 | all 100 |
| Deathrite Shaman | 4 | 12 11 0 0 0 0 0 0 0 0 0 0 | 100 100 95 94 89 81 72 62 49 40 30 22 | 100 100 100 100 98 98 98 97 95 94 92 90 |
| Barrowgoyf | 4 | 89 61 29 7 3 0 0 0 0 0 0 0 | 100 100 100 99 98 97 94 90 84 78 70 62 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Wary Zone Guard | 4 | 100 100 60 28 7 2 0 0 0 0 0 0 | 100 100 100 100 100 100 100 98 98 94 91 85 | all 100 |
| Grief | 4 | 100 12 12 0 0 0 0 0 0 0 0 0 | 100 100 100 100 95 95 90 85 75 70 54 48 | 100 100 100 100 100 100 100 98 98 98 97 95 |
| Troll of Khazad-dûm | 4 | 100 100 100 100 12 12 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 |
| Sheoldred, the Apocalypse | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 1 | 98 74 0 0 0 0 0 0 0 0 0 0 | 100 100 99 95 85 68 46 28 17 13 8 4 | 100 100 100 100 99 99 97 94 90 83 74 67 |
| Deathrite Shaman + Barrowgoyf | 1 | 99 86 46 8 1 0 0 0 0 0 0 0 | 100 100 100 100 98 94 86 75 60 46 33 23 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Deathrite Shaman + Wary Zone Guard | 1 | 100 100 100 99 54 20 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 99 95 84 | all 100 |
| Deathrite Shaman + Grief | 1 | 100 100 97 3 1 0 0 0 0 0 0 0 | 100 100 100 100 100 100 97 88 67 55 33 19 | 100 100 100 100 100 100 100 100 100 100 99 97 |
| Deathrite Shaman + Troll of Khazad-dûm | 1 | 100 100 100 100 100 97 3 0 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 98 0 0 0 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Barrowgoyf | 1 | 92 92 59 59 17 17 1 1 0 0 0 0 | 100 100 100 100 100 100 98 97 92 90 80 78 | all 100 |
| Barrowgoyf + Wary Zone Guard | 1 | 100 100 100 96 78 47 19 5 1 0 0 0 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Barrowgoyf + Grief | 1 | 100 100 91 57 18 2 0 0 0 0 0 0 | 100 100 100 100 100 100 100 99 96 87 77 62 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 1 | 100 100 100 100 100 90 56 17 2 1 0 0 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 92 58 17 1 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 1 | 100 100 100 100 100 100 79 46 18 5 1 0 | all 100 | all 100 |
| Wary Zone Guard + Grief | 1 | 100 100 100 100 100 54 20 2 1 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Troll of Khazad-dûm | 1 | 100 100 100 100 100 100 100 100 55 21 2 1 | all 100 | all 100 |
| Wary Zone Guard + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 100 100 100 53 19 1 0 | all 100 | all 100 |
| Grief + Grief | 1 | 100 100 100 100 3 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 68 68 | all 100 |
| Grief + Troll of Khazad-dûm | 1 | 100 100 100 100 100 100 100 3 3 0 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 1 | 100 100 100 100 100 100 100 100 100 100 3 3 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 1 | 100 100 100 100 100 100 100 100 100 100 0 0 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 2 | 99 87 3 1 0 0 0 0 0 0 0 0 | 100 100 100 98 92 85 71 55 36 27 18 12 | 100 100 100 100 100 100 99 98 97 94 90 86 |
| Deathrite Shaman + Barrowgoyf | 2 | 100 90 56 19 5 1 0 0 0 0 0 0 | 100 100 100 100 99 98 94 88 79 68 56 45 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Deathrite Shaman + Wary Zone Guard | 2 | 100 100 100 100 56 22 3 1 0 0 0 0 | 100 100 100 100 100 100 100 100 100 99 97 92 | all 100 |
| Deathrite Shaman + Grief | 2 | 100 100 99 7 2 0 0 0 0 0 0 0 | 100 100 100 100 100 100 99 94 84 76 58 39 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Deathrite Shaman + Troll of Khazad-dûm | 2 | 100 100 100 100 100 99 7 3 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 99 0 0 0 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Barrowgoyf | 2 | 94 94 67 67 28 28 6 6 0 0 0 0 | 100 100 100 100 100 100 99 99 96 95 90 88 | all 100 |
| Barrowgoyf + Wary Zone Guard | 2 | 100 100 100 97 82 55 27 10 3 0 0 0 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Barrowgoyf + Grief | 2 | 100 100 94 66 29 8 2 0 0 0 0 0 | 100 100 100 100 100 100 100 99 98 94 88 80 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 2 | 100 100 100 100 100 93 65 29 8 1 0 0 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 93 65 26 5 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 2 | 100 100 100 100 100 100 80 48 21 7 2 0 | all 100 | all 100 |
| Wary Zone Guard + Grief | 2 | 100 100 100 100 100 57 24 5 1 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Troll of Khazad-dûm | 2 | 100 100 100 100 100 100 100 100 57 24 4 1 | all 100 | all 100 |
| Wary Zone Guard + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 100 100 100 54 18 1 0 | all 100 | all 100 |
| Grief + Grief | 2 | 100 100 100 100 7 7 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 84 84 | all 100 |
| Grief + Troll of Khazad-dûm | 2 | 100 100 100 100 100 100 100 7 7 0 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 2 | 100 100 100 100 100 100 100 100 100 100 7 7 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 2 | 100 100 100 100 100 100 100 100 100 100 0 0 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 3 | 100 96 6 2 0 0 0 0 0 0 0 0 | 100 100 100 100 97 93 85 74 58 46 33 24 | 100 100 100 100 100 100 100 100 99 98 95 94 |
| Deathrite Shaman + Barrowgoyf | 3 | 100 95 70 33 12 2 0 0 0 0 0 0 | 100 100 100 100 100 99 98 95 90 84 76 67 | all 100 |
| Deathrite Shaman + Wary Zone Guard | 3 | 100 100 100 100 58 25 5 1 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 99 95 | all 100 |
| Deathrite Shaman + Grief | 3 | 100 100 100 10 6 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 98 91 87 76 63 | all 100 |
| Deathrite Shaman + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 10 6 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Barrowgoyf | 3 | 97 97 78 78 42 42 13 13 1 1 0 0 | 100 100 100 100 100 100 100 100 99 98 95 94 | all 100 |
| Barrowgoyf + Wary Zone Guard | 3 | 100 100 100 98 88 66 38 16 5 1 0 0 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Barrowgoyf + Grief | 3 | 100 100 96 76 44 16 3 1 0 0 0 0 | 100 100 100 100 100 100 100 100 99 97 94 89 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 3 | 100 100 100 100 100 96 76 43 16 4 1 0 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 96 75 38 11 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 3 | 100 100 100 100 100 100 80 50 22 8 2 0 | all 100 | all 100 |
| Wary Zone Guard + Grief | 3 | 100 100 100 100 100 58 26 6 1 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 100 100 57 26 6 2 | all 100 | all 100 |
| Wary Zone Guard + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 100 100 53 18 1 0 | all 100 | all 100 |
| Grief + Grief | 3 | 100 100 100 100 10 10 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 91 | all 100 |
| Grief + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 100 10 10 0 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 3 | 100 100 100 100 100 100 100 100 100 100 10 10 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 3 | 100 100 100 100 100 100 100 100 100 100 0 0 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 4 | 100 99 11 7 0 0 0 0 0 0 0 0 | 100 100 100 100 99 98 92 88 79 70 59 48 | 100 100 100 100 100 100 100 100 100 99 98 98 |
| Deathrite Shaman + Barrowgoyf | 4 | 100 99 84 51 24 5 2 0 0 0 0 0 | 100 100 100 100 100 100 100 99 96 94 90 84 | all 100 |
| Deathrite Shaman + Wary Zone Guard | 4 | 100 100 100 100 59 29 7 2 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 100 97 | all 100 |
| Deathrite Shaman + Grief | 4 | 100 100 100 12 11 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 95 94 88 81 | all 100 |
| Deathrite Shaman + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 12 11 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Barrowgoyf + Barrowgoyf | 4 | 99 99 89 89 59 59 24 24 2 2 0 0 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Barrowgoyf + Wary Zone Guard | 4 | 100 100 100 100 95 78 51 24 9 2 0 0 | all 100 | all 100 |
| Barrowgoyf + Grief | 4 | 100 100 99 88 59 27 6 2 0 0 0 0 | 100 100 100 100 100 100 100 100 100 99 98 96 | all 100 |
| Barrowgoyf + Troll of Khazad-dûm | 4 | 100 100 100 100 100 99 88 60 28 7 3 0 | all 100 | all 100 |
| Barrowgoyf + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 99 88 57 21 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 4 | 100 100 100 100 100 100 81 52 25 9 2 0 | all 100 | all 100 |
| Wary Zone Guard + Grief | 4 | 100 100 100 100 100 60 28 7 2 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 100 100 59 28 7 2 | all 100 | all 100 |
| Wary Zone Guard + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 100 100 53 18 1 0 | all 100 | all 100 |
| Grief + Grief | 4 | 100 100 100 100 12 12 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 |
| Grief + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 100 12 12 0 0 0 | all 100 | all 100 |
| Grief + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Troll of Khazad-dûm + Troll of Khazad-dûm | 4 | 100 100 100 100 100 100 100 100 100 100 12 12 | all 100 | all 100 |
| Troll of Khazad-dûm + Sheoldred, the Apocalypse | 4 | 100 100 100 100 100 100 100 100 100 100 0 0 | all 100 | all 100 |
