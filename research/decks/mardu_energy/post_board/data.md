# Mardu Energy, post-board

From about 3.3 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four. Strip Mine counts, and so does discard. On the draw they only keep a hand for discard alone half the time.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 63% | 23% | 13% | 1% | 6.48 | 96% |
| draw | 50% | 25% | 22% | 3% | 6.21 | 93% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 5.1, 4.0, 2.6, 1.7 cards when Doomsday resolves. In game 1 it's 6.8, 5.7, 4.6, 3.3, 2.6.

They take out 2 Galvanic Discharge, 2 Static Prison for 4 Thoughtseize. Nobody has checked that against real sideboarding. They don't always side out all of their Galvanic Discharge, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 18 0 0 0 0 0 0 0 0 0 0 0 | 86 69 56 48 34 23 15 11 8 6 5 3 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 31 1 0 0 0 0 0 0 0 0 0 0 | 98 92 86 79 64 50 39 30 23 18 14 9 |
| 1 | post-board | 17 2 1 1 0 0 0 0 0 0 0 0 | 83 66 54 45 31 21 14 10 8 6 5 3 | 97 95 94 92 88 81 75 69 64 59 53 48 |
| 1 | game 1 | 32 7 4 3 2 2 1 1 1 1 0 0 | 97 90 83 75 61 48 38 30 24 19 16 12 | 99 99 98 98 96 95 92 89 86 82 79 75 |
| 2 | post-board | 83 66 51 39 25 18 13 10 8 6 4 3 | 99 97 96 94 90 84 77 71 66 60 55 49 | 100 99 99 99 98 98 97 96 95 93 91 89 |
| 2 | game 1 | 96 88 78 68 49 39 31 24 19 15 10 8 | 100 99 98 98 96 95 92 88 86 81 78 73 | 100 100 100 100 99 99 99 98 98 97 96 95 |
| 3 | post-board | 98 95 90 83 75 66 57 49 42 36 30 25 | 100 99 99 98 97 97 95 94 92 89 86 83 | 100 100 100 100 99 99 99 98 98 98 97 96 |
| 3 | game 1 | 99 98 96 92 87 80 73 66 59 52 45 39 | 100 100 99 99 98 98 97 96 95 94 92 90 | 100 100 100 100 100 100 99 99 99 99 98 98 |
| 4 | post-board | 99 97 95 91 86 80 73 65 57 50 44 38 | 100 100 99 99 98 98 96 96 94 92 90 88 | 100 100 100 100 100 99 99 99 99 98 98 97 |
| 4 | game 1 | 99 98 96 94 90 84 78 71 63 56 49 42 | 100 100 100 99 99 98 98 97 96 94 93 91 | 100 100 100 100 100 100 100 99 99 99 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 129,348 | 85 69 53 40 26 19 14 10 8 6 4 3 | 99 98 96 95 91 86 80 74 69 63 58 52 | 100 99 99 99 99 98 97 96 96 94 93 91 |
| 6 | yes | 57,421 | 83 66 51 38 24 17 13 9 7 6 4 3 | 99 98 96 94 90 84 77 71 66 59 54 48 | 100 99 99 99 98 98 97 96 95 94 92 89 |
| 5 | yes | 32,202 | 75 55 40 29 17 12 9 7 5 4 3 2 | 97 95 93 90 83 75 66 59 53 46 41 35 | 99 99 98 98 97 96 94 93 91 89 86 82 |
| 5 | no | 11,691 | 90 77 65 53 36 27 22 16 12 10 8 6 | 99 98 97 96 93 89 84 79 75 69 64 59 | 100 100 100 99 99 99 98 97 97 96 94 93 |
| 4 | yes | 3,058 | 62 37 25 16 8 5 3 2 2 1 1 1 | 95 92 87 83 72 58 47 39 34 29 24 19 | 98 97 96 95 93 91 89 85 82 78 72 66 |
| 4 | no | 790 | 79 57 44 32 16 10 7 4 2 2 1 0 | 98 97 94 92 85 78 69 61 55 49 43 38 | 100 99 99 98 97 97 96 94 92 90 87 84 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.05, 0.9, 0.82, 0.64 | 1.11, 1.05, 0.78, 0.61 | 1.28, 1.11, 0.7, 0.5 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.0, 1.0, 1.0 | 0.79, 0.84, 0.9, 0.96 | 0.85, 0.92, 0.94, 1.0 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Kill | 0, 4, 6, 8, 10 | 4, 6, 8, 9, 11 | 7, 8, 9, 11, 12 | 8, 9, 11, 12, 14 |
| Exile | 0, 24, 32, 37, 42 | 25, 30, 37, 42, 46 | 31, 36, 42, 47, 51 | 37, 41, 47, 51, 55 |
| Orcish Bowmasters | 0, 0, 34, 27, 7 | 0, 30, 24, 9, 1 | 34, 23, 10, 3, 0 | 25, 11, 4, 1, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 61, 55, 49, 44, 46 | 64, 58, 53, 48, 50 | 67, 61, 56, 52, 53 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 61, 35, 7, 7, 8 | 64, 39, 13, 14, 16 | 67, 43, 19, 21, 23 |
| Ragavan | 0, 0, 0, 0, 0 | 6, 11, 14, 10, 7 | 18, 16, 19, 15, 12 | 23, 21, 23, 19, 17 |
| Discard | 0, 0, 0, 0, 0 | 32, 50, 29, 20, 15 | 68, 63, 42, 32, 28 | 76, 70, 52, 43, 38 |

The runs are in `research/decks/mardu_energy/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
