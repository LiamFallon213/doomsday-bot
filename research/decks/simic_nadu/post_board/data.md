# Simic Nadu, post-board

From about 1.1 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 50% | 25% | 22% | 3% | 6.22 | 90% |
| draw | 50% | 25% | 22% | 3% | 6.21 | 90% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 5.1, 4.0, 2.8, 2.4 cards when Doomsday resolves. In game 1 it's 6.9, 5.7, 4.4, 3.2, 4.7.

They take out 2 Legolas's Quick Reflexes, 1 Springheart Nantuko, 1 Bristly Bill, Spine Sower, 3 Once Upon a Time for 3 Disruptor Flute, 4 Endurance. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 65 53 41 27 19 15 11 11 9 8 3 3 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 92 87 73 58 39 33 26 26 25 24 20 19 |
| 1 | post-board | 5 4 2 2 1 1 1 1 1 1 1 0 | 64 52 39 27 20 16 12 11 10 9 5 5 | 92 88 79 74 66 60 52 44 38 33 28 25 |
| 1 | game 1 | 6 4 2 2 1 1 1 1 1 1 1 1 | 90 85 70 56 38 33 26 25 24 23 19 18 | 99 98 97 96 93 91 86 81 70 66 61 57 |
| 2 | post-board | 58 46 38 25 16 11 10 10 8 8 4 3 | 94 90 81 76 65 61 49 42 39 36 30 27 | 99 98 97 96 95 93 90 86 82 78 76 73 |
| 2 | game 1 | 90 78 57 40 34 27 26 26 24 23 19 14 | 99 98 97 96 93 91 84 74 69 65 60 56 | 100 100 100 100 99 99 98 98 97 97 96 95 |
| 3 | post-board | 91 84 68 59 44 32 24 21 18 17 15 13 | 99 98 97 96 93 91 86 80 73 69 64 61 | 100 100 100 99 99 99 98 98 96 96 95 94 |
| 3 | game 1 | 97 94 88 81 69 57 46 39 34 30 27 26 | 99 99 99 98 98 97 95 93 91 89 86 84 | 100 100 100 100 99 99 99 99 99 98 98 97 |
| 4 | post-board | 98 95 91 86 76 66 57 51 45 40 37 34 | 99 99 99 99 98 97 96 94 92 90 88 86 | 100 100 100 100 100 99 99 99 99 98 98 98 |
| 4 | game 1 | 99 98 96 92 88 83 78 74 69 65 61 58 | 100 100 100 99 99 99 98 98 97 96 95 94 | 100 100 100 100 100 100 100 100 100 100 99 99 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 117,184 | 61 48 41 27 17 13 11 11 9 8 4 4 | 96 93 84 79 67 63 52 46 43 39 33 29 | 99 99 98 98 97 95 92 89 85 82 79 77 |
| 6 | yes | 60,349 | 56 44 38 25 14 10 9 8 7 7 3 3 | 94 90 81 75 63 59 47 40 37 34 28 25 | 99 99 97 97 95 93 90 86 81 77 74 72 |
| 5 | yes | 36,891 | 47 35 29 20 12 7 6 5 5 4 3 2 | 89 82 70 64 54 51 38 32 29 27 22 19 | 97 96 94 93 90 87 83 77 71 67 64 61 |
| 5 | no | 18,969 | 74 61 45 34 26 17 16 16 14 13 11 6 | 95 93 89 86 79 76 62 51 46 42 37 35 | 99 99 98 97 96 95 93 91 89 87 85 83 |
| 4 | yes | 3,836 | 36 22 17 11 6 3 2 2 2 2 1 0 | 79 70 55 49 41 38 25 19 17 14 11 10 | 93 91 86 84 80 75 69 62 55 51 48 46 |
| 4 | no | 2,164 | 56 38 27 21 14 5 5 5 4 4 3 1 | 88 84 75 70 61 57 39 28 23 21 18 17 | 97 95 94 93 90 88 84 80 77 73 70 67 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.64, 0.67, 0.64, 1.22 | 0.82, 0.7, 0.67, 1.0 | 0.9, 0.78, 0.82, 0.95 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.96, 1.02, 0.92, 0.94 | 0.77, 0.8, 0.76, 0.76 | 0.63, 0.74, 0.67, 0.76 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Endurance | 59, 61, 43, 15, 11 | 61, 48, 24, 12, 21 | 47, 30, 18, 16, 17 | 28, 22, 18, 18, 12 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 0, 44, 8, 11, 24 | 50, 50, 24, 33, 42 | 54, 58, 41, 50, 53 |

The runs are in `research/decks/simic_nadu/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
