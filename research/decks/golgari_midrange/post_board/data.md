# Golgari Midrange, post-board

From about 2.6 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 66% | 22% | 11% | 1% | 6.54 | 98% |
| draw | 66% | 22% | 11% | 1% | 6.54 | 98% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 3.2, 2.3, 1.9, 1.9 cards when Doomsday resolves. In game 1 it's 6.8, 4.4, 3.5, 3.2, 3.0.

They take out 4 Fatal Push, 4 Wary Zone Guard, 2 The One Ring for 4 Disruptor Flute, 4 Orcish Bowmasters, 2 Thoughtseize. Nobody has checked that against real sideboarding. They don't always side out all of their Fatal Push, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 8 5 3 1 0 0 0 0 0 0 0 | 57 44 35 30 18 15 10 6 5 4 2 2 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 34 16 9 7 2 2 0 0 0 0 0 0 | 86 78 63 58 41 34 25 19 13 10 7 5 |
| 1 | post-board | 22 11 7 4 2 1 0 0 0 0 0 0 | 56 43 34 30 19 16 11 9 6 5 3 3 | 78 70 65 59 50 46 40 32 29 26 21 18 |
| 1 | game 1 | 34 19 13 10 4 3 2 1 1 0 0 0 | 81 73 58 53 38 32 24 20 15 13 10 8 | 94 91 88 86 81 78 74 66 62 58 52 45 |
| 2 | post-board | 45 31 23 16 9 6 3 2 1 1 0 0 | 79 70 60 56 46 42 34 30 24 21 16 14 | 89 86 83 81 74 71 67 60 57 53 48 45 |
| 2 | game 1 | 73 59 47 38 21 18 10 7 4 3 2 1 | 93 91 85 84 75 72 67 62 55 51 43 38 | 98 97 96 95 94 93 92 88 87 85 82 79 |
| 3 | post-board | 66 55 44 34 23 18 11 8 4 3 2 1 | 89 85 77 76 68 64 57 53 47 44 37 34 | 94 92 91 90 85 84 82 77 75 73 69 67 |
| 3 | game 1 | 92 85 72 64 50 42 31 24 16 11 7 5 | 98 98 96 96 92 92 90 86 83 80 74 68 | 99 99 99 99 98 98 98 96 96 95 94 94 |
| 4 | post-board | 77 69 60 52 40 34 25 20 14 10 6 4 | 93 91 85 84 78 76 71 69 64 61 55 52 | 96 95 95 94 90 90 88 85 84 82 79 78 |
| 4 | game 1 | 98 97 92 88 83 76 67 56 47 37 29 23 | 100 100 99 99 98 98 98 97 96 95 93 91 | 100 100 100 100 100 100 99 99 99 99 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 166,599 | 48 34 25 17 10 7 3 2 1 1 0 0 | 81 73 63 59 49 44 37 32 26 23 18 15 | 91 88 85 83 76 74 70 63 60 57 52 48 |
| 6 | yes | 59,399 | 41 28 20 14 7 5 2 2 1 0 0 0 | 77 68 57 53 42 38 30 26 21 18 13 12 | 88 84 81 78 71 68 63 56 53 49 44 41 |
| 5 | yes | 22,747 | 31 20 14 9 5 3 1 1 0 0 0 0 | 68 57 45 42 31 27 21 18 14 12 8 7 | 82 77 73 69 60 57 51 44 40 37 32 29 |
| 5 | no | 3,838 | 57 47 32 27 14 10 3 2 0 0 0 0 | 87 82 72 69 62 57 47 42 36 32 24 22 | 93 91 90 88 82 81 77 74 71 67 62 59 |
| 4 | yes | 403 | 16 9 5 4 1 0 0 0 0 0 0 0 | 52 43 28 26 18 16 9 7 5 5 3 2 | 73 62 58 55 41 38 33 26 24 21 17 16 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.61, 0.74, 0.86, 1.0 | 0.67, 0.78, 0.9, 1.05 | 0.82, 0.86, 0.95, 1.0 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.27, 1.3, 1.3, 1.27 | 0.67, 0.64, 0.61, 0.52 | 0.47, 0.37, 0.35, 0.38 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Kill | 0, 4, 6, 9, 11 | 4, 6, 8, 11, 14 | 6, 8, 10, 14, 16 | 8, 10, 12, 16, 19 |
| Orcish Bowmasters | 0, 2, 10, 6, 4 | 2, 6, 5, 4, 3 | 8, 5, 4, 4, 4 | 5, 4, 4, 5, 4 |
| Strip Mine | 0, 0, 0, 0, 0 | 34, 29, 29, 29, 36 | 39, 35, 35, 36, 44 | 44, 40, 42, 44, 51 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 35, 24, 8, 10, 12 | 40, 30, 16, 20, 24 | 44, 36, 24, 30, 35 |
| Discard | 0, 0, 0, 0, 0 | 79, 23, 20, 24, 29 | 83, 37, 38, 44, 51 | 87, 52, 55, 61, 67 |
| Reanimate | 0, 0, 0, 0, 0 | 36, 29, 26, 26, 26 | 43, 36, 33, 34, 36 | 48, 42, 41, 42, 45 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 32, 30, 13, 11, 13 | 54, 38, 22, 22, 26 | 58, 46, 31, 33, 37 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 0, 2, 5, 7, 8 | 2, 5, 10, 13, 16 | 7, 10, 16, 21, 26 |

The runs are in `research/decks/golgari_midrange/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
