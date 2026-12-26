# Temur Eldrazi, post-board

From about 1.9 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 51% | 25% | 21% | 3% | 6.24 | 90% |
| draw | 51% | 25% | 21% | 3% | 6.24 | 90% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 5.3, 4.4, 3.3, 2.4 cards when Doomsday resolves. In game 1 it's 6.8, 6.1, 5.4, 4.5, 3.9.

They take out 4 Kozilek's Command, 2 Devourer of Destiny for 4 Chalice of the Void, 2 Disruptor Flute. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 14 12 1 1 1 1 0 0 0 0 0 0 | 74 70 45 36 32 28 25 20 15 13 10 7 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 70 64 61 54 49 40 34 29 25 20 |
| 1 | post-board | 13 11 2 2 1 1 0 0 0 0 0 0 | 68 65 39 32 28 26 23 18 13 11 8 6 | 89 88 79 76 73 71 67 63 59 56 48 45 |
| 1 | game 1 | 21 16 4 4 3 3 0 0 0 0 0 0 | 84 80 64 59 55 49 45 35 30 25 22 17 | 97 97 93 92 90 89 87 84 81 79 75 73 |
| 2 | post-board | 65 61 38 32 27 22 17 14 8 7 6 5 | 92 90 80 77 75 73 68 62 59 56 48 45 | 97 97 95 95 93 92 90 89 88 86 83 82 |
| 2 | game 1 | 84 80 66 59 54 43 37 31 19 16 14 13 | 98 98 94 93 92 91 88 85 83 80 76 74 | 99 99 99 99 98 98 98 97 97 97 96 95 |
| 3 | post-board | 89 87 76 72 67 60 52 47 39 36 32 29 | 98 98 96 95 94 93 90 89 87 86 82 80 | 99 99 99 99 98 98 98 98 97 97 96 95 |
| 3 | game 1 | 98 97 94 92 88 85 80 77 70 68 63 59 | 100 100 100 100 99 99 99 98 98 98 97 96 | 100 100 100 100 100 100 100 100 100 100 100 100 |
| 4 | post-board | 96 93 88 86 80 74 69 65 59 54 49 45 | 99 99 98 98 97 97 96 95 94 94 91 89 | 100 100 100 100 99 99 99 99 98 98 98 98 |
| 4 | game 1 | 100 98 97 96 92 89 86 83 79 75 71 67 | 100 100 100 100 100 100 100 100 100 100 99 98 | 100 100 100 100 100 100 100 100 100 100 100 100 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 117,894 | 69 64 42 35 30 24 18 15 10 8 7 6 | 94 92 84 81 79 77 73 68 64 61 54 51 | 98 98 97 96 95 95 94 93 92 90 88 87 |
| 6 | yes | 58,694 | 64 60 37 30 26 21 15 12 7 6 5 4 | 92 90 80 76 74 72 67 61 57 54 46 42 | 97 97 95 95 93 92 90 89 88 86 83 81 |
| 5 | yes | 31,517 | 56 52 27 21 18 14 11 8 4 4 3 3 | 86 83 70 66 63 61 55 49 45 42 33 30 | 95 94 91 90 88 86 82 80 79 77 71 68 |
| 5 | no | 20,949 | 66 63 44 39 35 29 23 19 10 9 8 7 | 91 90 80 77 76 74 71 65 62 58 52 49 | 97 97 94 94 92 91 90 88 88 86 82 81 |
| 4 | yes | 3,378 | 41 37 13 9 7 5 4 3 1 1 1 1 | 71 67 52 48 46 44 35 31 27 24 16 14 | 87 85 79 77 73 70 65 62 60 57 50 48 |
| 4 | no | 2,507 | 57 54 29 24 21 17 14 11 3 2 2 1 | 87 85 71 69 66 63 57 53 48 44 36 33 | 95 94 90 90 87 85 83 81 79 77 72 70 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.16, 0.9, 0.86, 0.95 | 1.11, 1.0, 1.0, 1.05 | 1.16, 1.16, 1.28, 1.16 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 0.92, 0.9, 0.92 | 0.7, 0.64, 0.58, 0.54 | 0.59, 0.43, 0.33, 0.32 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Discard | 0, 0, 0, 0, 0 | 0, 22, 28, 20, 12 | 24, 40, 39, 30, 22 | 45, 50, 48, 37, 30 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 27, 32, 30, 9, 8 | 51, 52, 38, 16, 16 | 67, 58, 44, 23, 23 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 15, 21, 22, 14, 6 | 30, 31, 26, 18, 10 | 39, 35, 29, 21, 14 |

The runs are in `research/decks/temur_eldrazi/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
