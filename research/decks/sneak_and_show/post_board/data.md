# Sneak and Show, post-board

From about 1.0 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 47% | 25% | 28% | 0% | 6.18 | 67% |
| draw | 46% | 25% | 29% | 0% | 6.18 | 67% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 5.3, 4.8, 4.3, 4.0 cards when Doomsday resolves. In game 1 it's 6.7, 5.6, 5.1, 4.5, 4.1.

They take out 1 Sink into Stupor, 1 Stock Up for 2 Force of Negation. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 44 44 44 44 44 33 33 33 33 33 33 33 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 8 8 8 8 6 6 6 6 6 6 6 | 49 49 49 49 49 37 37 37 37 37 37 37 |
| 1 | post-board | 4 4 4 4 4 3 3 3 3 3 3 3 | 34 34 34 34 34 25 25 25 25 25 25 25 | 61 61 61 61 61 55 55 55 55 55 55 55 |
| 1 | game 1 | 4 4 4 4 4 4 4 4 4 4 4 4 | 41 41 41 41 41 30 30 30 30 30 30 30 | 72 72 72 72 72 66 66 66 66 66 66 66 |
| 2 | post-board | 15 15 15 15 15 11 11 11 11 11 11 11 | 56 56 56 56 56 46 46 46 46 46 46 46 | 74 74 74 74 74 69 69 69 69 69 69 69 |
| 2 | game 1 | 19 19 19 19 19 15 15 15 15 15 15 15 | 66 66 66 66 66 56 56 56 56 56 56 56 | 82 82 82 82 82 79 79 79 79 79 79 79 |
| 3 | post-board | 42 42 42 42 42 34 34 34 34 34 34 34 | 67 67 67 67 67 60 60 60 60 60 60 60 | 77 77 77 77 77 73 73 73 73 73 73 73 |
| 3 | game 1 | 48 48 48 48 48 40 40 40 40 40 40 40 | 73 73 73 73 73 67 67 67 67 67 67 67 | 82 82 82 82 82 80 80 80 80 80 80 80 |
| 4 | post-board | 38 38 38 38 38 31 31 31 31 31 31 31 | 56 56 56 56 56 50 50 50 50 50 50 50 | 68 68 68 68 68 64 64 64 64 64 64 64 |
| 4 | game 1 | 46 46 46 46 46 38 38 38 38 38 38 38 | 64 64 64 64 64 58 58 58 58 58 58 58 | 75 75 75 75 75 71 71 71 71 71 71 71 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 54,582 | 16 16 16 16 16 12 12 12 12 12 12 12 | 60 60 60 60 60 49 49 49 49 49 49 49 | 77 77 77 77 77 73 73 73 73 73 73 73 |
| 7 | no | 10,561 | 39 39 39 39 39 32 32 32 32 32 32 32 | 83 83 83 83 83 75 75 75 75 75 75 75 | 90 90 90 90 90 88 88 88 88 88 88 88 |
| 6 | yes | 31,892 | 12 12 12 12 12 9 9 9 9 9 9 9 | 53 53 53 53 53 43 43 43 43 43 43 43 | 73 73 73 73 73 68 68 68 68 68 68 68 |
| 6 | no | 5,534 | 30 30 30 30 30 24 24 24 24 24 24 24 | 81 81 81 81 81 73 73 73 73 73 73 73 | 90 90 90 90 90 88 88 88 88 88 88 88 |
| 5 | yes | 30,701 | 6 6 6 6 6 4 4 4 4 4 4 4 | 38 38 38 38 38 30 30 30 30 30 30 30 | 60 60 60 60 60 55 55 55 55 55 55 55 |
| 5 | no | 22,834 | 9 9 9 9 9 7 7 7 7 7 7 7 | 52 52 52 52 52 43 43 43 43 43 43 43 | 71 71 71 71 71 67 67 67 67 67 67 67 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.42, 0.7, 1.11, 1.28 | 1.16, 1.11, 1.28, 1.28 | 1.22, 1.16, 1.35, 1.28 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.04, 0.98, 0.92, 0.96 | 0.94, 0.92, 0.87, 0.85 | 0.85, 0.85, 0.82, 0.8 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 48, 55, 60, 63, 65 | 52, 59, 65, 70, 73 | 57, 63, 71, 77, 79 | 62, 68, 76, 82, 84 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 14, 20, 20, 26, 28 | 28, 30, 36, 43, 45 | 36, 40, 48, 56, 58 |
| Force of Negation | 26, 32, 38, 41, 44 | 30, 37, 44, 49, 53 | 35, 42, 50, 58, 61 | 41, 48, 58, 65, 68 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 7, 8, 8, 12, 13 | 13, 13, 18, 24, 25 | 19, 21, 28, 35, 37 |

They could have stopped Doomsday itself in 72% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/sneak_and_show/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
