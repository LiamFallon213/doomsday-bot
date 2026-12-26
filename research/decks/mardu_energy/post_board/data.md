# Mardu Energy, post-board

From about 3.3 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four. Strip Mine counts, and so does discard. On the draw they only keep a hand for discard alone half the time.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 65% | 23% | 11% | 1% | 6.52 | 97% |
| draw | 51% | 25% | 22% | 3% | 6.23 | 94% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 5.1, 4.0, 2.6, 1.6 cards when Doomsday resolves. In game 1 it's 6.8, 5.7, 4.6, 3.3, 2.6.

They take out 2 Galvanic Discharge, 2 Static Prison for 4 Thoughtseize. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 17 0 0 0 0 0 0 0 0 0 0 0 | 84 66 53 45 31 21 14 10 7 6 4 3 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 92 86 79 64 50 39 30 23 18 14 9 |
| 1 | post-board | 16 2 1 1 0 0 0 0 0 0 0 0 | 82 63 51 42 29 19 13 10 7 6 5 3 | 97 95 93 91 86 80 74 67 62 56 51 46 |
| 1 | game 1 | 32 7 4 3 2 2 1 1 1 1 0 0 | 97 90 83 75 61 48 38 30 24 19 16 12 | 99 99 98 98 96 95 92 89 86 82 79 75 |
| 2 | post-board | 81 64 48 36 23 17 12 9 7 6 4 3 | 99 97 95 93 88 82 75 69 64 58 52 47 | 100 99 99 99 98 97 96 95 94 93 91 88 |
| 2 | game 1 | 96 88 78 68 49 39 31 24 19 15 10 8 | 100 99 98 98 96 95 92 88 86 81 78 73 | 100 100 100 100 99 99 99 98 98 97 96 95 |
| 3 | post-board | 98 95 90 82 73 64 56 48 41 35 29 24 | 100 99 99 98 97 96 95 93 91 88 86 82 | 100 100 100 100 99 99 99 98 98 98 97 96 |
| 3 | game 1 | 99 98 96 92 87 80 73 66 59 52 45 39 | 100 100 99 99 98 98 97 96 95 94 92 90 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| 4 | post-board | 99 97 95 91 86 80 73 65 57 50 44 38 | 100 100 99 99 98 98 96 96 94 92 90 88 | 100 100 100 100 100 100 99 99 99 98 98 97 |
| 4 | game 1 | 99 98 96 94 90 84 78 71 63 56 49 42 | 100 100 100 99 99 98 98 97 96 94 93 91 | 100 100 100 100 100 100 100 99 99 99 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 133,546 | 83 66 50 38 25 18 13 9 7 6 4 3 | 99 98 96 94 90 84 78 72 67 61 56 50 | 100 99 99 99 98 98 97 96 95 94 92 90 |
| 6 | yes | 56,932 | 81 64 48 36 23 16 12 9 7 5 4 3 | 99 97 96 93 89 82 75 69 63 57 52 46 | 100 99 99 99 99 98 97 96 95 93 91 89 |
| 5 | yes | 30,864 | 72 52 38 27 16 12 9 7 5 4 3 2 | 97 94 91 88 81 72 63 56 50 44 39 33 | 99 98 98 97 96 95 94 92 90 87 84 80 |
| 5 | no | 9,721 | 88 74 62 50 34 26 21 15 11 9 7 5 | 99 98 96 95 91 87 81 77 72 67 62 57 | 100 99 99 99 99 98 98 97 96 95 93 92 |
| 4 | yes | 2,860 | 62 37 24 17 9 5 4 3 2 1 1 1 | 95 91 87 82 71 57 46 38 34 28 23 18 | 98 97 97 96 94 91 89 85 82 77 72 65 |
| 4 | no | 744 | 76 54 38 26 13 7 5 2 1 1 0 0 | 97 95 92 90 82 73 66 58 51 44 37 30 | 99 99 98 98 97 95 95 92 90 88 85 81 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.11, 0.95, 0.82, 0.64 | 1.11, 1.11, 0.78, 0.61 | 1.28, 1.16, 0.7, 0.64 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 1.0, 0.98 | 0.77, 0.8, 0.9, 0.96 | 0.84, 0.9, 0.92, 1.0 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 0, 24, 32, 37, 41 | 24, 31, 37, 42, 46 | 31, 36, 42, 47, 51 | 36, 41, 47, 51, 55 |
| Orcish Bowmasters | 0, 0, 35, 28, 7 | 0, 30, 25, 9, 1 | 34, 24, 11, 3, 0 | 25, 11, 5, 1, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 60, 53, 48, 44, 46 | 62, 57, 52, 48, 49 | 65, 60, 55, 52, 53 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 59, 35, 7, 8, 8 | 62, 39, 13, 14, 16 | 65, 42, 20, 21, 23 |
| Ragavan | 0, 0, 0, 0, 0 | 6, 12, 14, 10, 7 | 18, 17, 19, 15, 12 | 23, 22, 24, 19, 17 |
| Discard | 0, 0, 0, 0, 0 | 39, 53, 32, 22, 17 | 72, 65, 46, 36, 31 | 80, 73, 56, 47, 42 |

The runs are in `research/decks/mardu_energy/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
