# UBx Tempo, post-board

From about 2.5 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 64% | 23% | 13% | 0% | 6.51 | 97% |
| draw | 64% | 23% | 13% | 0% | 6.51 | 97% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 5.3, 4.5, 4.1, 4.3 cards when Doomsday resolves. In game 1 it's 6.8, 5.6, 4.7, 4.3, 4.5.

They take out 4 Fatal Push, 1 Bloodchief's Thirst, 2 Treasure Cruise for 2 Force of Negation, 4 Stern Scolding, 1 Thoughtseize. Nobody has checked that against real sideboarding.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 74 57 48 34 24 12 4 1 0 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 84 69 60 44 35 20 7 1 0 0 0 0 |
| 1 | post-board | 9 7 5 5 4 4 3 2 1 0 0 0 | 74 57 48 34 24 15 9 6 5 4 3 2 | 92 87 83 76 68 59 50 40 31 23 16 11 |
| 1 | game 1 | 9 8 6 5 5 4 4 2 1 1 0 0 | 84 69 58 44 33 20 10 6 6 5 4 2 | 97 94 92 86 79 72 64 53 43 32 23 16 |
| 2 | post-board | 61 50 38 29 20 12 6 4 2 1 0 0 | 92 88 80 74 64 57 44 37 27 20 14 9 | 97 95 93 92 86 84 79 74 68 63 55 49 |
| 2 | game 1 | 71 58 46 37 27 15 7 4 3 1 0 0 | 96 94 88 83 75 69 57 49 37 28 19 12 | 99 98 97 96 93 91 88 84 80 76 69 63 |
| 3 | post-board | 81 71 59 49 40 30 20 11 6 3 1 0 | 95 94 87 85 78 75 65 61 51 46 36 30 | 98 97 96 95 91 90 88 84 81 78 72 68 |
| 3 | game 1 | 89 81 70 60 52 42 29 17 8 4 2 1 | 98 97 93 92 87 85 77 74 65 60 51 44 | 100 99 99 98 96 95 94 92 90 88 83 80 |
| 4 | post-board | 86 77 66 58 51 44 36 26 16 8 3 1 | 96 95 90 88 83 81 73 70 62 58 50 45 | 99 98 97 97 94 92 91 88 86 83 78 75 |
| 4 | game 1 | 93 87 79 71 63 57 50 42 31 19 9 3 | 99 98 96 95 92 90 85 83 77 74 67 63 | 100 100 99 99 98 97 97 95 94 92 90 88 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 151,417 | 61 50 39 32 24 14 7 4 2 1 0 0 | 93 89 82 76 67 60 48 40 30 23 15 10 | 97 95 94 93 88 86 82 77 72 66 59 53 |
| 6 | yes | 57,030 | 62 50 39 28 16 8 5 3 1 1 0 0 | 91 88 79 73 62 55 42 34 25 18 12 8 | 97 94 93 91 85 83 78 72 66 61 52 46 |
| 5 | yes | 24,730 | 53 44 30 17 10 6 3 2 1 0 0 0 | 85 81 69 62 50 42 30 24 16 12 8 5 | 93 89 88 84 77 73 67 60 53 47 39 33 |
| 5 | no | 7,704 | 66 57 38 19 9 5 3 1 0 0 0 0 | 92 90 81 75 64 55 41 32 21 14 9 6 | 97 95 94 92 88 85 81 75 69 63 54 47 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.86, 0.82, 1.05, 1.35 | 0.95, 0.78, 0.82, 0.95 | 1.05, 0.7, 0.67, 0.78 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.04, 1.0, 0.98, 0.94 | 0.89, 0.85, 0.84, 0.82 | 0.85, 0.85, 0.8, 0.76 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 49, 54, 59, 64, 68 | 56, 60, 65, 70, 74 | 60, 66, 72, 76, 80 | 66, 72, 78, 82, 85 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 15, 16, 24, 29, 31 | 25, 28, 40, 47, 49 | 35, 40, 53, 60, 64 |
| Daze | 0, 49, 54, 61, 66 | 50, 53, 61, 68, 73 | 56, 60, 67, 74, 79 | 62, 66, 74, 80, 84 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 75, 13, 15, 18, 20 | 78, 24, 29, 34, 36 | 81, 36, 42, 48, 51 |
| Force of Negation | 27, 31, 35, 39, 42 | 32, 36, 40, 45, 48 | 36, 41, 46, 50, 54 | 40, 46, 52, 56, 60 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 8, 8, 12, 15, 16 | 14, 14, 22, 26, 28 | 19, 22, 31, 36, 38 |
| Stern Scolding | 0, 41, 50, 57, 60 | 45, 51, 59, 65, 68 | 52, 58, 66, 72, 76 | 58, 65, 73, 78, 82 |
| Orcish Bowmasters | 0, 0, 25, 12, 6 | 0, 25, 14, 7, 6 | 29, 16, 8, 6, 6 | 16, 10, 7, 6, 6 |
| Strip Mine | 0, 0, 0, 0, 0 | 37, 33, 29, 28, 33 | 42, 40, 38, 38, 43 | 47, 47, 47, 48, 52 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 37, 27, 9, 12, 16 | 42, 34, 20, 25, 30 | 47, 41, 32, 37, 42 |
| Discard | 0, 0, 0, 0, 0 | 14, 4, 3, 3, 4 | 19, 7, 7, 8, 9 | 22, 11, 11, 12, 14 |

They could have stopped Doomsday itself in 93% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/ubx_tempo/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
