# Golgari Lands: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 2.8 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/golgari_lands/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Golgari Lands - Untapped (https://moxfield.com/decks/3mKX0GyXm0GrnwdBNgbzpw), from Metaconfluence's tier list: 4 Icetill Explorer, 2 Sowing Mycospawn, 4 Wary Zone Guard, 1 Demonic Tutor, 4 Malevolent Rumble, 2 Toxic Deluge, 4 Crop Rotation, 2 Once Upon a Time, 4 Vexing Bauble, 4 Exploration, 4 Ancient Tomb, 1 Ba Sing Se, 1 Blast Zone, 1 Bojuka Bog, 1 Boseiju, Who Endures, 1 Dark Depths, 1 Field of the Dead, 2 Forest, 2 Misty Rainforest, 1 Nurturing Peatland, 1 Overgrown Tomb, 1 Snow-Covered Forest, 4 Strip Mine, 1 Thespian's Stage, 1 Underground Mortuary, 2 Verdant Catacombs, 1 Windswept Heath, 1 Wooded Foothills, 2 Yavimaya, Cradle of Growth.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 29 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 16 0 0 0 0 0 0 0 0 0 0 | 54 44 26 26 26 26 26 20 20 18 14 10 |
| 2 | normal | 6 6 0 0 0 0 0 0 0 0 0 0 | 46 37 14 14 14 14 14 11 11 11 9 8 | 80 74 64 63 61 61 59 53 51 46 42 36 |
| 3 | normal | 23 23 3 2 2 2 2 0 0 0 0 0 | 72 62 47 47 47 46 46 40 40 36 31 26 | 89 87 83 83 80 80 78 75 73 69 66 63 |
| 4 | normal | 71 58 34 26 23 17 11 6 5 3 2 1 | 91 88 81 81 77 76 72 67 63 56 51 44 | 96 96 94 94 91 90 89 87 85 84 83 81 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 24 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 14 14 0 0 0 0 0 0 0 0 0 0 | 42 42 22 22 22 22 22 15 15 12 12 9 |
| 2 | post-board | 5 5 0 0 0 0 0 0 0 0 0 0 | 37 37 12 12 12 12 12 9 9 8 8 7 | 68 68 54 54 52 52 51 43 43 36 36 29 |
| 3 | post-board | 20 20 3 2 2 2 2 0 0 0 0 0 | 60 60 41 41 41 41 40 33 33 28 28 24 | 81 81 73 73 70 70 68 63 63 57 57 52 |
| 4 | post-board | 59 59 30 21 18 12 10 4 3 2 2 1 | 82 82 70 70 67 67 64 56 55 43 42 32 | 90 90 86 86 80 80 79 77 74 73 72 71 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 29 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 16 0 0 0 0 0 0 0 0 0 0 | 54 44 26 26 26 26 26 20 20 18 14 10 |
| 2 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 40 31 7 7 7 7 7 7 7 7 7 7 | 78 71 59 59 57 56 54 48 46 41 36 30 |
| 3 | their best creature is gone | 2 2 0 0 0 0 0 0 0 0 0 0 | 59 45 25 25 25 24 24 24 24 23 23 23 | 85 81 74 74 70 69 66 62 59 54 50 45 |
| 4 | their best creature is gone | 18 12 6 4 3 2 1 1 0 0 0 0 | 68 59 41 40 36 35 31 30 27 26 24 23 | 87 86 78 78 71 70 66 62 58 55 52 48 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 29 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 16 0 0 0 0 0 0 0 0 0 0 | 54 44 26 26 26 26 26 20 20 18 14 10 |
| 2 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 40 31 7 7 7 7 7 7 7 7 7 7 | 78 70 59 59 56 56 54 48 46 41 36 30 |
| 3 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 57 44 23 23 23 23 22 22 22 22 22 22 | 85 80 73 73 69 68 65 60 57 52 48 43 |
| 4 | their best two are gone | 3 2 1 1 0 0 0 0 0 0 0 0 | 56 47 28 27 24 23 21 21 20 20 20 19 | 82 80 70 69 63 62 57 52 49 45 42 39 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 29 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 16 0 0 0 0 0 0 0 0 0 0 | 54 44 26 26 26 26 26 20 20 18 14 10 |
| 2 | 4 4 0 0 0 0 0 0 0 0 0 0 | 45 35 12 12 12 12 12 10 10 10 9 8 | 79 73 62 62 60 59 57 52 49 45 40 34 |
| 3 | 16 16 2 1 1 1 1 0 0 0 0 0 | 68 57 40 40 40 40 39 35 35 32 29 25 | 88 85 80 80 77 77 74 71 69 65 61 57 |
| 4 | 54 43 25 19 17 12 8 4 3 2 2 1 | 83 79 68 68 64 63 59 55 52 46 43 37 | 93 92 89 88 84 84 82 79 77 75 73 71 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 5.7, 4.9, 4.5, 2.5 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.3, 0.86, 1.11, 0.7 | 1.82, 1.05, 1.22, 1.0 | 1.35, 1.42, 1.28, 1.16 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Icetill Explorer | 2, x1 | 4, x1.49 | 6, x1.11 |
| Marit Lage | 14, x1 | 14, x1 | 14, x1 |
| Sowing Mycospawn | 3, x1 | 6, x0.9 | 9, x0.9 |
| Wary Zone Guard | 4.5, x1.11 | 9.5, x0.9 | 14, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.0 | 1.23 | 1.49 |
| post-board | 0.98, 1.0, 1.02, 1.0 | 0.92, 0.87, 0.89, 0.73 | 0.74, 0.7, 0.63, 0.59 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 0.1, 0.0 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Strip Mine | 0, 0, 0, 0, 0 | 42, 44, 42, 36, 27 | 46, 48, 47, 41, 33 | 51, 52, 51, 46, 38 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 32, 7, 7, 8 | 46, 36, 14, 14, 15 | 51, 40, 21, 21, 22 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 20, 24, 25, 30, 26 | 23, 27, 28, 32, 29 | 26, 30, 31, 36, 32 | 29, 32, 34, 38, 36 |
| Strip Mine | 0, 0, 0, 0, 0 | 41, 43, 41, 35, 25 | 46, 48, 46, 40, 31 | 50, 52, 50, 45, 36 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 30, 7, 7, 7 | 46, 35, 14, 14, 14 | 50, 39, 20, 20, 21 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 5, 18, 17, 13, 10 | 24, 29, 24, 18, 16 | 33, 35, 30, 24, 21 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 2 Toxic Deluge, 2 Once Upon a Time, 2 Sowing Mycospawn for 2 Disruptor Flute, 2 Faerie Macabre, 2 Veil of Summer. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Marit Lage is made as soon as they can, and attacks a turn later.
- Ba Sing Se and Boseiju only make mana.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Golgari Lands": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Golgari Lands" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | all 0 | 29 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | second | taps out | no | all 0 | 29 25 1 1 1 1 1 1 1 1 1 1 | 66 58 42 41 40 40 38 31 30 25 21 15 |
| 2 | second | taps out | no | 26 22 0 0 0 0 0 0 0 0 0 0 | 65 56 39 39 37 37 35 29 28 24 19 14 | 89 86 79 79 77 77 75 71 69 66 62 58 |
| 3 | second | taps out | no | 58 47 28 19 18 12 7 1 1 1 0 0 | 87 83 76 75 73 73 70 66 63 57 53 47 | 94 93 91 91 89 89 88 87 85 84 82 80 |
| 4 | second | taps out | no | 79 72 63 55 50 41 31 22 18 13 10 6 | 92 91 87 87 84 84 81 80 77 74 72 67 | 96 96 95 95 93 92 92 91 89 89 88 87 |
| 0 | first | taps out | no | all 0 | all 0 | 29 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | first | taps out | no | all 0 | 23 20 1 1 1 1 1 1 1 1 1 1 | 59 50 32 32 31 31 30 22 22 18 14 10 |
| 2 | first | taps out | no | 21 18 0 0 0 0 0 0 0 0 0 0 | 59 49 30 30 29 29 28 21 21 17 14 10 | 83 79 71 71 69 68 66 61 59 55 51 47 |
| 3 | first | taps out | no | 52 41 22 13 13 8 5 0 0 0 0 0 | 81 76 67 67 64 64 61 57 54 47 43 37 | 91 89 86 86 84 83 82 80 78 76 75 72 |
| 4 | first | taps out | no | 72 65 54 46 41 32 23 15 12 7 6 3 | 88 86 81 80 78 77 74 73 70 66 63 58 | 93 93 91 91 89 89 88 86 85 84 83 81 |
| 0 | second | taps out | yes | all 0 | all 0 | 24 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | second | taps out | yes | all 0 | 23 23 1 1 1 1 1 1 1 1 1 1 | 54 54 34 34 33 33 33 23 23 18 17 12 |
| 2 | second | taps out | yes | 20 20 0 0 0 0 0 0 0 0 0 0 | 53 53 32 32 31 31 30 22 21 17 17 11 | 79 79 69 69 66 66 65 59 58 53 52 47 |
| 3 | second | taps out | yes | 45 45 23 13 12 7 6 1 1 0 0 0 | 76 76 63 63 61 61 59 53 53 43 42 34 | 88 88 83 83 79 79 77 75 73 71 70 67 |
| 4 | second | taps out | yes | 66 66 52 44 37 30 23 15 11 8 6 3 | 85 85 76 76 73 73 70 67 66 60 59 51 | 92 92 89 89 84 84 83 82 80 79 77 76 |
| 0 | first | taps out | yes | all 0 | all 0 | 24 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | first | taps out | yes | all 0 | 19 19 1 1 1 1 1 1 1 1 1 1 | 47 47 28 28 27 27 26 17 17 13 13 9 |
| 2 | first | taps out | yes | 17 17 0 0 0 0 0 0 0 0 0 0 | 46 46 25 25 25 25 24 16 16 12 12 8 | 72 72 60 60 58 58 56 50 49 43 43 38 |
| 3 | first | taps out | yes | 39 39 19 9 8 5 4 0 0 0 0 0 | 69 69 55 55 53 53 52 45 45 34 34 26 | 83 83 77 77 72 72 71 68 66 63 63 60 |
| 4 | first | taps out | yes | 59 59 45 36 29 22 16 10 7 4 3 2 | 80 80 69 69 66 66 63 60 59 52 51 42 | 88 88 84 84 79 79 77 76 74 73 71 70 |

