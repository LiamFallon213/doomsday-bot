# Golgari Midrange, post-board

From about 2.6 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 66% | 22% | 11% | 1% | 6.54 | 98% |
| draw | 66% | 22% | 11% | 1% | 6.54 | 98% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 3.2, 2.3, 1.9, 1.8 cards when Doomsday resolves. In game 1 it's 6.8, 4.4, 3.5, 3.2, 3.0.

They take out 4 Fatal Push, 4 Wary Zone Guard, 2 The One Ring for 4 Disruptor Flute, 4 Orcish Bowmasters, 2 Thoughtseize. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 24 9 5 3 1 0 0 0 0 0 0 0 | 60 46 38 31 20 16 10 7 5 4 2 2 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 34 16 9 7 2 2 0 0 0 0 0 0 | 86 78 63 58 41 34 25 19 13 10 7 5 |
| 1 | post-board | 22 12 7 4 2 1 0 0 0 0 0 0 | 60 45 36 31 21 17 12 9 7 6 4 3 | 81 74 68 62 54 49 43 35 31 27 23 19 |
| 1 | game 1 | 34 19 13 10 4 3 2 1 1 0 0 0 | 81 73 58 53 38 32 24 20 15 13 10 8 | 94 91 88 86 81 78 74 66 62 58 52 45 |
| 2 | post-board | 48 35 24 17 10 6 3 2 1 1 0 0 | 82 73 63 59 50 45 37 32 26 23 18 15 | 91 88 86 83 77 74 70 64 60 57 51 48 |
| 2 | game 1 | 73 59 47 38 21 18 10 7 4 3 2 1 | 93 91 85 84 75 72 67 62 55 51 43 38 | 98 97 96 95 94 93 92 88 87 85 82 79 |
| 3 | post-board | 70 59 46 37 26 20 12 9 5 3 2 1 | 91 88 80 78 72 68 61 57 50 47 40 36 | 96 94 93 92 88 87 85 81 79 77 72 70 |
| 3 | game 1 | 92 85 72 64 50 42 31 24 16 11 7 5 | 98 98 96 96 92 92 90 86 83 80 74 68 | 99 99 99 99 98 98 98 96 96 95 94 94 |
| 4 | post-board | 80 72 62 54 43 36 26 21 14 11 7 5 | 95 93 87 86 82 79 74 71 66 64 57 54 | 98 97 96 95 92 92 90 88 86 85 81 80 |
| 4 | game 1 | 98 97 92 88 83 76 67 56 47 37 29 23 | 100 100 99 99 98 98 98 97 96 95 93 91 | 100 100 100 100 100 100 99 99 99 99 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 167,036 | 50 37 26 19 11 7 4 3 1 1 0 0 | 84 76 66 62 53 48 40 34 28 25 20 17 | 93 90 88 85 80 77 73 67 64 60 55 51 |
| 6 | yes | 60,224 | 44 31 21 15 8 5 3 2 1 1 0 0 | 80 71 61 56 46 41 33 28 23 20 15 13 | 90 87 84 81 75 72 67 61 57 53 47 44 |
| 5 | yes | 22,983 | 34 22 15 10 5 3 1 1 0 0 0 0 | 73 61 49 45 34 30 23 19 15 13 9 8 | 85 80 77 72 64 60 55 48 44 40 34 32 |
| 5 | no | 4,074 | 60 50 34 29 17 11 4 2 1 1 0 0 | 90 84 76 72 65 60 49 45 39 35 27 23 | 95 93 93 90 85 84 81 77 74 71 65 61 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.61, 0.7, 0.86, 1.0 | 0.67, 0.78, 0.95, 1.05 | 0.78, 0.86, 0.95, 1.0 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.58, 1.55, 1.58, 1.58 | 0.84, 0.74, 0.7, 0.61 | 0.54, 0.46, 0.43, 0.44 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Orcish Bowmasters | 0, 4, 16, 10, 6 | 4, 11, 8, 6, 6 | 14, 8, 7, 7, 7 | 9, 8, 8, 8, 8 |
| Strip Mine | 0, 0, 0, 0, 0 | 34, 28, 28, 29, 36 | 38, 34, 34, 36, 43 | 43, 40, 41, 43, 51 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 34, 24, 8, 9, 12 | 38, 29, 16, 19, 23 | 43, 35, 24, 29, 34 |
| Discard | 0, 0, 0, 0, 0 | 79, 22, 20, 23, 29 | 83, 37, 38, 43, 50 | 86, 51, 54, 60, 66 |
| Reanimate | 0, 0, 0, 0, 0 | 36, 29, 26, 25, 26 | 43, 36, 33, 33, 36 | 48, 42, 40, 42, 45 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 32, 30, 12, 11, 13 | 54, 38, 22, 22, 26 | 58, 45, 31, 32, 37 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 0, 2, 5, 7, 8 | 2, 5, 10, 13, 15 | 7, 10, 16, 21, 26 |

The runs are in `research/decks/golgari_midrange/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
