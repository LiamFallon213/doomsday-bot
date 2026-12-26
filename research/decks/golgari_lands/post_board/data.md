# Golgari Lands, post-board

From about 1.2 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four. Strip Mine counts.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 48% | 25% | 24% | 3% | 6.17 | 89% |
| draw | 47% | 25% | 24% | 3% | 6.16 | 88% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 5.0, 4.2, 3.6, 1.9 cards when Doomsday resolves. In game 1 it's 6.9, 5.7, 4.9, 4.5, 2.5.

They take out 2 Toxic Deluge, 2 Once Upon a Time, 2 Sowing Mycospawn for 2 Disruptor Flute, 2 Faerie Macabre, 2 Veil of Summer. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 16 1 1 1 1 1 1 1 1 1 1 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 29 24 1 1 1 1 1 1 1 1 1 1 |
| 1 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 9 9 0 0 0 0 0 0 0 0 0 0 | 37 37 15 15 15 15 15 10 10 8 8 7 |
| 1 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 16 0 0 0 0 0 0 0 0 0 0 | 54 44 26 26 26 26 26 20 20 18 14 10 |
| 2 | post-board | 4 4 0 0 0 0 0 0 0 0 0 0 | 32 32 9 9 9 9 9 7 7 7 7 6 | 62 62 46 46 45 45 45 35 35 29 29 24 |
| 2 | game 1 | 6 6 0 0 0 0 0 0 0 0 0 0 | 46 37 14 14 14 14 14 11 11 11 9 8 | 80 74 64 63 61 61 59 53 51 46 42 36 |
| 3 | post-board | 15 15 2 1 1 1 1 0 0 0 0 0 | 53 53 32 32 32 32 32 25 25 22 22 18 | 76 76 65 65 62 62 61 54 54 48 48 42 |
| 3 | game 1 | 23 23 3 2 2 2 2 0 0 0 0 0 | 72 62 47 47 47 46 46 40 40 36 31 26 | 89 87 83 83 80 80 78 75 73 69 66 63 |
| 4 | post-board | 54 54 26 16 13 9 7 3 2 1 1 0 | 77 77 64 64 61 61 58 48 48 36 35 26 | 87 87 82 82 76 76 74 71 69 67 66 65 |
| 4 | game 1 | 71 58 34 26 23 17 11 6 5 3 2 1 | 91 88 81 81 77 76 72 67 63 56 51 44 | 96 96 94 94 91 90 89 87 85 84 83 81 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 93,084 | 3 3 0 0 0 0 0 0 0 0 0 0 | 33 33 9 9 9 9 9 7 7 7 7 6 | 65 65 48 48 47 47 46 37 37 31 31 24 |
| 6 | yes | 49,258 | 3 3 0 0 0 0 0 0 0 0 0 0 | 32 32 9 9 9 9 9 7 7 7 7 6 | 62 62 46 46 45 45 44 35 35 29 29 23 |
| 5 | yes | 28,447 | 4 4 0 0 0 0 0 0 0 0 0 0 | 30 30 8 8 8 8 8 6 6 5 5 4 | 58 58 42 42 42 42 41 30 30 26 26 20 |
| 5 | no | 19,404 | 6 6 0 0 0 0 0 0 0 0 0 0 | 36 36 13 13 13 13 13 10 10 9 9 8 | 65 65 50 50 50 50 49 39 39 34 34 28 |
| 4 | yes | 2,920 | 4 4 0 0 0 0 0 0 0 0 0 0 | 28 28 7 7 7 7 7 4 4 4 4 3 | 51 51 37 37 36 36 36 23 23 20 20 16 |
| 4 | no | 2,323 | 6 6 0 0 0 0 0 0 0 0 0 0 | 36 36 12 12 12 12 12 7 7 7 7 6 | 62 62 48 48 47 47 47 33 33 29 29 24 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.3, 0.86, 1.0, 0.82 | 1.05, 1.05, 1.16, 1.11 | 1.05, 1.22, 1.16, 1.22 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 1.02, 1.02 | 0.85, 0.8, 0.9, 0.71 | 0.7, 0.67, 0.62, 0.56 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 10, 12, 15, 19, 18 | 13, 15, 18, 22, 21 | 16, 19, 22, 25, 25 | 20, 22, 25, 28, 28 |
| Strip Mine | 0, 0, 0, 0, 0 | 65, 64, 57, 43, 31 | 68, 66, 60, 47, 36 | 70, 69, 63, 51, 40 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 65, 36, 6, 7, 7 | 68, 39, 13, 13, 13 | 71, 43, 18, 19, 20 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 9, 27, 20, 10, 7 | 35, 40, 28, 16, 13 | 46, 45, 33, 22, 19 |

The runs are in `research/decks/golgari_lands/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
