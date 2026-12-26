# Izzet Affinity: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 8.7 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/izzet_affinity/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Izzet Affinity (https://moxfield.com/decks/bvdZFKlx1Ua3FBnXvTIrnA), from Metaconfluence's tier list: 4 Arcbound Ravager, 3 Kappa Cannoneer, 1 Krang, Master Mind, 4 Landlore Navigator, 4 Ornithopter, 4 Pinnacle Emissary, 4 Galvanic Blast, 2 Sink into Stupor, 4 Chrome Mox, 4 Drix Interlacer, 4 Mishra's Bauble, 4 Mox Opal, 4 Weapons Manufacturing, 4 Fiery Islet, 4 Great Furnace, 4 Seat of the Synod, 2 Spirebluff Canal.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 9 9 0 0 0 0 0 0 0 0 0 0 | 39 32 15 12 6 4 1 1 0 0 0 0 | 79 73 57 51 40 32 25 20 14 10 8 6 |
| 1 | normal | 55 49 29 25 22 17 12 10 8 6 5 4 | 79 76 59 56 48 43 35 31 27 23 20 18 | 96 95 89 87 81 77 70 66 61 57 52 48 |
| 2 | normal | 83 78 65 61 50 42 34 29 23 19 15 13 | 98 97 92 91 88 85 78 73 68 63 57 52 | 99 99 98 98 97 96 95 94 93 91 89 88 |
| 3 | normal | 97 94 89 87 82 76 69 65 58 51 45 40 | 99 99 98 98 97 96 94 93 91 89 87 85 | 100 100 99 99 99 99 98 98 98 97 96 96 |
| 4 | normal | 99 98 96 95 94 91 87 85 82 78 74 70 | 100 100 99 99 98 98 97 97 96 95 93 92 | 100 100 99 99 99 99 99 99 99 98 98 98 |
| 0 | keeps Galvanic Blast up | 10 10 0 0 0 0 0 0 0 0 0 0 | 50 42 13 10 7 4 1 1 0 0 0 0 | 80 76 50 46 39 32 22 18 13 9 7 6 |
| 1 | keeps Galvanic Blast up | 52 46 21 18 15 12 7 6 4 4 3 2 | 79 75 51 47 41 36 27 24 19 16 14 13 | 95 94 82 80 73 70 62 58 52 47 42 39 |
| 2 | keeps Galvanic Blast up | 80 74 50 46 39 32 24 20 16 13 11 9 | 97 96 87 85 78 74 66 62 54 50 44 40 | 99 99 95 95 94 93 90 88 85 83 79 76 |
| 3 | keeps Galvanic Blast up | 97 93 85 83 73 66 58 53 46 40 34 30 | 99 99 97 97 96 94 91 89 86 83 79 76 | 100 100 99 99 99 98 97 97 96 96 94 93 |
| 4 | keeps Galvanic Blast up | 99 98 94 93 91 87 82 79 75 70 65 60 | 100 100 98 98 98 97 96 96 94 93 91 90 | 100 100 99 99 99 99 99 98 98 98 97 97 |
| 0 | post-board | 8 8 0 0 0 0 0 0 0 0 0 0 | 41 31 16 12 6 3 1 1 0 0 0 0 | 80 74 59 52 40 32 24 19 13 9 7 6 |
| 1 | post-board | 57 51 34 28 25 20 14 12 10 8 6 5 | 80 77 61 57 49 44 36 33 28 25 21 19 | 95 94 88 85 79 74 68 63 57 53 48 44 |
| 2 | post-board | 85 79 65 61 51 42 34 29 24 19 15 12 | 97 96 90 89 85 81 74 69 62 58 52 46 | 99 99 97 96 95 94 92 91 88 86 83 81 |
| 3 | post-board | 96 92 85 83 78 70 61 56 49 41 34 29 | 99 98 96 96 94 93 90 88 85 82 79 76 | 99 99 98 98 98 97 96 96 95 94 92 91 |
| 4 | post-board | 98 96 92 90 88 83 77 73 68 63 56 51 | 99 99 97 97 96 95 93 92 90 88 86 84 | 99 99 98 98 98 98 97 97 96 96 95 94 |
| 0 | their best creature is gone | 9 9 0 0 0 0 0 0 0 0 0 0 | 39 32 15 12 6 4 1 1 0 0 0 0 | 79 73 57 51 40 32 25 20 14 10 8 6 |
| 1 | their best creature is gone | 36 35 14 11 10 9 6 4 4 3 2 2 | 69 63 42 38 29 25 18 16 13 11 10 9 | 92 90 82 79 71 65 56 52 45 40 35 32 |
| 2 | their best creature is gone | 61 59 34 29 25 23 16 13 10 9 7 6 | 87 83 68 65 59 54 45 41 37 33 29 27 | 97 96 91 90 87 83 78 76 71 68 63 60 |
| 3 | their best creature is gone | 85 82 67 61 57 52 42 36 31 26 22 19 | 96 94 88 87 84 82 76 74 70 67 63 60 | 98 98 96 95 94 93 91 90 88 87 85 84 |
| 4 | their best creature is gone | 93 92 83 80 77 74 66 61 57 53 48 44 | 98 97 94 93 92 91 87 86 84 82 79 77 | 99 99 97 97 96 96 94 94 93 92 91 90 |
| 0 | their best two are gone | 9 9 0 0 0 0 0 0 0 0 0 0 | 39 32 15 12 6 4 1 1 0 0 0 0 | 79 73 57 51 40 32 25 20 14 10 8 6 |
| 1 | their best two are gone | 32 32 8 7 7 6 3 3 2 2 1 1 | 65 59 35 31 23 19 12 11 9 8 6 6 | 90 88 79 75 66 59 50 45 38 34 29 25 |
| 2 | their best two are gone | 52 51 22 20 18 16 10 8 6 5 4 3 | 82 76 58 55 48 44 34 31 27 24 20 19 | 95 94 87 85 81 76 70 67 62 58 53 50 |
| 3 | their best two are gone | 71 70 48 43 38 35 26 22 18 16 13 11 | 92 89 78 77 72 68 60 57 53 50 45 42 | 97 96 92 91 89 87 83 82 79 77 74 72 |
| 4 | their best two are gone | 83 81 67 62 57 54 46 42 38 35 31 28 | 94 93 85 84 81 79 73 71 68 65 62 60 | 97 97 93 92 91 90 87 86 84 82 80 79 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 9 9 0 0 0 0 0 0 0 0 0 0 | 42 34 14 12 7 4 1 1 0 0 0 0 | 79 74 56 50 40 32 24 19 14 10 8 6 |
| 1 | 48 44 22 19 16 13 9 7 6 5 4 3 | 76 72 52 48 41 36 28 25 21 18 16 14 | 94 93 85 83 76 72 64 60 54 49 44 41 |
| 2 | 75 71 52 48 40 34 26 22 18 14 12 10 | 94 92 83 81 76 73 65 61 55 51 46 42 | 98 98 95 95 93 91 88 87 84 82 79 76 |
| 3 | 93 90 80 78 72 65 58 53 46 41 35 31 | 98 97 94 94 92 91 87 86 82 80 77 74 | 99 99 98 98 97 97 95 95 94 93 92 91 |
| 4 | 97 96 91 89 87 84 79 76 72 68 63 59 | 99 99 97 97 96 95 93 92 91 90 88 86 | 99 99 98 98 98 98 97 97 96 96 95 94 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 3.4, 3.0, 2.6, 2.7 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.67, 0.82, 1.11, 1.16 | 0.55, 0.82, 1.05, 1.16 | 0.64, 0.95, 1.0, 1.05 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Arcbound Ravager | 4.5, x11.02 | 7.5, x1.65 | 9.5, x1 |
| Kappa Cannoneer | 7.5, x9.03 | 14, x1 | 14, x1 |
| Krang, Master Mind | 4.5, x11.02 | 8.5, x6.05 | 13.5, x1 |
| Landlore Navigator | 3.5, x1 | 6.5, x1.65 | 11.5, x1.82 |
| Ornithopter | 0, x1.11 | 0.5, x1.11 | 1.5, x0.9 |
| Pinnacle Emissary | 3.5, x1.49 | 8.5, x1.82 | 13.5, x1.22 |
| Weapons Manufacturing | 3.5, x1 | 1.5, x1.35 | 2.5, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.52 | 1.73 | 1.87 |
| keeps Galvanic Blast up | 1.0, 1.0, 1.0, 1.0 | 0.94, 0.96, 0.98, 0.98 | 0.89, 0.89, 0.94, 0.98 |
| post-board | 0.98, 0.92, 0.94, 0.9 | 0.89, 0.79, 0.76, 0.73 | 0.8, 0.71, 0.66, 0.63 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 1.5, 0.2 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Kill | 0, 37, 44, 49, 53 | 7, 11, 8, 10, 10 | 4, 6, 8, 10, 13 | 4, 8, 11, 14, 17 |
| Bounce | 0, 0, 6, 18, 22 | 1, 5, 11, 21, 26 | 7, 10, 16, 26, 31 | 13, 14, 22, 30, 34 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Negation | 26, 16, 17, 17, 16 | 20, 19, 20, 21, 21 | 22, 22, 23, 25, 29 | 22, 25, 28, 33, 38 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 5, 7, 7, 9, 11 | 10, 12, 13, 17, 21 | 13, 17, 21, 27, 31 |
| Kill | 0, 40, 46, 47, 49 | 8, 12, 8, 9, 10 | 4, 6, 7, 9, 11 | 3, 7, 10, 13, 15 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 25, 8, 8, 8, 10 | 31, 15, 16, 18, 22 | 36, 22, 25, 29, 33 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They play around you by keeping a mana up for Galvanic Blast 25% of the time (`HOLDS_UP` in clock.py).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 2 Sink into Stupor, 1 Krang, Master Mind, 4 Drix Interlacer for 4 Force of Negation, 3 Tormod's Crypt. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Maps never explore.
- Arcbound Ravager only sacrifices everything when they go all in.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Izzet Affinity": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Izzet Affinity" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | 9 9 0 0 0 0 0 0 0 0 0 0 | 39 32 15 12 7 4 1 1 0 0 0 0 | 79 73 57 51 40 33 25 20 14 10 8 6 |
| 1 | second | taps out | no | 50 42 18 15 12 7 3 2 1 0 0 0 | 79 75 56 53 44 37 27 23 17 13 10 8 | 97 96 92 90 84 80 73 68 62 57 51 46 |
| 2 | second | taps out | no | 82 76 63 59 46 36 27 21 16 11 7 5 | 97 97 92 91 88 85 77 72 67 62 55 49 | 99 99 98 98 97 96 95 94 93 91 89 88 |
| 3 | second | taps out | no | 97 94 89 88 83 77 70 66 59 52 45 39 | 99 99 97 97 97 96 94 93 92 90 88 86 | 100 100 99 99 99 99 98 98 97 97 96 96 |
| 4 | second | taps out | no | 99 98 97 96 95 93 90 89 86 82 78 75 | 100 100 99 99 99 98 98 97 96 96 95 94 | 100 100 100 100 99 99 99 99 99 99 98 98 |
| 0 | first | taps out | no | 9 9 0 0 0 0 0 0 0 0 0 0 | 39 31 14 12 7 4 1 1 0 0 0 0 | 79 73 58 52 41 33 25 20 14 10 8 6 |
| 1 | first | taps out | no | 40 33 12 8 6 4 1 1 0 0 0 0 | 70 65 44 39 30 23 15 12 9 6 4 3 | 94 92 85 81 73 67 58 53 45 40 34 30 |
| 2 | first | taps out | no | 73 67 48 43 32 23 15 11 7 4 3 2 | 94 92 84 81 76 72 62 56 49 43 36 30 | 98 98 95 94 92 91 88 86 84 81 78 75 |
| 3 | first | taps out | no | 93 89 80 78 71 63 54 48 40 33 27 22 | 98 98 95 94 93 91 88 86 83 80 77 74 | 99 99 98 98 97 97 96 95 94 93 92 91 |
| 4 | first | taps out | no | 98 97 93 92 90 87 82 79 75 70 65 60 | 99 99 98 98 97 97 95 94 93 92 90 89 | 100 100 99 99 99 99 98 98 97 97 96 96 |
| 0 | second | keeps Galvanic Blast up | no | 9 9 0 0 0 0 0 0 0 0 0 0 | 49 43 13 10 7 4 1 1 0 0 0 0 | 81 76 50 46 39 32 22 18 13 9 7 6 |
| 1 | second | keeps Galvanic Blast up | no | 48 40 12 10 7 4 1 1 0 0 0 0 | 80 75 49 45 39 31 22 18 13 9 7 6 | 97 96 87 86 77 74 66 61 54 49 43 38 |
| 2 | second | keeps Galvanic Blast up | no | 78 72 45 41 35 27 17 13 10 7 5 3 | 97 96 87 85 76 73 65 60 52 47 41 37 | 99 98 95 94 93 92 89 88 84 82 78 76 |
| 3 | second | keeps Galvanic Blast up | no | 96 93 83 81 71 65 56 51 43 37 32 27 | 99 98 94 94 93 92 88 86 83 80 76 73 | 99 99 97 97 97 96 95 95 94 93 92 91 |
| 4 | second | keeps Galvanic Blast up | no | 98 98 93 92 90 87 81 79 74 70 64 60 | 99 99 97 97 96 96 94 94 92 91 90 88 | 100 100 99 99 98 98 97 97 97 96 96 95 |
| 0 | first | keeps Galvanic Blast up | no | 10 10 0 0 0 0 0 0 0 0 0 0 | 50 42 13 10 7 5 1 1 0 0 0 0 | 81 76 51 46 39 32 22 18 13 9 7 6 |
| 1 | first | keeps Galvanic Blast up | no | 37 31 8 5 3 2 0 0 0 0 0 0 | 70 65 38 33 27 20 12 9 6 4 3 2 | 93 92 79 76 67 62 52 47 39 34 28 24 |
| 2 | first | keeps Galvanic Blast up | no | 68 62 34 29 23 16 9 6 4 3 2 1 | 93 91 78 74 66 61 51 45 37 32 27 23 | 97 97 90 90 87 86 81 79 75 71 67 63 |
| 3 | first | keeps Galvanic Blast up | no | 91 87 71 69 58 51 41 35 28 23 18 15 | 97 97 90 90 87 85 79 77 71 68 63 59 | 99 99 95 95 94 93 91 90 88 87 85 83 |
| 4 | first | keeps Galvanic Blast up | no | 97 95 88 86 82 78 71 67 62 56 50 46 | 99 99 95 95 93 93 90 89 86 84 82 80 | 99 99 98 97 97 97 95 95 94 93 92 91 |
| 0 | second | taps out | yes | 8 8 0 0 0 0 0 0 0 0 0 0 | 41 31 16 12 6 3 1 1 0 0 0 0 | 80 75 59 52 40 32 24 19 13 9 7 6 |
| 1 | second | taps out | yes | 51 41 22 16 13 8 4 2 1 0 0 0 | 80 74 57 53 43 36 27 23 17 12 10 8 | 96 95 90 87 80 76 68 63 56 50 45 40 |
| 2 | second | taps out | yes | 82 76 60 56 45 35 25 20 14 9 6 4 | 96 95 89 87 83 79 71 66 60 54 47 41 | 98 98 96 95 94 93 90 89 87 85 82 79 |
| 3 | second | taps out | yes | 96 93 86 84 79 72 63 58 50 42 35 29 | 98 98 95 95 94 93 90 88 85 83 80 77 | 99 99 98 98 97 97 96 95 94 93 92 91 |
| 4 | second | taps out | yes | 98 97 94 93 91 88 83 80 76 71 66 61 | 99 99 97 97 97 96 95 94 92 91 89 88 | 100 99 99 99 98 98 97 97 97 96 96 95 |
| 0 | first | taps out | yes | 8 8 0 0 0 0 0 0 0 0 0 0 | 41 31 16 12 6 3 1 1 0 0 0 0 | 79 75 59 52 40 32 24 19 13 9 7 6 |
| 1 | first | taps out | yes | 40 32 14 9 7 4 2 1 0 0 0 0 | 70 65 45 40 30 23 16 13 8 6 4 3 | 92 90 82 78 69 63 54 48 41 35 29 25 |
| 2 | first | taps out | yes | 74 67 48 42 32 23 14 10 7 4 2 1 | 92 90 81 78 72 67 57 51 42 37 30 25 | 96 96 92 91 89 86 83 80 77 73 69 65 |
| 3 | first | taps out | yes | 92 87 76 73 67 57 47 41 33 26 20 15 | 97 96 91 91 88 86 81 79 74 71 66 62 | 98 98 96 96 95 94 92 91 89 88 86 84 |
| 4 | first | taps out | yes | 96 94 89 88 84 79 73 69 63 57 51 46 | 98 98 96 95 94 93 91 89 87 85 82 80 | 99 99 98 98 97 97 95 95 94 93 92 91 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | 25 25 2 2 2 2 0 0 0 0 0 0 | 66 55 35 31 24 17 11 8 6 4 2 2 | 91 88 80 76 69 63 55 50 42 37 32 28 |
| nothing | 2 | 34 34 4 4 3 3 0 0 0 0 0 0 | 84 72 57 53 45 35 27 22 18 14 10 7 | 97 96 92 91 87 83 77 74 68 63 57 54 |
| nothing | 3 | 38 38 6 6 5 5 0 0 0 0 0 0 | 91 84 71 69 60 51 41 36 29 23 19 15 | 98 98 95 94 93 91 87 85 82 78 74 70 |
| nothing | 4 | 39 39 8 8 6 6 1 1 0 0 0 0 | 93 88 79 77 69 60 51 47 40 33 28 24 | 98 97 95 94 93 91 89 87 84 82 79 76 |
| Ornithopter | 1 | 32 32 3 3 3 3 0 0 0 0 0 0 | 75 63 45 42 34 26 17 14 10 7 5 4 | 95 93 88 85 79 74 68 63 56 51 45 40 |
| Landlore Navigator | 1 | 82 58 41 32 24 14 7 3 2 1 0 0 | 100 100 100 96 94 89 83 76 69 61 54 47 | 100 100 100 100 100 100 100 99 99 99 97 96 |
| Arcbound Ravager | 1 | 99 94 80 64 51 37 25 15 9 5 3 2 | 100 100 99 98 93 86 77 66 53 43 33 26 | 100 100 100 100 99 99 97 95 93 89 85 80 |
| Weapons Manufacturing | 1 | 60 60 34 34 28 28 18 18 13 13 8 8 | 90 81 71 70 68 64 58 57 55 52 49 47 | 98 97 94 93 92 89 86 85 82 79 77 76 |
| Pinnacle Emissary | 1 | 100 73 53 44 40 25 13 8 6 4 2 1 | 100 100 100 100 100 98 94 92 86 80 72 65 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Kappa Cannoneer | 1 | 100 100 100 100 99 93 82 69 56 42 29 20 | all 100 | all 100 |
| Krang, Master Mind | 1 | 99 93 78 62 49 35 23 14 8 4 2 1 | 100 100 100 100 99 97 94 91 86 79 72 64 | 100 100 100 100 100 100 100 100 99 99 98 98 |
| Ornithopter | 2 | 37 37 4 4 4 4 0 0 0 0 0 0 | 89 80 68 65 56 46 37 32 26 20 15 12 | 98 98 95 94 92 90 86 84 78 75 70 66 |
| Landlore Navigator | 2 | 84 63 47 40 29 17 9 5 3 2 1 0 | 100 100 100 98 97 95 91 86 80 75 68 63 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Arcbound Ravager | 2 | 100 99 93 84 72 57 42 30 20 12 8 5 | 100 100 100 99 98 96 91 85 77 68 59 50 | 100 100 100 100 100 100 99 99 98 97 95 93 |
| Weapons Manufacturing | 2 | 63 63 39 39 34 34 24 24 17 17 12 12 | 95 88 80 79 77 71 66 65 63 60 58 56 | 99 98 97 96 95 93 91 91 88 86 84 84 |
| Pinnacle Emissary | 2 | 100 75 57 48 44 27 15 10 8 5 2 1 | 100 100 100 100 100 99 97 96 93 89 84 80 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Kappa Cannoneer | 2 | 100 100 100 100 99 96 89 80 68 55 41 30 | all 100 | all 100 |
| Krang, Master Mind | 2 | 100 98 92 81 68 55 41 28 18 11 7 4 | 100 100 100 100 100 100 99 98 96 93 90 86 | all 100 |
| Ornithopter | 3 | 40 40 7 7 5 5 0 0 0 0 0 0 | 93 87 77 75 67 58 49 44 37 31 25 20 | 98 98 95 95 94 92 89 87 85 82 78 76 |
| Landlore Navigator | 3 | 85 66 51 43 32 19 10 6 4 2 1 0 | 100 100 100 99 98 97 94 90 87 82 78 73 | 100 100 100 100 100 100 100 100 99 99 99 99 |
| Arcbound Ravager | 3 | 100 99 97 92 83 71 58 44 31 22 15 10 | 100 100 100 100 100 99 97 94 90 84 77 68 | 100 100 100 100 100 100 100 100 99 98 97 96 |
| Weapons Manufacturing | 3 | 66 66 43 43 39 39 28 28 21 21 15 15 | 97 91 85 84 81 75 71 70 68 66 64 62 | 99 99 97 97 96 94 93 93 91 90 88 88 |
| Pinnacle Emissary | 3 | 100 77 60 50 45 29 17 12 9 5 3 1 | 100 100 100 100 100 99 98 98 95 93 89 86 | all 100 |
| Kappa Cannoneer | 3 | 100 100 100 100 99 97 91 83 73 61 47 36 | all 100 | all 100 |
| Krang, Master Mind | 3 | 100 99 97 91 80 68 55 42 30 20 13 8 | 100 100 100 100 100 100 100 99 98 98 96 94 | all 100 |
| Ornithopter | 4 | 41 41 8 8 6 6 1 1 0 0 0 0 | 94 89 81 80 73 66 58 54 47 41 35 31 | 98 98 95 95 94 92 90 89 86 84 81 79 |
| Landlore Navigator | 4 | 86 66 52 44 33 20 12 8 5 3 1 1 | 100 100 100 99 99 97 95 92 90 86 82 77 | 100 100 100 100 100 100 100 100 99 99 99 98 |
| Arcbound Ravager | 4 | 100 100 99 96 89 80 69 56 44 32 23 15 | 100 100 100 100 100 100 99 97 94 91 85 78 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Weapons Manufacturing | 4 | 65 65 43 43 39 39 29 29 22 22 16 16 | 97 92 86 86 83 77 73 72 69 66 64 63 | 99 98 97 97 96 94 92 92 90 89 87 87 |
| Pinnacle Emissary | 4 | 100 77 60 52 47 32 20 14 10 6 3 2 | 100 100 100 100 100 99 98 98 96 94 90 88 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Kappa Cannoneer | 4 | 100 100 100 100 100 97 92 84 74 63 50 39 | all 100 | all 100 |
| Krang, Master Mind | 4 | 100 100 99 96 88 77 64 51 39 28 19 12 | 100 100 100 100 100 100 100 100 100 99 99 98 | all 100 |
| Ornithopter + Ornithopter | 1 | 35 35 3 3 3 3 0 0 0 0 0 0 | 80 71 54 52 44 36 26 21 16 12 9 7 | 97 96 91 89 85 81 76 72 66 61 56 52 |
| Ornithopter + Landlore Navigator | 1 | 82 59 43 36 26 14 7 4 2 1 0 0 | 100 100 100 97 95 91 86 79 73 65 59 53 | 100 100 100 100 100 100 100 99 99 99 98 97 |
| Ornithopter + Arcbound Ravager | 1 | 100 99 94 83 68 53 39 25 15 9 5 3 | 100 100 100 99 98 95 89 80 70 59 48 39 | 100 100 100 100 100 100 99 99 97 95 92 88 |
| Ornithopter + Weapons Manufacturing | 1 | 61 61 35 35 28 28 19 19 13 13 8 8 | 92 85 75 74 72 67 62 61 58 56 52 49 | 98 97 95 94 93 90 87 86 84 81 80 79 |
| Ornithopter + Pinnacle Emissary | 1 | 100 73 54 45 41 25 13 8 6 4 2 1 | 100 100 100 100 100 99 96 94 88 83 75 70 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Ornithopter + Kappa Cannoneer | 1 | 100 100 100 100 99 94 84 71 58 45 31 21 | all 100 | all 100 |
| Ornithopter + Krang, Master Mind | 1 | 100 99 93 80 64 49 36 24 13 8 4 2 | 100 100 100 100 100 100 99 98 96 93 88 82 | all 100 |
| Landlore Navigator + Landlore Navigator | 1 | 100 100 95 82 65 50 38 28 19 11 6 3 | 100 100 100 100 100 100 100 100 99 99 96 94 | all 100 |
| Landlore Navigator + Arcbound Ravager | 1 | 100 100 100 98 94 87 78 68 55 42 31 22 | 100 100 100 100 100 100 100 100 100 99 98 96 | all 100 |
| Landlore Navigator + Weapons Manufacturing | 1 | 90 76 67 63 55 46 38 33 28 24 20 17 | 100 100 100 98 98 96 93 90 87 83 80 78 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Landlore Navigator + Pinnacle Emissary | 1 | 100 100 100 93 78 62 50 40 28 18 11 7 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Landlore Navigator + Kappa Cannoneer | 1 | 100 100 100 100 100 100 100 98 93 84 74 61 | all 100 | all 100 |
| Landlore Navigator + Krang, Master Mind | 1 | 100 100 100 98 94 86 77 66 54 41 29 20 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Arcbound Ravager + Arcbound Ravager | 1 | 100 99 94 84 68 53 39 25 15 9 5 3 | 100 100 100 100 100 98 95 88 80 70 59 47 | 100 100 100 100 100 100 100 100 99 98 96 94 |
| Arcbound Ravager + Weapons Manufacturing | 1 | 100 100 100 99 99 98 97 96 92 89 87 82 | 100 100 100 100 100 100 100 100 100 99 99 99 | all 100 |
| Arcbound Ravager + Pinnacle Emissary | 1 | 100 100 100 100 99 98 94 89 81 70 58 46 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Arcbound Ravager + Kappa Cannoneer | 1 | 100 100 100 100 100 100 100 99 97 94 89 82 | all 100 | all 100 |
| Arcbound Ravager + Krang, Master Mind | 1 | 100 100 100 99 99 95 95 82 82 61 61 38 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Weapons Manufacturing + Weapons Manufacturing | 1 | 65 65 42 42 42 42 37 37 35 35 32 32 | 95 88 80 79 78 74 70 70 69 67 66 65 | 99 98 96 96 95 92 90 90 87 85 84 84 |
| Weapons Manufacturing + Pinnacle Emissary | 1 | 100 85 72 67 65 53 44 38 35 30 25 21 | 100 100 100 100 100 99 98 97 94 91 87 83 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Weapons Manufacturing + Kappa Cannoneer | 1 | 100 100 100 100 100 99 98 95 92 87 82 75 | all 100 | all 100 |
| Weapons Manufacturing + Krang, Master Mind | 1 | 100 100 99 97 95 91 86 79 71 63 55 48 | 100 100 100 100 100 100 100 100 99 99 99 98 | all 100 |
| Pinnacle Emissary + Pinnacle Emissary | 1 | 100 100 100 100 88 72 58 50 39 27 18 12 | all 100 | all 100 |
| Pinnacle Emissary + Kappa Cannoneer | 1 | 100 100 100 100 100 100 100 100 99 97 94 90 | all 100 | all 100 |
| Pinnacle Emissary + Krang, Master Mind | 1 | 100 100 100 100 100 99 98 95 90 83 74 65 | all 100 | all 100 |
| Kappa Cannoneer + Kappa Cannoneer | 1 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 | all 100 |
| Kappa Cannoneer + Krang, Master Mind | 1 | 100 100 100 100 100 100 100 100 99 98 95 89 | all 100 | all 100 |
| Ornithopter + Ornithopter | 2 | 39 39 5 5 4 4 0 0 0 0 0 0 | 91 85 73 71 63 54 46 41 34 28 22 18 | 98 98 95 95 93 91 88 86 82 79 75 72 |
| Ornithopter + Landlore Navigator | 2 | 84 63 48 41 30 17 9 5 3 2 1 0 | 100 100 100 99 98 97 93 89 85 80 75 70 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ornithopter + Arcbound Ravager | 2 | 100 100 99 94 85 73 59 45 31 21 13 8 | 100 100 100 100 100 99 97 94 88 81 73 64 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Ornithopter + Weapons Manufacturing | 2 | 64 64 40 40 35 35 25 25 18 18 12 12 | 96 89 83 82 79 73 69 68 66 63 61 59 | 99 98 97 97 96 94 93 92 90 88 86 85 |
| Ornithopter + Pinnacle Emissary | 2 | 100 77 59 49 45 28 16 10 8 5 2 1 | 100 100 100 100 100 99 98 97 94 91 86 82 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Ornithopter + Kappa Cannoneer | 2 | 100 100 100 100 99 96 90 80 68 54 41 30 | all 100 | all 100 |
| Ornithopter + Krang, Master Mind | 2 | 100 100 99 93 82 68 54 41 28 18 11 7 | 100 100 100 100 100 100 100 100 99 98 97 95 | all 100 |
| Landlore Navigator + Landlore Navigator | 2 | 100 100 96 84 69 54 43 31 21 13 7 4 | 100 100 100 100 100 100 100 100 99 99 98 97 | all 100 |
| Landlore Navigator + Arcbound Ravager | 2 | 100 100 100 100 98 95 90 82 71 59 47 36 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Landlore Navigator + Weapons Manufacturing | 2 | 90 77 69 66 58 50 43 39 34 30 26 22 | 100 100 100 99 99 98 96 93 91 88 85 83 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Landlore Navigator + Pinnacle Emissary | 2 | 100 100 100 93 80 65 53 43 31 21 13 9 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Landlore Navigator + Kappa Cannoneer | 2 | 100 100 100 100 100 100 100 99 96 90 82 71 | all 100 | all 100 |
| Landlore Navigator + Krang, Master Mind | 2 | 100 100 100 100 98 95 89 80 70 58 45 34 | all 100 | all 100 |
| Arcbound Ravager + Arcbound Ravager | 2 | 100 100 99 94 84 72 58 44 31 21 14 9 | 100 100 100 100 100 100 99 97 93 87 80 71 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Arcbound Ravager + Weapons Manufacturing | 2 | 100 100 100 100 100 99 98 98 96 94 92 89 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Arcbound Ravager + Pinnacle Emissary | 2 | 100 100 100 100 100 99 98 95 90 84 74 64 | all 100 | all 100 |
| Arcbound Ravager + Kappa Cannoneer | 2 | 100 100 100 100 100 100 100 100 99 98 95 91 | all 100 | all 100 |
| Arcbound Ravager + Krang, Master Mind | 2 | 100 100 100 100 100 99 99 93 93 82 82 64 | all 100 | all 100 |
| Weapons Manufacturing + Weapons Manufacturing | 2 | 68 68 46 46 46 46 41 41 40 40 37 37 | 97 91 85 84 82 77 74 73 72 71 70 69 | 99 99 97 97 97 95 94 93 91 89 88 87 |
| Weapons Manufacturing + Pinnacle Emissary | 2 | 100 85 74 70 68 57 50 45 42 35 32 27 | 100 100 100 100 100 100 99 98 96 94 92 89 | all 100 |
| Weapons Manufacturing + Kappa Cannoneer | 2 | 100 100 100 100 100 99 99 98 96 92 87 81 | all 100 | all 100 |
| Weapons Manufacturing + Krang, Master Mind | 2 | 100 100 100 99 98 96 92 88 81 74 67 59 | all 100 | all 100 |
| Pinnacle Emissary + Pinnacle Emissary | 2 | 100 100 100 100 91 76 63 55 44 30 21 15 | all 100 | all 100 |
| Pinnacle Emissary + Kappa Cannoneer | 2 | 100 100 100 100 100 100 100 100 99 98 97 93 | all 100 | all 100 |
| Pinnacle Emissary + Krang, Master Mind | 2 | 100 100 100 100 100 100 99 98 96 93 88 81 | all 100 | all 100 |
| Kappa Cannoneer + Kappa Cannoneer | 2 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 | all 100 |
| Kappa Cannoneer + Krang, Master Mind | 2 | 100 100 100 100 100 100 100 100 100 99 98 96 | all 100 | all 100 |
| Ornithopter + Ornithopter | 3 | 40 40 7 7 6 6 0 0 0 0 0 0 | 94 89 81 80 72 65 58 54 47 41 35 29 | 98 98 96 96 95 94 92 90 88 86 83 81 |
| Ornithopter + Landlore Navigator | 3 | 85 66 52 45 32 20 11 7 5 2 1 0 | 100 100 100 99 99 97 95 92 89 86 81 77 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ornithopter + Arcbound Ravager | 3 | 100 100 100 98 92 83 71 59 46 33 23 15 | 100 100 100 100 100 100 99 97 95 91 86 80 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Ornithopter + Weapons Manufacturing | 3 | 66 66 43 43 38 38 28 28 20 20 14 14 | 97 92 87 86 82 76 73 72 69 67 65 63 | 99 99 97 97 96 95 94 93 92 90 89 88 |
| Ornithopter + Pinnacle Emissary | 3 | 100 78 61 53 48 31 18 12 9 6 3 1 | 100 100 100 100 100 99 98 98 95 94 90 87 | all 100 |
| Ornithopter + Kappa Cannoneer | 3 | 100 100 100 100 99 97 91 83 72 60 48 36 | all 100 | all 100 |
| Ornithopter + Krang, Master Mind | 3 | 100 100 100 97 91 82 70 57 43 30 21 13 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Landlore Navigator + Landlore Navigator | 3 | 100 100 96 85 71 57 45 34 23 15 9 5 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Landlore Navigator + Arcbound Ravager | 3 | 100 100 100 100 99 98 95 89 81 72 60 49 | all 100 | all 100 |
| Landlore Navigator + Weapons Manufacturing | 3 | 90 78 70 66 59 51 45 41 37 33 28 24 | 100 100 100 99 99 98 97 95 93 90 88 85 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Landlore Navigator + Pinnacle Emissary | 3 | 100 100 100 94 81 68 57 46 34 23 16 11 | all 100 | all 100 |
| Landlore Navigator + Kappa Cannoneer | 3 | 100 100 100 100 100 100 100 99 97 93 86 77 | all 100 | all 100 |
| Landlore Navigator + Krang, Master Mind | 3 | 100 100 100 100 99 98 94 88 80 69 59 47 | all 100 | all 100 |
| Arcbound Ravager + Arcbound Ravager | 3 | 100 100 100 97 92 83 71 57 45 33 23 15 | 100 100 100 100 100 100 100 99 97 94 90 85 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Arcbound Ravager + Weapons Manufacturing | 3 | 100 100 100 100 100 99 99 99 98 97 95 93 | all 100 | all 100 |
| Arcbound Ravager + Pinnacle Emissary | 3 | 100 100 100 100 100 100 99 97 95 90 84 76 | all 100 | all 100 |
| Arcbound Ravager + Kappa Cannoneer | 3 | 100 100 100 100 100 100 100 100 100 99 98 96 | all 100 | all 100 |
| Arcbound Ravager + Krang, Master Mind | 3 | 100 100 100 100 100 99 99 97 97 91 91 78 | all 100 | all 100 |
| Weapons Manufacturing + Weapons Manufacturing | 3 | 68 68 47 47 47 47 43 43 42 42 40 40 | 97 93 88 88 85 79 76 76 74 72 72 71 | 99 99 98 98 97 96 95 95 93 92 91 90 |
| Weapons Manufacturing + Pinnacle Emissary | 3 | 100 86 75 71 69 60 52 47 44 39 35 31 | 100 100 100 100 100 100 99 98 97 95 93 91 | all 100 |
| Weapons Manufacturing + Kappa Cannoneer | 3 | 100 100 100 100 100 100 99 98 96 93 89 83 | all 100 | all 100 |
| Weapons Manufacturing + Krang, Master Mind | 3 | 100 100 100 100 99 97 95 91 87 81 74 68 | all 100 | all 100 |
| Pinnacle Emissary + Pinnacle Emissary | 3 | 100 100 100 100 90 76 64 57 45 32 22 16 | all 100 | all 100 |
| Pinnacle Emissary + Kappa Cannoneer | 3 | 100 100 100 100 100 100 100 100 99 99 97 95 | all 100 | all 100 |
| Pinnacle Emissary + Krang, Master Mind | 3 | 100 100 100 100 100 100 100 99 98 96 92 86 | all 100 | all 100 |
| Kappa Cannoneer + Kappa Cannoneer | 3 | all 100 | all 100 | all 100 |
| Kappa Cannoneer + Krang, Master Mind | 3 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 | all 100 |
| Ornithopter + Ornithopter | 4 | 41 41 9 9 6 6 1 1 0 0 0 0 | 95 91 84 82 77 71 64 61 54 49 44 39 | 98 98 96 95 94 93 91 90 88 86 84 82 |
| Ornithopter + Landlore Navigator | 4 | 85 66 52 45 34 22 13 8 5 3 1 1 | 100 100 100 99 99 97 96 93 91 88 85 81 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Ornithopter + Arcbound Ravager | 4 | 100 100 100 99 96 90 80 69 56 43 32 23 | 100 100 100 100 100 100 99 99 97 95 91 86 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Ornithopter + Weapons Manufacturing | 4 | 66 66 43 43 40 40 30 30 22 22 16 16 | 97 93 87 87 84 78 74 74 71 69 67 65 | 99 99 97 97 96 95 93 93 91 90 89 88 |
| Ornithopter + Pinnacle Emissary | 4 | 100 78 62 52 48 32 20 13 10 6 3 2 | 100 100 100 100 100 99 98 98 96 94 91 89 | all 100 |
| Ornithopter + Kappa Cannoneer | 4 | 100 100 100 100 100 97 93 85 75 64 51 40 | all 100 | all 100 |
| Ornithopter + Krang, Master Mind | 4 | 100 100 100 99 95 88 77 65 52 40 28 19 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Landlore Navigator + Landlore Navigator | 4 | 100 100 96 86 72 59 47 36 25 16 10 6 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Landlore Navigator + Arcbound Ravager | 4 | 100 100 100 100 100 99 97 93 87 79 69 59 | all 100 | all 100 |
| Landlore Navigator + Weapons Manufacturing | 4 | 90 78 69 66 60 52 45 42 38 34 30 26 | 100 100 100 99 99 98 97 95 93 91 88 85 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Landlore Navigator + Pinnacle Emissary | 4 | 100 100 100 94 82 68 58 47 35 24 17 11 | all 100 | all 100 |
| Landlore Navigator + Kappa Cannoneer | 4 | 100 100 100 100 100 100 100 99 97 93 86 78 | all 100 | all 100 |
| Landlore Navigator + Krang, Master Mind | 4 | 100 100 100 100 100 99 97 93 86 78 67 56 | all 100 | all 100 |
| Arcbound Ravager + Arcbound Ravager | 4 | 100 100 100 99 96 89 78 67 55 42 31 21 | 100 100 100 100 100 100 100 100 99 97 94 90 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Arcbound Ravager + Weapons Manufacturing | 4 | 100 100 100 100 100 100 100 99 99 98 97 95 | all 100 | all 100 |
| Arcbound Ravager + Pinnacle Emissary | 4 | 100 100 100 100 100 100 100 99 97 94 89 82 | all 100 | all 100 |
| Arcbound Ravager + Kappa Cannoneer | 4 | 100 100 100 100 100 100 100 100 100 99 99 97 | all 100 | all 100 |
| Arcbound Ravager + Krang, Master Mind | 4 | 100 100 100 100 100 100 100 99 99 96 96 87 | all 100 | all 100 |
| Weapons Manufacturing + Weapons Manufacturing | 4 | 67 67 47 47 47 47 42 42 41 41 39 39 | 97 93 89 88 85 80 77 76 74 72 71 70 | 99 99 97 97 96 95 94 94 92 91 90 89 |
| Weapons Manufacturing + Pinnacle Emissary | 4 | 100 86 75 71 69 59 51 47 44 39 35 31 | 100 100 100 100 100 100 99 98 97 95 93 91 | all 100 |
| Weapons Manufacturing + Kappa Cannoneer | 4 | 100 100 100 100 100 100 99 98 96 93 88 83 | all 100 | all 100 |
| Weapons Manufacturing + Krang, Master Mind | 4 | 100 100 100 100 99 98 97 94 90 85 79 72 | all 100 | all 100 |
| Pinnacle Emissary + Pinnacle Emissary | 4 | 100 100 100 100 91 77 65 56 45 34 24 18 | all 100 | all 100 |
| Pinnacle Emissary + Kappa Cannoneer | 4 | 100 100 100 100 100 100 100 100 100 99 97 95 | all 100 | all 100 |
| Pinnacle Emissary + Krang, Master Mind | 4 | 100 100 100 100 100 100 100 100 99 98 95 90 | all 100 | all 100 |
| Kappa Cannoneer + Kappa Cannoneer | 4 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 | all 100 |
| Kappa Cannoneer + Krang, Master Mind | 4 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 | all 100 |
