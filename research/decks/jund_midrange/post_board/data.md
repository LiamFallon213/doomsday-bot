# Jund Midrange, post-board

From about 2.6 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 40% | 24% | 31% | 5% | 5.98 | 80% |
| draw | 40% | 24% | 31% | 6% | 5.98 | 80% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.0, 4.5, 3.4, 2.3, 2.0 cards when Doomsday resolves. In game 1 it's 6.9, 5.4, 4.2, 3.0, 2.7.

They take out 2 Fatal Push for 2 Surgical Extraction. Nobody has checked that against real sideboarding. They don't always side out all of their Fatal Push, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 26 0 0 0 0 0 0 0 0 0 0 0 | 38 16 12 5 0 0 0 0 0 0 0 0 | 73 52 39 20 10 5 2 1 0 0 0 0 |
| 0 | game 1 | 34 0 0 0 0 0 0 0 0 0 0 0 | 59 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 3 1 0 0 0 |
| 1 | post-board | 39 10 8 4 2 1 0 0 0 0 0 0 | 72 51 40 24 14 9 5 4 3 2 2 1 | 90 83 78 67 56 46 36 26 20 14 10 7 |
| 1 | game 1 | 54 21 17 8 3 2 1 1 0 0 0 0 | 87 72 59 42 29 20 12 8 5 4 3 2 | 97 95 91 85 76 67 56 46 37 29 22 18 |
| 2 | post-board | 70 53 40 25 17 10 6 3 2 1 0 0 | 94 87 80 71 62 52 43 34 26 20 15 12 | 98 97 95 92 88 84 79 72 66 60 53 47 |
| 2 | game 1 | 84 73 58 41 30 18 11 6 4 2 1 0 | 98 95 92 87 80 71 63 53 43 35 28 21 | 99 98 98 97 94 92 89 85 81 76 70 65 |
| 3 | post-board | 90 82 69 56 42 29 19 11 6 3 2 1 | 98 97 94 90 86 80 73 66 58 49 40 33 | 99 99 98 97 95 94 92 88 86 82 76 73 |
| 3 | game 1 | 95 90 81 71 58 44 32 21 13 8 4 2 | 99 98 97 95 92 88 83 77 71 63 55 48 | 100 99 99 99 97 97 95 93 91 89 85 82 |
| 4 | post-board | 94 88 79 67 54 40 28 18 10 6 3 2 | 99 98 96 94 90 86 80 74 66 59 51 43 | 100 99 99 98 97 96 95 91 90 87 82 79 |
| 4 | game 1 | 97 93 88 78 67 54 41 30 20 12 7 4 | 99 99 98 97 94 92 88 84 77 72 65 57 | 100 100 99 99 98 98 97 95 94 92 89 87 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 98,949 | 70 53 39 23 16 9 5 3 1 1 0 0 | 95 88 82 72 61 51 42 32 24 18 13 10 | 98 97 96 93 89 85 80 73 67 60 53 47 |
| 6 | yes | 61,975 | 68 51 38 22 15 9 5 3 1 1 0 0 | 94 87 80 70 60 49 41 31 24 18 13 10 | 98 97 96 93 88 84 79 72 65 58 51 45 |
| 5 | yes | 39,392 | 61 45 32 18 12 6 4 2 1 0 0 0 | 92 83 74 64 54 43 34 26 20 15 11 8 | 98 96 93 90 84 79 73 65 59 52 45 38 |
| 5 | no | 41,167 | 81 69 55 40 28 18 11 6 3 2 1 0 | 95 91 87 81 75 67 59 51 42 34 27 21 | 98 97 96 94 91 89 85 80 77 72 66 61 |
| 4 | yes | 6,362 | 50 35 23 13 8 4 2 1 0 0 0 0 | 84 73 61 52 42 33 25 19 14 10 7 5 | 93 89 86 80 72 67 60 52 45 39 32 27 |
| 4 | no | 8,247 | 73 61 44 31 21 12 7 4 2 1 0 0 | 94 88 82 75 68 59 49 41 33 26 20 15 | 98 96 95 92 88 84 80 74 70 65 57 52 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.0, 0.78, 0.86, 0.9 | 0.86, 0.74, 0.74, 0.74 | 0.9, 0.82, 0.74, 0.67 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.96, 1.0, 1.0, 0.98 | 0.79, 0.87, 0.92, 0.96 | 0.77, 0.89, 0.94, 0.98 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Surgical Extraction | 8, 12, 15, 17, 19 | 12, 15, 18, 21, 22 | 16, 19, 22, 24, 26 | 19, 22, 25, 27, 29 |
| Kill | 0, 40, 51, 57, 60 | 23, 27, 29, 31, 32 | 24, 27, 31, 34, 35 | 27, 31, 34, 37, 39 |
| Orcish Bowmasters | 0, 0, 33, 13, 2 | 0, 20, 13, 2, 0 | 25, 9, 3, 0, 0 | 9, 4, 1, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 30, 27, 26, 23, 28 | 36, 32, 32, 29, 33 | 41, 38, 37, 34, 38 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 30, 23, 7, 8, 8 | 36, 28, 14, 15, 15 | 41, 33, 20, 22, 22 |
| Ragavan | 0, 0, 0, 0, 0 | 2, 21, 20, 12, 9 | 27, 31, 28, 19, 17 | 37, 39, 34, 26, 24 |
| Discard | 0, 0, 0, 0, 0 | 73, 41, 21, 15, 15 | 87, 52, 34, 28, 28 | 91, 61, 44, 38, 40 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 7, 9, 6, 3, 2 | 10, 11, 8, 5, 4 | 12, 14, 11, 8, 7 |

The runs are in `research/decks/jund_midrange/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
