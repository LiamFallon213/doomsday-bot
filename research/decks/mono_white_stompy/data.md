# Mono-White Stompy: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 10.4 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/mono_white_stompy/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Mono-White Stompy - Dem (https://moxfield.com/decks/Oxyuh2pi3kyxyf1HbTP0Iw), from Metaconfluence's tier list: 4 Anointed Peacekeeper, 1 Boromir, Warden of the Tower, 1 Haliya, Guided by Light, 4 Jennifer Walters, 4 Sage of the Skies, 4 Solitude, 1 Thalia, Heretic Cathar, 1 The Wandering Rescuer, 4 Witch Enchanter, 1 Fragment Reality, 4 Swords to Plowshares, 4 Chalice of the Void, 4 Chrome Mox, 1 Essence Reliquary, 4 The One Ring, 4 Ancient Tomb, 4 Branchloft Pathway, 4 Cavern of Souls, 1 Gemstone Caverns, 4 Library of Alexandria, 1 Snow-Covered Plains.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 53 20 14 14 11 7 5 3 2 0 0 0 |
| 1 | normal | 9 4 3 2 1 0 0 0 0 0 0 0 | 53 23 15 15 12 8 6 4 3 2 2 2 | 81 69 63 63 51 46 34 21 18 15 12 11 |
| 2 | normal | 44 17 14 7 3 2 1 0 0 0 0 0 | 83 65 57 57 48 41 30 19 14 13 9 6 | 96 92 90 90 83 80 74 62 59 57 50 45 |
| 3 | normal | 78 55 47 27 14 10 5 2 1 0 0 0 | 97 93 90 90 84 78 69 58 50 46 35 28 | 99 99 98 98 97 97 96 92 90 89 85 82 |
| 4 | normal | 93 84 77 57 43 32 18 10 7 3 1 0 | 99 99 97 97 96 94 90 87 80 77 68 60 | 100 100 99 99 99 99 98 98 97 97 96 95 |
| 0 | keeps Swords to Plowshares up | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 46 18 13 13 10 6 4 3 2 0 0 0 |
| 1 | keeps Swords to Plowshares up | 8 4 2 1 0 0 0 0 0 0 0 0 | 47 21 13 13 11 7 5 3 2 2 1 1 | 71 60 55 55 44 40 30 19 16 14 10 9 |
| 2 | keeps Swords to Plowshares up | 38 15 12 6 2 2 1 0 0 0 0 0 | 72 57 50 50 41 36 26 16 12 11 8 5 | 88 82 79 79 72 69 63 54 50 48 42 38 |
| 3 | keeps Swords to Plowshares up | 68 47 40 23 12 8 4 2 1 0 0 0 | 90 83 78 78 72 67 58 50 42 39 30 24 | 95 94 92 92 89 88 86 81 79 77 73 70 |
| 4 | keeps Swords to Plowshares up | 86 75 68 49 37 27 15 9 6 3 1 0 | 97 95 93 93 89 86 81 77 70 67 58 52 | 99 98 98 98 97 96 96 94 93 92 90 89 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 3 0 0 0 0 0 0 0 0 0 0 | 56 30 22 22 16 7 5 3 2 0 0 0 |
| 1 | post-board | 10 6 4 2 1 1 0 0 0 0 0 0 | 56 31 24 24 18 11 7 6 4 4 2 2 | 87 80 74 74 63 55 42 32 27 24 19 17 |
| 2 | post-board | 47 26 19 9 5 3 1 0 0 0 0 0 | 86 73 67 67 56 48 36 29 21 19 13 10 | 98 96 95 95 90 86 81 75 70 67 60 56 |
| 3 | post-board | 83 67 54 34 22 13 7 4 2 1 0 0 | 98 95 93 93 89 85 77 71 62 57 45 37 | 99 99 99 99 98 98 97 96 95 94 91 89 |
| 4 | post-board | 97 92 84 70 57 40 25 16 10 4 2 1 | 100 99 99 99 98 98 95 94 89 86 79 75 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 53 20 14 14 11 7 5 3 2 0 0 0 |
| 1 | their best creature is gone | 2 1 0 0 0 0 0 0 0 0 0 0 | 45 9 3 3 2 2 1 1 0 0 0 0 | 79 65 57 57 44 38 25 10 8 4 2 2 |
| 2 | their best creature is gone | 6 3 2 1 0 0 0 0 0 0 0 0 | 59 23 17 16 10 7 4 4 2 2 1 1 | 92 85 78 78 63 56 43 27 22 19 13 11 |
| 3 | their best creature is gone | 26 14 9 4 2 1 0 0 0 0 0 0 | 82 62 53 52 38 28 21 17 12 9 6 4 | 97 95 92 92 83 80 72 62 56 54 45 40 |
| 4 | their best creature is gone | 55 44 29 17 8 6 3 1 0 0 0 0 | 95 90 82 81 71 60 51 46 37 30 24 19 | 98 98 97 97 94 93 91 87 84 83 75 72 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 53 20 14 14 11 7 5 3 2 0 0 0 |
| 1 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 42 6 1 1 0 0 0 0 0 0 0 0 | 78 64 56 55 42 36 22 8 6 2 1 1 |
| 2 | their best two are gone | 1 0 0 0 0 0 0 0 0 0 0 0 | 51 11 7 6 2 1 0 0 0 0 0 0 | 90 82 72 72 56 47 33 17 13 10 6 5 |
| 3 | their best two are gone | 4 3 1 0 0 0 0 0 0 0 0 0 | 61 27 21 19 9 5 3 3 2 1 1 0 | 93 89 81 81 65 58 46 34 28 25 18 16 |
| 4 | their best two are gone | 14 10 4 3 1 0 0 0 0 0 0 0 | 78 59 48 46 31 19 15 13 9 6 5 4 | 95 92 88 88 78 75 68 60 54 52 42 38 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 51 20 14 14 10 7 5 3 2 0 0 0 |
| 1 | 6 3 2 1 0 0 0 0 0 0 0 0 | 49 18 11 11 9 6 4 3 2 2 1 1 | 78 65 59 59 47 42 31 17 15 12 9 8 |
| 2 | 31 12 10 5 2 1 0 0 0 0 0 0 | 73 50 43 43 35 29 21 14 10 9 6 5 | 93 88 83 83 74 70 62 49 46 43 37 33 |
| 3 | 59 41 34 19 10 7 3 1 1 0 0 0 | 90 80 75 74 66 60 51 44 36 33 25 20 | 97 96 94 94 90 88 85 79 76 75 69 66 |
| 4 | 78 69 60 43 31 23 13 7 5 2 1 0 | 97 93 90 90 85 80 75 71 64 60 52 46 | 99 98 98 98 96 96 94 92 91 90 87 85 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 5.3, 4.4, 3.7, 3.2 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.55, 0.55, 0.58, 0.7 | 0.52, 0.55, 0.64, 0.82 | 0.58, 0.58, 0.67, 0.95 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Anointed Peacekeeper | 3, x1 | 6, x0.9 | 9, x0.9 |
| Boromir, Warden of the Tower | 3, x1 | 6, x0.9 | 9, x0.9 |
| Haliya, Guided by Light | 3, x1 | 6, x0.9 | 9, x0.9 |
| Jennifer Walters | 2, x1 | 4, x0.67 | 6, x0.67 |
| Sage of the Skies | 2, x1 | 4, x0.9 | 6, x0.9 |
| Solitude | 3, x1 | 6, x1 | 9, x1 |
| Thalia, Heretic Cathar | 3, x1 | 6, x0.9 | 9, x0.9 |
| The Wandering Rescuer | 6, x1 | 12, x1 | 14, x1 |
| Witch Enchanter | 2, x1 | 4, x1 | 6, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.0 | 1.56 | 1.73 |
| keeps Swords to Plowshares up | 1.0, 1.0, 1.0, 1.0 | 0.79, 0.73, 0.79, 0.79 | 0.73, 0.71, 0.68, 0.77 |
| post-board | 1.0, 1.0, 1.0, 1.0 | 1.97, 1.93, 1.9, 1.62 | 1.82, 1.93, 1.86, 1.93 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 0.0, 0.0 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 37, 50, 53, 57, 56 | 53, 52, 56, 59, 58 | 54, 55, 58, 60, 62 | 57, 58, 60, 64, 67 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 22, 29, 13, 11, 14 | 48, 36, 23, 22, 28 | 53, 44, 33, 34, 42 |
| Anointed Peacekeeper | 0, 0, 0, 0, 0 | 4, 26, 28, 17, 15 | 32, 44, 38, 28, 30 | 49, 52, 48, 40, 44 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 37, 30, 32, 32, 25 | 32, 29, 31, 29, 20 | 31, 29, 28, 25, 18 | 31, 27, 25, 22, 17 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 21, 29, 12, 10, 13 | 47, 35, 21, 21, 25 | 52, 42, 31, 32, 38 |
| Thalia, Guardian of Thraben | 0, 0, 0, 0, 0 | 14, 27, 24, 18, 14 | 36, 33, 31, 26, 25 | 42, 39, 38, 34, 35 |
| Containment Priest | 0, 0, 0, 0, 0 | 14, 28, 31, 28, 23 | 36, 34, 36, 35, 32 | 41, 39, 42, 42, 41 |
| Anointed Peacekeeper | 0, 0, 0, 0, 0 | 4, 26, 28, 18, 16 | 32, 43, 38, 28, 29 | 49, 50, 47, 39, 42 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They play around you by keeping a mana up for Swords to Plowshares 25% of the time (`HOLDS_UP` in clock.py).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Swords to Plowshares, 1 Fragment Reality, 1 Essence Reliquary for 3 Containment Priest, 3 Thalia, Guardian of Thraben. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Gemstone Caverns never starts in play.
- Haliya is never warped, Jennifer Walters never transforms and Essence Reliquary isn't used.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Mono-White Stompy": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Mono-White Stompy" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 53 20 14 14 11 7 5 3 2 0 0 0 |
| 1 | second | taps out | no | 5 1 0 0 0 0 0 0 0 0 0 0 | 53 18 11 11 9 4 2 1 0 0 0 0 | 81 69 64 64 52 47 34 20 16 13 9 8 |
| 2 | second | taps out | no | 40 11 8 2 0 0 0 0 0 0 0 0 | 80 61 55 54 45 39 27 14 10 9 5 3 | 96 90 88 88 83 79 73 62 58 55 48 43 |
| 3 | second | taps out | no | 74 52 45 25 11 8 3 1 1 0 0 0 | 96 89 85 85 80 75 66 56 48 44 34 26 | 99 98 98 98 96 96 94 89 87 86 82 79 |
| 4 | second | taps out | no | 93 83 78 60 46 35 19 11 8 4 1 1 | 99 98 96 96 95 93 90 86 80 78 70 63 | 99 99 99 99 98 98 98 97 97 96 95 95 |
| 0 | first | taps out | no | all 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 53 20 14 14 11 7 5 3 2 0 0 0 |
| 1 | first | taps out | no | 4 1 0 0 0 0 0 0 0 0 0 0 | 46 16 9 9 6 3 2 1 0 0 0 0 | 81 65 59 59 45 39 27 15 12 9 6 5 |
| 2 | first | taps out | no | 36 9 6 2 0 0 0 0 0 0 0 0 | 81 60 51 51 40 32 20 10 6 5 3 2 | 95 92 89 88 80 77 69 55 51 49 42 36 |
| 3 | first | taps out | no | 72 46 39 18 6 4 2 0 0 0 0 0 | 95 92 85 85 77 71 60 48 38 36 25 18 | 98 97 96 96 93 92 91 87 85 83 78 74 |
| 4 | first | taps out | no | 88 82 74 52 36 26 12 6 4 2 0 0 | 98 96 93 93 91 89 84 82 73 70 61 53 | 99 98 98 98 97 96 96 94 93 93 91 90 |
| 0 | second | keeps Swords to Plowshares up | no | all 0 | 8 3 0 0 0 0 0 0 0 0 0 0 | 46 18 13 13 10 6 4 3 2 0 0 0 |
| 1 | second | keeps Swords to Plowshares up | no | 4 1 0 0 0 0 0 0 0 0 0 0 | 46 17 10 10 8 4 2 1 0 0 0 0 | 71 60 55 55 45 41 30 18 15 11 8 7 |
| 2 | second | keeps Swords to Plowshares up | no | 36 10 7 2 0 0 0 0 0 0 0 0 | 71 54 48 47 39 33 23 13 9 8 4 2 | 88 81 78 78 72 69 63 53 50 47 41 37 |
| 3 | second | keeps Swords to Plowshares up | no | 65 44 38 22 9 7 3 1 0 0 0 0 | 88 80 75 75 69 64 56 48 40 38 29 22 | 95 92 91 91 88 87 84 79 77 75 71 68 |
| 4 | second | keeps Swords to Plowshares up | no | 83 73 67 51 39 30 17 9 6 3 1 1 | 95 92 89 89 86 83 79 75 69 66 59 53 | 98 96 96 96 94 94 93 90 90 89 87 86 |
| 0 | first | keeps Swords to Plowshares up | no | all 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 46 18 13 13 10 6 4 3 2 0 0 0 |
| 1 | first | keeps Swords to Plowshares up | no | 4 1 0 0 0 0 0 0 0 0 0 0 | 42 15 8 8 6 3 2 1 0 0 0 0 | 70 57 51 51 39 35 24 13 11 8 5 4 |
| 2 | first | keeps Swords to Plowshares up | no | 32 8 5 2 0 0 0 0 0 0 0 0 | 70 52 44 44 34 28 18 9 5 5 2 1 | 86 81 77 77 68 65 58 47 44 42 35 31 |
| 3 | first | keeps Swords to Plowshares up | no | 62 40 33 16 5 4 1 0 0 0 0 0 | 86 81 74 73 65 60 50 41 33 30 21 15 | 92 90 88 88 84 83 80 75 73 71 66 63 |
| 4 | first | keeps Swords to Plowshares up | no | 79 70 63 44 30 22 10 5 3 2 0 0 | 93 90 85 85 81 78 73 70 61 59 50 44 | 96 94 94 94 91 90 89 86 85 84 81 80 |
| 0 | second | taps out | yes | all 0 | 8 3 0 0 0 0 0 0 0 0 0 0 | 56 30 22 22 16 7 5 3 2 0 0 0 |
| 1 | second | taps out | yes | 4 1 0 0 0 0 0 0 0 0 0 0 | 55 25 18 18 13 5 2 1 0 0 0 0 | 84 77 72 72 62 54 39 29 23 19 15 13 |
| 2 | second | taps out | yes | 43 19 12 3 1 0 0 0 0 0 0 0 | 82 68 62 62 52 44 32 24 16 14 8 4 | 98 95 93 93 89 84 78 72 67 64 57 53 |
| 3 | second | taps out | yes | 78 63 51 31 19 11 5 2 1 0 0 0 | 97 92 90 90 86 80 73 68 59 54 42 36 | 99 99 98 98 98 97 96 94 92 91 88 86 |
| 4 | second | taps out | yes | 96 90 83 71 58 42 28 18 10 5 2 1 | 99 99 98 98 97 97 94 92 88 85 79 75 | 99 99 99 99 99 99 99 98 98 98 98 97 |
| 0 | first | taps out | yes | all 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 56 30 22 22 17 8 5 4 2 0 0 0 |
| 1 | first | taps out | yes | 4 1 0 0 0 0 0 0 0 0 0 0 | 49 22 14 14 9 3 2 1 0 0 0 0 | 89 80 72 72 58 47 32 23 17 14 9 8 |
| 2 | first | taps out | yes | 38 15 9 2 0 0 0 0 0 0 0 0 | 86 70 63 63 49 38 25 17 10 8 4 2 | 97 96 94 94 88 85 78 70 64 62 53 48 |
| 3 | first | taps out | yes | 80 62 47 24 12 5 2 1 0 0 0 0 | 97 96 93 93 86 82 71 64 52 47 34 26 | 98 98 98 98 96 96 95 94 93 92 88 85 |
| 4 | first | taps out | yes | 95 92 82 67 52 33 19 11 5 2 1 0 | 98 98 97 97 96 95 92 91 85 82 73 68 | 99 99 99 99 98 98 98 97 97 97 96 95 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 34 5 1 0 0 0 0 0 0 0 0 0 | 72 59 48 48 32 26 15 6 4 2 0 0 |
| nothing | 2 | all 0 | 57 13 8 6 1 0 0 0 0 0 0 0 | 91 85 76 76 59 51 36 20 15 12 8 6 |
| nothing | 3 | all 0 | 72 32 26 19 6 1 0 0 0 0 0 0 | 96 94 88 88 75 70 56 42 35 30 24 20 |
| nothing | 4 | all 0 | 84 58 48 37 17 5 3 1 0 0 0 0 | 98 97 93 93 86 83 75 66 59 54 46 41 |
| Anointed Peacekeeper | 1 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 56 56 32 5 0 0 0 0 | 100 100 100 100 100 100 100 83 83 70 58 46 |
| Jennifer Walters | 1 | all 0 | 100 100 45 45 36 4 0 0 0 0 0 0 | 100 100 100 100 73 73 64 47 42 42 25 23 |
| Sage of the Skies | 1 | all 0 | 100 100 55 55 34 4 1 0 0 0 0 0 | 100 100 100 100 83 83 72 57 46 45 31 25 |
| Boromir, Warden of the Tower | 1 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 55 55 31 5 0 0 0 0 | 100 100 100 100 100 100 100 83 83 70 57 46 |
| Haliya, Guided by Light | 1 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 57 57 33 5 1 0 0 0 | 100 100 100 100 100 100 100 83 83 70 59 47 |
| Thalia, Heretic Cathar | 1 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 55 55 32 5 0 0 0 0 | 100 100 100 100 100 100 100 82 82 69 57 46 |
| Witch Enchanter | 1 | all 0 | 100 100 56 56 35 5 1 0 0 0 0 0 | 100 100 100 100 82 82 71 58 47 47 32 26 |
| Solitude | 1 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 58 58 35 5 0 0 0 0 | 100 100 100 100 100 100 100 84 84 72 59 48 |
| The Wandering Rescuer | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 57 57 | all 100 |
| Anointed Peacekeeper | 2 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 82 82 54 14 9 6 1 0 | 100 100 100 100 100 100 100 95 95 90 85 76 |
| Jennifer Walters | 2 | all 0 | 100 100 76 76 60 11 6 5 2 0 0 0 | 100 100 100 100 91 91 87 79 72 72 53 48 |
| Sage of the Skies | 2 | all 0 | 100 100 83 83 58 12 8 6 1 0 0 0 | 100 100 100 100 95 95 91 85 76 76 58 51 |
| Boromir, Warden of the Tower | 2 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 82 82 54 14 9 7 1 0 | 100 100 100 100 100 100 100 95 95 90 85 75 |
| Haliya, Guided by Light | 2 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 83 83 54 14 9 6 1 0 | 100 100 100 100 100 100 100 95 95 90 85 76 |
| Thalia, Heretic Cathar | 2 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 82 82 53 13 9 6 1 0 | 100 100 100 100 100 100 100 95 95 90 85 75 |
| Witch Enchanter | 2 | all 0 | 100 100 83 83 58 14 9 6 1 0 0 0 | 100 100 100 100 95 95 91 86 76 76 59 52 |
| Solitude | 2 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 83 83 57 14 10 7 2 0 | 100 100 100 100 100 100 100 95 95 91 86 76 |
| The Wandering Rescuer | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 84 84 | all 100 |
| Anointed Peacekeeper | 3 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 91 91 69 32 24 18 5 1 | 100 100 100 100 100 100 100 98 98 95 93 86 |
| Jennifer Walters | 3 | all 0 | 100 100 86 86 73 26 16 16 6 1 0 0 | 100 100 100 100 96 96 93 89 83 83 69 65 |
| Sage of the Skies | 3 | all 0 | 100 100 90 90 70 30 24 17 5 1 0 0 | 100 100 100 100 97 97 96 93 86 86 72 66 |
| Boromir, Warden of the Tower | 3 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 91 91 69 32 25 18 5 1 | 100 100 100 100 100 100 100 98 98 96 93 86 |
| Haliya, Guided by Light | 3 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 90 90 69 32 25 18 5 1 | 100 100 100 100 100 100 100 97 97 96 93 87 |
| Thalia, Heretic Cathar | 3 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 90 90 69 31 24 18 5 1 | 100 100 100 100 100 100 100 97 97 95 92 86 |
| Witch Enchanter | 3 | all 0 | 100 100 91 91 73 33 26 19 6 1 0 0 | 100 100 100 100 97 97 96 93 87 87 75 69 |
| Solitude | 3 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 91 91 72 33 26 19 6 1 | 100 100 100 100 100 100 100 98 98 96 94 87 |
| The Wandering Rescuer | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 91 | all 100 |
| Anointed Peacekeeper | 4 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 95 95 82 56 46 36 17 5 | 100 100 100 100 100 100 100 99 99 98 96 92 |
| Jennifer Walters | 4 | all 0 | 100 100 92 92 83 49 38 35 17 3 2 1 | 100 100 100 100 97 97 96 94 90 90 80 77 |
| Sage of the Skies | 4 | all 0 | 100 100 94 94 83 54 46 34 14 4 2 1 | 100 100 100 100 98 98 97 96 92 92 84 81 |
| Boromir, Warden of the Tower | 4 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 95 95 82 55 46 36 16 5 | 100 100 100 100 100 100 100 99 99 97 96 92 |
| Haliya, Guided by Light | 4 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 95 95 82 56 46 36 16 5 | 100 100 100 100 100 100 100 99 99 98 97 93 |
| Thalia, Heretic Cathar | 4 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 95 95 81 56 46 36 17 5 | 100 100 100 100 100 100 100 99 99 98 97 92 |
| Witch Enchanter | 4 | all 0 | 100 100 95 95 85 58 49 39 18 5 2 1 | 100 100 100 100 99 99 98 97 94 93 86 83 |
| Solitude | 4 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 95 95 83 58 49 38 18 5 | 100 100 100 100 100 100 100 99 99 97 96 92 |
| The Wandering Rescuer | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 |
| Anointed Peacekeeper + Anointed Peacekeeper | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 54 54 | all 100 |
| Anointed Peacekeeper + Jennifer Walters | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 42 42 32 5 | all 100 |
| Anointed Peacekeeper + Sage of the Skies | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 54 54 32 4 | all 100 |
| Anointed Peacekeeper + Boromir, Warden of the Tower | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 55 55 | all 100 |
| Anointed Peacekeeper + Haliya, Guided by Light | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 53 53 | all 100 |
| Anointed Peacekeeper + Thalia, Heretic Cathar | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 53 53 | all 100 |
| Anointed Peacekeeper + Witch Enchanter | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 56 56 32 5 | all 100 |
| Anointed Peacekeeper + Solitude | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 56 56 | all 100 |
| Anointed Peacekeeper + The Wandering Rescuer | 1 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Jennifer Walters + Sage of the Skies | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 44 44 35 4 0 0 | 100 100 100 100 100 100 100 100 100 100 72 72 |
| Jennifer Walters + Boromir, Warden of the Tower | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 43 43 33 5 | all 100 |
| Jennifer Walters + Haliya, Guided by Light | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 43 43 33 5 | all 100 |
| Jennifer Walters + Thalia, Heretic Cathar | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 42 42 32 5 | all 100 |
| Jennifer Walters + Witch Enchanter | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 44 44 35 5 0 0 | 100 100 100 100 100 100 100 100 100 100 72 72 |
| Jennifer Walters + Solitude | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 45 45 35 5 | all 100 |
| Jennifer Walters + The Wandering Rescuer | 1 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Sage of the Skies + Sage of the Skies | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 56 56 34 3 1 0 | 100 100 100 100 100 100 100 100 100 100 82 82 |
| Sage of the Skies + Boromir, Warden of the Tower | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 55 55 31 4 | all 100 |
| Sage of the Skies + Haliya, Guided by Light | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 54 54 32 4 | all 100 |
| Sage of the Skies + Thalia, Heretic Cathar | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 54 54 31 4 | all 100 |
| Sage of the Skies + Witch Enchanter | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 56 56 34 4 1 0 | 100 100 100 100 100 100 100 100 100 100 82 82 |
| Sage of the Skies + Solitude | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 57 57 35 4 | all 100 |
| Sage of the Skies + The Wandering Rescuer | 1 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Boromir, Warden of the Tower + Haliya, Guided by Light | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 54 54 | all 100 |
| Boromir, Warden of the Tower + Thalia, Heretic Cathar | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 54 54 | all 100 |
| Boromir, Warden of the Tower + Witch Enchanter | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 55 55 31 5 | all 100 |
| Boromir, Warden of the Tower + Solitude | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 57 57 | all 100 |
| Boromir, Warden of the Tower + The Wandering Rescuer | 1 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Haliya, Guided by Light + Thalia, Heretic Cathar | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 54 54 | all 100 |
| Haliya, Guided by Light + Witch Enchanter | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 55 55 33 5 | all 100 |
| Haliya, Guided by Light + Solitude | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 56 56 | all 100 |
| Haliya, Guided by Light + The Wandering Rescuer | 1 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Thalia, Heretic Cathar + Witch Enchanter | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 55 55 31 5 | all 100 |
| Thalia, Heretic Cathar + Solitude | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 55 55 | all 100 |
| Thalia, Heretic Cathar + The Wandering Rescuer | 1 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Witch Enchanter + Witch Enchanter | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 56 56 35 5 1 0 | 100 100 100 100 100 100 100 100 100 100 82 82 |
| Witch Enchanter + Solitude | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 58 58 35 5 | all 100 |
| Witch Enchanter + The Wandering Rescuer | 1 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Solitude + Solitude | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 57 57 | all 100 |
| Solitude + The Wandering Rescuer | 1 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Anointed Peacekeeper + Anointed Peacekeeper | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Anointed Peacekeeper + Jennifer Walters | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 74 74 55 11 | all 100 |
| Anointed Peacekeeper + Sage of the Skies | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 81 81 54 13 | all 100 |
| Anointed Peacekeeper + Boromir, Warden of the Tower | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Anointed Peacekeeper + Haliya, Guided by Light | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Anointed Peacekeeper + Thalia, Heretic Cathar | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Anointed Peacekeeper + Witch Enchanter | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 82 82 55 14 | all 100 |
| Anointed Peacekeeper + Solitude | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 83 83 | all 100 |
| Anointed Peacekeeper + The Wandering Rescuer | 2 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Jennifer Walters + Sage of the Skies | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 74 74 59 10 5 5 | 100 100 100 100 100 100 100 100 100 100 91 91 |
| Jennifer Walters + Boromir, Warden of the Tower | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 74 74 56 12 | all 100 |
| Jennifer Walters + Haliya, Guided by Light | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 73 73 57 12 | all 100 |
| Jennifer Walters + Thalia, Heretic Cathar | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 74 74 56 11 | all 100 |
| Jennifer Walters + Witch Enchanter | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 76 76 61 12 5 5 | 100 100 100 100 100 100 100 100 100 100 91 91 |
| Jennifer Walters + Solitude | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 76 76 60 12 | all 100 |
| Jennifer Walters + The Wandering Rescuer | 2 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Sage of the Skies + Sage of the Skies | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 82 82 57 11 8 5 | 100 100 100 100 100 100 100 100 100 100 95 95 |
| Sage of the Skies + Boromir, Warden of the Tower | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 81 81 54 12 | all 100 |
| Sage of the Skies + Haliya, Guided by Light | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 81 81 54 13 | all 100 |
| Sage of the Skies + Thalia, Heretic Cathar | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 81 81 54 13 | all 100 |
| Sage of the Skies + Witch Enchanter | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 82 82 58 13 9 6 | 100 100 100 100 100 100 100 100 100 100 95 95 |
| Sage of the Skies + Solitude | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 83 83 58 13 | all 100 |
| Sage of the Skies + The Wandering Rescuer | 2 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Boromir, Warden of the Tower + Haliya, Guided by Light | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Boromir, Warden of the Tower + Thalia, Heretic Cathar | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Boromir, Warden of the Tower + Witch Enchanter | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 82 82 54 14 | all 100 |
| Boromir, Warden of the Tower + Solitude | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 83 83 | all 100 |
| Boromir, Warden of the Tower + The Wandering Rescuer | 2 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Haliya, Guided by Light + Thalia, Heretic Cathar | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Haliya, Guided by Light + Witch Enchanter | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 81 81 55 14 | all 100 |
| Haliya, Guided by Light + Solitude | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 82 82 | all 100 |
| Haliya, Guided by Light + The Wandering Rescuer | 2 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Thalia, Heretic Cathar + Witch Enchanter | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 81 81 55 14 | all 100 |
| Thalia, Heretic Cathar + Solitude | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 83 83 | all 100 |
| Thalia, Heretic Cathar + The Wandering Rescuer | 2 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Witch Enchanter + Witch Enchanter | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 82 82 58 14 9 6 | 100 100 100 100 100 100 100 100 100 100 94 94 |
| Witch Enchanter + Solitude | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 83 83 58 14 | all 100 |
| Witch Enchanter + The Wandering Rescuer | 2 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Solitude + Solitude | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 84 84 | all 100 |
| Solitude + The Wandering Rescuer | 2 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Anointed Peacekeeper + Anointed Peacekeeper | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Anointed Peacekeeper + Jennifer Walters | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 85 85 71 26 | all 100 |
| Anointed Peacekeeper + Sage of the Skies | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 69 30 | all 100 |
| Anointed Peacekeeper + Boromir, Warden of the Tower | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Anointed Peacekeeper + Haliya, Guided by Light | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 89 89 | all 100 |
| Anointed Peacekeeper + Thalia, Heretic Cathar | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Anointed Peacekeeper + Witch Enchanter | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 70 32 | all 100 |
| Anointed Peacekeeper + Solitude | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Anointed Peacekeeper + The Wandering Rescuer | 3 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Jennifer Walters + Sage of the Skies | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 85 85 73 23 16 15 | 100 100 100 100 100 100 100 100 100 100 95 95 |
| Jennifer Walters + Boromir, Warden of the Tower | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 85 85 71 26 | all 100 |
| Jennifer Walters + Haliya, Guided by Light | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 85 85 71 26 | all 100 |
| Jennifer Walters + Thalia, Heretic Cathar | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 85 85 70 25 | all 100 |
| Jennifer Walters + Witch Enchanter | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 85 85 74 26 17 16 | 100 100 100 100 100 100 100 100 100 100 95 95 |
| Jennifer Walters + Solitude | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 86 86 71 27 | all 100 |
| Jennifer Walters + The Wandering Rescuer | 3 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Sage of the Skies + Sage of the Skies | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 90 90 71 28 24 16 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Sage of the Skies + Boromir, Warden of the Tower | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 68 29 | all 100 |
| Sage of the Skies + Haliya, Guided by Light | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 68 29 | all 100 |
| Sage of the Skies + Thalia, Heretic Cathar | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 69 30 | all 100 |
| Sage of the Skies + Witch Enchanter | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 90 90 72 30 25 17 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Sage of the Skies + Solitude | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 70 31 | all 100 |
| Sage of the Skies + The Wandering Rescuer | 3 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Boromir, Warden of the Tower + Haliya, Guided by Light | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Boromir, Warden of the Tower + Thalia, Heretic Cathar | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Boromir, Warden of the Tower + Witch Enchanter | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 70 32 | all 100 |
| Boromir, Warden of the Tower + Solitude | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 91 | all 100 |
| Boromir, Warden of the Tower + The Wandering Rescuer | 3 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Haliya, Guided by Light + Thalia, Heretic Cathar | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 89 89 | all 100 |
| Haliya, Guided by Light + Witch Enchanter | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 70 33 | all 100 |
| Haliya, Guided by Light + Solitude | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Haliya, Guided by Light + The Wandering Rescuer | 3 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Thalia, Heretic Cathar + Witch Enchanter | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 69 31 | all 100 |
| Thalia, Heretic Cathar + Solitude | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 90 90 | all 100 |
| Thalia, Heretic Cathar + The Wandering Rescuer | 3 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Witch Enchanter + Witch Enchanter | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 90 90 73 32 26 19 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Witch Enchanter + Solitude | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 90 90 72 33 | all 100 |
| Witch Enchanter + The Wandering Rescuer | 3 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Solitude + Solitude | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 91 91 | all 100 |
| Solitude + The Wandering Rescuer | 3 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Anointed Peacekeeper + Anointed Peacekeeper | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Anointed Peacekeeper + Jennifer Walters | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 91 83 49 | all 100 |
| Anointed Peacekeeper + Sage of the Skies | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 80 54 | all 100 |
| Anointed Peacekeeper + Boromir, Warden of the Tower | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Anointed Peacekeeper + Haliya, Guided by Light | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Anointed Peacekeeper + Thalia, Heretic Cathar | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 |
| Anointed Peacekeeper + Witch Enchanter | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 83 57 | all 100 |
| Anointed Peacekeeper + Solitude | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Anointed Peacekeeper + The Wandering Rescuer | 4 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Jennifer Walters + Sage of the Skies | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 91 91 83 46 37 34 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Jennifer Walters + Boromir, Warden of the Tower | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 91 82 48 | all 100 |
| Jennifer Walters + Haliya, Guided by Light | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 91 81 48 | all 100 |
| Jennifer Walters + Thalia, Heretic Cathar | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 91 82 48 | all 100 |
| Jennifer Walters + Witch Enchanter | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 90 90 83 48 38 35 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Jennifer Walters + Solitude | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 91 82 50 | all 100 |
| Jennifer Walters + The Wandering Rescuer | 4 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Sage of the Skies + Sage of the Skies | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 94 94 82 50 44 30 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Sage of the Skies + Boromir, Warden of the Tower | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 81 53 | all 100 |
| Sage of the Skies + Haliya, Guided by Light | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 81 53 | all 100 |
| Sage of the Skies + Thalia, Heretic Cathar | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 81 54 | all 100 |
| Sage of the Skies + Witch Enchanter | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 95 95 83 55 47 35 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Sage of the Skies + Solitude | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 95 95 81 55 | all 100 |
| Sage of the Skies + The Wandering Rescuer | 4 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Boromir, Warden of the Tower + Haliya, Guided by Light | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Boromir, Warden of the Tower + Thalia, Heretic Cathar | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Boromir, Warden of the Tower + Witch Enchanter | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 82 57 | all 100 |
| Boromir, Warden of the Tower + Solitude | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Boromir, Warden of the Tower + The Wandering Rescuer | 4 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Haliya, Guided by Light + Thalia, Heretic Cathar | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Haliya, Guided by Light + Witch Enchanter | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 95 95 82 57 | all 100 |
| Haliya, Guided by Light + Solitude | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 |
| Haliya, Guided by Light + The Wandering Rescuer | 4 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Thalia, Heretic Cathar + Witch Enchanter | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 82 56 | all 100 |
| Thalia, Heretic Cathar + Solitude | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Thalia, Heretic Cathar + The Wandering Rescuer | 4 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
| Witch Enchanter + Witch Enchanter | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 94 94 84 57 49 39 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Witch Enchanter + Solitude | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 94 83 58 | all 100 |
| Witch Enchanter + The Wandering Rescuer | 4 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Solitude + Solitude | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 94 | all 100 |
| Solitude + The Wandering Rescuer | 4 | 100 100 100 100 100 100 100 0 0 0 0 0 | all 100 | all 100 |