Those games don't have Marit Lage in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:

| Turns they'd had | They went | How often | 1 turn | 2 turns |
|---|---|---|---|---|
| 2 | second | 1% | all 100 | all 100 |
| 3 | second | 13% | all 100 | all 100 |
| 4 | second | 27% | all 100 | all 100 |
| 3 | first | 10% | all 100 | all 100 |
| 4 | first | 22% | all 100 | all 100 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 8 8 0 0 0 0 0 0 0 0 0 0 | 37 30 13 13 13 13 13 9 9 8 7 6 |
| nothing | 2 | all 0 | 37 30 8 8 8 8 8 8 8 8 8 8 | 74 68 56 56 53 52 50 42 40 35 33 29 |
| nothing | 3 | all 0 | 58 49 28 28 28 28 27 27 27 27 27 27 | 85 82 74 74 70 69 66 60 58 54 51 47 |
| nothing | 4 | 2 2 1 1 1 1 0 0 0 0 0 0 | 73 64 43 42 37 34 30 29 28 28 27 27 | 90 90 83 83 79 78 75 69 66 62 60 55 |
| Wary Zone Guard | 1 | 100 100 52 14 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 55 55 19 19 3 | all 100 |
| Sowing Mycospawn | 1 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 8 8 8 8 0 0 0 0 | 100 100 100 100 100 100 100 41 41 35 31 14 |
| Icetill Explorer | 1 | all 0 | 100 100 29 29 27 23 3 3 3 3 3 3 | 100 100 100 100 80 80 72 63 49 49 47 46 |
| Marit Lage | 1 | all 100 | all 100 | all 100 |
| Wary Zone Guard | 2 | 100 100 52 14 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 71 71 45 41 22 | all 100 |
| Sowing Mycospawn | 2 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 41 41 36 32 8 8 8 8 | 100 100 100 100 100 100 100 78 78 71 68 55 |
| Icetill Explorer | 2 | all 0 | 100 100 63 63 55 43 18 18 17 17 16 16 | 100 100 100 100 88 88 84 82 73 73 69 68 |
| Marit Lage | 2 | all 100 | all 100 | all 100 |
| Wary Zone Guard | 3 | 100 100 52 14 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 82 82 65 60 44 | all 100 |
| Sowing Mycospawn | 3 | 100 0 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 65 65 56 51 27 27 27 27 | 100 100 100 100 100 100 100 87 87 82 81 71 |
| Icetill Explorer | 3 | all 0 | 100 100 76 76 68 58 35 35 34 32 31 31 | 100 100 100 100 91 91 89 88 82 81 78 77 |
| Marit Lage | 3 | all 100 | all 100 | all 100 |
| Wary Zone Guard | 4 | 100 100 52 17 2 2 1 1 1 1 0 0 | 100 100 100 100 100 100 100 91 91 79 74 58 | all 100 |
| Sowing Mycospawn | 4 | 100 3 3 2 2 1 1 1 1 0 0 0 | 100 100 100 100 82 82 68 63 40 40 34 32 | 100 100 100 100 100 100 100 92 92 89 89 80 |
| Icetill Explorer | 4 | 3 3 2 2 1 1 1 1 0 0 0 0 | 100 100 85 85 76 68 50 48 41 38 32 32 | 100 100 100 100 93 93 92 91 85 85 81 81 |
| Marit Lage | 4 | all 100 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 1 | 100 100 100 100 100 100 77 40 13 2 0 0 | all 100 | all 100 |
| Wary Zone Guard + Sowing Mycospawn | 1 | 100 100 100 100 100 52 14 0 0 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Icetill Explorer | 1 | 100 100 100 100 51 15 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 100 63 | all 100 |
| Wary Zone Guard + Marit Lage | 1 | all 100 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 1 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 8 8 | all 100 |
| Sowing Mycospawn + Icetill Explorer | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 28 28 26 24 | all 100 |
| Sowing Mycospawn + Marit Lage | 1 | all 100 | all 100 | all 100 |
| Icetill Explorer + Icetill Explorer | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 51 51 46 36 9 9 | 100 100 100 100 100 100 100 100 100 100 85 85 |
| Icetill Explorer + Marit Lage | 1 | all 100 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 2 | 100 100 100 100 100 100 76 41 12 2 0 0 | all 100 | all 100 |
| Wary Zone Guard + Sowing Mycospawn | 2 | 100 100 100 100 100 52 14 0 0 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Icetill Explorer | 2 | 100 100 100 100 52 14 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 100 81 | all 100 |
| Wary Zone Guard + Marit Lage | 2 | all 100 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 39 39 | all 100 |
| Sowing Mycospawn + Icetill Explorer | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 61 61 52 46 | all 100 |
| Sowing Mycospawn + Marit Lage | 2 | all 100 | all 100 | all 100 |
| Icetill Explorer + Icetill Explorer | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 71 71 64 52 26 26 | 100 100 100 100 100 100 100 100 100 100 89 89 |
| Icetill Explorer + Marit Lage | 2 | all 100 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 3 | 100 100 100 100 100 100 76 40 12 2 0 0 | all 100 | all 100 |
| Wary Zone Guard + Sowing Mycospawn | 3 | 100 100 100 100 100 52 15 0 0 0 0 0 | all 100 | all 100 |
| Wary Zone Guard + Icetill Explorer | 3 | 100 100 100 100 51 14 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 100 87 | all 100 |
| Wary Zone Guard + Marit Lage | 3 | all 100 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 62 62 | all 100 |
| Sowing Mycospawn + Icetill Explorer | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 74 74 64 58 | all 100 |
| Sowing Mycospawn + Marit Lage | 3 | all 100 | all 100 | all 100 |
| Icetill Explorer + Icetill Explorer | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 78 78 72 62 43 42 | 100 100 100 100 100 100 100 100 100 100 91 91 |
| Icetill Explorer + Marit Lage | 3 | all 100 | all 100 | all 100 |
| Wary Zone Guard + Wary Zone Guard | 4 | 100 100 100 100 100 100 78 43 16 4 2 1 | all 100 | all 100 |
| Wary Zone Guard + Sowing Mycospawn | 4 | 100 100 100 100 100 53 17 2 2 1 1 1 | all 100 | all 100 |
| Wary Zone Guard + Icetill Explorer | 4 | 100 100 100 100 53 17 3 2 1 1 1 1 | 100 100 100 100 100 100 100 100 100 100 100 91 | all 100 |
| Wary Zone Guard + Marit Lage | 4 | all 100 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 4 | 100 100 100 100 4 4 2 2 1 1 1 1 | 100 100 100 100 100 100 100 100 100 100 80 80 | all 100 |
| Sowing Mycospawn + Icetill Explorer | 4 | 100 100 100 3 3 2 2 1 1 1 1 0 | 100 100 100 100 100 100 100 100 83 83 72 68 | all 100 |
| Sowing Mycospawn + Marit Lage | 4 | all 100 | all 100 | all 100 |
| Icetill Explorer + Icetill Explorer | 4 | 100 100 3 3 2 2 1 1 1 1 0 0 | 100 100 100 100 100 100 84 84 78 71 53 52 | 100 100 100 100 100 100 100 100 100 100 92 92 |
| Icetill Explorer + Marit Lage | 4 | all 100 | all 100 | all 100 |
