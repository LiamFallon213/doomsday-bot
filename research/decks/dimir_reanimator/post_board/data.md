# Dimir Reanimator, post-board

From about 2.0 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 65% | 23% | 12% | 0% | 6.52 | 89% |
| draw | 65% | 23% | 13% | 0% | 6.52 | 89% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 5.3, 4.5, 4.1, 4.2 cards when Doomsday resolves. In game 1 it's 6.8, 5.4, 4.5, 4.1, 4.2.

They take out 4 Fatal Push for 2 Force of Negation, 2 Orcish Bowmasters. Nobody has checked that against real sideboarding. They don't always side out all of their Fatal Push, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 15%, 50% and 35% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 68 50 37 25 21 16 9 4 1 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 73 52 37 22 16 13 9 4 1 0 0 0 |
| 1 | post-board | 6 4 1 1 0 0 0 0 0 0 0 0 | 66 50 38 28 23 17 10 5 2 1 1 0 | 89 84 80 72 64 57 49 42 35 30 25 22 |
| 1 | game 1 | 6 4 1 0 0 0 0 0 0 0 0 0 | 72 53 39 26 20 15 9 5 2 1 0 0 | 94 88 84 75 67 59 50 42 34 29 24 20 |
| 2 | post-board | 40 24 12 6 4 2 1 0 0 0 0 0 | 83 79 65 60 48 43 32 26 17 12 7 5 | 93 89 87 84 76 72 68 61 56 52 46 42 |
| 2 | game 1 | 46 26 11 3 1 0 0 0 0 0 0 0 | 88 84 70 64 51 45 33 26 17 12 7 4 | 96 93 91 88 80 77 72 65 60 55 48 43 |
| 3 | post-board | 58 40 24 15 9 6 3 2 1 0 0 0 | 86 84 70 67 54 51 38 34 26 22 16 13 | 94 91 89 87 79 76 72 65 61 57 50 46 |
| 3 | game 1 | 65 44 24 11 4 1 0 0 0 0 0 0 | 91 89 76 72 58 54 39 35 25 21 14 11 | 97 94 93 91 84 81 77 70 66 61 52 48 |
| 4 | post-board | 63 46 29 18 12 8 6 4 2 1 0 0 | 88 86 73 69 58 55 42 38 29 26 20 17 | 95 92 91 89 81 79 75 68 65 62 54 50 |
| 4 | game 1 | 72 53 32 17 7 2 1 0 0 0 0 0 | 93 91 80 77 65 61 46 42 30 27 19 16 | 98 96 95 94 88 85 82 75 71 68 58 54 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 115,986 | 43 26 13 7 4 2 1 1 0 0 0 0 | 85 81 67 61 50 44 34 27 18 13 8 6 | 94 90 88 86 78 75 70 63 59 54 48 43 |
| 7 | no | 4,858 | 8 2 1 1 0 0 0 0 0 0 0 0 | 92 90 86 85 82 79 69 57 38 26 10 7 | 97 96 95 94 92 91 90 89 87 86 84 83 |
| 6 | yes | 42,226 | 41 24 12 6 3 1 1 0 0 0 0 0 | 82 78 62 57 44 39 27 22 14 10 6 4 | 93 88 86 83 73 69 64 57 52 48 41 36 |
| 6 | no | 989 | 6 1 1 0 0 0 0 0 0 0 0 0 | 96 95 93 92 90 87 80 67 44 31 11 7 | 99 98 98 97 96 96 96 94 94 94 92 92 |
| 5 | yes | 17,790 | 29 17 8 4 2 1 0 0 0 0 0 0 | 72 67 50 44 33 29 19 15 9 6 4 3 | 87 80 77 73 62 57 52 45 40 36 30 27 |
| 5 | no | 5,925 | 39 25 10 4 1 0 0 0 0 0 0 0 | 84 80 66 60 48 42 29 22 14 9 5 3 | 94 89 87 85 76 73 68 61 55 51 42 38 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.61, 0.58, 0.55, 0.64 | 0.78, 0.61, 0.58, 0.64 | 0.9, 0.64, 0.55, 0.61 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.06, 1.15, 1.13, 1.13 | 1.17, 1.15, 1.17, 1.2 | 1.22, 1.2, 1.17, 1.17 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 46, 48, 53, 59, 63 | 50, 57, 65, 69, 72 | 57, 67, 73, 76, 79 | 69, 75, 80, 83, 85 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 13, 28, 39, 34, 34 | 31, 50, 56, 55, 56 | 49, 60, 68, 69, 70 |
| Daze | 0, 51, 60, 67, 70 | 54, 60, 68, 73, 76 | 61, 68, 74, 78, 82 | 69, 74, 79, 83, 86 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 72, 18, 22, 19, 19 | 77, 34, 36, 35, 36 | 82, 46, 48, 48, 49 |
| Force of Negation | 25, 28, 32, 37, 40 | 29, 35, 41, 44, 48 | 35, 43, 48, 52, 55 | 44, 50, 55, 58, 61 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 7, 15, 24, 20, 21 | 15, 29, 36, 34, 35 | 25, 38, 46, 46, 47 |
| Kill | 0, 19, 23, 28, 32 | 19, 23, 29, 34, 38 | 24, 29, 35, 40, 44 | 30, 35, 41, 46, 49 |
| Orcish Bowmasters | 0, 0, 8, 2, 1 | 0, 16, 9, 3, 2 | 17, 11, 4, 2, 2 | 12, 5, 3, 2, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 29, 26, 23, 22, 26 | 33, 31, 29, 29, 33 | 37, 36, 35, 36, 39 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 29, 22, 6, 8, 9 | 33, 27, 14, 16, 18 | 37, 32, 21, 24, 26 |
| Reanimate | 0, 0, 0, 0, 0 | 43, 52, 54, 50, 52 | 58, 62, 62, 59, 60 | 64, 68, 68, 67, 68 |

They could have stopped Doomsday itself in 86% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/dimir_reanimator/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
