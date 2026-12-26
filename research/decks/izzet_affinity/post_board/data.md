# Izzet Affinity, post-board

From about 2.9 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They have too few cards against Doomsday to mulligan for, so they keep normal hands.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 71% | 21% | 8% | 0% | 6.63 | - |
| draw | 71% | 20% | 8% | 0% | 6.63 | - |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.6, 3.3, 2.8, 2.5, 2.5 cards when Doomsday resolves. In game 1 it's 6.8, 3.4, 3.0, 2.6, 2.7.

They take out 2 Sink into Stupor, 1 Krang, Master Mind, 4 Drix Interlacer for 4 Force of Negation, 3 Tormod's Crypt. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 8 8 0 0 0 0 0 0 0 0 0 0 | 40 31 16 12 6 3 1 1 0 0 0 0 | 79 74 59 52 40 31 24 19 13 9 7 6 |
| 0 | game 1 | 9 9 0 0 0 0 0 0 0 0 0 0 | 39 32 15 12 6 4 1 1 0 0 0 0 | 79 73 57 51 40 32 25 20 14 10 8 6 |
| 1 | post-board | 57 50 34 28 24 19 14 11 9 8 6 5 | 80 76 60 57 49 44 36 33 28 24 21 19 | 95 93 87 85 78 74 67 63 57 52 48 44 |
| 1 | game 1 | 55 49 29 25 22 17 12 10 8 6 5 4 | 79 76 59 56 48 43 35 31 27 23 20 18 | 96 95 89 87 81 77 70 66 61 57 52 48 |
| 2 | post-board | 85 79 65 61 52 42 33 28 24 19 15 12 | 97 96 91 89 85 82 74 69 63 58 52 47 | 99 99 97 96 95 94 92 91 88 86 84 81 |
| 2 | game 1 | 83 78 65 61 50 42 34 29 23 19 15 13 | 98 97 92 91 88 85 78 73 68 63 57 52 | 99 99 98 98 97 96 95 94 93 91 89 88 |
| 3 | post-board | 96 92 85 83 78 70 61 56 49 41 35 29 | 99 98 96 96 94 93 90 88 85 82 79 76 | 99 99 98 98 98 97 96 96 95 94 93 91 |
| 3 | game 1 | 97 94 89 87 82 76 69 65 58 51 45 40 | 99 99 98 98 97 96 94 93 91 89 87 85 | 100 100 99 99 99 99 98 98 98 97 96 96 |
| 4 | post-board | 98 96 91 90 88 83 77 73 69 63 56 52 | 99 99 97 97 96 95 93 92 90 88 86 84 | 100 99 98 98 98 98 97 97 96 95 94 93 |
| 4 | game 1 | 99 98 96 95 94 91 87 85 82 78 74 70 | 100 100 99 99 98 98 97 97 96 95 93 92 | 100 100 99 99 99 99 99 99 99 98 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | no | 199,878 | 87 81 68 64 55 46 37 32 26 21 17 14 | 98 97 92 91 87 85 78 73 67 62 56 51 | 99 99 97 97 96 95 94 93 91 89 86 84 |
| 6 | no | 58,240 | 83 76 59 55 45 36 27 23 19 14 11 9 | 96 94 88 86 81 77 68 62 55 50 44 39 | 99 98 96 96 94 92 90 88 85 82 79 76 |
| 5 | no | 20,986 | 75 67 47 43 34 26 18 15 12 9 6 5 | 93 91 83 79 72 66 57 50 42 37 32 28 | 97 96 93 92 90 87 84 81 77 74 69 66 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.67, 0.82, 1.0, 1.05 | 0.61, 0.82, 0.95, 1.05 | 0.67, 0.9, 0.95, 1.0 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.98, 0.96, 0.94, 0.89 | 0.89, 0.82, 0.79, 0.73 | 0.82, 0.7, 0.68, 0.67 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Negation | 26, 16, 17, 17, 16 | 20, 19, 20, 21, 21 | 22, 21, 23, 26, 29 | 22, 25, 28, 34, 38 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 5, 7, 7, 9, 11 | 10, 12, 14, 17, 21 | 13, 17, 21, 27, 31 |
| Kill | 0, 40, 46, 48, 50 | 8, 12, 8, 9, 9 | 4, 6, 7, 9, 12 | 3, 7, 10, 13, 15 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 25, 8, 7, 8, 10 | 32, 15, 15, 18, 22 | 36, 22, 25, 29, 34 |

They could have stopped Doomsday itself in 17% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/izzet_affinity/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
