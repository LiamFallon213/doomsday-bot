# UBx Tempo, post-board

From about 2.5 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 62% | 24% | 15% | 0% | 6.47 | 96% |
| draw | 62% | 24% | 15% | 0% | 6.47 | 96% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.5, 5.3, 4.5, 4.2, 4.4 cards when Doomsday resolves. In game 1 it's 6.8, 5.6, 4.7, 4.3, 4.5.

They take out 4 Fatal Push, 1 Bloodchief's Thirst, 2 Treasure Cruise for 2 Force of Negation, 4 Stern Scolding, 1 Thoughtseize. Nobody has checked that against real sideboarding. They don't always side out all of their Fatal Push and Bloodchief's Thirst, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 78 61 52 36 26 14 5 1 0 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 84 69 60 44 35 20 7 1 0 0 0 0 |
| 1 | post-board | 10 8 6 5 4 4 3 2 1 0 0 0 | 77 61 51 36 26 16 9 6 5 4 3 2 | 93 89 85 78 70 62 53 43 34 25 18 12 |
| 1 | game 1 | 9 8 6 5 5 4 4 2 1 1 0 0 | 84 69 58 44 33 20 10 6 6 5 4 2 | 97 94 92 86 79 72 64 53 43 32 23 16 |
| 2 | post-board | 64 52 40 31 21 12 6 4 2 1 0 0 | 92 89 81 76 66 59 47 39 29 22 15 10 | 97 95 94 92 87 85 81 76 70 65 58 51 |
| 2 | game 1 | 71 58 46 37 27 15 7 4 3 1 0 0 | 96 94 88 83 75 69 57 49 37 28 19 12 | 99 98 97 96 93 91 88 84 80 76 69 63 |
| 3 | post-board | 82 72 60 51 42 32 21 12 6 3 1 0 | 95 94 88 86 79 76 67 62 53 48 38 32 | 98 97 96 95 92 90 88 84 82 79 73 69 |
| 3 | game 1 | 89 81 70 60 52 42 29 17 8 4 2 1 | 98 97 93 92 87 85 77 74 65 60 51 44 | 100 99 99 98 96 95 94 92 90 88 83 80 |
| 4 | post-board | 86 78 67 59 52 46 38 29 18 10 4 1 | 96 96 91 89 84 82 74 71 63 60 52 46 | 99 98 97 97 94 93 91 88 86 84 79 76 |
| 4 | game 1 | 93 87 79 71 63 57 50 42 31 19 9 3 | 99 98 96 95 92 90 85 83 77 74 67 63 | 100 100 99 99 98 97 97 95 94 92 90 88 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 144,912 | 64 52 41 34 26 15 7 5 3 1 1 0 | 93 90 83 77 69 63 51 43 32 24 17 11 | 98 96 95 93 89 86 83 78 73 69 61 55 |
| 6 | yes | 58,711 | 65 53 41 29 17 9 6 3 2 1 0 0 | 92 89 80 75 65 58 45 37 26 19 13 9 | 97 95 94 92 87 84 80 75 69 64 56 49 |
| 5 | yes | 27,099 | 57 47 32 18 10 7 4 2 1 0 0 0 | 87 83 72 66 54 45 33 26 18 13 9 6 | 94 91 89 87 80 76 71 64 57 51 43 36 |
| 5 | no | 10,069 | 69 59 40 22 11 6 4 2 1 0 0 0 | 93 91 83 78 66 58 45 36 24 18 11 8 | 97 96 95 93 89 86 82 77 71 66 57 50 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.82, 0.82, 1.05, 1.35 | 0.9, 0.78, 0.82, 1.0 | 1.0, 0.67, 0.67, 0.78 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.02, 1.02, 1.0, 0.94 | 0.94, 0.94, 0.92, 0.89 | 0.92, 0.92, 0.89, 0.82 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 50, 54, 58, 63, 68 | 57, 60, 65, 70, 75 | 60, 65, 72, 77, 81 | 66, 72, 78, 82, 86 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 16, 15, 28, 32, 35 | 25, 28, 45, 51, 54 | 36, 40, 59, 65, 68 |
| Daze | 0, 50, 57, 63, 68 | 52, 56, 63, 70, 74 | 58, 62, 70, 76, 80 | 64, 68, 76, 81, 85 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 81, 13, 16, 18, 19 | 83, 24, 30, 33, 35 | 86, 36, 43, 48, 51 |
| Force of Negation | 27, 31, 35, 39, 42 | 33, 36, 40, 45, 49 | 36, 40, 46, 51, 55 | 41, 46, 52, 57, 61 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 8, 7, 15, 17, 18 | 14, 14, 25, 30, 31 | 20, 22, 35, 40, 40 |
| Stern Scolding | 0, 25, 31, 36, 38 | 28, 32, 37, 41, 44 | 32, 37, 42, 47, 50 | 37, 42, 47, 52, 55 |
| Kill | 0, 14, 18, 21, 24 | 14, 17, 22, 25, 29 | 18, 21, 26, 30, 34 | 22, 25, 30, 34, 38 |
| Orcish Bowmasters | 0, 0, 24, 11, 6 | 0, 25, 14, 7, 6 | 29, 16, 8, 6, 6 | 15, 10, 7, 6, 6 |
| Strip Mine | 0, 0, 0, 0, 0 | 37, 33, 29, 28, 34 | 42, 40, 38, 38, 44 | 47, 47, 47, 48, 52 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 37, 27, 9, 12, 16 | 42, 34, 20, 26, 30 | 47, 41, 32, 38, 42 |
| Discard | 0, 0, 0, 0, 0 | 5, 2, 1, 1, 2 | 7, 3, 2, 3, 3 | 8, 4, 4, 4, 5 |

They could have stopped Doomsday itself in 93% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/ubx_tempo/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
