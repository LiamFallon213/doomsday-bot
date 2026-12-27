# Dimir Reanimator, post-board

From about 2.0 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 65% | 23% | 12% | 0% | 6.52 | 89% |
| draw | 65% | 23% | 12% | 0% | 6.52 | 89% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 5.3, 4.4, 3.9, 4.0 cards when Doomsday resolves. In game 1 it's 6.8, 5.4, 4.5, 4.1, 4.2.

They take out 4 Fatal Push for 2 Force of Negation, 2 Orcish Bowmasters. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 75 56 45 29 23 17 9 5 1 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 73 52 37 22 16 13 9 4 1 0 0 0 |
| 1 | post-board | 7 5 2 1 1 0 0 0 0 0 0 0 | 73 55 45 31 26 20 10 6 3 1 1 0 | 92 88 85 77 71 64 56 48 40 35 28 25 |
| 1 | game 1 | 6 4 1 0 0 0 0 0 0 0 0 0 | 72 53 39 26 20 15 9 5 2 1 0 0 | 94 88 84 75 67 59 50 42 34 29 24 20 |
| 2 | post-board | 48 32 17 9 4 2 1 1 0 0 0 0 | 89 85 74 68 58 52 40 33 23 17 11 8 | 96 93 92 90 83 81 76 71 66 62 55 51 |
| 2 | game 1 | 46 26 11 3 1 0 0 0 0 0 0 0 | 88 84 70 64 51 45 33 26 17 12 7 4 | 96 93 91 88 80 77 72 65 60 55 48 43 |
| 3 | post-board | 69 54 35 23 14 8 5 2 1 0 0 0 | 92 90 80 77 66 63 50 46 36 32 23 20 | 97 95 94 92 87 85 82 77 73 69 62 58 |
| 3 | game 1 | 65 44 24 11 4 1 0 0 0 0 0 0 | 91 89 76 72 58 54 39 35 25 21 14 11 | 97 94 93 91 84 81 77 70 66 61 52 48 |
| 4 | post-board | 74 60 42 29 19 13 8 5 3 1 0 0 | 94 92 83 80 71 68 55 51 41 38 29 26 | 98 96 95 94 90 87 84 80 77 74 66 63 |
| 4 | game 1 | 72 53 32 17 7 2 1 0 0 0 0 0 | 93 91 80 77 65 61 46 42 30 27 19 16 | 98 96 95 94 88 85 82 75 71 68 58 54 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 117,252 | 51 35 19 10 5 3 1 1 0 0 0 0 | 90 87 77 71 61 55 42 35 24 18 12 8 | 97 94 93 91 86 83 79 74 69 65 58 53 |
| 7 | no | 4,752 | 11 4 1 1 1 0 0 0 0 0 0 0 | 93 90 87 86 83 82 73 62 44 33 15 13 | 98 97 96 96 94 93 92 91 89 88 86 85 |
| 6 | yes | 42,300 | 48 32 17 8 4 2 1 0 0 0 0 0 | 88 84 71 65 54 49 35 29 19 14 9 6 | 95 92 91 88 81 78 73 67 62 58 50 45 |
| 6 | no | 993 | 8 1 0 0 0 0 0 0 0 0 0 0 | 96 94 92 92 90 88 82 72 49 37 18 15 | 99 98 97 97 96 96 96 95 94 94 92 92 |
| 5 | yes | 17,854 | 35 24 11 5 2 1 1 0 0 0 0 0 | 79 74 58 52 41 36 24 20 12 9 6 4 | 90 86 83 80 70 66 60 54 49 45 37 33 |
| 5 | no | 5,596 | 46 33 13 5 1 0 0 0 0 0 0 0 | 90 87 75 68 58 52 34 28 17 12 6 4 | 96 94 92 91 84 81 76 70 65 60 52 46 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.58, 0.61, 0.55, 0.67 | 0.78, 0.64, 0.58, 0.64 | 0.9, 0.67, 0.58, 0.61 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.79, 2.36, 2.41, 2.51 | 1.55, 1.49, 1.58, 1.58 | 1.52, 1.55, 1.65, 1.65 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 46, 48, 53, 60, 64 | 50, 57, 65, 69, 73 | 58, 68, 73, 77, 80 | 70, 75, 80, 83, 86 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 13, 30, 41, 36, 35 | 31, 52, 58, 56, 57 | 50, 62, 69, 70, 71 |
| Daze | 0, 51, 59, 66, 70 | 53, 59, 67, 72, 76 | 60, 67, 73, 78, 82 | 68, 73, 79, 83, 86 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 71, 18, 22, 20, 20 | 77, 34, 37, 36, 38 | 81, 46, 50, 50, 52 |
| Force of Negation | 26, 28, 32, 37, 40 | 29, 35, 41, 45, 48 | 35, 43, 49, 52, 56 | 44, 50, 56, 60, 62 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 7, 15, 24, 21, 21 | 15, 29, 37, 35, 36 | 25, 38, 46, 47, 49 |
| Orcish Bowmasters | 0, 0, 16, 4, 3 | 0, 26, 15, 6, 5 | 28, 19, 8, 5, 4 | 21, 10, 5, 4, 3 |
| Strip Mine | 0, 0, 0, 0, 0 | 29, 26, 23, 22, 27 | 33, 31, 29, 29, 34 | 37, 36, 36, 36, 40 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 29, 22, 7, 8, 10 | 33, 27, 14, 16, 19 | 37, 32, 22, 25, 28 |
| Reanimate | 0, 0, 0, 0, 0 | 43, 52, 53, 50, 52 | 58, 62, 61, 60, 61 | 64, 68, 68, 68, 69 |

They could have stopped Doomsday itself in 87% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/dimir_reanimator/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
