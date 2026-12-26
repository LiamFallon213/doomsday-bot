# Mono-Red Stompy, post-board

From about 2.1 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 60% | 24% | 14% | 2% | 6.43 | 95% |
| draw | 60% | 24% | 14% | 2% | 6.44 | 95% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 4.5, 3.5, 2.7, 2.0 cards when Doomsday resolves. In game 1 it's 6.9, 5.2, 4.2, 3.6, 3.3.

They take out 4 The One Ring, 1 Pinnacle Monk for 3 Disruptor Flute, 2 Faerie Macabre. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 4 4 0 0 0 0 0 0 0 0 0 0 | 21 21 8 8 3 2 2 0 0 0 0 0 | 54 54 36 35 25 25 19 9 8 6 2 1 |
| 0 | game 1 | 5 5 0 0 0 0 0 0 0 0 0 0 | 26 26 11 11 10 8 4 2 1 1 0 0 | 70 70 56 55 44 43 33 24 20 18 10 7 |
| 1 | post-board | 21 21 9 9 4 3 2 1 0 0 0 0 | 52 51 35 35 25 24 19 10 8 6 4 2 | 79 79 66 66 53 53 43 39 33 30 23 17 |
| 1 | game 1 | 25 24 9 9 8 6 3 1 1 0 0 0 | 65 64 51 50 41 40 30 22 17 15 8 6 | 92 92 85 84 72 72 64 60 54 53 44 38 |
| 2 | post-board | 51 47 32 31 21 19 16 6 4 2 2 1 | 81 79 68 67 55 53 43 37 32 27 23 16 | 94 94 89 89 81 80 74 72 65 63 56 52 |
| 2 | game 1 | 60 56 38 37 33 31 22 11 8 4 3 1 | 90 89 82 81 71 68 61 55 49 44 38 30 | 98 98 97 96 92 92 88 87 83 82 77 73 |
| 3 | post-board | 74 68 55 52 41 39 34 19 16 8 7 4 | 95 93 88 87 80 77 69 66 60 55 50 42 | 98 98 97 96 94 93 90 90 86 85 80 78 |
| 3 | game 1 | 85 79 68 64 58 56 49 36 29 18 14 10 | 98 98 96 95 91 89 85 83 78 75 70 64 | 100 100 99 99 98 98 98 97 96 96 94 92 |
| 4 | post-board | 87 81 71 67 57 54 47 37 32 21 19 13 | 98 97 94 94 90 88 84 82 77 74 69 64 | 99 99 98 98 96 96 95 95 93 92 90 89 |
| 4 | game 1 | 95 92 86 83 78 75 70 63 56 46 39 32 | 100 99 99 99 98 97 96 95 93 91 89 87 | 100 100 100 100 100 100 99 99 99 99 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 154,677 | 55 50 35 34 23 21 18 6 5 2 2 1 | 84 82 72 71 60 57 48 41 36 30 25 18 | 95 95 92 91 85 84 78 76 70 68 61 57 |
| 6 | yes | 66,363 | 48 45 30 29 19 18 14 5 4 2 1 1 | 80 78 66 65 52 51 40 35 30 25 21 14 | 93 93 88 88 79 78 71 70 63 61 53 48 |
| 5 | yes | 28,277 | 35 33 21 20 13 11 9 3 2 1 1 0 | 69 67 52 52 38 36 27 24 20 16 13 8 | 87 87 79 79 66 65 57 55 47 45 37 33 |
| 5 | no | 11,831 | 53 49 35 33 26 23 15 8 6 2 2 1 | 84 83 73 72 60 58 49 44 37 33 27 20 | 94 94 91 90 83 83 78 76 70 69 60 56 |
| 4 | yes | 1,669 | 13 13 7 7 3 3 2 0 0 0 0 0 | 44 42 27 27 15 15 10 7 6 4 3 1 | 74 74 59 58 40 39 31 29 22 21 15 12 |
| 4 | no | 418 | 37 33 21 21 15 11 6 1 0 0 0 0 | 77 77 61 61 40 38 30 27 21 17 13 7 | 94 94 88 88 76 76 67 66 55 54 46 43 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.7, 0.82, 0.95, 0.95 | 0.86, 0.82, 0.9, 1.05 | 0.9, 0.86, 1.0, 1.16 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.98, 0.98, 0.98, 0.96 | 0.85, 0.8, 0.79, 0.73 | 0.66, 0.61, 0.67, 0.59 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 12, 9, 11, 14, 14 | 9, 11, 13, 15, 15 | 11, 13, 14, 16, 17 | 14, 14, 15, 16, 18 |
| Strip Mine | 0, 0, 0, 0, 0 | 27, 25, 24, 22, 21 | 31, 29, 28, 26, 25 | 35, 34, 32, 30, 28 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 27, 20, 5, 6, 6 | 31, 24, 10, 11, 12 | 35, 28, 15, 16, 17 |
| Ragavan | 0, 0, 0, 0, 0 | 9, 5, 5, 4, 3 | 12, 7, 7, 6, 5 | 14, 9, 9, 8, 8 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 32, 36, 17, 11, 9 | 60, 42, 24, 19, 18 | 63, 47, 31, 27, 26 |
| Blood Moon | 0, 0, 0, 0, 0 | 7, 30, 22, 10, 9 | 38, 45, 30, 18, 17 | 52, 52, 38, 26, 25 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 25, 34, 23, 14, 8 | 48, 38, 28, 19, 14 | 51, 42, 33, 25, 20 |

The runs are in `research/decks/mono_red_stompy/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
