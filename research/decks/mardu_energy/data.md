# Mardu Energy: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 10.5 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/mardu_energy/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Mardu Energy - Korae (https://moxfield.com/decks/fl8yBkIyv0inRz487qpELQ), from Metaconfluence's tier list: 4 Ajani, Nacatl Pariah, 4 Amped Raptor, 4 Guide of Souls, 4 Juggernaut Peddler, 4 Ocelot Pride, 4 Orcish Bowmasters, 2 Ragavan, Nimble Pilferer, 2 Galvanic Discharge, 4 Swords to Plowshares, 3 Goblin Bombardment, 2 Static Prison, 4 Arid Mesa, 1 Blood Crypt, 3 Bloodstained Mire, 1 Elegant Parlor, 2 Godless Shrine, 4 Marsh Flats, 1 Plains, 2 Sacred Foundry, 4 Strip Mine, 1 Swamp.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 92 86 79 64 50 39 30 23 18 14 9 |
| 1 | normal | 32 7 4 3 2 2 1 1 1 1 0 0 | 97 90 83 75 61 48 38 30 24 19 16 12 | 99 99 98 98 96 95 92 89 86 82 79 75 |
| 2 | normal | 96 88 78 68 49 39 31 24 19 15 10 8 | 100 99 98 98 96 95 92 88 86 81 78 73 | 100 100 100 100 99 99 99 98 98 97 96 95 |
| 3 | normal | 99 98 96 92 87 80 73 66 59 52 45 39 | 100 100 99 99 98 98 97 96 95 94 92 90 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| 4 | normal | 99 98 96 94 90 84 78 71 63 56 49 42 | 100 100 100 99 99 98 98 97 96 94 93 91 | 100 100 100 100 100 100 100 99 99 99 98 98 |
| 0 | keeps Swords to Plowshares up | 0 0 0 0 0 0 0 0 0 0 0 0 | 21 1 0 0 0 0 0 0 0 0 0 0 | 68 58 51 47 39 31 24 19 15 12 10 6 |
| 1 | keeps Swords to Plowshares up | 21 4 2 2 1 1 1 0 0 0 0 0 | 67 58 52 47 38 30 24 19 15 12 10 7 | 91 86 83 79 74 69 65 61 58 54 52 49 |
| 2 | keeps Swords to Plowshares up | 68 57 50 43 31 25 19 15 12 9 6 4 | 92 88 85 81 76 71 66 62 59 55 52 48 | 96 95 95 93 92 90 88 86 85 82 80 78 |
| 3 | keeps Swords to Plowshares up | 94 90 84 78 70 63 56 50 44 38 33 28 | 98 98 97 96 94 93 91 88 86 83 81 78 | 99 99 99 98 98 98 97 96 96 95 94 94 |
| 4 | keeps Swords to Plowshares up | 98 96 93 90 84 78 71 64 57 50 44 38 | 100 99 99 98 98 97 96 95 93 92 90 88 | 100 100 100 99 99 99 99 99 98 98 98 97 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 28 1 0 0 0 0 0 0 0 0 0 0 | 95 87 79 70 55 41 30 24 18 14 11 8 |
| 1 | post-board | 24 5 4 3 2 1 1 1 1 0 0 0 | 92 81 71 61 47 36 28 23 18 15 13 9 | 98 98 97 95 93 90 86 81 77 73 69 64 |
| 2 | post-board | 92 81 68 57 40 32 25 19 15 12 8 6 | 99 99 98 97 95 92 88 84 79 74 71 65 | 100 100 100 99 99 99 98 98 97 96 95 94 |
| 3 | post-board | 99 97 94 89 83 76 69 62 55 49 42 36 | 100 100 99 99 98 98 97 96 94 92 90 88 | 100 100 100 100 100 100 99 99 99 98 98 98 |
| 4 | post-board | 99 98 96 93 89 83 77 70 62 55 48 42 | 100 100 100 99 99 98 97 96 95 94 92 91 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 92 86 79 64 50 39 30 23 18 14 9 |
| 1 | their best creature is gone | 4 3 2 2 1 1 0 0 0 0 0 0 | 86 65 50 34 16 12 7 5 4 4 3 2 | 98 96 95 91 87 82 75 66 59 51 46 39 |
| 2 | their best creature is gone | 75 61 43 31 22 16 10 8 5 4 3 3 | 97 95 92 88 83 79 74 68 62 56 50 44 | 99 99 98 97 96 95 94 92 90 88 86 84 |
| 3 | their best creature is gone | 95 90 83 74 66 56 47 38 32 26 22 19 | 99 98 97 96 95 93 91 88 85 81 78 74 | 100 99 99 99 98 98 97 97 96 95 94 93 |
| 4 | their best creature is gone | 96 93 87 80 72 64 55 46 40 34 28 24 | 99 98 97 97 95 94 91 89 86 83 80 77 | 100 99 99 99 98 98 98 97 96 95 94 93 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 92 86 79 64 50 39 30 23 18 14 9 |
| 1 | their best two are gone | 2 2 1 1 0 0 0 0 0 0 0 0 | 85 63 48 32 13 10 5 4 2 2 2 1 | 98 96 94 91 86 81 74 64 57 49 44 37 |
| 2 | their best two are gone | 41 27 17 10 8 5 4 3 3 2 2 1 | 92 84 78 67 57 50 42 36 31 26 23 20 | 98 96 95 93 91 88 84 80 76 72 67 62 |
| 3 | their best two are gone | 84 74 64 52 44 34 28 22 18 14 12 9 | 97 94 92 89 85 82 77 73 69 64 60 56 | 99 98 97 96 95 94 92 91 89 87 85 83 |
| 4 | their best two are gone | 87 80 71 62 52 43 35 29 24 19 15 13 | 97 94 92 90 86 83 80 75 72 67 63 60 | 99 98 97 96 95 94 93 91 89 87 85 83 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 29 1 0 0 0 0 0 0 0 0 0 0 | 90 84 77 71 58 45 35 27 21 16 13 9 |
| 1 | 22 5 3 2 2 1 1 1 1 0 0 0 | 86 75 66 57 43 34 26 21 16 13 11 8 | 97 95 94 91 88 85 81 76 71 66 63 58 |
| 2 | 82 72 60 50 37 29 22 17 13 10 7 5 | 97 95 93 90 86 83 79 75 71 66 62 57 | 99 98 98 97 96 95 94 93 92 90 88 87 |
| 3 | 96 93 88 82 75 68 61 53 47 41 35 30 | 99 99 98 97 96 95 93 91 89 87 84 81 | 100 99 99 99 99 98 98 97 97 96 96 95 |
| 4 | 98 95 92 88 82 76 69 61 54 47 41 35 | 99 99 98 98 97 96 95 93 92 90 87 85 | 100 100 100 99 99 99 99 98 98 97 96 96 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 5.7, 4.6, 3.3, 2.6 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.58, 0.64, 0.5, 0.37 | 0.61, 0.5, 0.45, 0.39 | 0.5, 0.55, 0.41, 0.41 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Ajani, Nacatl Pariah | 3.5, x3.32 | 5.5, x2.23 | 9.5, x1.35 |
| Amped Raptor | 2, x1.49 | 4, x1.22 | 7, x1 |
| Goblin Bombardment | 2.5, x4.95 | 3.5, x0.9 | 2.5, x0.74 |
| Guide of Souls | 1.5, x2.46 | 1.5, x4.48 | 1.5, x4.06 |
| Juggernaut Peddler | 2, x1.35 | 4, x1.22 | 7, x1 |
| Ocelot Pride | 1.5, x2.23 | 3, x4.95 | 8.5, x1.82 |
| Orcish Bowmasters | 2, x1.65 | 3.5, x1.82 | 8, x1 |
| Ragavan, Nimble Pilferer | 2, x1.65 | 4.5, x1.22 | 7, x0.9 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.58 | 1.8 | 1.87 |
| keeps Swords to Plowshares up | 0.98, 1.0, 0.98, 0.98 | 0.67, 0.8, 0.89, 0.92 | 0.49, 0.68, 0.85, 0.94 |
| post-board | 0.98, 1.0, 1.0, 0.98 | 0.92, 0.94, 0.98, 0.98 | 0.94, 0.98, 1.0, 1.0 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 5.0, 0.5 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Kill | 0, 16, 22, 25, 30 | 17, 22, 25, 28, 33 | 23, 25, 29, 31, 36 | 26, 28, 32, 34, 39 |
| Exile | 0, 37, 43, 47, 53 | 39, 43, 48, 51, 57 | 44, 47, 52, 55, 60 | 49, 52, 56, 59, 64 |
| Orcish Bowmasters | 0, 0, 36, 28, 8 | 0, 28, 17, 5, 1 | 32, 15, 4, 1, 0 | 16, 5, 1, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 43, 42, 41, 40, 46 | 48, 46, 46, 44, 50 | 52, 51, 50, 49, 54 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 44, 32, 7, 8, 8 | 48, 36, 14, 15, 16 | 52, 41, 20, 21, 24 |
| Ragavan | 0, 0, 0, 0, 0 | 12, 15, 17, 9, 6 | 26, 21, 21, 14, 12 | 31, 25, 26, 18, 16 |
| Discard | 0, 0, 0, 0, 0 | 0, 37, 37, 24, 10 | 41, 47, 45, 31, 18 | 50, 55, 51, 38, 25 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 0, 37, 44, 46, 52 | 38, 43, 48, 51, 56 | 44, 47, 52, 55, 59 | 48, 52, 56, 58, 63 |
| Orcish Bowmasters | 0, 0, 40, 31, 8 | 0, 30, 20, 6, 1 | 35, 18, 6, 1, 0 | 20, 7, 2, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 40, 40, 40, 45 | 47, 45, 44, 44, 49 | 51, 49, 49, 49, 53 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 31, 7, 8, 9 | 47, 36, 14, 15, 16 | 51, 40, 20, 22, 24 |
| Ragavan | 0, 0, 0, 0, 0 | 11, 16, 17, 10, 7 | 25, 22, 21, 15, 12 | 30, 26, 26, 19, 16 |
| Discard | 0, 0, 0, 0, 0 | 35, 50, 52, 36, 20 | 69, 64, 62, 47, 34 | 78, 72, 70, 57, 44 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They play around you by keeping a mana up for Swords to Plowshares 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 2 Galvanic Discharge, 2 Static Prison for 4 Thoughtseize. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Amped Raptor's free spell isn't counted when they go all in, so those turns are a little low.
- Ajani only flips when they have Goblin Bombardment or a second Ajani, and Ocelot Pride never gets the city's blessing.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Mardu Energy": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Mardu Energy" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 92 86 79 64 50 39 30 23 18 14 9 |
| 1 | second | taps out | no | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 92 86 78 64 50 39 30 23 18 15 9 | 100 99 99 99 98 96 95 92 89 85 82 79 |
| 2 | second | taps out | no | 97 89 79 68 48 37 27 20 15 11 6 3 | 100 99 99 98 97 96 93 90 87 83 80 75 | 100 100 100 100 99 99 99 98 98 98 97 96 |
| 3 | second | taps out | no | 99 98 96 94 89 84 77 70 63 57 50 43 | 100 100 99 99 99 98 98 97 96 95 94 92 | 100 100 100 100 100 100 99 99 99 99 99 98 |
| 4 | second | taps out | no | 99 99 97 96 93 89 85 79 73 66 59 52 | 100 100 100 99 99 99 98 98 97 96 95 94 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| 0 | first | taps out | no | all 0 | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 93 86 79 64 50 39 30 23 18 14 9 |
| 1 | first | taps out | no | 24 1 0 0 0 0 0 0 0 0 0 0 | 96 88 79 69 53 39 29 22 16 12 9 6 | 99 99 98 97 96 93 90 86 82 77 73 68 |
| 2 | first | taps out | no | 94 83 70 57 36 26 19 13 9 7 3 2 | 99 98 97 96 94 92 89 83 79 74 69 63 | 100 99 99 99 99 98 98 97 96 95 94 93 |
| 3 | first | taps out | no | 98 96 94 89 82 74 66 58 50 43 37 31 | 100 99 99 98 98 97 96 95 94 92 90 87 | 100 100 100 100 99 99 99 99 98 98 97 97 |
| 4 | first | taps out | no | 99 98 96 93 90 84 78 71 64 57 50 43 | 100 100 99 99 98 98 97 96 95 94 93 91 | 100 100 100 100 100 99 99 99 99 99 98 98 |
| 0 | second | keeps Swords to Plowshares up | no | all 0 | 21 1 0 0 0 0 0 0 0 0 0 0 | 68 58 51 47 39 31 24 19 15 12 10 6 |
| 1 | second | keeps Swords to Plowshares up | no | 21 1 0 0 0 0 0 0 0 0 0 0 | 67 58 51 47 39 31 24 19 15 12 10 6 | 93 89 86 81 76 71 66 63 60 56 53 50 |
| 2 | second | keeps Swords to Plowshares up | no | 67 55 47 41 30 23 18 13 10 7 4 2 | 93 89 86 82 76 72 66 62 59 54 52 48 | 97 96 96 94 93 92 90 88 86 84 82 80 |
| 3 | second | keeps Swords to Plowshares up | no | 92 88 83 77 68 63 56 50 44 39 34 29 | 97 96 95 94 93 91 89 87 85 82 80 77 | 99 98 98 98 97 97 96 95 95 94 93 93 |
| 4 | second | keeps Swords to Plowshares up | no | 95 93 91 88 83 78 72 66 60 53 48 42 | 98 98 97 96 95 95 93 93 91 90 88 86 | 99 99 99 99 98 98 98 97 97 96 96 95 |
| 0 | first | keeps Swords to Plowshares up | no | all 0 | 21 1 0 0 0 0 0 0 0 0 0 0 | 68 58 52 47 39 31 24 19 15 12 10 6 |
| 1 | first | keeps Swords to Plowshares up | no | 17 1 0 0 0 0 0 0 0 0 0 0 | 68 58 52 46 36 27 20 15 12 9 7 4 | 91 86 83 78 73 69 64 60 57 53 50 47 |
| 2 | first | keeps Swords to Plowshares up | no | 66 55 46 38 25 18 13 9 7 5 2 1 | 90 86 82 78 73 68 63 59 55 51 48 43 | 95 94 93 92 90 88 86 84 82 79 77 75 |
| 3 | first | keeps Swords to Plowshares up | no | 89 84 78 71 62 56 49 43 37 32 27 22 | 95 94 93 91 89 87 84 82 80 76 74 70 | 97 97 96 96 95 94 93 93 92 91 90 89 |
| 4 | first | keeps Swords to Plowshares up | no | 92 90 86 82 77 71 64 57 51 45 39 33 | 97 96 95 94 93 92 90 89 87 85 83 80 | 98 98 98 97 97 96 95 95 95 94 93 92 |
| 0 | second | taps out | yes | all 0 | 28 1 0 0 0 0 0 0 0 0 0 0 | 95 87 79 70 55 41 30 24 18 14 11 8 |
| 1 | second | taps out | yes | 23 1 0 0 0 0 0 0 0 0 0 0 | 94 83 73 63 48 37 27 21 17 13 11 7 | 99 99 98 97 95 92 89 85 81 76 72 68 |
| 2 | second | taps out | yes | 91 79 66 54 36 27 20 14 10 8 4 2 | 99 98 98 96 94 92 88 83 79 74 70 65 | 100 100 99 99 99 99 98 98 97 96 95 94 |
| 3 | second | taps out | yes | 98 97 94 90 84 77 71 64 57 51 44 38 | 100 99 99 99 98 98 97 96 95 93 92 89 | 100 100 100 100 100 99 99 99 99 99 98 98 |
| 4 | second | taps out | yes | 99 98 97 95 92 88 83 77 71 65 58 52 | 100 100 99 99 99 99 98 98 97 96 95 94 | 100 100 100 100 100 100 99 99 99 99 99 99 |
| 0 | first | taps out | yes | all 0 | 29 1 0 0 0 0 0 0 0 0 0 0 | 95 87 79 70 55 42 31 24 18 14 12 8 |
| 1 | first | taps out | yes | 18 1 0 0 0 0 0 0 0 0 0 0 | 91 78 68 56 41 30 22 17 13 10 8 5 | 99 98 97 94 92 88 83 78 73 68 63 58 |
| 2 | first | taps out | yes | 87 74 59 47 29 21 15 11 7 5 3 2 | 98 97 96 94 91 87 82 76 71 65 61 55 | 99 99 99 98 98 97 97 96 95 94 92 90 |
| 3 | first | taps out | yes | 97 94 90 84 75 67 60 52 45 39 33 27 | 99 99 98 98 97 96 94 93 91 88 86 83 | 100 100 100 99 99 99 99 98 98 97 97 96 |
| 4 | first | taps out | yes | 98 97 94 92 87 81 75 68 61 54 48 42 | 100 99 99 99 98 98 96 96 95 93 92 90 | 100 100 100 100 99 99 99 99 99 98 98 98 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 68 42 30 15 5 3 1 1 0 0 0 0 | 93 89 85 78 70 60 51 42 35 28 23 18 |
| nothing | 2 | 1 1 0 0 0 0 0 0 0 0 0 0 | 86 68 55 39 22 16 9 6 4 2 1 1 | 97 95 92 89 84 80 73 66 60 52 47 40 |
| nothing | 3 | 15 2 0 0 0 0 0 0 0 0 0 0 | 89 79 70 56 42 33 23 18 12 10 7 5 | 98 96 94 90 88 84 80 75 70 64 59 52 |
| nothing | 4 | 21 8 3 0 0 0 0 0 0 0 0 0 | 91 82 76 65 53 44 33 26 20 16 13 10 | 98 96 95 92 89 86 83 79 74 70 65 60 |
| Guide of Souls | 1 | 45 12 8 3 2 1 0 0 0 0 0 0 | 96 93 84 78 69 51 42 32 25 19 14 10 | 100 98 97 95 95 92 91 88 84 80 78 75 |
| Ocelot Pride | 1 | 59 35 14 9 3 3 0 0 0 0 0 0 | 100 99 97 92 84 75 61 51 38 30 23 18 | 100 100 100 100 99 99 99 98 97 95 92 89 |
| Ajani, Nacatl Pariah | 1 | 100 58 42 27 5 3 0 0 0 0 0 0 | 100 100 100 100 96 84 72 57 52 42 35 25 | 100 100 100 100 100 100 100 98 97 95 93 90 |
| Amped Raptor | 1 | 53 20 5 3 1 0 0 0 0 0 0 0 | 100 100 96 83 74 50 38 26 18 12 6 5 | 100 100 100 100 98 97 94 91 87 81 73 64 |
| Juggernaut Peddler | 1 | 53 20 5 2 1 0 0 0 0 0 0 0 | 100 100 95 83 74 49 38 25 18 13 7 5 | 100 100 100 100 98 96 94 90 86 80 73 64 |
| Ragavan, Nimble Pilferer | 1 | 52 17 6 4 2 1 0 0 0 0 0 0 | 100 100 96 88 81 62 50 40 31 23 17 15 | 100 100 100 100 98 97 95 93 90 86 81 75 |
| Orcish Bowmasters | 1 | 51 45 6 1 1 0 0 0 0 0 0 0 | 100 100 95 86 75 57 43 27 21 14 10 8 | 100 100 100 100 98 97 95 91 88 82 76 67 |
| Goblin Bombardment | 1 | 54 0 0 0 0 0 0 0 0 0 0 0 | 89 78 71 64 51 46 39 34 21 19 12 7 | 97 94 93 90 86 82 77 73 67 64 59 55 |
| Guide of Souls | 2 | 79 40 23 9 4 2 1 0 0 0 0 0 | 98 97 94 92 88 82 74 67 60 51 43 33 | 100 99 99 98 98 96 96 94 93 92 91 89 |
| Ocelot Pride | 2 | 70 47 25 13 5 3 1 0 0 0 0 0 | 100 100 99 96 92 87 77 69 58 50 41 34 | 100 100 100 100 100 100 100 99 98 97 96 94 |
| Ajani, Nacatl Pariah | 2 | 100 72 55 38 17 13 3 2 0 0 0 0 | 100 100 100 100 98 94 85 74 68 59 54 45 | 100 100 100 100 100 100 100 100 99 98 97 95 |
| Amped Raptor | 2 | 67 38 9 4 1 0 0 0 0 0 0 0 | 100 100 98 93 87 72 59 48 37 29 21 17 | 100 100 100 100 99 98 97 96 93 90 85 80 |
| Juggernaut Peddler | 2 | 67 38 9 4 1 0 0 0 0 0 0 0 | 100 100 98 93 88 73 59 47 38 30 22 17 | 100 100 100 100 99 98 97 96 93 90 86 81 |
| Ragavan, Nimble Pilferer | 2 | 63 36 16 10 5 2 1 0 0 0 0 0 | 100 100 98 92 87 75 65 55 45 38 31 27 | 100 100 100 100 99 97 96 94 92 89 85 81 |
| Orcish Bowmasters | 2 | 65 61 16 3 1 0 0 0 0 0 0 0 | 100 100 98 94 88 75 64 49 41 32 25 20 | 100 100 100 100 99 99 97 96 94 91 87 82 |
| Goblin Bombardment | 2 | 64 28 12 1 0 0 0 0 0 0 0 0 | 94 88 84 78 70 64 56 50 39 35 28 21 | 98 97 96 94 91 90 86 84 80 77 74 70 |
| Guide of Souls | 3 | 89 61 45 24 14 8 3 1 0 0 0 0 | 99 98 96 94 91 89 85 81 76 69 62 54 | 100 100 99 98 98 97 97 96 94 94 93 92 |
| Ocelot Pride | 3 | 77 57 38 24 15 9 7 3 3 2 1 1 | 100 100 99 97 95 92 85 79 70 63 55 47 | 100 100 100 100 100 100 100 99 99 98 97 96 |
| Ajani, Nacatl Pariah | 3 | 100 78 65 50 34 29 14 11 6 2 1 0 | 100 100 100 100 99 96 91 84 78 69 64 57 | 100 100 100 100 100 100 100 99 99 99 98 96 |
| Amped Raptor | 3 | 73 55 28 18 9 2 1 0 0 0 0 0 | 100 100 98 94 90 81 73 62 52 45 37 31 | 100 100 100 100 99 99 98 96 94 92 89 85 |
| Juggernaut Peddler | 3 | 72 55 27 17 8 2 1 0 0 0 0 0 | 100 100 98 95 91 82 73 63 52 44 36 32 | 100 100 100 100 99 98 97 96 94 92 89 86 |
| Ragavan, Nimble Pilferer | 3 | 68 48 28 19 11 4 3 1 1 0 0 0 | 100 100 98 94 90 82 74 65 56 48 41 37 | 100 100 100 100 99 98 97 96 94 92 88 85 |
| Orcish Bowmasters | 3 | 70 67 32 20 12 7 5 1 0 0 0 0 | 100 100 98 96 91 84 76 64 56 45 38 32 | 100 100 100 100 99 99 98 97 95 93 90 87 |
| Goblin Bombardment | 3 | 69 54 35 16 11 7 0 0 0 0 0 0 | 95 90 88 83 77 72 65 59 52 47 42 36 | 99 98 97 95 93 92 89 88 85 82 80 76 |
| Guide of Souls | 4 | 91 67 53 33 20 13 6 4 1 1 0 0 | 99 98 96 95 92 90 87 84 80 74 68 61 | 100 100 99 99 99 98 97 96 95 94 94 93 |
| Ocelot Pride | 4 | 80 62 45 30 20 14 11 6 5 3 2 1 | 100 100 99 98 96 93 88 84 76 69 62 55 | 100 100 100 100 100 100 100 99 99 98 97 96 |
| Ajani, Nacatl Pariah | 4 | 100 81 69 55 41 35 22 19 12 6 3 1 | 100 100 100 100 99 96 93 87 82 74 70 63 | 100 100 100 100 100 100 100 99 99 98 98 96 |
| Amped Raptor | 4 | 77 62 38 26 16 6 4 1 1 0 0 0 | 100 100 99 95 92 86 79 70 61 53 46 41 | 100 100 100 100 99 99 98 97 95 93 91 88 |
| Juggernaut Peddler | 4 | 77 62 37 25 16 5 4 1 1 0 0 0 | 100 100 99 96 92 85 79 70 61 53 46 41 | 100 100 100 100 100 99 98 97 95 94 90 88 |
| Ragavan, Nimble Pilferer | 4 | 71 53 34 24 17 8 7 3 2 1 0 0 | 100 100 98 94 91 83 76 68 60 53 47 42 | 100 100 100 100 99 98 97 96 94 92 89 86 |
| Orcish Bowmasters | 4 | 73 70 41 31 18 13 9 3 2 1 1 0 | 100 100 99 96 92 86 80 71 63 53 47 40 | 100 100 100 100 99 99 98 97 96 94 91 88 |
| Goblin Bombardment | 4 | 75 61 46 26 21 11 5 4 1 0 0 0 | 96 92 90 85 80 76 69 64 58 53 48 42 | 99 98 98 96 94 93 91 89 86 84 82 79 |
| Guide of Souls + Guide of Souls | 1 | 81 81 44 25 14 8 4 2 1 0 0 0 | 100 100 97 96 92 89 83 81 75 69 65 54 | 100 100 100 100 98 98 97 96 95 94 93 92 |
| Guide of Souls + Ocelot Pride | 1 | 92 78 54 36 19 13 5 4 1 1 0 0 | 100 100 100 99 99 97 95 91 85 77 67 61 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Guide of Souls + Ajani, Nacatl Pariah | 1 | 100 100 74 64 38 34 25 10 7 2 1 0 | 100 100 100 100 100 100 97 95 88 83 74 65 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Guide of Souls + Amped Raptor | 1 | 100 69 58 17 13 5 3 1 1 0 0 0 | 100 100 100 100 96 94 85 79 72 57 48 37 | 100 100 100 100 100 100 100 98 98 96 95 93 |
| Guide of Souls + Juggernaut Peddler | 1 | 100 71 60 17 13 4 3 1 1 0 0 0 | 100 100 100 100 96 95 86 80 73 57 48 37 | 100 100 100 100 100 100 100 98 98 96 95 94 |
| Guide of Souls + Ragavan, Nimble Pilferer | 1 | 100 75 67 30 18 9 6 3 1 1 0 0 | 100 100 100 100 98 96 90 85 80 68 61 54 | 100 100 100 100 100 100 100 99 99 97 96 95 |
| Guide of Souls + Orcish Bowmasters | 1 | 100 69 66 32 12 6 3 1 1 0 0 0 | 100 100 100 100 97 95 87 81 70 60 49 38 | 100 100 100 100 100 100 100 99 98 97 96 93 |
| Guide of Souls + Goblin Bombardment | 1 | 93 73 72 39 14 7 4 2 1 0 0 0 | 100 97 95 93 89 81 77 73 69 61 56 50 | 100 100 98 98 98 96 95 93 92 90 89 88 |
| Ocelot Pride + Ocelot Pride | 1 | 97 86 66 46 28 19 11 10 5 5 1 1 | 100 100 100 100 100 99 98 96 91 85 78 68 | all 100 |
| Ocelot Pride + Ajani, Nacatl Pariah | 1 | 100 100 90 70 50 36 27 20 18 16 9 9 | 100 100 100 100 100 100 100 99 98 92 87 78 | all 100 |
| Ocelot Pride + Amped Raptor | 1 | 100 88 67 42 26 12 10 4 3 0 0 0 | 100 100 100 100 100 99 97 93 85 77 67 57 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ocelot Pride + Juggernaut Peddler | 1 | 100 88 66 40 25 12 9 3 3 0 0 0 | 100 100 100 100 100 99 97 93 86 77 65 56 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ocelot Pride + Ragavan, Nimble Pilferer | 1 | 100 88 65 41 26 16 12 7 4 2 1 1 | 100 100 100 100 100 99 98 95 89 83 75 66 | all 100 |
| Ocelot Pride + Orcish Bowmasters | 1 | 100 88 69 49 28 20 9 8 3 3 0 0 | 100 100 100 100 100 99 97 93 87 78 69 59 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ocelot Pride + Goblin Bombardment | 1 | 98 89 86 65 55 36 34 14 13 10 3 3 | 100 100 100 99 99 98 94 91 88 82 76 71 | 100 100 100 100 100 100 100 100 99 99 99 98 |
| Ajani, Nacatl Pariah + Amped Raptor | 1 | 100 100 100 71 60 46 30 25 6 5 1 1 | 100 100 100 100 100 100 100 100 96 89 81 70 | all 100 |
| Ajani, Nacatl Pariah + Juggernaut Peddler | 1 | 100 100 100 62 47 31 27 21 5 4 1 1 | 100 100 100 100 100 100 100 100 96 85 75 62 | all 100 |
| Ajani, Nacatl Pariah + Ragavan, Nimble Pilferer | 1 | 100 100 100 72 58 50 37 30 14 12 4 4 | 100 100 100 100 100 100 100 100 97 93 87 77 | all 100 |
| Ajani, Nacatl Pariah + Orcish Bowmasters | 1 | 100 100 100 61 57 32 28 24 21 20 5 3 | 100 100 100 100 100 100 100 100 96 86 75 68 | all 100 |
| Ajani, Nacatl Pariah + Goblin Bombardment | 1 | 100 100 100 100 93 93 49 47 28 6 4 0 | 100 100 100 100 100 100 100 100 100 97 97 94 | all 100 |
| Amped Raptor + Amped Raptor | 1 | 100 100 57 42 10 8 2 1 0 0 0 0 | 100 100 100 100 100 100 96 86 76 56 45 32 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Amped Raptor + Juggernaut Peddler | 1 | 100 100 57 41 9 7 1 1 0 0 0 0 | 100 100 100 100 100 100 96 86 76 57 46 33 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Amped Raptor + Ragavan, Nimble Pilferer | 1 | 100 100 56 36 15 7 4 2 2 0 0 0 | 100 100 100 100 100 100 97 91 82 65 54 45 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Amped Raptor + Orcish Bowmasters | 1 | 100 100 56 50 26 7 3 1 0 0 0 0 | 100 100 100 100 100 100 96 87 78 62 51 38 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Amped Raptor + Goblin Bombardment | 1 | 100 92 63 59 31 5 3 1 0 0 0 0 | 100 100 100 96 95 90 81 73 66 55 49 43 | 100 100 100 100 100 99 97 97 95 94 91 87 |
| Juggernaut Peddler + Juggernaut Peddler | 1 | 100 100 56 40 8 6 1 1 0 0 0 0 | 100 100 100 100 100 100 96 86 78 57 46 32 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Juggernaut Peddler + Ragavan, Nimble Pilferer | 1 | 100 100 57 37 16 8 4 2 1 0 0 0 | 100 100 100 100 100 100 97 91 84 68 56 46 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Juggernaut Peddler + Orcish Bowmasters | 1 | 100 100 55 50 25 6 2 1 0 0 0 0 | 100 100 100 100 100 100 96 88 79 62 51 36 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Juggernaut Peddler + Goblin Bombardment | 1 | 100 93 62 58 30 4 2 1 0 0 0 0 | 100 100 100 97 95 90 81 75 68 56 50 43 | 100 100 100 100 100 98 98 97 95 94 91 88 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 1 | 100 100 55 50 29 13 5 3 2 1 1 0 | 100 100 100 100 100 100 97 92 85 72 61 49 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Ragavan, Nimble Pilferer + Goblin Bombardment | 1 | 100 93 66 58 42 14 12 3 3 2 1 0 | 100 100 100 97 95 91 85 80 73 65 57 52 | 100 100 100 100 100 98 98 97 96 95 92 89 |
| Orcish Bowmasters + Orcish Bowmasters | 1 | 100 100 54 44 25 5 1 1 0 0 0 0 | 100 100 100 100 100 100 96 87 77 59 48 32 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Orcish Bowmasters + Goblin Bombardment | 1 | 100 100 93 59 52 31 27 3 0 0 0 0 | 100 100 100 100 97 95 89 79 72 64 53 48 | 100 100 100 100 100 100 98 97 97 94 93 90 |
| Goblin Bombardment + Goblin Bombardment | 1 | 55 0 0 0 0 0 0 0 0 0 0 0 | 90 79 72 65 52 46 40 35 22 19 12 7 | 97 95 94 91 88 84 79 75 69 64 60 55 |
| Guide of Souls + Guide of Souls | 2 | 94 94 72 60 37 20 12 6 3 2 1 0 | 100 100 99 98 96 96 94 92 89 87 83 78 | 100 100 100 100 99 99 99 98 98 97 97 96 |
| Guide of Souls + Ocelot Pride | 2 | 97 91 76 57 37 23 12 8 4 2 1 0 | 100 100 100 100 100 99 98 96 94 90 86 82 | all 100 |
| Guide of Souls + Ajani, Nacatl Pariah | 2 | 100 100 89 83 63 50 39 23 18 8 6 2 | 100 100 100 100 100 100 99 98 95 94 90 86 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Guide of Souls + Amped Raptor | 2 | 100 88 83 48 29 15 7 4 2 1 0 0 | 100 100 100 100 98 98 94 92 89 83 76 69 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Guide of Souls + Juggernaut Peddler | 2 | 100 88 85 48 30 14 7 4 2 1 0 0 | 100 100 100 100 98 97 94 92 89 82 76 70 | 100 100 100 100 100 100 100 99 99 98 97 96 |
| Guide of Souls + Ragavan, Nimble Pilferer | 2 | 100 88 85 54 34 24 14 11 6 4 2 1 | 100 100 100 100 98 97 94 92 89 85 80 75 | 100 100 100 100 100 100 100 99 99 98 97 96 |
| Guide of Souls + Orcish Bowmasters | 2 | 100 88 87 52 38 14 9 3 2 1 0 0 | 100 100 100 100 99 98 94 92 88 84 76 70 | 100 100 100 100 100 100 100 99 99 99 98 97 |
| Guide of Souls + Goblin Bombardment | 2 | 96 88 86 69 50 41 20 18 5 5 1 1 | 100 98 98 97 94 92 90 88 85 81 77 72 | 100 100 99 99 99 98 98 97 96 95 94 94 |
| Ocelot Pride + Ocelot Pride | 2 | 98 90 75 57 37 25 16 12 7 5 3 2 | 100 100 100 100 100 100 99 98 95 92 87 80 | all 100 |
| Ocelot Pride + Ajani, Nacatl Pariah | 2 | 100 100 93 79 61 47 37 29 25 22 15 14 | 100 100 100 100 100 100 100 99 99 96 93 88 | all 100 |
| Ocelot Pride + Amped Raptor | 2 | 100 91 75 52 34 20 13 7 4 1 0 0 | 100 100 100 100 100 99 99 96 92 87 79 71 | all 100 |
| Ocelot Pride + Juggernaut Peddler | 2 | 100 91 76 52 33 19 12 7 4 2 0 0 | 100 100 100 100 100 99 99 97 93 88 80 72 | all 100 |
| Ocelot Pride + Ragavan, Nimble Pilferer | 2 | 100 90 73 52 36 25 17 13 9 7 4 3 | 100 100 100 100 100 99 99 96 93 89 82 76 | all 100 |
| Ocelot Pride + Orcish Bowmasters | 2 | 100 91 78 59 38 25 14 10 6 3 1 0 | 100 100 100 100 100 99 99 96 93 88 81 74 | all 100 |
| Ocelot Pride + Goblin Bombardment | 2 | 99 94 91 81 67 56 45 30 22 17 8 7 | 100 100 100 100 99 99 97 96 94 90 87 84 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ajani, Nacatl Pariah + Amped Raptor | 2 | 100 100 100 82 70 57 43 33 17 14 4 3 | 100 100 100 100 100 100 100 100 98 95 90 83 | all 100 |
| Ajani, Nacatl Pariah + Juggernaut Peddler | 2 | 100 100 100 74 59 42 36 28 15 13 3 3 | 100 100 100 100 100 100 100 100 98 94 87 77 | all 100 |
| Ajani, Nacatl Pariah + Ragavan, Nimble Pilferer | 2 | 100 100 100 79 67 58 47 38 28 23 10 9 | 100 100 100 100 100 100 100 100 98 94 90 84 | all 100 |
| Ajani, Nacatl Pariah + Orcish Bowmasters | 2 | 100 100 100 73 70 41 37 32 28 26 14 12 | 100 100 100 100 100 100 100 100 98 95 87 81 | all 100 |
| Ajani, Nacatl Pariah + Goblin Bombardment | 2 | 100 100 100 100 96 96 71 69 47 33 20 8 | 100 100 100 100 100 100 100 100 100 98 98 97 | all 100 |
| Amped Raptor + Amped Raptor | 2 | 100 100 70 54 22 10 4 2 1 0 0 0 | 100 100 100 100 100 100 98 94 88 74 63 52 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Juggernaut Peddler | 2 | 100 100 71 54 22 9 4 2 1 0 0 0 | 100 100 100 100 100 100 98 95 89 76 65 53 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Ragavan, Nimble Pilferer | 2 | 100 100 66 48 28 14 10 6 5 1 1 0 | 100 100 100 100 100 100 98 94 88 77 67 57 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Amped Raptor + Orcish Bowmasters | 2 | 100 100 67 63 32 17 5 2 1 0 0 0 | 100 100 100 100 100 100 98 94 88 77 68 54 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Goblin Bombardment | 2 | 100 96 79 71 55 21 19 4 4 0 0 0 | 100 100 100 98 97 94 88 84 78 71 66 60 | 100 100 100 100 100 99 99 98 97 96 94 92 |
| Juggernaut Peddler + Juggernaut Peddler | 2 | 100 100 72 55 21 9 3 1 0 0 0 0 | 100 100 100 100 100 100 98 94 89 76 65 54 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Ragavan, Nimble Pilferer | 2 | 100 100 67 50 29 15 11 6 5 2 1 0 | 100 100 100 100 100 100 98 94 89 79 70 61 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Orcish Bowmasters | 2 | 100 100 69 65 34 18 5 2 1 0 0 0 | 100 100 100 100 100 100 98 94 90 78 70 56 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Goblin Bombardment | 2 | 100 96 80 72 56 21 19 4 4 0 0 0 | 100 100 100 98 97 94 89 85 80 73 68 62 | 100 100 100 100 100 99 98 98 97 96 94 92 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 2 | 100 100 64 60 35 25 12 9 6 5 4 1 | 100 100 100 100 100 100 98 94 90 81 73 63 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ragavan, Nimble Pilferer + Goblin Bombardment | 2 | 100 96 78 67 57 30 26 12 10 6 3 1 | 100 100 100 98 96 93 88 85 79 74 69 64 | 100 100 100 100 100 99 98 98 96 96 93 91 |
| Orcish Bowmasters + Orcish Bowmasters | 2 | 100 100 66 58 33 16 4 1 0 0 0 0 | 100 100 100 100 100 100 98 94 88 75 66 53 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters + Goblin Bombardment | 2 | 100 100 96 77 68 53 37 18 13 4 3 0 | 100 100 100 100 98 97 94 88 84 78 70 65 | 100 100 100 100 100 100 99 98 98 97 96 94 |
| Goblin Bombardment + Goblin Bombardment | 2 | 65 29 13 1 0 0 0 0 0 0 0 0 | 94 89 85 79 72 66 57 52 40 36 30 23 | 98 97 96 94 92 90 87 85 81 79 76 72 |
| Guide of Souls + Guide of Souls | 3 | 96 96 85 81 60 43 30 18 15 7 5 2 | 100 100 99 99 97 97 96 95 93 91 88 86 | 100 100 100 100 100 100 99 99 98 98 98 97 |
| Guide of Souls + Ocelot Pride | 3 | 98 94 86 72 55 38 28 18 14 9 7 5 | 100 100 100 100 100 99 99 97 96 94 92 89 | all 100 |
| Guide of Souls + Ajani, Nacatl Pariah | 3 | 100 100 93 89 73 61 51 40 35 24 20 11 | 100 100 100 100 100 100 99 98 96 95 93 91 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Guide of Souls + Amped Raptor | 3 | 100 92 90 66 49 33 20 16 8 6 2 2 | 100 100 100 100 99 98 96 94 92 89 84 81 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Guide of Souls + Juggernaut Peddler | 3 | 100 93 92 67 50 33 20 15 7 6 2 1 | 100 100 100 100 99 99 96 95 92 90 86 82 | 100 100 100 100 100 100 100 100 100 99 98 98 |
| Guide of Souls + Ragavan, Nimble Pilferer | 3 | 100 91 90 65 46 34 23 18 11 8 4 3 | 100 100 100 100 99 98 95 93 91 89 86 82 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Guide of Souls + Orcish Bowmasters | 3 | 100 92 91 65 58 30 26 14 12 8 5 4 | 100 100 100 100 99 98 96 95 91 90 84 81 | 100 100 100 100 100 100 100 99 99 99 99 98 |
| Guide of Souls + Goblin Bombardment | 3 | 97 92 90 81 67 62 42 39 20 18 10 4 | 100 99 98 97 95 94 92 91 89 87 84 80 | 100 100 100 99 99 98 98 97 96 96 95 95 |
| Ocelot Pride + Ocelot Pride | 3 | 98 91 79 62 48 35 26 19 16 13 10 7 | 100 100 100 100 100 100 99 98 97 94 91 86 | all 100 |
| Ocelot Pride + Ajani, Nacatl Pariah | 3 | 100 100 95 84 69 55 45 38 34 29 25 22 | 100 100 100 100 100 100 100 100 99 97 96 92 | all 100 |
| Ocelot Pride + Amped Raptor | 3 | 100 93 79 61 43 31 21 17 10 9 6 4 | 100 100 100 100 100 100 99 97 95 92 86 80 | all 100 |
| Ocelot Pride + Juggernaut Peddler | 3 | 100 94 81 62 44 31 20 16 9 8 5 3 | 100 100 100 100 100 100 99 98 96 92 87 81 | all 100 |
| Ocelot Pride + Ragavan, Nimble Pilferer | 3 | 100 92 76 57 40 31 22 18 13 10 8 5 | 100 100 100 100 100 99 99 97 95 92 86 81 | all 100 |
| Ocelot Pride + Orcish Bowmasters | 3 | 100 93 82 65 48 34 25 18 15 11 8 5 | 100 100 100 100 100 99 99 97 96 92 88 82 | all 100 |
| Ocelot Pride + Goblin Bombardment | 3 | 99 95 92 85 74 67 52 44 34 25 18 15 | 100 100 100 100 99 99 97 96 95 92 89 86 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ajani, Nacatl Pariah + Amped Raptor | 3 | 100 100 100 85 76 62 53 43 36 28 14 12 | 100 100 100 100 100 100 100 100 99 96 93 88 | all 100 |
| Ajani, Nacatl Pariah + Juggernaut Peddler | 3 | 100 100 100 80 68 52 43 36 29 25 12 11 | 100 100 100 100 100 100 100 100 99 96 91 85 | all 100 |
| Ajani, Nacatl Pariah + Ragavan, Nimble Pilferer | 3 | 100 100 100 81 72 62 53 45 38 32 19 16 | 100 100 100 100 100 100 100 100 99 96 92 88 | all 100 |
| Ajani, Nacatl Pariah + Orcish Bowmasters | 3 | 100 100 100 78 75 51 48 39 35 32 26 23 | 100 100 100 100 100 100 100 100 99 96 92 86 | all 100 |
| Ajani, Nacatl Pariah + Goblin Bombardment | 3 | 100 100 100 100 97 97 82 82 59 54 36 20 | 100 100 100 100 100 100 100 100 100 99 99 97 | all 100 |
| Amped Raptor + Amped Raptor | 3 | 100 100 75 61 38 23 17 9 7 1 1 0 | 100 100 100 100 100 100 98 95 91 82 75 64 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Juggernaut Peddler | 3 | 100 100 76 63 39 23 17 9 7 1 1 0 | 100 100 100 100 100 100 99 96 92 84 77 66 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Ragavan, Nimble Pilferer | 3 | 100 100 71 56 38 24 20 13 10 4 3 1 | 100 100 100 100 100 100 98 95 90 83 76 66 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Orcish Bowmasters | 3 | 100 100 73 71 41 34 18 14 8 6 6 1 | 100 100 100 100 100 100 98 96 92 85 78 69 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Goblin Bombardment | 3 | 100 97 86 75 67 43 39 20 17 9 3 1 | 100 100 100 99 98 95 91 88 83 77 73 67 | 100 100 100 100 100 99 99 99 98 97 95 93 |
| Juggernaut Peddler + Juggernaut Peddler | 3 | 100 100 75 62 39 23 17 9 7 1 1 0 | 100 100 100 100 100 100 98 95 91 84 77 67 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Ragavan, Nimble Pilferer | 3 | 100 100 71 56 38 24 19 12 9 4 3 1 | 100 100 100 100 100 100 98 95 90 84 77 67 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Orcish Bowmasters | 3 | 100 100 73 71 40 32 16 13 8 6 5 1 | 100 100 100 100 100 100 98 96 92 85 79 70 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Goblin Bombardment | 3 | 100 97 86 76 68 44 39 19 16 10 3 1 | 100 100 100 98 97 95 91 89 83 79 75 69 | 100 100 100 100 100 99 99 99 97 97 95 93 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 3 | 100 100 70 66 40 34 20 17 11 8 7 3 | 100 100 100 100 100 100 98 95 92 85 79 70 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ragavan, Nimble Pilferer + Goblin Bombardment | 3 | 100 96 84 71 64 45 38 22 18 13 6 4 | 100 100 100 98 97 94 90 87 82 77 74 69 | 100 100 100 100 100 99 98 98 97 96 94 92 |
| Orcish Bowmasters + Orcish Bowmasters | 3 | 100 100 71 64 39 29 15 11 7 6 6 1 | 100 100 100 100 100 100 99 96 91 84 77 66 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters + Goblin Bombardment | 3 | 100 100 97 85 73 64 45 35 30 15 14 3 | 100 100 100 100 99 98 95 91 88 82 77 73 | 100 100 100 100 100 100 99 99 99 98 97 95 |
| Goblin Bombardment + Goblin Bombardment | 3 | 70 55 36 17 11 7 0 0 0 0 0 0 | 96 92 89 84 78 74 66 61 54 49 44 38 | 99 98 98 96 95 93 90 89 86 83 81 78 |
| Guide of Souls + Guide of Souls | 4 | 97 97 87 85 67 52 38 26 20 13 9 5 | 100 100 99 99 98 97 96 95 93 92 89 87 | 100 100 100 100 100 100 99 99 99 98 98 97 |
| Guide of Souls + Ocelot Pride | 4 | 98 95 87 75 60 46 35 25 20 15 11 8 | 100 100 100 100 100 99 99 98 97 95 93 91 | all 100 |
| Guide of Souls + Ajani, Nacatl Pariah | 4 | 100 100 94 90 78 67 57 47 41 32 28 20 | 100 100 100 100 100 100 99 99 97 96 94 93 | all 100 |
| Guide of Souls + Amped Raptor | 4 | 100 93 92 72 58 42 29 22 14 10 5 4 | 100 100 100 100 99 99 96 95 93 91 87 84 | 100 100 100 100 100 100 100 100 99 99 99 98 |
| Guide of Souls + Juggernaut Peddler | 4 | 100 94 93 73 58 42 28 21 14 9 5 3 | 100 100 100 100 99 99 96 95 93 91 88 85 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Guide of Souls + Ragavan, Nimble Pilferer | 4 | 100 92 91 70 52 39 28 22 16 11 8 6 | 100 100 100 100 99 98 95 94 92 90 87 83 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Guide of Souls + Orcish Bowmasters | 4 | 100 94 93 71 66 40 36 22 17 13 8 7 | 100 100 100 100 99 99 97 96 93 92 88 85 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Guide of Souls + Goblin Bombardment | 4 | 97 92 91 83 73 68 53 46 31 26 18 10 | 100 99 98 98 96 95 93 92 90 88 85 82 | 100 100 100 99 99 99 98 98 97 97 96 96 |
| Ocelot Pride + Ocelot Pride | 4 | 98 93 82 68 53 39 31 24 20 17 14 11 | 100 100 100 100 100 100 99 99 97 96 93 90 | all 100 |
| Ocelot Pride + Ajani, Nacatl Pariah | 4 | 100 100 95 84 72 59 50 42 37 33 29 26 | 100 100 100 100 100 100 100 100 99 98 97 93 | all 100 |
| Ocelot Pride + Amped Raptor | 4 | 100 94 82 66 50 38 27 22 15 13 10 6 | 100 100 100 100 100 100 99 98 96 93 89 84 | all 100 |
| Ocelot Pride + Juggernaut Peddler | 4 | 100 94 83 66 49 37 27 21 15 12 9 6 | 100 100 100 100 100 100 99 98 96 93 89 84 | all 100 |
| Ocelot Pride + Ragavan, Nimble Pilferer | 4 | 100 92 78 60 44 34 26 21 17 14 11 7 | 100 100 100 100 100 100 99 98 96 93 89 84 | all 100 |
| Ocelot Pride + Orcish Bowmasters | 4 | 100 94 84 69 53 41 31 24 19 15 12 9 | 100 100 100 100 100 100 99 98 97 93 90 85 | all 100 |
| Ocelot Pride + Goblin Bombardment | 4 | 99 96 93 87 78 71 59 50 41 31 25 20 | 100 100 100 100 99 99 98 97 95 93 91 88 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ajani, Nacatl Pariah + Amped Raptor | 4 | 100 100 100 85 77 65 57 49 43 36 23 20 | 100 100 100 100 100 100 100 100 99 96 94 89 | all 100 |
| Ajani, Nacatl Pariah + Juggernaut Peddler | 4 | 100 100 100 83 72 58 49 41 34 31 20 19 | 100 100 100 100 100 100 100 100 99 97 93 88 | all 100 |
| Ajani, Nacatl Pariah + Ragavan, Nimble Pilferer | 4 | 100 100 100 82 73 64 56 49 42 37 25 23 | 100 100 100 100 100 100 100 100 98 96 93 89 | all 100 |
| Ajani, Nacatl Pariah + Orcish Bowmasters | 4 | 100 100 100 81 78 57 54 45 41 37 32 28 | 100 100 100 100 100 100 100 100 99 97 93 89 | all 100 |
| Ajani, Nacatl Pariah + Goblin Bombardment | 4 | 100 100 100 100 97 97 85 85 65 62 45 34 | 100 100 100 100 100 100 100 100 100 99 99 98 | all 100 |
| Amped Raptor + Amped Raptor | 4 | 100 100 79 66 46 32 24 16 12 6 4 1 | 100 100 100 100 100 100 99 96 92 86 80 71 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Juggernaut Peddler | 4 | 100 100 79 67 46 31 23 15 11 5 4 1 | 100 100 100 100 100 100 99 96 93 86 80 71 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Amped Raptor + Ragavan, Nimble Pilferer | 4 | 100 100 73 59 42 29 23 17 12 8 6 3 | 100 100 100 100 100 100 98 95 91 84 78 70 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Orcish Bowmasters | 4 | 100 100 77 74 48 42 25 21 14 10 9 4 | 100 100 100 100 100 100 99 96 94 88 83 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Amped Raptor + Goblin Bombardment | 4 | 100 97 88 78 70 52 45 30 25 18 10 5 | 100 100 100 99 98 95 92 89 85 80 76 70 | 100 100 100 100 100 99 99 99 98 97 96 94 |
| Juggernaut Peddler + Juggernaut Peddler | 4 | 100 100 79 67 46 31 23 15 10 5 3 1 | 100 100 100 100 100 100 99 96 93 87 81 73 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Ragavan, Nimble Pilferer | 4 | 100 100 73 58 41 29 22 17 12 7 5 2 | 100 100 100 100 100 100 98 95 91 85 79 71 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Orcish Bowmasters | 4 | 100 100 76 74 46 41 24 20 14 10 9 4 | 100 100 100 100 100 100 99 97 94 88 83 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Juggernaut Peddler + Goblin Bombardment | 4 | 100 97 88 80 73 55 47 31 25 17 10 5 | 100 100 100 99 98 96 92 90 86 81 78 73 | 100 100 100 100 100 100 99 99 98 97 96 94 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 4 | 100 100 71 68 44 39 26 21 16 12 11 6 | 100 100 100 100 100 100 98 96 92 86 81 73 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ragavan, Nimble Pilferer + Goblin Bombardment | 4 | 100 96 85 74 67 52 43 28 24 17 12 7 | 100 100 100 99 97 95 91 89 84 80 76 71 | 100 100 100 100 100 99 99 99 97 97 95 93 |
| Orcish Bowmasters + Orcish Bowmasters | 4 | 100 100 74 68 44 36 23 18 13 9 8 4 | 100 100 100 100 100 100 99 97 94 87 82 72 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Orcish Bowmasters + Goblin Bombardment | 4 | 100 100 97 87 76 69 54 42 37 22 20 9 | 100 100 100 100 99 98 96 92 90 85 80 76 | 100 100 100 100 100 100 100 99 99 98 98 96 |
| Goblin Bombardment + Goblin Bombardment | 4 | 75 62 48 28 23 12 5 4 1 0 0 0 | 96 93 91 86 81 77 71 66 60 55 51 45 | 99 98 98 96 95 94 91 90 87 85 84 80 |
