# Dimir Doomsday, post-board

From about 0.6 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 66% | 22% | 12% | 0% | 6.55 | 90% |
| draw | 66% | 22% | 11% | 0% | 6.55 | 90% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 5.2, 4.5, 4.3, 4.5 cards when Doomsday resolves. In game 1 it's 6.8, 5.3, 4.8, 4.9, 5.0.

They take out 4 Deathrite Shaman, 1 Narcomoeba, 1 Unearth for 3 Thoughtseize, 2 Consign to Memory, 1 Veil of Summer. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 2 2 2 2 2 2 2 2 2 2 2 2 | 34 34 34 34 34 34 34 34 34 34 34 34 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 4 3 2 2 2 2 2 2 2 2 2 2 | 66 60 51 48 47 47 47 47 47 47 47 47 |
| 1 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 15 15 15 15 15 15 15 15 15 15 15 15 | 49 49 49 49 49 49 49 49 49 49 49 49 |
| 1 | game 1 | 3 2 0 0 0 0 0 0 0 0 0 0 | 58 48 38 34 32 32 31 31 31 31 31 31 | 88 87 82 80 76 75 73 72 72 71 71 71 |
| 2 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 45 45 45 45 45 45 45 45 45 45 45 45 | 69 69 69 69 69 69 69 69 69 69 69 69 |
| 2 | game 1 | 15 14 2 2 1 1 1 1 1 1 1 1 | 84 82 73 72 70 68 65 65 64 64 64 64 | 94 94 93 93 88 88 87 87 86 85 84 84 |
| 3 | post-board | 1 1 1 1 1 1 1 1 1 1 1 1 | 48 48 48 48 48 48 48 48 48 48 48 48 | 72 72 72 72 72 72 72 72 72 72 72 72 |
| 3 | game 1 | 22 22 6 5 2 2 2 2 2 2 2 2 | 81 80 64 63 61 60 52 52 52 51 50 50 | 92 92 91 91 80 80 79 79 78 77 72 72 |
| 4 | post-board | 1 1 1 1 1 1 1 1 1 1 1 1 | 54 54 54 54 54 54 54 54 54 54 54 54 | 69 69 69 69 69 69 69 69 69 69 69 69 |
| 4 | game 1 | 29 29 7 7 2 2 2 2 2 2 2 2 | 84 84 61 61 58 58 44 44 42 42 39 39 | 92 92 90 90 76 76 74 74 72 72 62 62 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 92,134 | 0 0 0 0 0 0 0 0 0 0 0 0 | 47 47 47 47 47 47 47 47 47 47 47 47 | 71 71 71 71 71 71 71 71 71 71 71 71 |
| 6 | yes | 32,651 | 0 0 0 0 0 0 0 0 0 0 0 0 | 44 44 44 44 44 44 44 44 44 44 44 44 | 67 67 67 67 67 67 67 67 67 67 67 67 |
| 5 | yes | 15,385 | 0 0 0 0 0 0 0 0 0 0 0 0 | 35 35 35 35 35 35 35 35 35 35 35 35 | 58 58 58 58 58 58 58 58 58 58 58 58 |
| 5 | no | 3,244 | 0 0 0 0 0 0 0 0 0 0 0 0 | 49 49 49 49 49 49 49 49 49 49 49 49 | 69 69 69 69 69 69 69 69 69 69 69 69 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.3, 1.22, 1.57, 1.35 | 1.16, 1.05, 0.95, 0.86 | 1.11, 1.11, 1.0, 0.86 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 0.84, 0.92 | 0.96, 0.98, 0.94, 0.96 | 0.64, 0.67, 0.8, 0.96 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 44, 50, 51, 58, 65 | 47, 52, 55, 63, 70 | 50, 56, 61, 68, 74 | 54, 60, 64, 70, 75 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 10, 12, 15, 18, 17 | 21, 22, 27, 32, 30 | 28, 30, 32, 38, 35 |
| Daze | 0, 40, 52, 63, 70 | 40, 50, 59, 68, 74 | 50, 57, 65, 72, 77 | 57, 62, 67, 73, 78 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 46, 17, 14, 12, 11 | 56, 29, 25, 22, 21 | 62, 37, 30, 27, 24 |
| Consign to Memory | 0, 14, 15, 19, 24 | 14, 14, 18, 22, 28 | 15, 17, 21, 26, 30 | 17, 20, 23, 27, 31 |
| Discard | 0, 0, 0, 0, 0 | 38, 22, 24, 18, 12 | 53, 41, 36, 29, 21 | 64, 50, 44, 36, 28 |

They could have stopped Doomsday itself in 75% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/dimir_doomsday/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
