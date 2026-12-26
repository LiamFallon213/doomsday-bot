# Mono-Black Scam, post-board

From about 3.0 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 54% | 25% | 20% | 2% | 6.30 | 94% |
| draw | 54% | 25% | 20% | 2% | 6.30 | 94% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.3, 3.4, 2.6, 2.2, 2.1 cards when Doomsday resolves. In game 1 it's 6.8, 4.5, 3.6, 3.2, 3.2.

They take out 4 Fatal Push, 1 Bloodchief's Thirst, 1 Sheoldred's Edict for 3 Faerie Macabre, 3 Mai, Scornful Striker. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 34 11 6 4 2 1 0 0 0 0 0 0 | 76 59 51 45 34 26 17 10 8 6 4 3 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 47 19 14 10 5 3 1 0 0 0 0 0 | 86 72 68 59 47 40 30 19 16 13 10 8 |
| 1 | post-board | 31 15 10 6 3 2 1 0 0 0 0 0 | 73 56 47 44 33 25 19 14 10 9 6 5 | 90 85 82 80 73 66 60 50 47 42 36 33 |
| 1 | game 1 | 39 22 14 11 5 2 1 1 0 0 0 0 | 84 69 62 57 43 37 29 21 17 15 10 9 | 94 91 90 88 83 81 75 65 61 57 51 48 |
| 2 | post-board | 62 45 34 25 15 10 6 4 2 1 1 0 | 91 86 80 77 69 60 52 46 39 36 29 25 | 96 95 94 93 90 88 86 81 79 76 72 69 |
| 2 | game 1 | 74 59 47 37 25 17 10 6 4 2 1 1 | 95 92 89 87 79 74 68 60 54 50 42 39 | 98 98 97 97 95 95 94 90 89 87 84 82 |
| 3 | post-board | 84 75 66 54 42 34 24 17 11 8 4 3 | 97 95 92 91 88 84 80 77 71 68 62 57 | 98 98 98 97 96 96 95 93 92 91 89 88 |
| 3 | game 1 | 92 84 78 69 57 48 37 28 20 14 9 6 | 98 98 97 96 94 92 90 87 83 81 76 72 | 99 99 99 99 98 98 98 97 96 96 95 95 |
| 4 | post-board | 92 87 82 74 65 57 47 38 30 23 16 12 | 98 98 96 96 94 92 90 88 85 83 79 77 | 99 99 99 99 98 98 97 96 96 96 94 94 |
| 4 | game 1 | 97 94 91 86 78 72 63 54 45 37 28 21 | 99 99 99 98 97 97 96 95 93 92 89 87 | 100 100 100 100 99 99 99 99 98 98 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 132,365 | 67 52 40 30 19 13 7 4 3 2 1 1 | 94 90 84 82 75 67 60 53 45 42 35 30 | 98 97 96 96 93 92 90 86 85 82 78 76 |
| 6 | yes | 64,415 | 60 42 31 22 13 8 5 3 2 1 1 0 | 91 85 78 76 67 58 49 42 35 32 25 22 | 96 94 94 93 89 88 85 79 78 75 70 67 |
| 5 | yes | 36,858 | 48 30 21 14 7 5 3 1 1 1 0 0 | 85 77 67 65 53 43 34 29 23 21 15 13 | 92 90 88 87 81 79 75 67 65 61 55 52 |
| 5 | no | 14,261 | 59 46 35 29 18 10 6 4 2 1 1 0 | 89 84 79 76 68 62 53 47 42 39 32 29 | 95 93 92 91 89 87 85 81 80 77 73 71 |
| 4 | yes | 2,842 | 29 13 8 5 2 1 1 0 0 0 0 0 | 71 61 47 44 32 23 17 13 9 8 6 5 | 84 79 77 75 65 61 56 46 44 39 33 29 |
| 4 | no | 1,153 | 32 21 14 12 4 1 0 0 0 0 0 0 | 76 67 58 54 44 36 26 21 18 17 11 9 | 89 85 83 82 76 74 68 62 60 55 50 47 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.61, 0.74, 0.95, 1.16 | 0.67, 0.86, 1.05, 1.22 | 0.86, 0.95, 1.05, 1.16 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.96, 0.98, 1.0, 0.96 | 1.0, 0.92, 0.98, 0.87 | 0.94, 0.79, 0.87, 0.73 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 15, 7, 11, 15, 19 | 6, 11, 15, 21, 25 | 10, 15, 20, 25, 29 | 15, 20, 25, 28, 31 |
| Orcish Bowmasters | 0, 3, 16, 14, 9 | 4, 13, 11, 10, 8 | 16, 11, 9, 10, 8 | 12, 10, 10, 10, 9 |
| Discard | 0, 0, 0, 0, 0 | 74, 18, 17, 20, 25 | 78, 30, 32, 39, 45 | 82, 44, 48, 56, 62 |
| Reanimate | 0, 0, 0, 0, 0 | 33, 28, 24, 23, 23 | 42, 34, 32, 32, 35 | 48, 41, 40, 41, 46 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 4, 5, 6, 7, 8 | 8, 8, 10, 12, 15 | 11, 13, 15, 19, 23 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 1, 3, 9, 14, 17 | 4, 10, 18, 25, 31 | 12, 19, 30, 39, 47 |

The runs are in `research/decks/mono_black_scam/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
