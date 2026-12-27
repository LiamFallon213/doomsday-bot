# Mono-Black Aggro, post-board

From about 2.8 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 43% | 25% | 28% | 5% | 6.05 | 83% |
| draw | 43% | 25% | 28% | 5% | 6.05 | 83% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.0, 3.3, 2.1, 1.2, 1.0 cards when Doomsday resolves. In game 1 it's 6.8, 3.6, 2.7, 1.9, 1.7.

They take out 4 Fatal Push for 2 Duress, 2 Faerie Macabre. Nobody has checked that against real sideboarding. They don't always side out all of their Fatal Push, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 12 6 3 1 0 0 0 0 0 0 0 | 73 55 42 34 26 20 15 10 7 5 3 2 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 45 29 20 10 4 2 0 0 0 0 0 0 | 95 87 79 69 57 45 35 28 22 16 12 8 |
| 1 | post-board | 28 20 13 9 6 4 2 1 1 0 0 0 | 74 58 46 39 32 26 21 17 14 11 9 7 | 92 89 85 81 75 69 62 54 48 41 36 31 |
| 1 | game 1 | 44 33 23 15 9 6 4 2 1 1 0 0 | 93 83 73 65 55 45 37 31 26 21 16 13 | 99 98 97 95 93 89 85 79 73 67 61 55 |
| 2 | post-board | 71 55 39 28 19 12 8 4 2 1 1 0 | 96 92 88 83 76 70 61 53 44 37 31 25 | 99 98 97 96 94 93 91 87 84 81 77 72 |
| 2 | game 1 | 88 77 62 48 34 23 14 9 5 3 1 1 | 99 98 96 94 90 87 80 74 67 60 52 45 | 100 100 99 99 98 98 97 96 94 93 90 87 |
| 3 | post-board | 92 85 74 60 45 31 20 12 6 3 2 1 | 99 98 96 95 92 89 84 80 73 67 59 53 | 100 99 99 99 98 97 97 95 94 92 90 88 |
| 3 | game 1 | 97 94 87 77 64 50 36 24 15 8 4 2 | 100 99 99 98 97 95 92 90 86 82 76 71 | 100 100 100 100 99 99 99 98 98 97 96 94 |
| 4 | post-board | 95 90 81 70 56 41 28 18 10 6 3 1 | 99 99 97 96 94 92 88 85 79 75 67 62 | 100 100 99 99 98 98 98 96 96 94 92 91 |
| 4 | game 1 | 98 95 90 82 70 57 42 30 19 11 6 3 | 100 100 99 98 97 96 94 92 88 85 80 75 | 100 100 100 100 100 99 99 98 98 98 96 96 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 108,497 | 73 58 42 31 22 15 10 6 4 2 1 0 | 97 94 90 86 80 74 66 58 50 42 35 30 | 99 99 98 98 96 95 93 91 88 85 82 78 |
| 6 | yes | 65,857 | 69 52 35 25 17 11 7 4 2 1 0 0 | 96 92 87 82 75 68 59 50 41 34 27 23 | 99 99 98 97 95 93 91 87 84 80 76 71 |
| 5 | yes | 39,799 | 62 41 27 18 11 6 3 2 1 0 0 0 | 94 89 82 75 66 57 47 37 30 24 19 15 | 98 98 97 95 92 89 86 81 76 71 65 59 |
| 5 | no | 35,412 | 83 70 55 37 24 14 8 5 2 1 0 0 | 94 92 90 87 83 79 72 64 56 48 39 32 | 97 96 96 95 94 93 91 89 87 85 82 79 |
| 4 | yes | 6,170 | 54 30 20 12 6 3 1 1 0 0 0 0 | 88 80 71 63 52 45 34 25 20 16 11 9 | 96 94 91 89 83 79 74 66 61 55 49 43 |
| 4 | no | 7,025 | 75 58 44 28 17 9 5 3 1 0 0 0 | 93 90 85 81 75 68 60 51 41 35 27 22 | 97 96 95 94 91 89 87 84 80 76 72 67 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.47, 0.47, 0.55, 0.55 | 0.47, 0.55, 0.58, 0.52 | 0.55, 0.67, 0.58, 0.5 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.04, 1.04, 1.04, 1.02 | 0.82, 0.89, 0.9, 0.94 | 0.74, 0.87, 0.96, 0.96 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 3, 5, 6, 7, 8 | 4, 6, 8, 8, 9 | 6, 8, 9, 10, 10 | 8, 9, 10, 11, 12 |
| Kill | 0, 13, 16, 17, 18 | 12, 16, 18, 20, 20 | 15, 19, 21, 22, 23 | 18, 21, 23, 24, 25 |
| Orcish Bowmasters | 0, 0, 18, 8, 1 | 0, 9, 6, 1, 0 | 12, 5, 2, 0, 0 | 5, 3, 0, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 33, 28, 29, 28, 33 | 41, 35, 35, 34, 39 | 46, 41, 41, 40, 44 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 33, 24, 8, 9, 9 | 41, 30, 16, 17, 18 | 46, 36, 24, 25, 26 |
| Discard | 0, 0, 0, 0, 0 | 83, 26, 11, 11, 12 | 87, 34, 21, 21, 22 | 89, 42, 30, 30, 32 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 10, 28, 26, 14, 11 | 38, 39, 36, 23, 21 | 47, 48, 43, 32, 30 |

The runs are in `research/decks/mono_black_aggro/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
