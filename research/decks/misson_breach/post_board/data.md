# Misson Breach, post-board

From about 1.0 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 38% | 24% | 39% | 0% | 5.99 | 65% |
| draw | 37% | 23% | 39% | 0% | 5.98 | 65% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.0, 5.1, 4.3, 4.0, 4.3 cards when Doomsday resolves. In game 1 it's 6.9, 5.5, 4.6, 4.5, 5.3.

They take out 3 Engineered Explosives for 3 Harbinger of the Seas. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 14 14 14 14 14 14 14 14 14 14 14 14 | 21 21 21 21 21 21 21 21 21 21 21 21 | 32 32 31 31 31 31 31 31 31 31 31 31 |
| 0 | game 1 | 14 14 14 14 14 14 14 14 14 14 14 14 | 22 22 22 22 22 22 22 22 22 22 22 22 | 36 36 36 36 36 36 36 36 36 36 36 36 |
| 1 | post-board | 16 16 16 16 16 16 16 16 16 16 16 16 | 30 30 28 28 28 28 28 28 28 28 28 28 | 51 51 46 46 44 44 44 44 43 43 43 43 |
| 1 | game 1 | 16 16 16 16 16 16 16 16 16 16 16 16 | 32 32 32 32 32 32 32 32 32 32 32 32 | 53 53 53 53 53 53 53 53 53 53 53 53 |
| 2 | post-board | 22 22 21 21 21 21 21 21 21 21 21 21 | 52 52 44 44 42 42 41 41 41 41 41 41 | 77 77 70 70 62 62 62 62 60 60 60 60 |
| 2 | game 1 | 27 27 27 27 27 27 27 27 27 27 27 27 | 53 53 53 53 53 53 53 53 53 53 53 53 | 73 73 73 73 73 73 73 73 73 73 73 73 |
| 3 | post-board | 39 39 38 38 37 37 37 37 37 37 37 37 | 78 78 64 64 61 61 60 60 60 60 60 60 | 90 90 88 88 79 79 78 78 76 76 75 75 |
| 3 | game 1 | 49 49 49 49 49 49 49 49 49 49 49 49 | 72 72 72 72 72 72 72 72 72 72 72 72 | 84 84 84 84 84 84 84 84 84 84 84 84 |
| 4 | post-board | 59 59 56 56 56 56 56 56 56 56 56 56 | 88 88 77 77 76 76 74 74 74 74 74 74 | 94 94 93 93 87 87 86 86 85 85 84 84 |
| 4 | game 1 | 69 69 69 69 69 69 69 69 69 69 69 69 | 84 84 84 84 84 84 84 84 84 84 84 84 | 90 90 90 90 90 90 90 90 90 90 90 90 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 76,286 | 22 22 21 21 21 21 21 21 21 21 21 21 | 54 54 44 44 42 42 42 42 42 42 42 42 | 79 79 72 72 64 64 63 63 62 62 61 61 |
| 7 | no | 15,575 | 39 39 38 38 38 38 38 38 38 38 38 38 | 74 74 71 71 70 70 70 70 70 70 70 70 | 91 91 89 89 87 87 87 87 87 87 87 87 |
| 6 | yes | 48,545 | 21 21 20 20 20 20 20 20 20 20 20 20 | 50 50 41 41 39 39 38 38 38 38 38 38 | 76 76 68 68 59 59 59 59 57 57 57 57 |
| 6 | no | 9,810 | 40 40 39 39 39 39 39 39 39 39 39 39 | 74 74 69 69 68 68 67 67 67 67 67 67 | 91 91 89 89 85 85 85 85 84 84 84 84 |
| 5 | yes | 35,264 | 18 18 17 17 17 17 17 17 17 17 17 17 | 43 43 35 35 33 33 33 33 33 33 33 33 | 69 69 61 61 52 52 52 52 51 51 50 50 |
| 5 | no | 57,536 | 18 18 17 17 17 17 17 17 17 17 17 17 | 48 48 38 38 37 37 36 36 36 36 36 36 | 75 75 67 67 57 57 57 57 55 55 55 55 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.05, 1.0, 1.22, 1.57 | 1.0, 1.0, 1.22, 1.49 | 1.0, 1.0, 1.28, 1.42 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.98, 0.84, 0.76, 0.71 | 0.92, 0.74, 0.64, 0.7 | 0.87, 0.7, 0.66, 0.77 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 65, 63, 56, 56, 62 | 58, 54, 50, 52, 59 | 51, 52, 51, 54, 62 | 49, 52, 53, 57, 64 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 10, 11, 15, 20, 26 | 14, 18, 25, 30, 36 | 18, 24, 32, 37, 42 |
| Brain Freeze | 0, 12, 45, 49, 56 | 2, 26, 33, 27, 27 | 23, 25, 25, 21, 26 | 22, 21, 20, 20, 27 |
| Bounce | 0, 1, 7, 7, 6 | 1, 6, 8, 10, 12 | 7, 8, 9, 12, 15 | 8, 9, 11, 14, 16 |
| Harbinger of the Seas | 0, 0, 0, 0, 0 | 1, 10, 23, 23, 29 | 12, 29, 40, 44, 51 | 31, 41, 53, 53, 57 |

They could have stopped Doomsday itself in 59% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/misson_breach/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
