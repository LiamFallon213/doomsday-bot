# Simic Nadu: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 2.6 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/simic_nadu/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Simic Nadu - Trail (https://moxfield.com/decks/5B0NSpLlDEi-rucZCRsoKw), from Metaconfluence's tier list: 4 Badgermole Cub, 1 Bristly Bill, Spine Sower, 1 Craterhoof Behemoth, 4 Deathrite Shaman, 4 Delighted Halfling, 4 Nadu, Winged Wisdom, 1 Atraxa, Grand Unifier, 1 Springheart Nantuko, 4 Green Sun's Zenith, 4 Natural Order, 2 Legolas's Quick Reflexes, 4 Once Upon a Time, 4 Lightning Greaves, 2 Breeding Pool, 6 Forest, 1 Hedge Maze, 4 Misty Rainforest, 1 Overgrown Tomb, 2 Petrified Hamlet, 4 Verdant Catacombs, 2 Yavimaya, Cradle of Growth.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 92 87 73 58 39 33 26 26 25 24 20 19 |
| 1 | normal | 6 4 2 2 1 1 1 1 1 1 1 1 | 90 85 70 56 38 33 26 25 24 23 19 18 | 99 98 97 96 93 91 86 81 70 66 61 57 |
| 2 | normal | 90 78 57 40 34 27 26 26 24 23 19 14 | 99 98 97 96 93 91 84 74 69 65 60 56 | 100 100 100 100 99 99 98 98 97 97 96 95 |
| 3 | normal | 97 94 88 81 69 57 46 39 34 30 27 26 | 99 99 99 98 98 97 95 93 91 89 86 84 | 100 100 100 100 99 99 99 99 99 98 98 97 |
| 4 | normal | 99 98 96 92 88 83 78 74 69 65 61 58 | 100 100 100 99 99 99 98 98 97 96 95 94 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 86 79 65 50 34 29 23 23 21 20 16 15 |
| 1 | post-board | 7 6 3 2 2 2 1 1 1 1 1 1 | 84 77 63 50 35 30 24 23 22 21 16 16 | 98 96 93 91 86 82 77 72 61 57 52 49 |
| 2 | post-board | 83 70 51 36 31 24 23 23 20 20 16 11 | 98 97 94 91 86 84 75 64 60 56 51 47 | 100 99 99 99 98 98 97 95 94 92 91 90 |
| 3 | post-board | 96 89 79 71 58 44 35 31 25 23 21 20 | 99 99 98 98 97 95 92 87 83 80 77 74 | 100 100 100 100 99 99 99 99 98 98 97 96 |
| 4 | post-board | 99 98 95 91 85 78 73 69 63 60 56 53 | 100 100 100 99 99 99 98 97 96 95 94 92 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 92 87 73 58 39 33 26 26 25 24 20 19 |
| 1 | their best creature is gone | 2 1 1 0 0 0 0 0 0 0 0 0 | 67 62 33 26 18 18 3 3 2 2 2 1 | 95 93 89 84 77 71 62 54 34 29 26 24 |
| 2 | their best creature is gone | 38 24 21 20 15 7 6 6 4 4 2 2 | 94 90 82 74 62 51 40 30 28 27 25 24 | 98 98 97 96 95 93 90 86 82 79 75 72 |
| 3 | their best creature is gone | 79 68 52 39 31 23 19 16 15 15 14 13 | 96 95 92 89 84 80 75 70 64 60 55 52 | 99 98 98 98 96 95 95 93 91 90 88 86 |
| 4 | their best creature is gone | 88 84 78 72 66 60 55 51 49 47 46 45 | 98 98 96 95 92 91 89 88 85 83 80 79 | 100 99 99 99 99 98 98 97 97 96 95 95 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 92 87 73 58 39 33 26 26 25 24 20 19 |
| 1 | their best two are gone | 1 0 0 0 0 0 0 0 0 0 0 0 | 64 59 31 25 17 16 2 2 0 0 0 0 | 94 91 87 82 74 69 60 52 32 27 24 23 |
| 2 | their best two are gone | 10 7 6 6 4 1 1 1 1 1 1 1 | 82 76 62 50 37 28 21 16 14 13 12 11 | 96 93 91 89 86 82 77 71 64 57 53 50 |
| 3 | their best two are gone | 50 33 24 16 11 8 6 6 5 5 4 4 | 90 86 78 71 60 53 46 41 37 33 30 28 | 97 95 93 92 90 87 84 81 77 73 69 66 |
| 4 | their best two are gone | 77 68 60 54 48 44 42 40 38 37 35 34 | 96 95 91 89 84 82 78 76 73 70 67 65 | 99 98 97 97 96 95 94 93 91 90 89 87 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 92 87 73 58 39 33 26 26 25 24 20 19 |
| 1 | 5 3 2 1 1 1 1 1 1 1 1 0 | 83 78 59 47 32 28 19 19 18 16 14 13 | 98 97 94 92 88 85 79 73 59 54 50 47 |
| 2 | 73 61 45 33 28 21 20 20 18 17 14 11 | 97 95 92 88 83 78 70 60 56 53 49 45 | 99 99 98 98 97 97 95 94 92 90 89 87 |
| 3 | 90 85 76 67 57 46 37 32 28 25 23 21 | 98 98 96 95 92 91 87 85 81 79 76 73 | 99 99 99 99 98 98 97 97 96 95 94 93 |
| 4 | 95 93 90 85 80 75 71 66 62 59 56 54 | 99 99 98 98 97 96 95 94 93 92 90 89 | 100 100 100 99 99 99 99 99 98 98 98 97 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 5.7, 4.4, 3.2, 4.7 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.3, 0.7, 0.64, 1.35 | 0.67, 0.52, 0.58, 1.11 | 0.58, 0.58, 0.52, 0.95 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Atraxa, Grand Unifier | 7, x1.11 | 14, x1 | 14, x1 |
| Badgermole Cub | 2.5, x3.67 | 5.5, x3.67 | 9.5, x2.72 |
| Bristly Bill, Spine Sower | 3.5, x1.65 | 5.5, x4.95 | 6.5, x8.17 |
| Deathrite Shaman | 1, x1.49 | 2, x1.35 | 3, x1.22 |
| Delighted Halfling | 1, x1.65 | 1.5, x2.23 | 3.5, x1.49 |
| Nadu, Winged Wisdom | 3, x3 | 5.5, x3 | 9.5, x1.35 |
| Springheart Nantuko | 1.5, x1.65 | 3, x2.72 | 4.5, x3.67 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.3 | 1.52 | 1.82 |
| post-board | 1.0, 1.02, 1.0, 0.98 | 0.92, 0.94, 0.9, 0.87 | 0.84, 0.89, 0.85, 0.87 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 3.4, 0.2 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Endurance | 0, 0, 0, 35, 42 | 0, 0, 33, 28, 50 | 0, 31, 37, 29, 25 | 36, 35, 36, 23, 16 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 0, 35, 31, 19, 39 | 37, 41, 44, 38, 58 | 42, 52, 59, 52, 68 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 2 Legolas's Quick Reflexes, 1 Springheart Nantuko, 1 Bristly Bill, Spine Sower, 3 Once Upon a Time for 3 Disruptor Flute, 4 Endurance. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Springheart Nantuko only makes 1/1 Insects. It never copies a creature.
- Creatures given haste by Lightning Greaves don't tap for mana that turn, so the longest turns are a little short.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Simic Nadu": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Simic Nadu" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | all 0 | 92 87 73 58 39 33 26 26 25 24 20 19 |
| 1 | second | taps out | no | all 0 | 92 87 74 58 39 33 26 26 25 24 19 19 | 99 99 98 97 94 93 89 84 74 69 64 60 |
| 2 | second | taps out | no | 91 79 58 40 34 27 27 27 24 24 20 15 | 99 99 98 97 94 93 86 76 71 67 62 58 | 100 100 100 100 99 99 99 98 98 97 97 96 |
| 3 | second | taps out | no | 98 96 92 86 77 68 59 53 48 45 41 39 | 100 100 99 99 98 98 97 96 94 93 91 89 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| 4 | second | taps out | no | 99 98 96 92 87 81 74 66 59 52 47 44 | 100 100 99 99 99 99 98 98 96 96 94 93 | 100 100 100 100 100 100 100 100 99 99 99 99 |
| 0 | first | taps out | no | all 0 | all 0 | 92 87 74 58 39 33 26 26 25 24 20 19 |
| 1 | first | taps out | no | all 0 | 88 82 64 49 31 26 20 20 19 18 14 14 | 99 98 96 94 91 88 83 76 64 59 53 49 |
| 2 | first | taps out | no | 86 73 48 32 27 20 20 20 18 18 15 9 | 98 97 95 94 90 87 79 67 61 56 52 47 | 100 99 99 99 99 98 97 96 96 95 93 92 |
| 3 | first | taps out | no | 96 93 87 79 67 56 47 42 38 36 34 32 | 99 99 99 98 97 96 94 92 90 88 85 83 | 100 100 100 99 99 99 99 99 98 98 97 97 |
| 4 | first | taps out | no | 98 96 93 88 81 73 65 57 50 44 40 37 | 99 99 99 99 98 98 97 96 94 93 91 90 | 100 100 100 100 100 99 99 99 99 99 98 98 |
| 0 | second | taps out | yes | all 0 | all 0 | 85 79 65 50 34 29 23 23 21 20 16 15 |
| 1 | second | taps out | yes | all 0 | 86 80 66 51 34 30 23 23 22 21 16 16 | 99 97 94 92 88 85 80 75 64 59 55 51 |
| 2 | second | taps out | yes | 84 70 51 35 31 24 24 24 20 20 17 11 | 99 97 94 92 87 85 76 65 61 57 52 48 | 100 100 99 99 99 98 97 96 94 93 92 91 |
| 3 | second | taps out | yes | 96 92 83 77 65 53 46 42 37 35 33 31 | 99 99 99 98 97 96 94 90 88 85 83 80 | 100 100 100 100 100 99 99 99 99 98 98 97 |
| 4 | second | taps out | yes | 98 97 94 90 83 75 68 61 54 48 44 40 | 100 99 99 99 99 98 97 97 95 94 93 91 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| 0 | first | taps out | yes | all 0 | all 0 | 86 80 65 51 34 29 23 23 22 21 16 16 |
| 1 | first | taps out | yes | all 0 | 80 73 57 42 27 23 17 17 16 15 11 11 | 98 95 91 88 82 79 73 66 55 49 44 41 |
| 2 | first | taps out | yes | 78 63 41 28 23 18 18 18 15 15 12 7 | 97 94 91 88 82 78 68 56 51 47 42 38 | 99 99 98 98 97 96 95 93 91 89 87 85 |
| 3 | first | taps out | yes | 94 87 77 69 56 44 36 33 29 28 26 25 | 99 98 97 97 95 94 90 86 82 79 76 73 | 100 99 99 99 99 99 98 98 97 97 96 95 |
| 4 | first | taps out | yes | 97 95 91 86 77 67 60 53 45 40 37 33 | 99 99 99 98 98 97 96 95 93 91 89 87 | 100 100 100 100 99 99 99 99 99 98 98 98 |

