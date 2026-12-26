# Golgari Fleshraker: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 4.1 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/golgari_fleshraker/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Golgari Raker (https://moxfield.com/decks/bVLxvXN1pkeHL4Ydb7j39g), from Metaconfluence's tier list: 3 Tezzeret, Cruel Captain, 4 Basking Broodscale, 4 Faceless Agent, 4 Glaring Fleshraker, 1 Demonic Tutor, 4 Kozilek's Command, 1 Once Upon a Time, 4 Firdoch Core, 3 Ghost Lantern, 1 Giant's Boulder, 1 Mox Jasper, 1 Mox Opal, 1 Sphere of Annihilation, 4 The One Ring, 1 Vexing Bauble, 4 Ancient Tomb, 4 Eldrazi Temple, 4 Eye of Ugin, 2 Llanowar Wastes, 4 Petrified Hamlet, 1 Urborg, Tomb of Yawgmoth, 3 Vault of Whispers, 1 Yavimaya, Cradle of Growth.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 0 0 0 0 0 0 0 0 0 0 0 | 68 58 43 36 28 24 21 19 16 15 14 13 |
| 1 | normal | 1 0 0 0 0 0 0 0 0 0 0 0 | 61 51 36 30 23 19 16 15 12 12 10 10 | 88 86 80 78 74 70 67 64 60 57 53 51 |
| 2 | normal | 67 57 42 35 27 22 19 17 14 13 12 12 | 92 91 85 83 79 76 72 70 66 62 59 56 | 97 97 96 96 95 94 93 92 92 91 89 88 |
| 3 | normal | 90 87 79 74 68 63 57 53 48 46 42 40 | 98 98 96 95 94 94 92 91 90 89 87 86 | 99 99 99 99 98 98 98 98 98 97 97 96 |
| 4 | normal | 95 93 88 86 83 80 76 73 70 67 64 62 | 99 99 98 97 97 97 95 95 94 94 92 92 | 100 100 99 99 99 99 99 98 98 98 98 97 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 0 0 0 0 0 0 0 0 0 0 0 | 69 59 44 36 28 24 21 19 16 15 14 13 |
| 1 | post-board | 1 0 0 0 0 0 0 0 0 0 0 0 | 63 53 38 30 23 20 17 15 13 12 11 10 | 88 86 80 78 74 71 67 64 60 57 54 51 |
| 2 | post-board | 68 58 43 35 28 23 19 18 15 14 12 12 | 92 91 85 83 79 76 72 69 65 62 58 56 | 96 96 94 94 93 92 90 90 88 87 86 84 |
| 3 | post-board | 90 87 77 73 67 62 55 51 46 44 40 38 | 97 96 94 93 92 91 88 86 85 83 81 79 | 98 98 98 97 97 96 95 94 94 94 92 92 |
| 4 | post-board | 90 88 79 77 71 67 61 58 53 50 46 44 | 96 96 94 92 91 91 87 86 84 84 80 78 | 98 98 98 97 96 96 95 94 94 94 91 91 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 0 0 0 0 0 0 0 0 0 0 0 | 68 58 43 36 28 24 21 19 16 15 14 13 |
| 1 | their best creature is gone | 1 0 0 0 0 0 0 0 0 0 0 0 | 62 52 36 30 23 19 17 15 12 12 10 10 | 88 87 80 78 74 71 67 64 60 57 54 52 |
| 2 | their best creature is gone | 26 22 12 9 7 5 4 3 3 3 3 2 | 75 69 55 50 45 41 37 35 32 31 29 28 | 94 93 89 88 85 83 80 78 76 73 71 69 |
| 3 | their best creature is gone | 67 62 45 40 35 30 26 24 21 20 18 17 | 91 90 84 82 80 78 74 73 71 69 66 64 | 97 97 96 96 95 94 93 92 92 91 89 89 |
| 4 | their best creature is gone | 82 80 67 64 60 57 51 49 46 43 41 40 | 96 95 92 92 91 90 86 86 85 84 82 81 | 98 98 98 98 97 97 96 96 96 95 94 94 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 0 0 0 0 0 0 0 0 0 0 0 | 68 58 43 36 28 24 21 19 16 15 14 13 |
| 1 | their best two are gone | 1 0 0 0 0 0 0 0 0 0 0 0 | 62 51 36 30 23 19 17 15 12 12 10 10 | 88 86 80 78 74 71 67 64 60 57 54 51 |
| 2 | their best two are gone | 15 12 3 2 1 1 1 1 1 1 1 1 | 70 63 47 42 36 32 28 26 24 22 21 20 | 92 91 86 85 82 80 76 74 71 69 66 64 |
| 3 | their best two are gone | 46 43 20 18 14 13 10 9 8 7 6 6 | 85 82 71 69 66 63 56 55 52 50 48 47 | 96 95 93 92 91 90 88 87 86 84 82 81 |
| 4 | their best two are gone | 67 65 43 40 36 33 27 26 24 22 21 21 | 91 90 85 84 83 82 76 75 73 72 69 68 | 97 96 96 95 94 94 93 92 92 92 89 88 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 0 0 0 0 0 0 0 0 0 0 0 | 68 58 43 36 28 24 21 19 16 15 14 13 |
| 1 | 1 0 0 0 0 0 0 0 0 0 0 0 | 61 51 36 30 23 19 17 15 12 12 10 10 | 88 86 80 78 74 71 67 64 60 57 53 51 |
| 2 | 54 46 32 27 20 17 14 13 11 10 9 9 | 87 84 76 73 69 65 61 59 55 52 49 47 | 96 96 94 93 92 91 89 88 86 85 84 82 |
| 3 | 82 79 67 63 57 52 47 43 39 37 34 33 | 96 95 92 91 89 88 86 85 83 82 80 78 | 99 98 98 98 97 97 96 96 95 95 94 94 |
| 4 | 90 88 80 78 75 72 67 65 61 59 56 54 | 98 97 96 95 95 94 92 91 91 90 88 88 | 99 99 99 99 98 98 98 97 97 97 96 96 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 6.0, 5.1, 4.2, 3.9 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.57, 0.7, 0.67, 0.9 | 1.28, 0.82, 0.74, 0.9 | 1.28, 0.86, 0.82, 0.9 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Basking Broodscale | 2, x2.23 | 1, x11.02 | 6, x3.32 |
| Faceless Agent | 2, x1 | 4, x1 | 6, x1 |
| Ghost Lantern | 0, x1.82 | 0, x1.49 | 0, x1.35 |
| Glaring Fleshraker | 3.5, x7.39 | 4.5, x8.17 | 6.5, x6.69 |
| Tezzeret, Cruel Captain | 0, x1 | 0, x1 | 0, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.47 | 1.64 | 1.83 |
| post-board | 1.02, 1.02, 1.02, 0.98 | 1.02, 0.98, 0.92, 0.89 | 0.94, 0.77, 0.71, 0.66 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 2.6, 0.5 and 0.1 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 0, 0, 3, 14, 15 | 0, 2, 11, 10, 7 | 3, 10, 8, 6, 6 | 12, 8, 6, 6, 6 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 18, 21, 24, 27, 31 | 22, 23, 27, 30, 34 | 24, 26, 30, 32, 37 | 28, 28, 32, 34, 38 |
| Exile | 0, 1, 22, 27, 16 | 2, 20, 26, 16, 6 | 22, 25, 17, 8, 3 | 28, 16, 11, 6, 3 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 The One Ring, 1 Sphere of Annihilation for 2 Faerie Macabre, 3 Warping Wail. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Basking Broodscale with Ghost Lantern and a way to start counts as a win as soon as they can finish with it.
- Tezzeret only searches, for a Ghost Lantern first. He never uses his other abilities.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Golgari Fleshraker": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Golgari Fleshraker" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 1 0 0 0 0 0 0 0 0 0 0 0 | 68 58 43 36 28 24 21 19 16 15 14 13 |
| 1 | second | taps out | no | 2 0 0 0 0 0 0 0 0 0 0 0 | 68 58 43 36 28 23 20 18 16 15 13 13 | 92 91 86 84 81 78 75 72 68 65 62 59 |
| 2 | second | taps out | no | 67 58 42 35 26 22 19 17 14 13 12 11 | 93 92 86 84 81 78 74 71 68 65 61 59 | 98 97 96 96 95 95 94 93 92 92 90 90 |
| 3 | second | taps out | no | 90 87 79 75 70 64 58 54 50 48 44 42 | 97 97 95 95 94 93 92 91 90 89 87 86 | 99 99 98 98 98 98 97 97 97 97 96 96 |
| 4 | second | taps out | no | 94 92 88 86 83 81 76 74 70 68 65 63 | 98 97 96 96 96 95 94 94 93 93 92 91 | 99 99 98 98 98 98 98 98 98 97 97 97 |
| 0 | first | taps out | no | all 0 | 1 0 0 0 0 0 0 0 0 0 0 0 | 69 59 43 36 28 24 21 19 16 15 14 13 |
| 1 | first | taps out | no | 1 0 0 0 0 0 0 0 0 0 0 0 | 60 49 33 26 20 16 14 12 10 9 8 8 | 88 86 79 76 72 68 64 61 56 53 49 47 |
| 2 | first | taps out | no | 60 49 32 25 18 15 12 11 9 8 7 7 | 88 87 79 77 72 68 64 60 56 52 49 46 | 95 95 93 92 91 90 89 88 87 86 84 83 |
| 3 | first | taps out | no | 85 80 71 66 59 53 47 43 38 36 33 32 | 95 94 92 91 89 89 86 85 83 82 80 78 | 97 97 97 96 96 95 95 95 94 94 93 92 |
| 4 | first | taps out | no | 90 88 83 80 76 73 68 65 61 59 55 53 | 96 96 95 94 93 93 91 91 90 89 88 87 | 98 98 98 98 97 97 96 96 96 96 95 95 |
| 0 | second | taps out | yes | all 0 | 1 0 0 0 0 0 0 0 0 0 0 0 | 69 59 44 36 29 24 21 19 16 15 14 13 |
| 1 | second | taps out | yes | 1 0 0 0 0 0 0 0 0 0 0 0 | 69 59 44 36 28 24 21 19 16 15 13 13 | 92 91 86 84 81 77 74 71 68 64 61 59 |
| 2 | second | taps out | yes | 68 59 44 36 28 23 19 17 14 13 12 12 | 92 91 86 84 81 77 74 71 68 65 61 59 | 96 96 95 95 93 93 91 90 90 89 87 86 |
| 3 | second | taps out | yes | 90 87 78 74 68 63 57 53 48 46 42 40 | 96 96 94 93 91 91 88 87 86 84 82 81 | 98 98 97 97 96 96 95 95 94 94 93 92 |
| 4 | second | taps out | yes | 91 89 82 80 75 71 66 63 58 55 51 49 | 96 96 94 93 92 92 89 88 87 86 83 82 | 98 98 97 97 97 96 95 95 95 94 93 92 |
| 0 | first | taps out | yes | all 0 | 1 0 0 0 0 0 0 0 0 0 0 0 | 70 60 45 37 29 25 21 19 16 15 14 13 |
| 1 | first | taps out | yes | 1 0 0 0 0 0 0 0 0 0 0 0 | 62 50 34 27 20 17 14 13 10 10 9 8 | 88 86 79 76 72 68 64 61 56 53 49 47 |
| 2 | first | taps out | yes | 60 50 33 26 19 15 12 11 9 8 8 7 | 88 86 79 76 72 68 63 60 56 52 48 46 | 94 93 91 91 89 88 86 85 83 82 80 78 |
| 3 | first | taps out | yes | 85 80 70 65 58 52 45 41 37 35 31 30 | 94 93 90 88 87 86 82 81 79 77 74 72 | 96 96 95 95 94 93 92 91 91 90 88 88 |
| 4 | first | taps out | yes | 87 85 76 74 68 63 58 54 49 46 42 41 | 95 94 91 90 89 88 85 84 82 81 78 76 | 97 97 96 96 95 94 93 93 92 92 90 89 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 42 30 15 11 7 5 4 3 2 2 1 1 | 74 71 61 57 51 46 40 36 31 28 25 23 |
| nothing | 2 | 15 13 3 2 1 1 1 1 0 0 0 0 | 70 62 46 41 36 30 25 23 20 18 16 15 | 90 89 82 80 77 75 70 67 63 61 58 55 |
| nothing | 3 | 40 37 13 10 7 6 4 4 3 3 3 3 | 86 82 70 66 63 58 53 49 46 43 41 39 | 96 95 92 91 90 89 86 84 83 81 79 77 |
| nothing | 4 | 59 55 31 27 22 20 16 15 13 13 12 12 | 93 91 85 83 81 79 75 73 71 69 66 65 | 98 98 97 97 96 95 93 93 92 91 90 90 |
| Glaring Fleshraker | 1 | 91 78 49 33 23 19 13 10 7 6 4 4 | 100 100 97 93 88 84 79 74 67 60 53 49 | 100 100 100 100 99 97 95 94 93 91 89 87 |
| Faceless Agent | 1 | 5 3 0 0 0 0 0 0 0 0 0 0 | 100 100 61 59 46 33 18 13 9 6 5 4 | 100 100 100 100 81 80 77 73 62 58 53 47 |
| Ghost Lantern | 1 | all 0 | 44 40 26 23 20 17 16 15 15 14 14 14 | 78 77 67 65 61 59 55 53 50 48 47 45 |
| Basking Broodscale | 1 | 33 8 5 5 4 4 4 4 4 4 4 4 | 100 100 78 69 58 48 38 33 26 24 22 21 | 100 100 100 100 90 87 85 82 79 77 73 69 |
| Tezzeret, Cruel Captain | 1 | all 0 | 44 33 16 12 8 5 4 3 2 2 2 1 | 76 72 61 58 52 47 41 37 32 28 25 23 |
| Glaring Fleshraker | 2 | 97 87 74 64 52 43 33 28 21 19 15 15 | 100 100 99 97 95 93 91 88 85 81 76 72 | 100 100 100 100 99 99 98 97 97 96 95 94 |
| Faceless Agent | 2 | 26 20 15 12 3 2 1 1 1 1 1 1 | 100 100 80 78 71 62 45 40 36 30 26 23 | 100 100 100 100 92 91 90 89 82 79 77 74 |
| Ghost Lantern | 2 | 18 16 7 6 6 5 5 5 5 5 5 5 | 73 70 56 54 50 47 44 43 41 40 40 39 | 92 91 86 85 83 82 79 78 76 75 73 72 |
| Basking Broodscale | 2 | 62 29 21 17 14 12 11 10 10 10 9 9 | 100 100 92 87 81 76 70 65 58 55 53 51 | 100 100 100 100 97 96 96 95 93 92 91 89 |
| Tezzeret, Cruel Captain | 2 | 15 13 3 2 1 1 1 1 0 0 0 0 | 72 63 47 41 36 31 26 23 20 18 16 14 | 92 91 84 82 79 76 71 68 64 60 57 54 |
| Glaring Fleshraker | 3 | 98 94 86 80 72 65 55 48 40 36 31 29 | 100 100 99 98 97 96 95 94 92 90 87 85 | 100 100 100 100 100 99 99 98 98 98 97 97 |
| Faceless Agent | 3 | 53 47 40 37 13 10 7 6 5 4 4 4 | 100 100 90 89 85 81 70 66 62 57 52 49 | 100 100 100 100 96 96 95 95 92 91 90 89 |
| Ghost Lantern | 3 | 44 42 22 20 18 17 16 16 16 16 16 16 | 87 86 77 75 73 72 68 67 65 64 62 61 | 96 96 94 93 92 92 89 89 88 87 86 85 |
| Basking Broodscale | 3 | 82 55 46 41 38 32 29 28 26 26 25 25 | 100 100 97 95 93 91 88 86 82 80 78 75 | 100 100 100 100 99 99 99 98 98 97 97 96 |
| Tezzeret, Cruel Captain | 3 | 40 37 14 11 8 6 5 4 4 4 3 3 | 85 81 69 66 62 56 51 47 44 41 39 37 | 96 95 92 91 90 88 85 83 81 80 77 75 |
| Glaring Fleshraker | 4 | 99 97 93 90 85 81 74 68 62 57 51 49 | 100 100 100 99 99 98 98 97 96 95 94 93 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| Faceless Agent | 4 | 69 65 59 56 31 27 22 20 16 15 13 13 | 100 100 95 95 93 91 85 83 81 79 75 73 | 100 100 100 100 98 98 98 98 97 96 95 95 |
| Ghost Lantern | 4 | 62 60 40 37 34 33 31 30 29 29 29 29 | 94 94 89 88 87 86 83 82 81 80 79 78 | 98 98 97 97 97 97 95 95 95 94 93 93 |
| Basking Broodscale | 4 | 91 75 70 66 62 54 51 49 46 45 44 43 | 100 100 99 98 97 97 96 95 93 92 91 90 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| Tezzeret, Cruel Captain | 4 | 58 56 32 27 23 21 17 15 13 13 12 12 | 93 91 85 83 81 78 74 72 70 67 65 62 | 98 98 97 96 96 95 94 93 92 91 90 89 |
| Glaring Fleshraker + Glaring Fleshraker | 1 | 100 100 94 94 94 94 81 81 68 68 57 57 | 100 100 100 100 100 100 98 98 98 98 95 95 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Glaring Fleshraker + Faceless Agent | 1 | 100 100 92 76 49 33 23 19 13 10 6 6 | 100 100 100 100 100 100 97 93 88 84 79 73 | 100 100 100 100 100 100 100 100 100 100 99 97 |
| Glaring Fleshraker + Ghost Lantern | 1 | 92 80 56 42 32 28 22 20 17 16 15 14 | 100 100 97 94 91 88 84 81 76 72 66 64 | 100 100 100 100 99 98 97 96 95 94 93 92 |
| Glaring Fleshraker + Basking Broodscale | 1 | 100 100 94 85 62 46 36 31 26 23 20 18 | 100 100 100 100 100 100 98 95 93 91 88 85 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Glaring Fleshraker + Tezzeret, Cruel Captain | 1 | 91 78 50 34 23 19 13 10 6 6 4 4 | 100 100 97 93 88 84 80 75 68 61 53 49 | 100 100 100 100 99 97 95 94 93 91 89 87 |
| Faceless Agent + Faceless Agent | 1 | 100 100 6 3 1 0 0 0 0 0 0 0 | 100 100 100 100 100 100 57 56 45 32 17 12 | 100 100 100 100 100 100 100 100 100 100 78 77 |
| Faceless Agent + Ghost Lantern | 1 | 6 3 1 1 0 0 0 0 0 0 0 0 | 100 100 63 62 48 44 30 26 23 21 20 19 | 100 100 100 100 83 82 80 78 69 67 63 62 |
| Faceless Agent + Basking Broodscale | 1 | 100 100 40 10 6 5 5 5 5 4 4 4 | 100 100 100 100 100 100 82 71 59 51 42 37 | 100 100 100 100 100 100 100 100 100 100 92 90 |
| Faceless Agent + Tezzeret, Cruel Captain | 1 | 6 3 1 0 0 0 0 0 0 0 0 0 | 100 100 61 59 46 33 18 13 10 7 5 4 | 100 100 100 100 82 81 78 73 62 58 52 47 |
| Ghost Lantern + Ghost Lantern | 1 | 1 1 0 0 0 0 0 0 0 0 0 0 | 50 46 32 28 25 23 22 21 20 20 20 19 | 80 79 71 70 66 65 61 58 56 54 52 51 |
| Ghost Lantern + Basking Broodscale | 1 | 36 33 33 33 33 33 33 33 33 33 33 33 | 100 100 82 82 78 78 77 77 77 77 77 77 | 100 100 100 100 94 94 92 92 91 91 91 91 |
| Ghost Lantern + Tezzeret, Cruel Captain | 1 | all 0 | 46 41 27 24 21 19 17 17 16 16 15 15 | 79 77 68 66 62 60 56 54 51 50 48 47 |
| Basking Broodscale + Basking Broodscale | 1 | 100 100 42 15 9 8 8 7 7 7 7 7 | 100 100 100 100 100 100 82 76 64 53 43 37 | 100 100 100 100 100 100 100 100 100 100 92 90 |
| Basking Broodscale + Tezzeret, Cruel Captain | 1 | 34 8 5 4 4 4 4 4 4 4 4 4 | 100 100 80 71 59 49 38 32 25 22 21 20 | 100 100 100 100 91 88 86 83 80 77 72 67 |
| Glaring Fleshraker + Glaring Fleshraker | 2 | 100 100 97 97 97 97 89 89 83 83 75 75 | 100 100 100 100 100 100 99 99 99 99 97 97 | all 100 |
| Glaring Fleshraker + Faceless Agent | 2 | 100 100 96 87 73 64 52 43 33 27 20 18 | 100 100 100 100 100 100 99 97 94 93 90 88 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Glaring Fleshraker + Ghost Lantern | 2 | 97 89 78 71 62 56 48 44 38 37 34 34 | 100 100 99 98 96 95 93 91 89 87 84 82 | 100 100 100 100 100 99 99 98 98 97 97 96 |
| Glaring Fleshraker + Basking Broodscale | 2 | 100 100 98 94 84 76 67 59 51 46 41 38 | 100 100 100 100 100 100 99 99 98 97 96 95 | all 100 |
| Glaring Fleshraker + Tezzeret, Cruel Captain | 2 | 96 87 73 64 52 43 33 27 20 18 15 14 | 100 100 98 96 94 93 90 88 84 80 75 71 | 100 100 100 100 99 98 97 97 96 96 95 94 |
| Faceless Agent + Faceless Agent | 2 | 100 100 27 21 15 13 3 2 1 1 1 1 | 100 100 100 100 100 100 78 76 70 60 44 39 | 100 100 100 100 100 100 100 100 100 100 91 91 |
| Faceless Agent + Ghost Lantern | 2 | 28 23 18 16 7 6 6 6 5 5 5 5 | 100 100 81 80 74 71 57 54 51 48 45 43 | 100 100 100 100 92 92 91 91 86 85 83 82 |
| Faceless Agent + Basking Broodscale | 2 | 100 100 67 33 24 20 17 14 13 13 12 12 | 100 100 100 100 100 100 94 88 82 78 72 68 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Faceless Agent + Tezzeret, Cruel Captain | 2 | 27 22 16 14 3 2 1 1 1 1 1 1 | 100 100 80 79 71 62 47 41 36 30 26 23 | 100 100 100 100 93 92 91 89 83 81 78 75 |
| Ghost Lantern + Ghost Lantern | 2 | 19 18 8 7 6 6 6 6 6 6 6 6 | 76 74 61 58 55 52 49 48 46 45 44 43 | 93 93 89 88 86 86 82 81 80 78 77 76 |
| Ghost Lantern + Basking Broodscale | 2 | 74 73 73 73 73 73 73 73 73 73 73 73 | 100 100 95 95 93 93 93 93 92 92 92 92 | 100 100 100 100 99 99 98 98 98 98 98 98 |
| Ghost Lantern + Tezzeret, Cruel Captain | 2 | 18 16 7 6 5 5 5 5 5 5 5 5 | 75 71 57 55 51 49 46 44 42 41 40 39 | 92 92 88 87 85 84 80 79 77 76 74 72 |
| Basking Broodscale + Basking Broodscale | 2 | 100 100 67 41 26 22 18 16 15 15 14 14 | 100 100 100 100 100 100 94 91 86 80 74 70 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Basking Broodscale + Tezzeret, Cruel Captain | 2 | 63 30 21 18 14 12 11 11 10 10 10 10 | 100 100 93 87 82 76 69 64 56 53 50 47 | 100 100 100 100 98 97 96 95 93 92 90 88 |
| Glaring Fleshraker + Glaring Fleshraker | 3 | 100 100 98 98 98 98 93 93 91 91 84 84 | 100 100 100 100 100 100 99 99 99 99 98 98 | all 100 |
| Glaring Fleshraker + Faceless Agent | 3 | 100 100 98 94 86 80 72 64 55 48 40 36 | 100 100 100 100 100 100 100 98 97 96 95 94 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Glaring Fleshraker + Ghost Lantern | 3 | 98 95 90 86 82 78 70 65 60 57 54 53 | 100 100 99 99 98 97 96 96 95 94 92 91 | 100 100 100 100 100 99 99 99 99 98 98 98 |
| Glaring Fleshraker + Basking Broodscale | 3 | 100 100 99 97 94 89 84 80 74 68 63 59 | 100 100 100 100 100 100 100 100 99 99 98 98 | all 100 |
| Glaring Fleshraker + Tezzeret, Cruel Captain | 3 | 98 94 87 81 73 66 55 48 40 36 31 29 | 100 100 99 98 97 96 95 94 93 91 88 85 | 100 100 100 100 100 99 99 98 98 98 98 97 |
| Faceless Agent + Faceless Agent | 3 | 100 100 53 46 39 36 12 9 7 5 4 4 | 100 100 100 100 100 100 88 88 85 80 67 64 | 100 100 100 100 100 100 100 100 100 100 96 96 |
| Faceless Agent + Ghost Lantern | 3 | 55 50 45 43 22 20 18 17 16 16 16 16 | 100 100 91 90 87 86 77 75 73 72 68 66 | 100 100 100 100 97 97 96 96 94 93 93 92 |
| Faceless Agent + Basking Broodscale | 3 | 100 100 83 55 46 42 38 32 30 28 27 26 | 100 100 100 100 100 100 97 95 92 91 88 85 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Faceless Agent + Tezzeret, Cruel Captain | 3 | 53 47 40 37 13 10 7 6 5 4 4 4 | 100 100 90 89 85 81 70 66 62 57 52 48 | 100 100 100 100 97 97 97 96 93 92 90 88 |
| Ghost Lantern + Ghost Lantern | 3 | 45 43 23 21 19 18 17 17 16 16 16 16 | 89 88 79 78 76 74 71 70 68 67 66 65 | 97 97 95 94 94 94 91 91 90 90 88 87 |
| Ghost Lantern + Basking Broodscale | 3 | 90 89 89 89 89 89 89 89 89 89 89 89 | 100 100 98 98 98 98 98 98 97 97 97 97 | 100 100 100 100 99 99 99 99 99 99 99 99 |
| Ghost Lantern + Tezzeret, Cruel Captain | 3 | 45 43 22 20 18 17 16 16 15 15 15 15 | 88 86 77 75 73 71 68 66 64 63 62 61 | 97 97 94 94 93 93 90 89 89 88 87 86 |
| Basking Broodscale + Basking Broodscale | 3 | 100 100 84 67 49 44 39 36 33 31 29 28 | 100 100 100 100 100 100 98 96 94 92 90 88 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Basking Broodscale + Tezzeret, Cruel Captain | 3 | 82 55 46 41 37 31 28 27 26 25 24 24 | 100 100 97 94 91 89 86 83 78 76 74 71 | 100 100 100 100 99 99 98 98 97 96 95 95 |
| Glaring Fleshraker + Glaring Fleshraker | 4 | 100 100 99 99 99 99 96 96 95 95 91 91 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Glaring Fleshraker + Faceless Agent | 4 | 100 100 99 97 92 89 85 80 74 69 63 59 | 100 100 100 100 100 100 100 99 99 98 98 97 | all 100 |
| Glaring Fleshraker + Ghost Lantern | 4 | 99 98 95 93 90 88 84 80 76 74 71 70 | 100 100 100 100 99 99 98 98 98 97 97 96 | 100 100 100 100 100 100 100 100 99 99 99 99 |
| Glaring Fleshraker + Basking Broodscale | 4 | 100 100 100 99 98 96 93 91 88 84 80 77 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Glaring Fleshraker + Tezzeret, Cruel Captain | 4 | 99 96 92 89 85 80 74 68 61 57 52 49 | 100 100 100 99 98 98 97 97 96 95 93 91 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| Faceless Agent + Faceless Agent | 4 | 100 100 67 62 57 54 30 26 21 19 15 14 | 100 100 100 100 100 100 94 94 92 90 82 80 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Faceless Agent + Ghost Lantern | 4 | 69 66 62 60 39 37 34 33 31 30 29 29 | 100 100 96 95 94 94 88 87 86 86 82 81 | 100 100 100 100 99 99 98 98 97 97 97 96 |
| Faceless Agent + Basking Broodscale | 4 | 100 100 92 74 70 66 63 54 51 49 47 45 | 100 100 100 100 100 100 99 98 97 96 95 94 | all 100 |
| Faceless Agent + Tezzeret, Cruel Captain | 4 | 68 64 58 55 31 26 22 19 15 14 12 12 | 100 100 95 94 92 90 84 82 80 76 72 70 | 100 100 100 100 98 98 98 98 96 96 95 94 |
| Ghost Lantern + Ghost Lantern | 4 | 63 61 42 39 37 35 33 32 31 31 31 30 | 95 94 89 88 87 87 84 83 82 81 80 79 | 99 98 98 97 97 97 96 95 95 95 94 94 |
| Ghost Lantern + Basking Broodscale | 4 | 96 95 95 95 95 95 95 95 95 95 95 95 | 100 100 99 99 99 99 99 99 99 99 99 99 | all 100 |
| Ghost Lantern + Tezzeret, Cruel Captain | 4 | 62 60 41 38 35 33 31 30 30 30 29 29 | 94 93 89 88 87 86 84 83 81 80 79 79 | 98 98 97 97 97 97 95 95 95 94 93 93 |
| Basking Broodscale + Basking Broodscale | 4 | 100 100 92 84 71 68 63 60 55 52 50 48 | 100 100 100 100 100 100 99 99 98 97 96 95 | all 100 |
| Basking Broodscale + Tezzeret, Cruel Captain | 4 | 91 74 69 65 62 52 49 46 44 42 41 40 | 100 100 99 98 97 96 94 93 90 88 87 85 | 100 100 100 100 100 99 99 99 99 99 98 98 |
