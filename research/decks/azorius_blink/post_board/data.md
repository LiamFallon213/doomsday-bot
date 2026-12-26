# Azorius Blink, post-board

From about 2.3 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 60% | 24% | 16% | 0% | 6.43 | 96% |
| draw | 60% | 24% | 16% | 0% | 6.44 | 96% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 5.6, 5.2, 5.0, 4.9 cards when Doomsday resolves. In game 1 it's 6.6, 5.7, 5.2, 5.2, 5.6.

They take out 4 Swords to Plowshares, 2 Prismatic Ending, 2 Treasure Cruise for 2 Force of Negation, 3 Harbinger of the Seas, 3 Stern Scolding. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 9 0 0 0 0 0 0 0 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 13 0 0 0 0 0 0 0 0 0 0 |
| 1 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 15 10 1 0 0 0 0 0 0 0 0 0 | 61 50 39 24 17 12 10 3 2 2 0 0 |
| 1 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 14 1 0 0 0 0 0 0 0 0 0 | 74 57 43 27 24 18 15 6 4 4 1 0 |
| 2 | post-board | 11 2 2 2 2 1 0 0 0 0 0 0 | 54 51 28 25 14 13 11 5 4 2 1 1 | 84 76 67 59 47 40 34 26 22 19 16 13 |
| 2 | game 1 | 15 2 2 2 2 1 0 0 0 0 0 0 | 60 56 32 28 20 18 17 8 6 2 1 1 | 85 70 66 60 47 41 36 29 27 24 20 15 |
| 3 | post-board | 42 23 12 10 9 4 2 1 0 0 0 0 | 78 76 56 53 35 32 22 19 16 12 10 6 | 93 89 84 82 71 66 60 53 45 40 34 29 |
| 3 | game 1 | 39 21 16 15 15 7 2 0 0 0 0 0 | 70 67 46 44 31 29 26 23 22 14 11 7 | 93 85 79 76 64 55 52 42 38 35 30 28 |
| 4 | post-board | 57 40 25 18 16 14 10 6 3 2 1 0 | 88 88 71 69 54 53 38 35 27 24 20 16 | 96 94 92 90 83 80 76 70 65 61 54 49 |
| 4 | game 1 | 48 32 26 26 25 22 13 7 5 5 3 1 | 86 85 65 63 45 43 35 32 31 26 25 19 | 96 92 90 88 80 76 72 63 60 55 49 45 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 134,442 | 11 2 1 1 1 1 0 0 0 0 0 0 | 55 52 29 26 14 13 11 5 4 2 1 1 | 85 78 69 61 49 41 36 28 23 20 16 13 |
| 6 | yes | 56,813 | 11 2 2 2 2 1 0 0 0 0 0 0 | 53 50 28 25 14 13 11 5 4 2 1 1 | 83 75 66 58 46 38 33 25 21 18 15 12 |
| 5 | yes | 28,732 | 9 2 2 2 2 1 0 0 0 0 0 0 | 44 42 23 21 12 11 10 4 3 2 1 1 | 76 67 57 50 36 31 26 21 17 14 13 10 |
| 5 | no | 10,066 | 11 2 2 2 2 0 0 0 0 0 0 0 | 56 53 32 29 16 15 13 6 4 2 1 1 | 86 79 70 63 50 43 38 30 25 21 18 15 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.11, 0.82, 1.16, 1.35 | 0.82, 0.64, 0.74, 0.86 | 0.9, 0.67, 0.7, 0.82 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.02, 1.06, 1.02, 1.02 | 0.98, 1.32, 1.65, 1.02 | 1.13, 1.72, 1.72, 1.4 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 50, 56, 62, 66, 70 | 59, 62, 68, 72, 75 | 63, 67, 73, 77, 80 | 68, 72, 77, 81, 84 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 17, 16, 18, 22, 27 | 27, 28, 32, 39, 46 | 36, 40, 44, 51, 57 |
| Daze | 0, 52, 59, 65, 69 | 55, 58, 65, 70, 74 | 61, 64, 71, 76, 79 | 66, 70, 76, 80, 84 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 86, 15, 16, 15, 18 | 89, 26, 28, 29, 33 | 90, 39, 40, 43, 45 |
| Force of Negation | 28, 32, 37, 40, 43 | 34, 37, 42, 45, 48 | 38, 41, 46, 50, 54 | 42, 46, 51, 55, 58 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 9, 8, 10, 12, 15 | 14, 15, 18, 21, 26 | 20, 22, 26, 30, 33 |
| Stern Scolding | 0, 33, 41, 46, 50 | 36, 41, 48, 53, 56 | 42, 47, 54, 59, 63 | 48, 53, 60, 65, 69 |
| Stifle | 0, 30, 39, 46, 51 | 31, 36, 46, 54, 59 | 40, 45, 54, 61, 66 | 48, 52, 61, 68, 72 |
| Strip Mine | 0, 0, 0, 0, 0 | 38, 34, 32, 31, 34 | 43, 41, 40, 39, 43 | 48, 48, 48, 47, 50 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 38, 28, 11, 12, 14 | 42, 35, 21, 23, 26 | 48, 42, 30, 33, 36 |
| Harbinger of the Seas | 0, 0, 0, 0, 0 | 0, 0, 30, 22, 15 | 0, 30, 45, 34, 29 | 34, 43, 54, 45, 41 |

They could have stopped Doomsday itself in 97% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/azorius_blink/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
