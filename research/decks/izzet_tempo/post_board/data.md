# Izzet Tempo, post-board

From about 2.3 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 62% | 24% | 14% | 0% | 6.48 | 96% |
| draw | 62% | 23% | 14% | 0% | 6.48 | 96% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 5.0, 4.7, 4.2, 4.1 cards when Doomsday resolves. In game 1 it's 6.9, 5.2, 4.9, 4.5, 4.7.

They take out 1 Lithomantic Barrage, 2 Treasure Cruise, 2 Ponder for 1 Flusterstorm, 1 Spell Pierce, 3 Harbinger of the Seas. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 39 0 0 0 0 0 0 0 0 0 0 0 | 54 16 11 10 0 0 0 0 0 0 0 0 | 82 60 44 32 18 12 8 3 2 1 0 0 |
| 0 | game 1 | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 19 14 13 0 0 0 0 0 0 0 0 | 90 75 61 49 32 22 16 8 5 3 1 1 |
| 1 | post-board | 52 31 10 7 2 1 0 0 0 0 0 0 | 80 59 52 36 25 19 12 7 4 3 2 1 | 94 87 82 73 61 51 42 33 27 22 17 13 |
| 1 | game 1 | 57 35 13 11 3 1 1 0 0 0 0 0 | 88 72 65 50 38 30 20 14 9 6 3 2 | 97 92 89 85 76 70 64 54 48 43 36 31 |
| 2 | post-board | 71 56 40 30 18 11 7 4 2 1 1 0 | 93 85 77 66 56 48 39 33 27 22 17 14 | 98 96 94 91 85 80 73 65 60 53 48 43 |
| 2 | game 1 | 82 70 56 45 31 21 15 8 4 3 2 1 | 96 92 88 82 76 70 62 56 50 44 37 33 | 99 97 96 95 92 89 87 82 79 76 71 67 |
| 3 | post-board | 89 78 68 57 45 35 26 18 13 9 6 5 | 98 95 92 88 83 77 70 63 56 50 43 38 | 99 98 98 97 94 93 91 87 84 80 75 71 |
| 3 | game 1 | 93 87 80 73 64 54 48 39 31 26 20 16 | 99 97 95 92 89 86 82 78 74 70 65 61 | 100 99 99 98 97 96 94 92 90 88 86 83 |
| 4 | post-board | 94 87 79 70 59 49 40 31 24 18 14 10 | 99 97 96 93 90 86 81 75 69 64 58 52 | 100 99 99 98 97 96 94 92 90 88 84 81 |
| 4 | game 1 | 97 93 89 84 78 71 65 58 50 44 38 32 | 99 98 98 96 95 93 90 87 85 81 78 75 | 100 100 99 99 98 98 97 96 95 94 92 91 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 145,692 | 73 59 43 32 20 13 8 4 2 2 1 1 | 94 87 80 71 60 53 44 37 31 25 20 17 | 99 97 96 93 88 84 78 71 66 59 54 49 |
| 6 | yes | 57,906 | 69 54 38 27 16 10 6 3 2 1 1 0 | 93 83 75 63 52 44 35 29 23 18 14 12 | 98 95 94 90 83 77 69 61 55 48 42 38 |
| 5 | yes | 25,230 | 62 43 26 18 10 5 3 1 1 1 0 0 | 86 71 61 48 36 29 22 16 13 10 7 6 | 96 90 87 80 69 61 51 42 36 30 26 22 |
| 5 | no | 10,784 | 72 57 41 29 18 11 7 3 2 1 0 0 | 93 84 76 65 53 46 36 29 23 18 14 11 | 98 95 94 90 83 77 69 61 55 48 42 37 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.05, 0.95, 0.86, 0.9 | 1.05, 0.82, 0.74, 0.78 | 1.05, 0.78, 0.67, 0.7 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.8, 0.74, 0.7, 0.68 | 0.68, 0.61, 0.59, 0.66 | 0.63, 0.67, 0.71, 0.79 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 50, 54, 60, 62, 64 | 55, 61, 65, 68, 71 | 62, 66, 70, 75, 78 | 66, 71, 76, 80, 83 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 13, 28, 29, 32, 33 | 28, 38, 42, 48, 51 | 37, 46, 52, 61, 66 |
| Daze | 0, 52, 59, 63, 68 | 54, 58, 64, 68, 73 | 61, 64, 69, 74, 78 | 66, 69, 74, 79, 82 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 68, 20, 18, 17, 18 | 73, 30, 30, 32, 34 | 76, 40, 41, 44, 47 |
| Spell Pierce | 0, 17, 20, 22, 24 | 17, 20, 23, 26, 28 | 21, 23, 26, 30, 32 | 24, 26, 30, 33, 35 |
| Spell Pierce, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 22, 5, 4, 4, 5 | 25, 8, 8, 9, 9 | 28, 12, 12, 14, 15 |
| Flusterstorm | 0, 17, 20, 23, 24 | 17, 20, 23, 26, 27 | 21, 23, 26, 30, 31 | 24, 26, 30, 34, 35 |
| Flusterstorm, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 22, 5, 4, 4, 4 | 26, 8, 8, 9, 9 | 28, 12, 12, 13, 14 |
| Kill | 0, 41, 53, 59, 62 | 12, 15, 9, 6, 4 | 7, 5, 3, 2, 1 | 2, 3, 2, 1, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 34, 33, 29, 27, 33 | 42, 40, 36, 35, 40 | 47, 46, 43, 43, 47 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 34, 28, 9, 10, 13 | 42, 34, 18, 20, 23 | 47, 41, 27, 30, 33 |
| Harbinger of the Seas | 0, 0, 0, 0, 0 | 0, 0, 30, 22, 16 | 0, 28, 46, 37, 34 | 34, 43, 58, 50, 47 |

They could have stopped Doomsday itself in 93% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/izzet_tempo/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