Those games don't have Atraxa in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:

| Turns they'd had | They went | How often | 1 turn | 2 turns |
|---|---|---|---|---|
| 3 | second | 36% | 100 100 100 100 100 99 89 71 67 58 51 48 | all 100 |
| 4 | second | 55% | 100 100 100 100 100 100 99 97 96 94 90 88 | all 100 |
| 3 | first | 33% | 100 100 100 100 100 98 85 66 62 52 46 43 | all 100 |
| 4 | first | 48% | 100 100 100 100 100 100 98 96 94 91 87 84 | all 100 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 42 36 16 14 7 6 1 1 0 0 0 0 | 88 82 74 65 53 45 34 28 17 14 12 11 |
| nothing | 2 | all 0 | 53 46 25 19 11 10 4 4 2 2 2 2 | 88 84 78 71 63 55 46 39 29 24 22 21 |
| nothing | 3 | all 0 | 66 58 40 29 19 17 11 11 9 8 7 7 | 92 90 86 82 76 70 61 56 47 40 37 36 |
| nothing | 4 | 5 4 4 4 2 1 1 1 1 1 0 0 | 86 81 71 60 50 47 42 40 37 34 32 30 | 96 96 95 93 91 88 85 81 76 72 69 67 |
| Deathrite Shaman | 1 | all 0 | 93 77 62 44 25 19 18 18 16 13 10 9 | 100 98 96 94 89 84 78 68 60 53 45 40 |
| Badgermole Cub | 1 | 100 39 24 24 24 0 0 0 0 0 0 0 | 100 100 100 99 93 87 72 36 24 22 22 20 | 100 100 100 100 100 100 100 99 97 95 94 92 |
| Delighted Halfling | 1 | all 0 | 92 80 66 48 30 24 24 24 22 20 16 15 | 100 98 96 94 91 88 83 74 67 60 54 50 |
| Nadu, Winged Wisdom | 1 | 100 29 3 2 1 1 0 0 0 0 0 0 | 100 100 100 100 92 67 50 40 24 21 21 20 | 100 100 100 100 100 100 100 98 96 91 86 82 |
| Bristly Bill, Spine Sower | 1 | 92 69 30 12 6 3 2 1 0 0 0 0 | 100 100 99 96 93 86 77 67 54 42 34 26 | 100 100 100 100 100 99 98 97 96 95 93 90 |
| Springheart Nantuko | 1 | 24 12 8 7 6 6 5 4 3 1 0 0 | 98 92 80 68 58 46 34 29 26 24 23 22 | 100 99 98 98 96 94 92 89 86 82 78 73 |
| Atraxa, Grand Unifier | 1 | 100 100 100 100 100 29 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman | 2 | 9 6 6 6 0 0 0 0 0 0 0 0 | 93 81 69 57 39 29 22 21 21 17 16 14 | 100 98 97 94 90 86 82 76 69 62 56 51 |
| Badgermole Cub | 2 | 100 50 26 25 25 5 5 5 5 5 5 0 | 100 100 100 99 94 88 79 53 38 34 33 31 | 100 100 100 100 100 100 100 99 98 97 95 93 |
| Delighted Halfling | 2 | 10 10 10 10 0 0 0 0 0 0 0 0 | 93 83 74 59 41 32 24 22 21 20 17 16 | 100 98 97 95 92 89 85 79 75 69 64 60 |
| Nadu, Winged Wisdom | 2 | 100 43 7 4 1 1 1 0 0 0 0 0 | 100 100 100 100 95 75 62 53 41 36 35 34 | 100 100 100 100 100 100 100 99 97 94 89 85 |
| Bristly Bill, Spine Sower | 2 | 94 74 33 13 7 4 2 1 0 0 0 0 | 100 100 99 96 94 89 83 75 64 53 44 37 | 100 100 100 100 100 99 99 98 97 96 94 92 |
| Springheart Nantuko | 2 | 25 13 8 7 6 6 5 5 4 2 1 1 | 98 94 85 76 67 55 44 38 34 32 30 29 | 100 99 99 98 97 96 94 92 90 87 84 79 |
| Atraxa, Grand Unifier | 2 | 100 100 100 100 100 36 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman | 3 | 21 15 15 15 2 0 0 0 0 0 0 0 | 95 87 79 70 53 42 32 27 25 23 22 20 | 100 99 97 96 93 90 87 84 80 76 71 66 |
| Badgermole Cub | 3 | 100 59 28 27 27 13 13 13 12 12 12 3 | 100 100 100 100 96 91 84 67 53 49 47 44 | 100 100 100 100 100 100 100 99 99 97 96 94 |
| Delighted Halfling | 3 | 19 18 18 18 2 0 0 0 0 0 0 0 | 94 87 80 70 54 45 33 29 27 25 24 23 | 100 99 98 96 94 92 89 86 83 78 73 70 |
| Nadu, Winged Wisdom | 3 | 100 60 19 14 3 3 2 2 2 2 1 1 | 100 100 100 100 96 85 75 67 58 52 48 47 | 100 100 100 100 100 100 100 99 97 95 93 90 |
| Bristly Bill, Spine Sower | 3 | 95 76 41 20 8 4 2 1 1 0 0 0 | 100 100 99 97 96 93 86 77 69 59 51 43 | 100 100 100 100 100 99 99 99 98 97 96 95 |
| Springheart Nantuko | 3 | 34 21 15 14 13 10 8 7 6 5 3 3 | 99 96 90 83 77 69 59 51 45 42 39 38 | 100 100 99 99 98 97 96 95 93 91 88 85 |
| Atraxa, Grand Unifier | 3 | 100 100 100 100 100 45 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 99 98 98 | all 100 |
| Deathrite Shaman | 4 | 47 32 29 29 17 10 9 9 6 6 3 3 | 99 97 94 89 81 73 64 58 54 50 48 46 | 100 100 99 99 98 97 97 96 94 91 89 86 |
| Badgermole Cub | 4 | 100 73 42 35 34 29 29 29 26 26 26 17 | 100 100 100 100 99 96 92 87 79 75 72 68 | 100 100 100 100 100 100 100 100 99 99 98 96 |
| Delighted Halfling | 4 | 38 30 28 28 18 10 9 8 7 7 3 3 | 98 96 92 87 79 72 65 58 54 52 50 48 | 100 100 99 99 98 97 96 95 93 91 89 86 |
| Nadu, Winged Wisdom | 4 | 100 85 57 43 26 23 22 22 21 21 13 13 | 100 100 100 100 99 96 91 87 82 79 76 75 | 100 100 100 100 100 100 100 100 99 99 98 97 |
| Bristly Bill, Spine Sower | 4 | 97 86 63 42 23 17 12 10 9 8 5 3 | 100 100 100 99 99 98 93 88 84 78 72 66 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| Springheart Nantuko | 4 | 58 41 33 30 28 25 20 18 17 16 13 13 | 100 99 97 94 90 86 79 73 68 64 61 58 | 100 100 100 100 100 99 99 98 98 97 96 94 |
| Atraxa, Grand Unifier | 4 | 100 100 100 100 100 69 23 13 11 11 10 10 | 100 100 100 100 100 100 100 100 100 98 97 97 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 1 | 48 0 0 0 0 0 0 0 0 0 0 0 | 100 99 92 76 64 45 24 21 21 20 17 16 | 100 100 100 100 98 96 93 89 84 79 71 64 |
| Deathrite Shaman + Badgermole Cub | 1 | 100 100 60 28 28 28 28 28 28 28 28 16 | 100 100 100 100 100 100 96 91 82 71 61 56 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Deathrite Shaman + Delighted Halfling | 1 | 57 16 16 16 16 0 0 0 0 0 0 0 | 100 99 94 86 75 54 41 31 27 26 25 24 | 100 100 100 100 99 98 96 94 92 88 83 78 |
| Deathrite Shaman + Nadu, Winged Wisdom | 1 | 100 100 56 5 3 2 1 1 1 1 0 0 | 100 100 100 100 100 100 96 85 76 65 51 48 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Deathrite Shaman + Bristly Bill, Spine Sower | 1 | 100 95 78 40 14 8 4 2 1 1 0 0 | 100 100 100 100 99 97 95 90 85 78 67 57 | 100 100 100 100 100 100 100 99 99 99 98 97 |
| Deathrite Shaman + Springheart Nantuko | 1 | 66 26 14 8 7 6 6 5 4 4 2 0 | 100 100 99 96 89 79 69 55 44 39 36 34 | 100 100 100 100 100 99 99 98 97 96 93 91 |
| Deathrite Shaman + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 48 0 0 0 0 0 | all 100 | all 100 |
| Badgermole Cub + Badgermole Cub | 1 | 100 100 100 100 51 39 39 39 39 39 39 39 | 100 100 100 100 100 100 100 100 100 99 95 91 | all 100 |
| Badgermole Cub + Delighted Halfling | 1 | 100 100 46 28 28 28 28 28 28 28 28 21 | 100 100 100 100 100 99 94 89 80 72 66 59 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Badgermole Cub + Nadu, Winged Wisdom | 1 | 100 100 100 99 49 31 30 29 28 28 28 28 | 100 100 100 100 100 100 100 100 100 99 96 92 | all 100 |
| Badgermole Cub + Bristly Bill, Spine Sower | 1 | 100 100 100 94 78 46 34 30 28 27 26 20 | 100 100 100 100 100 100 100 100 99 99 98 96 | all 100 |
| Badgermole Cub + Springheart Nantuko | 1 | 100 100 63 42 33 30 29 29 28 28 28 27 | 100 100 100 100 100 100 100 98 93 89 82 72 | all 100 |
| Badgermole Cub + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 100 100 43 26 25 25 | all 100 | all 100 |
| Delighted Halfling + Delighted Halfling | 1 | 44 24 24 24 24 0 0 0 0 0 0 0 | 99 98 92 86 74 55 46 34 32 32 32 30 | 100 100 100 100 98 97 95 94 91 88 85 80 |
| Delighted Halfling + Nadu, Winged Wisdom | 1 | 100 100 33 5 4 2 2 2 2 2 1 1 | 100 100 100 100 100 99 95 86 80 69 57 55 | 100 100 100 100 100 100 100 100 100 99 98 97 |
| Delighted Halfling + Bristly Bill, Spine Sower | 1 | 100 93 72 32 13 7 4 2 1 0 0 0 | 100 100 100 100 99 98 96 93 90 84 73 64 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Delighted Halfling + Springheart Nantuko | 1 | 54 23 11 7 6 6 5 5 4 3 1 0 | 100 100 99 96 91 83 74 63 53 47 44 43 | 100 100 100 100 100 100 99 99 98 97 96 94 |
| Delighted Halfling + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 27 0 0 0 0 0 | all 100 | all 100 |
| Nadu, Winged Wisdom + Bristly Bill, Spine Sower | 1 | 100 100 100 94 78 46 26 17 11 6 4 2 | 100 100 100 100 100 100 100 100 99 97 96 93 | all 100 |
| Nadu, Winged Wisdom + Springheart Nantuko | 1 | 100 100 67 42 31 25 21 20 19 19 18 17 | 100 100 100 100 100 100 99 97 90 82 75 67 | all 100 |
| Nadu, Winged Wisdom + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 100 100 34 4 3 2 | all 100 | all 100 |
| Bristly Bill, Spine Sower + Springheart Nantuko | 1 | 100 96 82 52 30 19 12 10 8 7 6 5 | 100 100 100 100 99 98 97 95 91 86 82 75 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Bristly Bill, Spine Sower + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 100 93 72 31 12 7 | all 100 | all 100 |
| Springheart Nantuko + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 55 24 11 7 6 5 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 2 | 53 14 11 11 11 7 7 7 0 0 0 0 | 100 100 93 81 71 58 40 31 27 26 23 22 | 100 100 100 100 99 97 94 91 88 84 78 72 |
| Deathrite Shaman + Badgermole Cub | 2 | 100 100 61 32 29 29 29 29 28 28 28 17 | 100 100 100 100 100 99 96 91 84 74 66 60 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Deathrite Shaman + Delighted Halfling | 2 | 58 23 20 20 20 11 11 11 0 0 0 0 | 100 99 95 88 79 64 52 43 38 36 35 35 | 100 100 100 100 99 98 97 95 93 90 86 82 |
| Deathrite Shaman + Nadu, Winged Wisdom | 2 | 100 100 58 19 13 11 11 11 11 10 3 3 | 100 100 100 100 100 100 96 87 80 74 62 57 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Deathrite Shaman + Bristly Bill, Spine Sower | 2 | 100 94 77 43 20 14 10 8 7 7 5 1 | 100 100 100 100 99 97 96 92 88 82 72 63 | 100 100 100 100 100 100 100 100 100 99 98 98 |
| Deathrite Shaman + Springheart Nantuko | 2 | 68 34 21 16 14 13 13 12 12 11 7 6 | 100 100 99 96 91 83 75 64 54 49 44 42 | 100 100 100 100 100 100 99 99 98 97 95 93 |
| Deathrite Shaman + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 48 10 7 7 7 7 | all 100 | all 100 |
| Badgermole Cub + Badgermole Cub | 2 | 100 100 100 100 58 48 48 48 48 48 48 48 | 100 100 100 100 100 100 100 100 100 100 96 92 | all 100 |
| Badgermole Cub + Delighted Halfling | 2 | 100 100 55 32 31 31 31 31 31 31 31 25 | 100 100 100 100 100 99 96 92 85 78 71 65 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Badgermole Cub + Nadu, Winged Wisdom | 2 | 100 100 100 100 58 35 32 31 30 30 30 29 | 100 100 100 100 100 100 100 100 100 99 96 92 | all 100 |
| Badgermole Cub + Bristly Bill, Spine Sower | 2 | 100 100 100 94 80 51 36 31 28 27 26 20 | 100 100 100 100 100 100 100 100 100 99 98 96 | all 100 |
| Badgermole Cub + Springheart Nantuko | 2 | 100 100 69 47 38 34 33 33 33 32 32 30 | 100 100 100 100 100 100 100 98 94 90 83 75 | all 100 |
| Badgermole Cub + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 100 100 52 28 28 28 | all 100 | all 100 |
| Delighted Halfling + Delighted Halfling | 2 | 54 24 24 24 24 10 10 10 0 0 0 0 | 100 99 94 88 78 64 53 45 40 39 38 38 | 100 100 100 100 99 98 96 95 93 91 88 83 |
| Delighted Halfling + Nadu, Winged Wisdom | 2 | 100 100 51 20 17 16 16 15 15 15 5 5 | 100 100 100 100 100 99 95 88 83 76 66 62 | 100 100 100 100 100 100 100 100 100 100 99 97 |
| Delighted Halfling + Bristly Bill, Spine Sower | 2 | 100 93 76 42 23 17 14 12 11 11 7 2 | 100 100 100 100 99 98 97 94 90 86 77 69 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Delighted Halfling + Springheart Nantuko | 2 | 63 31 21 17 16 15 15 15 14 13 9 8 | 100 100 99 97 92 86 79 69 59 55 51 49 | 100 100 100 100 100 100 100 99 99 98 97 95 |
| Delighted Halfling + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 43 10 10 10 10 10 | all 100 | all 100 |
| Nadu, Winged Wisdom + Bristly Bill, Spine Sower | 2 | 100 100 100 95 82 54 35 25 19 13 10 7 | 100 100 100 100 100 100 100 100 99 98 97 95 | all 100 |
| Nadu, Winged Wisdom + Springheart Nantuko | 2 | 100 100 74 49 40 34 30 29 28 27 26 25 | 100 100 100 100 100 100 99 98 93 87 81 75 | all 100 |
| Nadu, Winged Wisdom + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 100 100 49 11 7 5 | all 100 | all 100 |
| Bristly Bill, Spine Sower + Springheart Nantuko | 2 | 100 96 82 54 31 20 14 10 9 7 6 5 | 100 100 100 100 100 98 97 95 92 89 85 79 | 100 100 100 100 100 100 100 100 99 99 99 98 |
| Bristly Bill, Spine Sower + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 100 93 73 35 14 7 | all 100 | all 100 |
| Springheart Nantuko + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 60 25 13 8 7 6 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 3 | 65 26 19 19 19 16 16 15 3 3 1 1 | 100 100 95 87 79 70 56 47 41 37 35 34 | 100 100 100 100 99 98 96 94 91 89 85 81 |
| Deathrite Shaman + Badgermole Cub | 3 | 100 100 68 39 32 32 32 32 32 32 32 25 | 100 100 100 100 100 100 97 94 88 81 74 70 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Deathrite Shaman + Delighted Halfling | 3 | 68 31 25 25 25 19 19 18 4 4 2 2 | 100 99 96 90 84 75 64 56 49 46 44 43 | 100 100 100 100 99 98 97 96 94 92 90 86 |
| Deathrite Shaman + Nadu, Winged Wisdom | 3 | 100 100 73 39 28 25 24 24 23 23 10 10 | 100 100 100 100 100 100 97 92 87 83 76 72 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Deathrite Shaman + Bristly Bill, Spine Sower | 3 | 100 96 83 55 33 24 20 18 17 16 10 5 | 100 100 100 100 100 98 97 95 91 87 81 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Deathrite Shaman + Springheart Nantuko | 3 | 76 46 30 24 22 22 21 21 20 19 14 13 | 100 100 99 97 93 88 82 74 65 59 54 52 | 100 100 100 100 100 100 99 99 99 98 97 95 |
| Deathrite Shaman + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 61 23 17 17 17 17 | all 100 | all 100 |
| Badgermole Cub + Badgermole Cub | 3 | 100 100 100 100 67 57 57 57 57 57 57 56 | 100 100 100 100 100 100 100 100 100 100 97 94 | all 100 |
| Badgermole Cub + Delighted Halfling | 3 | 100 100 64 36 35 35 35 35 35 35 35 31 | 100 100 100 100 100 100 98 94 89 84 78 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Badgermole Cub + Nadu, Winged Wisdom | 3 | 100 100 100 100 72 46 41 40 39 38 38 38 | 100 100 100 100 100 100 100 100 100 99 97 95 | all 100 |
| Badgermole Cub + Bristly Bill, Spine Sower | 3 | 100 100 100 97 84 59 42 37 33 32 30 24 | 100 100 100 100 100 100 100 100 100 99 99 98 | all 100 |
| Badgermole Cub + Springheart Nantuko | 3 | 100 100 77 52 42 38 36 36 36 35 35 33 | 100 100 100 100 100 100 100 99 96 93 89 82 | all 100 |
| Badgermole Cub + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 100 100 61 30 29 29 | all 100 | all 100 |
| Delighted Halfling + Delighted Halfling | 3 | 61 28 27 27 27 19 19 19 4 4 2 2 | 100 99 95 90 84 73 65 57 50 48 47 47 | 100 100 100 100 99 98 97 96 94 93 91 87 |
| Delighted Halfling + Nadu, Winged Wisdom | 3 | 100 100 71 39 32 30 30 30 29 29 15 14 | 100 100 100 100 100 100 96 92 89 85 77 73 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Delighted Halfling + Bristly Bill, Spine Sower | 3 | 100 96 81 52 33 28 24 22 21 20 13 6 | 100 100 100 100 100 99 98 97 94 90 83 76 | all 100 |
| Delighted Halfling + Springheart Nantuko | 3 | 74 43 32 27 26 25 25 25 24 23 17 16 | 100 100 99 98 95 90 84 77 68 63 58 56 | 100 100 100 100 100 100 100 99 99 98 98 97 |
| Delighted Halfling + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 56 21 20 20 20 20 | all 100 | all 100 |
| Nadu, Winged Wisdom + Bristly Bill, Spine Sower | 3 | 100 100 100 97 87 66 50 40 33 27 22 17 | 100 100 100 100 100 100 100 100 100 99 98 97 | all 100 |
| Nadu, Winged Wisdom + Springheart Nantuko | 3 | 100 100 83 63 55 48 44 42 41 41 40 40 | 100 100 100 100 100 100 99 98 95 91 87 83 | all 100 |
| Nadu, Winged Wisdom + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 100 100 65 26 19 16 | all 100 | all 100 |
| Bristly Bill, Spine Sower + Springheart Nantuko | 3 | 100 97 86 60 38 28 21 18 16 15 14 13 | 100 100 100 100 99 99 98 97 95 92 89 85 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Bristly Bill, Spine Sower + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 100 96 79 44 23 16 | all 100 | all 100 |
| Springheart Nantuko + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 68 33 21 15 14 13 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 4 | 84 52 37 34 34 33 31 28 18 18 12 12 | 100 100 99 96 93 90 83 77 71 66 63 62 | 100 100 100 100 100 99 99 98 97 96 95 93 |
| Deathrite Shaman + Badgermole Cub | 4 | 100 100 86 58 50 48 48 48 48 48 48 46 | 100 100 100 100 100 100 99 98 96 93 89 86 | all 100 |
| Deathrite Shaman + Delighted Halfling | 4 | 85 53 38 35 35 33 31 31 21 21 15 15 | 100 100 99 97 94 90 85 80 75 71 68 66 | 100 100 100 100 100 100 99 98 98 97 96 95 |
| Deathrite Shaman + Nadu, Winged Wisdom | 4 | 100 100 91 74 60 52 49 47 46 46 38 38 | 100 100 100 100 100 100 99 98 96 95 92 90 | all 100 |
| Deathrite Shaman + Bristly Bill, Spine Sower | 4 | 100 98 91 75 56 46 40 37 34 31 27 21 | 100 100 100 100 100 100 99 99 98 96 93 89 | all 100 |
| Deathrite Shaman + Springheart Nantuko | 4 | 89 68 52 42 39 37 37 37 35 34 30 29 | 100 100 100 100 98 96 93 89 85 81 77 74 | 100 100 100 100 100 100 100 100 100 99 99 98 |
| Deathrite Shaman + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 83 51 35 32 31 30 | all 100 | all 100 |
| Badgermole Cub + Badgermole Cub | 4 | 100 100 100 100 78 65 62 62 62 62 62 62 | 100 100 100 100 100 100 100 100 100 100 98 96 | all 100 |
| Badgermole Cub + Delighted Halfling | 4 | 100 100 79 54 50 50 50 50 50 50 50 49 | 100 100 100 100 100 100 99 98 94 92 89 86 | all 100 |
| Badgermole Cub + Nadu, Winged Wisdom | 4 | 100 100 100 100 89 71 64 58 56 55 55 55 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Badgermole Cub + Bristly Bill, Spine Sower | 4 | 100 100 100 98 88 70 56 49 46 42 40 36 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Badgermole Cub + Springheart Nantuko | 4 | 100 100 86 64 52 45 43 43 43 43 42 41 | 100 100 100 100 100 100 100 100 98 96 94 91 | all 100 |
| Badgermole Cub + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 100 100 77 45 38 37 | all 100 | all 100 |
| Delighted Halfling + Delighted Halfling | 4 | 77 43 35 34 33 32 30 30 20 20 14 14 | 100 100 99 97 93 89 84 79 73 70 68 67 | 100 100 100 100 100 100 99 99 98 97 96 94 |
| Delighted Halfling + Nadu, Winged Wisdom | 4 | 100 100 90 69 59 52 49 48 48 48 40 39 | 100 100 100 100 100 100 99 98 97 95 92 90 | all 100 |
| Delighted Halfling + Bristly Bill, Spine Sower | 4 | 100 98 91 71 53 45 41 37 34 32 28 21 | 100 100 100 100 100 100 100 99 98 96 93 90 | all 100 |
| Delighted Halfling + Springheart Nantuko | 4 | 89 64 49 42 39 38 38 37 36 35 31 30 | 100 100 100 99 98 96 94 90 85 81 77 74 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Delighted Halfling + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 78 42 33 32 31 31 | all 100 | all 100 |
| Nadu, Winged Wisdom + Bristly Bill, Spine Sower | 4 | 100 100 100 99 95 87 79 73 67 61 53 44 | all 100 | all 100 |
| Nadu, Winged Wisdom + Springheart Nantuko | 4 | 100 100 95 86 81 76 67 64 62 62 61 61 | 100 100 100 100 100 100 100 100 99 98 97 95 | all 100 |
| Nadu, Winged Wisdom + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 100 100 88 65 52 44 | all 100 | all 100 |
| Bristly Bill, Spine Sower + Springheart Nantuko | 4 | 100 98 91 76 58 48 42 39 36 34 33 31 | 100 100 100 100 100 100 99 99 98 97 96 94 | all 100 |
| Bristly Bill, Spine Sower + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 100 98 87 64 46 38 | all 100 | all 100 |
| Springheart Nantuko + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 85 58 43 34 31 29 | all 100 | all 100 |
