# Mono-White Stompy, post-board

From about 3.3 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 59% | 24% | 15% | 2% | 6.40 | 94% |
| draw | 59% | 24% | 15% | 2% | 6.40 | 94% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 4.7, 3.8, 3.0, 2.3 cards when Doomsday resolves. In game 1 it's 6.8, 5.3, 4.4, 3.7, 3.2.

They take out 4 Swords to Plowshares, 1 Fragment Reality, 1 Essence Reliquary for 3 Containment Priest, 3 Thalia, Guardian of Thraben. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 5 0 0 0 0 0 0 0 0 0 0 0 | 50 23 17 17 12 4 2 0 0 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 53 20 14 14 11 7 5 3 2 0 0 0 |
| 1 | post-board | 9 6 3 2 1 1 0 0 0 0 0 0 | 50 25 21 21 16 9 6 5 4 3 2 2 | 86 78 70 70 57 48 34 26 21 20 16 14 |
| 1 | game 1 | 9 4 3 2 1 0 0 0 0 0 0 0 | 53 23 15 15 12 8 6 4 3 2 2 2 | 81 69 63 63 51 46 34 21 18 15 12 11 |
| 2 | post-board | 44 23 17 8 4 2 1 0 0 0 0 0 | 83 69 63 63 52 44 32 25 19 17 12 8 | 98 96 94 94 88 84 76 70 65 62 55 51 |
| 2 | game 1 | 44 17 14 7 3 2 1 0 0 0 0 0 | 83 65 57 57 48 41 30 19 14 13 9 6 | 96 92 90 90 83 80 74 62 59 57 50 45 |
| 3 | post-board | 81 63 51 30 19 11 6 3 2 1 0 0 | 98 96 94 94 88 83 73 67 57 52 40 33 | 99 99 99 99 98 98 97 96 94 93 89 87 |
| 3 | game 1 | 78 55 47 27 14 10 5 2 1 0 0 0 | 97 93 90 90 84 78 69 58 50 46 35 28 | 99 99 98 98 97 97 96 92 90 89 85 82 |
| 4 | post-board | 95 91 82 65 53 36 22 13 8 3 1 0 | 99 99 98 98 97 96 93 92 86 82 74 69 | 100 100 100 100 99 99 99 99 98 98 97 97 |
| 4 | game 1 | 93 84 77 57 43 32 18 10 7 3 1 0 | 99 99 97 97 96 94 90 87 80 77 68 60 | 100 100 99 99 99 99 98 98 97 97 96 95 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 145,231 | 47 25 20 8 5 3 1 1 0 0 0 0 | 84 70 65 64 55 47 36 28 22 20 14 10 | 98 97 95 95 90 85 79 73 68 65 58 54 |
| 6 | yes | 62,509 | 42 22 17 7 4 2 1 0 0 0 0 0 | 84 68 62 62 52 42 31 24 17 15 11 8 | 97 96 95 95 89 85 76 69 64 61 54 50 |
| 5 | yes | 28,533 | 37 17 12 5 3 1 0 0 0 0 0 0 | 79 64 57 57 44 35 23 17 11 10 6 5 | 96 94 92 92 82 78 68 61 55 53 45 40 |
| 5 | no | 12,395 | 33 17 10 5 2 1 0 0 0 0 0 0 | 84 74 66 66 49 33 21 16 11 9 6 4 | 94 92 91 91 85 82 76 69 63 62 51 46 |
| 4 | yes | 1,876 | 22 1 0 0 0 0 0 0 0 0 0 0 | 64 50 42 42 26 18 7 2 0 0 0 0 | 92 89 81 81 65 59 49 43 36 34 26 21 |
| 4 | no | 1,095 | 16 1 0 0 0 0 0 0 0 0 0 0 | 76 65 52 52 31 15 5 1 0 0 0 0 | 90 87 85 85 73 71 63 53 46 45 31 26 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.55, 0.55, 0.58, 0.74 | 0.55, 0.55, 0.67, 0.9 | 0.61, 0.64, 0.74, 0.95 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 1.0, 1.0 | 1.79, 1.82, 1.72, 1.46 | 1.72, 1.79, 1.79, 1.75 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 28, 24, 27, 27, 19 | 26, 25, 26, 24, 16 | 27, 25, 24, 21, 14 | 28, 23, 22, 19, 14 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 28, 39, 12, 10, 12 | 60, 45, 21, 20, 24 | 64, 50, 30, 30, 36 |
| Thalia, Guardian of Thraben | 0, 0, 0, 0, 0 | 17, 34, 27, 17, 12 | 45, 39, 33, 25, 22 | 50, 44, 39, 33, 32 |
| Containment Priest | 0, 0, 0, 0, 0 | 11, 26, 30, 28, 21 | 32, 31, 35, 34, 30 | 37, 36, 41, 41, 39 |
| Anointed Peacekeeper | 0, 0, 0, 0, 0 | 4, 30, 29, 15, 13 | 37, 46, 38, 25, 26 | 52, 53, 47, 36, 39 |

The runs are in `research/decks/mono_white_stompy/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
