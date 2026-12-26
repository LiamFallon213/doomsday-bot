# Golgari Fleshraker, post-board

From about 1.5 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They have too few cards against Doomsday to mulligan for, so they keep normal hands.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 87% | 12% | 2% | 0% | 6.85 | - |
| draw | 87% | 12% | 2% | 0% | 6.85 | - |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 5.9, 4.9, 3.9, 3.0 cards when Doomsday resolves. In game 1 it's 6.9, 6.0, 5.1, 4.2, 3.9.

They take out 4 The One Ring, 1 Sphere of Annihilation for 2 Faerie Macabre, 3 Warping Wail. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 0 0 0 0 0 0 0 0 0 0 0 | 69 59 44 36 29 25 21 19 16 15 14 13 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 0 0 0 0 0 0 0 0 0 0 0 | 68 58 43 36 28 24 21 19 16 15 14 13 |
| 1 | post-board | 1 0 0 0 0 0 0 0 0 0 0 0 | 63 53 38 31 24 20 17 16 13 12 11 10 | 88 86 80 78 74 71 67 64 60 57 54 52 |
| 1 | game 1 | 1 0 0 0 0 0 0 0 0 0 0 0 | 61 51 36 30 23 19 16 15 12 12 10 10 | 88 86 80 78 74 70 67 64 60 57 53 51 |
| 2 | post-board | 68 59 43 36 28 23 19 17 14 14 12 12 | 92 91 85 83 79 76 72 69 65 62 58 56 | 96 96 94 94 93 92 90 89 88 87 86 84 |
| 2 | game 1 | 67 57 42 35 27 22 19 17 14 13 12 12 | 92 91 85 83 79 76 72 70 66 62 59 56 | 97 97 96 96 95 94 93 92 92 91 89 88 |
| 3 | post-board | 90 87 77 73 67 61 55 51 46 44 40 38 | 97 96 94 93 91 90 87 86 85 83 81 79 | 98 98 98 97 97 96 95 94 94 94 92 92 |
| 3 | game 1 | 90 87 79 74 68 63 57 53 48 46 42 40 | 98 98 96 95 94 94 92 91 90 89 87 86 | 99 99 99 99 98 98 98 98 98 97 97 96 |
| 4 | post-board | 90 88 79 77 71 67 61 58 53 50 46 44 | 97 96 94 92 91 91 86 86 84 84 80 78 | 98 98 98 97 96 96 95 94 94 94 91 91 |
| 4 | game 1 | 95 93 88 86 83 80 76 73 70 67 64 62 | 99 99 98 97 97 97 95 95 94 94 92 92 | 100 100 99 99 99 99 99 98 98 98 98 97 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | no | 198,421 | 69 59 43 36 28 23 20 18 15 14 12 12 | 92 91 85 83 79 76 72 69 66 62 59 57 | 96 96 95 94 93 92 90 90 89 88 86 85 |
| 6 | no | 26,377 | 67 58 41 34 26 22 18 16 13 12 11 11 | 91 90 84 82 78 75 70 67 63 60 56 53 | 96 96 94 94 92 92 89 89 87 86 84 83 |
| 5 | no | 3,210 | 58 47 30 24 16 13 11 10 7 7 6 6 | 88 86 77 74 69 65 60 56 50 47 43 40 | 94 93 91 91 88 87 84 82 80 79 76 74 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.42, 0.74, 0.74, 0.86 | 1.28, 0.9, 0.86, 0.82 | 1.35, 1.0, 0.82, 0.74 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.02, 1.0, 0.98, 1.0 | 1.0, 0.96, 0.9, 0.89 | 0.94, 0.77, 0.68, 0.67 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 18, 20, 24, 26, 31 | 21, 23, 27, 30, 34 | 24, 26, 30, 32, 36 | 28, 28, 32, 34, 37 |
| Exile | 0, 1, 22, 27, 15 | 2, 20, 26, 16, 6 | 22, 25, 17, 8, 3 | 28, 17, 10, 6, 3 |

The runs are in `research/decks/golgari_fleshraker/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
