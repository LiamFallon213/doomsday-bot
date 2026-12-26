# Izzet Lurrus, post-board

From about 2.4 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 52% | 25% | 23% | 0% | 6.30 | 89% |
| draw | 52% | 25% | 23% | 0% | 6.30 | 89% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.3, 4.8, 4.0, 3.4, 3.7 cards when Doomsday resolves. In game 1 it's 6.9, 5.2, 4.7, 4.2, 4.5.

They take out 4 Pyrokinesis, 1 Illuminating Lash, 1 Molten Collapse for 1 Flusterstorm, 1 Spell Pierce, 2 Thoughtseize, 2 Ghost Vacuum. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 37 0 0 0 0 0 0 0 0 0 0 0 | 51 20 17 9 0 0 0 0 0 0 0 0 | 84 69 56 38 24 16 9 4 3 1 1 0 |
| 0 | game 1 | 43 0 0 0 0 0 0 0 0 0 0 0 | 63 32 26 16 0 0 0 0 0 0 0 0 | 94 83 73 56 41 29 18 10 6 3 2 1 |
| 1 | post-board | 52 33 18 10 4 3 2 1 0 0 0 0 | 82 67 59 43 34 24 17 12 8 6 4 3 | 94 88 84 77 69 62 54 46 40 34 28 24 |
| 1 | game 1 | 62 45 24 13 6 4 2 1 1 0 0 0 | 93 82 75 60 49 39 28 21 14 10 7 5 | 98 95 93 89 84 78 71 64 58 51 44 39 |
| 2 | post-board | 77 61 49 36 24 17 11 6 5 3 2 1 | 93 88 82 76 68 60 53 46 39 34 28 24 | 98 95 94 91 87 84 80 74 70 66 61 57 |
| 2 | game 1 | 87 75 63 51 37 28 19 12 8 5 3 2 | 98 94 91 87 81 75 69 62 56 50 44 38 | 99 98 98 96 94 92 90 86 83 80 76 73 |
| 3 | post-board | 88 78 69 59 48 39 32 24 18 14 11 8 | 97 94 91 87 82 77 72 66 61 56 51 46 | 99 98 97 96 94 92 90 86 84 81 77 74 |
| 3 | game 1 | 95 88 82 74 65 56 48 40 33 27 22 17 | 99 98 96 94 92 88 84 80 76 72 68 64 | 100 99 99 99 98 97 96 94 93 91 88 86 |
| 4 | post-board | 93 85 78 71 62 53 45 37 31 26 21 17 | 98 97 95 93 89 86 81 77 72 68 64 59 | 100 99 98 98 97 96 94 92 90 88 85 83 |
| 4 | game 1 | 97 94 90 86 79 73 66 59 52 46 40 35 | 100 99 98 98 96 94 92 90 87 84 81 78 | 100 100 100 100 99 99 98 97 97 96 94 93 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 122,599 | 80 66 54 41 28 20 13 8 5 4 2 2 | 95 91 87 81 74 67 60 53 46 40 34 29 | 99 97 96 94 91 88 85 81 77 74 69 65 |
| 6 | yes | 62,006 | 75 59 46 34 22 15 10 6 4 3 2 1 | 93 87 80 73 64 56 48 41 35 29 24 20 | 98 95 93 90 85 81 77 71 66 62 56 52 |
| 5 | yes | 31,473 | 66 48 35 24 15 10 6 3 2 1 1 1 | 87 78 70 61 51 42 35 28 23 19 15 12 | 95 90 87 83 75 70 65 57 52 47 41 37 |
| 5 | no | 25,997 | 77 61 48 36 24 17 11 6 4 3 2 1 | 92 86 81 74 66 57 50 43 36 31 25 21 | 97 94 92 90 85 82 78 72 67 62 57 53 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.11, 1.0, 0.95, 1.11 | 1.11, 1.0, 0.86, 1.05 | 1.16, 0.95, 0.82, 0.95 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.96, 0.94, 0.94, 0.92 | 0.94, 0.94, 0.87, 0.89 | 0.94, 0.89, 0.85, 0.89 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 59, 64, 68, 73 | 60, 64, 68, 74, 78 | 66, 69, 74, 79, 83 | 70, 74, 79, 83, 86 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 60, 14, 13, 19, 20 | 66, 26, 30, 37, 38 | 70, 40, 44, 50, 52 |
| Spell Pierce | 0, 19, 22, 24, 26 | 19, 22, 24, 27, 30 | 22, 25, 28, 32, 35 | 25, 28, 33, 36, 40 |
| Spell Pierce, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 19, 4, 3, 5, 5 | 22, 7, 8, 11, 12 | 25, 12, 13, 16, 17 |
| Flusterstorm | 0, 19, 22, 24, 26 | 19, 22, 25, 28, 30 | 22, 25, 29, 32, 35 | 25, 29, 33, 37, 40 |
| Flusterstorm, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 19, 4, 3, 5, 6 | 22, 8, 8, 11, 12 | 25, 12, 14, 16, 17 |
| Kill | 0, 39, 48, 54, 59 | 10, 9, 6, 5, 4 | 3, 3, 4, 3, 2 | 2, 3, 3, 2, 2 |
| Strip Mine | 0, 0, 0, 0, 0 | 34, 31, 28, 26, 35 | 41, 38, 35, 36, 43 | 46, 44, 44, 45, 50 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 34, 26, 8, 11, 16 | 41, 32, 18, 23, 28 | 46, 40, 29, 34, 38 |
| Ragavan | 0, 0, 0, 0, 0 | 9, 8, 8, 8, 10 | 26, 15, 16, 18, 22 | 32, 23, 25, 28, 32 |
| Discard | 0, 0, 0, 0, 0 | 12, 14, 8, 8, 10 | 27, 23, 17, 18, 22 | 33, 30, 26, 28, 32 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 18, 18, 11, 8, 11 | 23, 22, 18, 17, 20 | 27, 27, 25, 26, 29 |

They could have stopped Doomsday itself in 84% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/izzet_lurrus/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
