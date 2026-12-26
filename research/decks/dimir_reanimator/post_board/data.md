# Dimir Reanimator, post-board

From about 2.0 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 59% | 24% | 17% | 0% | 6.42 | 84% |
| draw | 59% | 24% | 17% | 0% | 6.42 | 85% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 5.2, 4.3, 3.9, 3.8 cards when Doomsday resolves. In game 1 it's 6.8, 5.4, 4.5, 4.1, 4.2.

They take out 4 Fatal Push, 2 Treasure Cruise for 4 Stern Scolding, 2 Orcish Bowmasters. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 73 53 42 27 22 17 9 5 1 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 73 52 37 22 16 13 9 4 1 0 0 0 |
| 1 | post-board | 6 4 2 1 0 0 0 0 0 0 0 0 | 70 52 42 29 24 19 10 6 2 1 0 0 | 90 86 82 74 67 60 53 44 37 32 27 24 |
| 1 | game 1 | 6 4 1 0 0 0 0 0 0 0 0 0 | 72 53 39 26 20 15 9 5 2 1 0 0 | 94 88 84 75 67 59 50 42 34 29 24 20 |
| 2 | post-board | 43 28 12 5 1 0 0 0 0 0 0 0 | 86 82 69 63 52 46 34 28 18 14 8 5 | 94 91 90 87 79 76 71 66 60 56 49 44 |
| 2 | game 1 | 46 26 11 3 1 0 0 0 0 0 0 0 | 88 84 70 64 51 45 33 26 17 12 7 4 | 96 93 91 88 80 77 72 65 60 55 48 43 |
| 3 | post-board | 62 46 26 14 6 2 0 0 0 0 0 0 | 90 87 75 71 60 56 41 38 27 24 16 13 | 96 93 92 90 82 80 76 70 66 62 54 50 |
| 3 | game 1 | 65 44 24 11 4 1 0 0 0 0 0 0 | 91 89 76 72 58 54 39 35 25 21 14 11 | 97 94 93 91 84 81 77 70 66 61 52 48 |
| 4 | post-board | 66 50 30 17 7 3 1 0 0 0 0 0 | 91 89 76 73 62 58 44 40 29 27 18 15 | 96 94 92 91 84 81 78 72 68 65 56 52 |
| 4 | game 1 | 72 53 32 17 7 2 1 0 0 0 0 0 | 93 91 80 77 65 61 46 42 30 27 19 16 | 98 96 95 94 88 85 82 75 71 68 58 54 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 104,185 | 48 31 15 6 2 1 0 0 0 0 0 0 | 89 85 73 66 55 49 36 30 19 15 9 6 | 96 93 92 90 83 80 75 69 64 60 52 47 |
| 7 | no | 5,666 | 9 3 1 0 0 0 0 0 0 0 0 0 | 93 90 86 85 83 81 72 62 42 32 13 10 | 98 97 96 96 93 93 91 90 89 88 85 84 |
| 6 | yes | 43,885 | 43 28 12 4 1 0 0 0 0 0 0 0 | 85 81 66 60 47 42 29 24 15 11 6 4 | 94 90 88 86 77 73 68 61 56 51 43 39 |
| 6 | no | 1,316 | 5 1 0 0 0 0 0 0 0 0 0 0 | 95 94 92 91 90 89 83 71 48 35 14 10 | 99 98 98 97 96 96 96 95 94 94 92 91 |
| 5 | yes | 21,435 | 28 17 6 2 0 0 0 0 0 0 0 0 | 74 68 50 44 33 30 18 15 9 7 4 2 | 87 81 79 74 63 59 52 46 41 37 31 27 |
| 5 | no | 11,608 | 41 29 11 4 1 0 0 0 0 0 0 0 | 86 82 67 61 50 45 30 25 15 11 6 4 | 94 91 89 87 78 74 69 63 58 54 45 41 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.61, 0.58, 0.5, 0.47 | 0.82, 0.67, 0.52, 0.5 | 0.9, 0.7, 0.52, 0.52 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.79, 2.36, 2.32, 2.46 | 1.52, 1.49, 1.52, 1.55 | 1.52, 1.55, 1.52, 1.49 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 50, 52, 57, 63, 66 | 52, 60, 67, 71, 73 | 60, 69, 74, 77, 79 | 71, 76, 80, 82, 84 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 13, 28, 40, 33, 33 | 29, 49, 56, 53, 52 | 46, 60, 67, 66, 66 |
| Daze | 0, 54, 61, 68, 71 | 55, 60, 67, 72, 75 | 61, 66, 72, 77, 79 | 68, 70, 76, 80, 82 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 70, 16, 19, 16, 15 | 75, 30, 32, 28, 29 | 79, 40, 41, 40, 40 |
| Stern Scolding | 0, 41, 50, 57, 58 | 44, 54, 62, 65, 66 | 54, 64, 69, 72, 73 | 65, 71, 75, 77, 78 |
| Orcish Bowmasters | 0, 0, 15, 3, 0 | 0, 26, 14, 4, 1 | 28, 19, 6, 2, 1 | 20, 8, 2, 1, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 28, 24, 22, 21, 24 | 31, 29, 28, 26, 30 | 36, 35, 33, 32, 36 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 28, 21, 6, 7, 8 | 31, 26, 13, 14, 15 | 36, 30, 20, 21, 23 |
| Reanimate | 0, 0, 0, 0, 0 | 43, 52, 53, 49, 48 | 58, 62, 60, 57, 56 | 64, 68, 66, 64, 63 |

They could have stopped Doomsday itself in 87% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/dimir_reanimator/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
