# Daze Shredder, post-board

From about 2.6 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 56% | 25% | 20% | 0% | 6.36 | 92% |
| draw | 56% | 25% | 19% | 0% | 6.36 | 91% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 4.0, 3.0, 2.4, 2.4 cards when Doomsday resolves. In game 1 it's 6.8, 4.2, 3.5, 2.9, 2.9.

They take out 4 Fatal Push for 2 Inquisition of Kozilek, 2 Surgical Extraction. Nobody has checked that against real sideboarding. They don't always side out all of their Fatal Push, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 27 13 7 3 1 0 0 0 0 0 0 0 | 76 57 46 36 28 21 16 10 7 5 3 2 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 46 26 17 10 4 1 0 0 0 0 0 0 | 91 78 68 58 49 40 31 22 18 13 10 6 |
| 1 | post-board | 28 17 10 6 3 2 1 0 0 0 0 0 | 75 58 47 38 31 24 19 14 11 8 6 5 | 92 87 84 79 72 66 60 50 44 38 32 28 |
| 1 | game 1 | 42 26 16 10 5 3 1 1 0 0 0 0 | 90 76 66 56 48 39 30 23 18 14 11 8 | 98 96 94 91 86 81 76 68 62 56 49 44 |
| 2 | post-board | 68 50 34 22 14 8 4 2 1 1 0 0 | 94 89 84 78 71 63 55 45 38 31 24 20 | 98 97 96 94 91 89 86 82 78 74 68 64 |
| 2 | game 1 | 80 65 48 33 21 13 7 4 2 1 0 0 | 98 95 92 88 82 76 68 60 52 44 36 30 | 99 99 98 97 95 94 92 89 87 84 79 76 |
| 3 | post-board | 87 76 62 47 33 21 12 7 3 2 1 0 | 98 96 93 90 85 81 75 69 61 55 47 40 | 99 98 98 98 96 95 93 91 89 87 83 80 |
| 3 | game 1 | 92 85 73 59 45 31 20 12 7 3 2 1 | 99 98 96 94 91 88 83 79 72 66 59 52 | 100 99 99 99 98 97 96 94 93 92 89 86 |
| 4 | post-board | 91 83 72 59 45 32 20 12 7 4 2 1 | 98 98 95 94 90 87 82 77 70 65 57 52 | 99 99 99 98 97 96 96 94 92 90 87 85 |
| 4 | game 1 | 94 89 80 67 54 40 28 18 11 6 3 2 | 99 99 97 96 93 91 87 84 78 73 66 61 | 100 99 99 99 98 98 97 96 95 94 92 90 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 140,819 | 69 52 36 24 15 9 5 3 1 1 0 0 | 95 90 85 79 72 65 57 48 40 33 27 22 | 98 97 97 95 92 90 88 83 80 76 71 66 |
| 6 | yes | 65,923 | 67 48 32 20 12 7 4 2 1 0 0 0 | 94 89 83 77 70 61 53 43 36 28 22 17 | 98 97 96 94 91 89 86 81 77 73 67 62 |
| 5 | yes | 30,599 | 59 39 23 14 8 4 2 1 0 0 0 0 | 92 85 78 70 61 51 41 32 25 19 14 11 | 97 95 94 92 87 84 80 73 68 63 56 51 |
| 5 | no | 21,151 | 76 60 43 27 16 9 4 2 1 0 0 0 | 93 90 86 82 77 70 62 53 45 37 29 23 | 96 95 94 93 91 89 87 84 81 78 73 69 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.52, 0.55, 0.61, 0.67 | 0.55, 0.64, 0.64, 0.7 | 0.64, 0.7, 0.64, 0.7 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 0.98, 1.0 | 0.84, 0.89, 0.89, 0.94 | 0.8, 0.9, 0.9, 1.0 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 44, 50, 55, 59 | 46, 48, 54, 60, 64 | 51, 53, 59, 65, 69 | 55, 58, 64, 69, 73 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 46, 9, 8, 11, 12 | 51, 16, 18, 21, 23 | 55, 25, 27, 31, 33 |
| Surgical Extraction | 4, 5, 7, 8, 9 | 5, 7, 8, 9, 11 | 7, 8, 10, 11, 12 | 8, 10, 11, 12, 14 |
| Kill | 0, 15, 17, 19, 21 | 14, 18, 20, 22, 24 | 17, 20, 23, 25, 27 | 20, 23, 26, 28, 29 |
| Orcish Bowmasters | 0, 0, 32, 16, 6 | 0, 17, 13, 5, 2 | 21, 10, 5, 2, 2 | 11, 7, 3, 2, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 34, 30, 30, 30, 38 | 41, 37, 37, 37, 44 | 46, 43, 43, 43, 49 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 34, 25, 8, 10, 12 | 41, 31, 17, 20, 21 | 46, 37, 25, 28, 30 |
| Discard | 0, 0, 0, 0, 0 | 72, 23, 11, 13, 16 | 78, 32, 22, 25, 28 | 81, 40, 33, 36, 39 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 9, 20, 17, 12, 12 | 31, 29, 25, 21, 22 | 38, 37, 33, 29, 30 |

They could have stopped Doomsday itself in 50% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/daze_shredder/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
