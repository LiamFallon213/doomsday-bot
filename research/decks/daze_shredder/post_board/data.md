# Daze Shredder, post-board

From about 2.6 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 58% | 24% | 18% | 0% | 6.40 | 93% |
| draw | 58% | 24% | 18% | 0% | 6.40 | 93% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 4.0, 3.0, 2.4, 2.3 cards when Doomsday resolves. In game 1 it's 6.8, 4.2, 3.5, 2.9, 2.9.

They take out 4 Fatal Push for 2 Inquisition of Kozilek, 2 Surgical Extraction. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 27 13 7 3 1 0 0 0 0 0 0 0 | 75 57 45 35 28 21 16 10 7 5 3 2 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 46 26 17 10 4 1 0 0 0 0 0 0 | 91 78 68 58 49 40 31 22 18 13 10 6 |
| 1 | post-board | 27 17 10 6 3 2 1 0 0 0 0 0 | 74 57 46 38 30 24 19 14 11 8 6 5 | 92 87 84 78 72 65 59 50 44 38 32 28 |
| 1 | game 1 | 42 26 16 10 5 3 1 1 0 0 0 0 | 90 76 66 56 48 39 30 23 18 14 11 8 | 98 96 94 91 86 81 76 68 62 56 49 44 |
| 2 | post-board | 67 50 33 22 14 8 4 2 1 1 0 0 | 94 89 84 77 70 63 54 45 38 30 24 20 | 98 97 96 94 92 89 86 82 78 74 68 64 |
| 2 | game 1 | 80 65 48 33 21 13 7 4 2 1 0 0 | 98 95 92 88 82 76 68 60 52 44 36 30 | 99 99 98 97 95 94 92 89 87 84 79 76 |
| 3 | post-board | 87 76 62 47 33 21 12 7 4 2 1 0 | 98 96 93 90 86 81 75 69 62 55 47 41 | 99 99 98 98 96 95 94 91 89 87 83 80 |
| 3 | game 1 | 92 85 73 59 45 31 20 12 7 3 2 1 | 99 98 96 94 91 88 83 79 72 66 59 52 | 100 99 99 99 98 97 96 94 93 92 89 86 |
| 4 | post-board | 91 84 73 59 45 32 21 13 8 4 2 1 | 98 98 95 94 90 87 82 78 71 66 58 52 | 99 99 99 98 97 97 96 94 92 91 88 86 |
| 4 | game 1 | 94 89 80 67 54 40 28 18 11 6 3 2 | 99 99 97 96 93 91 87 84 78 73 66 61 | 100 99 99 99 98 98 97 96 95 94 92 90 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 145,399 | 68 51 35 24 15 9 5 3 2 1 0 0 | 95 90 85 79 72 65 57 48 40 33 27 22 | 99 97 97 95 93 90 88 83 80 76 70 66 |
| 6 | yes | 64,798 | 66 48 31 20 12 7 4 2 1 0 0 0 | 94 89 83 77 69 61 53 43 36 28 22 17 | 98 97 96 95 91 89 86 81 77 73 67 62 |
| 5 | yes | 29,115 | 59 38 22 14 8 4 2 1 0 0 0 0 | 92 84 77 69 60 50 41 31 25 19 14 11 | 97 95 94 92 87 83 79 72 67 62 55 50 |
| 5 | no | 18,267 | 76 61 43 28 16 9 5 2 1 0 0 0 | 93 89 86 82 77 70 62 54 46 38 30 24 | 96 95 94 93 91 89 88 84 81 78 74 70 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.52, 0.55, 0.64, 0.67 | 0.55, 0.64, 0.64, 0.7 | 0.64, 0.7, 0.64, 0.7 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 1.0, 1.0 | 0.82, 0.87, 0.89, 0.94 | 0.77, 0.85, 0.9, 0.96 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 43, 50, 55, 59 | 45, 48, 54, 60, 64 | 50, 53, 59, 64, 68 | 55, 58, 64, 69, 72 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 45, 9, 8, 10, 12 | 50, 17, 18, 21, 23 | 55, 25, 27, 31, 32 |
| Surgical Extraction | 11, 16, 19, 22, 25 | 14, 20, 23, 26, 29 | 19, 24, 27, 31, 33 | 23, 28, 32, 35, 38 |
| Orcish Bowmasters | 0, 0, 32, 16, 6 | 0, 17, 14, 5, 2 | 21, 11, 6, 2, 2 | 11, 7, 3, 2, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 35, 31, 30, 31, 38 | 42, 37, 37, 38, 43 | 47, 43, 43, 44, 49 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 35, 25, 8, 10, 12 | 42, 31, 17, 20, 21 | 47, 37, 25, 28, 30 |
| Discard | 0, 0, 0, 0, 0 | 75, 25, 12, 14, 16 | 81, 34, 24, 27, 30 | 84, 43, 35, 38, 41 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 9, 21, 17, 12, 12 | 31, 29, 25, 21, 21 | 38, 37, 33, 30, 30 |

They could have stopped Doomsday itself in 50% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/daze_shredder/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
