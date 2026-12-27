# Izzet Lurrus, post-board

From about 2.4 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 50% | 25% | 25% | 0% | 6.25 | 88% |
| draw | 50% | 25% | 25% | 0% | 6.25 | 88% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 4.8, 4.0, 3.5, 3.8 cards when Doomsday resolves. In game 1 it's 6.9, 5.2, 4.7, 4.2, 4.5.

They take out 4 Pyrokinesis, 1 Illuminating Lash, 1 Molten Collapse for 1 Flusterstorm, 1 Spell Pierce, 2 Thoughtseize, 2 Ghost Vacuum. Nobody has checked that against real sideboarding. They don't always side out all of their Pyrokinesis, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 37 0 0 0 0 0 0 0 0 0 0 0 | 51 20 17 9 0 0 0 0 0 0 0 0 | 84 69 56 38 23 16 8 4 2 1 1 0 |
| 0 | game 1 | 43 0 0 0 0 0 0 0 0 0 0 0 | 63 32 26 16 0 0 0 0 0 0 0 0 | 94 83 73 56 41 29 18 10 6 3 2 1 |
| 1 | post-board | 52 33 18 9 4 3 2 1 0 0 0 0 | 82 67 59 43 33 24 16 12 8 6 4 3 | 94 87 84 77 68 61 53 45 39 33 27 23 |
| 1 | game 1 | 62 45 24 13 6 4 2 1 1 0 0 0 | 93 82 75 60 49 39 28 21 14 10 7 5 | 98 95 93 89 84 78 71 64 58 51 44 39 |
| 2 | post-board | 76 60 48 36 24 17 11 6 4 3 2 1 | 93 88 82 75 67 59 52 44 38 32 27 23 | 98 95 94 91 86 83 79 74 70 65 60 56 |
| 2 | game 1 | 87 75 63 51 37 28 19 12 8 5 3 2 | 98 94 91 87 81 75 69 62 56 50 44 38 | 99 98 98 96 94 92 90 86 83 80 76 73 |
| 3 | post-board | 88 77 68 58 47 38 31 23 18 14 10 8 | 97 94 91 87 82 76 71 65 60 55 50 45 | 99 98 97 96 94 92 90 86 83 80 76 73 |
| 3 | game 1 | 95 88 82 74 65 56 48 40 33 27 22 17 | 99 98 96 94 92 88 84 80 76 72 68 64 | 100 99 99 99 98 97 96 94 93 91 88 86 |
| 4 | post-board | 92 85 78 70 61 52 45 36 30 25 20 16 | 98 97 95 92 89 85 81 76 72 67 62 58 | 100 99 98 98 96 95 94 92 90 88 85 82 |
| 4 | game 1 | 97 94 90 86 79 73 66 59 52 46 40 35 | 100 99 98 98 96 94 92 90 87 84 81 78 | 100 100 100 100 99 99 98 97 97 96 94 93 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 117,255 | 79 65 53 40 27 19 12 7 5 3 2 2 | 95 91 86 80 73 66 58 51 44 39 33 28 | 99 97 96 94 90 88 84 80 76 72 67 63 |
| 6 | yes | 61,937 | 75 59 46 33 22 15 10 6 4 2 2 1 | 93 87 81 73 65 56 48 41 35 29 24 20 | 98 95 93 91 85 82 77 71 67 62 56 52 |
| 5 | yes | 32,921 | 67 48 35 24 14 9 6 3 2 1 1 1 | 88 79 70 61 51 42 34 28 22 18 14 11 | 95 90 88 83 75 70 65 57 52 47 41 36 |
| 5 | no | 29,399 | 77 61 48 35 24 17 11 6 4 3 2 1 | 93 87 82 74 66 57 49 42 35 30 25 20 | 97 94 93 90 85 82 78 71 67 62 56 52 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.05, 0.95, 0.9, 1.11 | 1.05, 0.95, 0.82, 1.0 | 1.11, 0.86, 0.78, 0.95 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.94, 0.92, 0.92, 0.89 | 0.96, 0.9, 0.84, 0.84 | 0.92, 0.85, 0.84, 0.87 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 60, 66, 69, 74 | 61, 65, 70, 75, 79 | 67, 70, 75, 80, 84 | 71, 75, 80, 84, 87 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 61, 14, 13, 19, 20 | 67, 26, 30, 37, 38 | 71, 40, 44, 51, 52 |
| Spell Pierce | 0, 15, 18, 19, 21 | 16, 18, 20, 22, 25 | 18, 20, 24, 26, 29 | 20, 24, 27, 30, 33 |
| Spell Pierce, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 16, 3, 2, 3, 4 | 18, 6, 6, 8, 9 | 20, 10, 10, 12, 13 |
| Flusterstorm | 0, 16, 18, 20, 21 | 16, 18, 20, 23, 25 | 18, 20, 23, 27, 29 | 20, 24, 27, 30, 33 |
| Flusterstorm, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 16, 3, 2, 3, 4 | 18, 6, 6, 8, 8 | 20, 10, 10, 12, 13 |
| Kill | 6, 43, 50, 55, 61 | 15, 14, 9, 9, 9 | 8, 8, 8, 8, 8 | 7, 8, 8, 8, 9 |
| Strip Mine | 0, 0, 0, 0, 0 | 34, 32, 28, 27, 35 | 41, 38, 36, 37, 43 | 46, 45, 45, 46, 51 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 34, 26, 9, 11, 17 | 41, 33, 18, 23, 29 | 46, 40, 30, 35, 40 |
| Ragavan | 0, 0, 0, 0, 0 | 9, 8, 8, 8, 10 | 26, 15, 16, 18, 22 | 32, 23, 25, 28, 33 |
| Discard | 0, 0, 0, 0, 0 | 12, 14, 8, 8, 10 | 27, 23, 16, 18, 21 | 33, 30, 26, 28, 32 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 6, 6, 4, 2, 3 | 8, 8, 6, 5, 6 | 10, 9, 8, 8, 8 |

They could have stopped Doomsday itself in 82% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/izzet_lurrus/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
