# Mono-White Stompy, post-board

From about 3.3 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 57% | 24% | 17% | 2% | 6.37 | 94% |
| draw | 57% | 25% | 16% | 2% | 6.37 | 94% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 4.6, 3.7, 3.0, 2.4 cards when Doomsday resolves. In game 1 it's 6.8, 5.3, 4.4, 3.7, 3.2.

They take out 4 Swords to Plowshares, 1 Fragment Reality, 1 Essence Reliquary for 3 Containment Priest, 3 Thalia, Guardian of Thraben. Nobody has checked that against real sideboarding. They don't always side out all of their Swords to Plowshares and Fragment Reality, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 5 0 0 0 0 0 0 0 0 0 0 0 | 50 21 16 16 11 4 2 0 0 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 4 0 0 0 0 0 0 0 0 0 0 | 53 20 14 14 11 7 5 3 2 0 0 0 |
| 1 | post-board | 8 5 3 2 1 0 0 0 0 0 0 0 | 50 23 18 18 14 8 5 4 3 3 2 2 | 85 75 67 67 54 46 33 23 19 18 14 12 |
| 1 | game 1 | 9 4 3 2 1 0 0 0 0 0 0 0 | 53 23 15 15 12 8 6 4 3 2 2 2 | 81 69 63 63 51 46 34 21 18 15 12 11 |
| 2 | post-board | 43 21 16 7 4 2 1 0 0 0 0 0 | 83 67 61 60 50 42 30 22 17 15 10 7 | 97 95 93 93 86 82 74 66 62 59 52 48 |
| 2 | game 1 | 44 17 14 7 3 2 1 0 0 0 0 0 | 83 65 57 57 48 41 30 19 14 13 9 6 | 96 92 90 90 83 80 74 62 59 57 50 45 |
| 3 | post-board | 80 60 50 28 17 10 5 2 1 0 0 0 | 97 95 92 92 86 81 71 63 53 49 37 30 | 99 99 98 98 97 97 96 94 92 92 87 85 |
| 3 | game 1 | 78 55 47 27 14 10 5 2 1 0 0 0 | 97 93 90 90 84 78 69 58 50 46 35 28 | 99 99 98 98 97 97 96 92 90 89 85 82 |
| 4 | post-board | 94 89 79 60 48 34 19 11 7 3 1 0 | 99 99 98 98 96 95 91 90 82 79 70 64 | 100 99 99 99 99 99 99 98 98 97 96 95 |
| 4 | game 1 | 93 84 77 57 43 32 18 10 7 3 1 0 | 99 99 97 97 96 94 90 87 80 77 68 60 | 100 100 99 99 99 99 98 98 97 97 96 95 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 140,481 | 46 23 18 8 5 3 1 0 0 0 0 0 | 83 68 63 62 53 46 34 26 20 18 12 9 | 98 96 94 94 88 84 77 69 65 62 56 52 |
| 6 | yes | 62,493 | 43 20 16 7 4 2 1 0 0 0 0 0 | 84 67 61 60 50 41 30 21 16 14 10 7 | 97 96 94 94 87 83 75 66 61 59 51 47 |
| 5 | yes | 29,653 | 37 15 11 5 2 1 0 0 0 0 0 0 | 79 62 55 55 42 34 22 15 10 9 6 4 | 95 93 90 90 80 76 67 57 52 50 42 38 |
| 5 | no | 13,970 | 34 16 10 5 2 1 0 0 0 0 0 0 | 83 70 60 60 46 33 21 15 10 9 6 5 | 94 91 89 89 82 79 73 63 58 56 47 42 |
| 4 | yes | 2,512 | 25 5 3 1 0 0 0 0 0 0 0 0 | 67 52 43 43 27 20 9 4 2 2 1 0 | 89 86 79 79 63 59 50 42 36 34 26 20 |
| 4 | no | 1,257 | 19 2 1 0 0 0 0 0 0 0 0 0 | 78 63 48 48 30 16 6 2 1 0 0 0 | 92 89 84 84 73 70 60 50 43 41 29 23 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.55, 0.58, 0.58, 0.74 | 0.55, 0.55, 0.7, 0.9 | 0.64, 0.67, 0.82, 1.0 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 1.0, 1.0 | 1.46, 1.43, 1.35, 1.25 | 1.4, 1.4, 1.4, 1.38 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 29, 30, 34, 37, 32 | 33, 33, 36, 37, 32 | 35, 35, 36, 36, 34 | 37, 35, 37, 37, 38 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 29, 40, 12, 10, 12 | 61, 46, 21, 20, 25 | 65, 51, 31, 31, 37 |
| Thalia, Guardian of Thraben | 0, 0, 0, 0, 0 | 15, 30, 23, 15, 10 | 40, 35, 28, 21, 19 | 44, 39, 34, 28, 28 |
| Containment Priest | 0, 0, 0, 0, 0 | 4, 9, 10, 9, 6 | 11, 11, 12, 11, 9 | 13, 13, 14, 13, 11 |
| Anointed Peacekeeper | 0, 0, 0, 0, 0 | 5, 31, 28, 15, 14 | 37, 46, 38, 26, 27 | 52, 54, 47, 36, 40 |

The runs are in `research/decks/mono_white_stompy/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
