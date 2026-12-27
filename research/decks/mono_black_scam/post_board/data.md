# Mono-Black Scam, post-board

From about 3.0 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for hate they can use early (Liam). They ship a seven and a six without it, and ship one five in four.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 50% | 25% | 23% | 2% | 6.22 | 91% |
| draw | 50% | 25% | 23% | 2% | 6.22 | 91% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.2, 3.2, 2.5, 2.2, 2.1 cards when Doomsday resolves. In game 1 it's 6.8, 4.5, 3.6, 3.2, 3.2.

They take out 4 Fatal Push, 1 Bloodchief's Thirst, 1 Sheoldred's Edict for 3 Faerie Macabre, 3 Mai, Scornful Striker. Nobody has checked that against real sideboarding. They don't always side out all of their Fatal Push and Bloodchief's Thirst and Sheoldred's Edict, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 34 10 6 4 2 1 0 0 0 0 0 0 | 75 57 50 44 32 24 17 10 8 6 4 3 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 47 19 14 10 5 3 1 0 0 0 0 0 | 86 72 68 59 47 40 30 19 16 13 10 8 |
| 1 | post-board | 31 14 9 6 3 1 1 0 0 0 0 0 | 72 55 46 42 31 24 18 13 10 8 6 5 | 88 83 80 77 71 65 58 48 44 40 34 31 |
| 1 | game 1 | 39 22 14 11 5 2 1 1 0 0 0 0 | 84 69 62 57 43 37 29 21 17 15 10 9 | 94 91 90 88 83 81 75 65 61 57 51 48 |
| 2 | post-board | 60 43 33 24 15 9 6 3 2 1 1 0 | 90 84 78 75 66 58 50 44 37 34 27 24 | 95 94 93 92 88 87 84 79 77 74 69 67 |
| 2 | game 1 | 74 59 47 37 25 17 10 6 4 2 1 1 | 95 92 89 87 79 74 68 60 54 50 42 39 | 98 98 97 97 95 95 94 90 89 87 84 82 |
| 3 | post-board | 82 73 63 52 40 32 23 16 10 7 4 3 | 96 94 91 90 86 83 78 75 69 66 59 55 | 98 98 97 97 95 95 94 92 91 90 88 87 |
| 3 | game 1 | 92 84 78 69 57 48 37 28 20 14 9 6 | 98 98 97 96 94 92 90 87 83 81 76 72 | 99 99 99 99 98 98 98 97 96 96 95 95 |
| 4 | post-board | 91 85 80 72 62 55 45 36 28 22 16 11 | 98 97 96 95 92 91 89 87 83 82 77 75 | 99 99 99 98 98 97 97 96 95 95 93 93 |
| 4 | game 1 | 97 94 91 86 78 72 63 54 45 37 28 21 | 99 99 99 98 97 97 96 95 93 92 89 87 | 100 100 100 100 99 99 99 99 98 98 98 98 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 122,676 | 66 50 39 29 18 12 7 4 2 1 1 0 | 93 88 83 81 73 66 58 51 44 40 33 29 | 97 96 96 95 92 91 89 84 83 81 76 74 |
| 6 | yes | 65,008 | 59 40 30 21 12 8 4 3 2 1 1 0 | 90 83 77 74 64 56 48 41 34 31 24 21 | 95 93 93 92 88 86 84 77 75 72 67 65 |
| 5 | yes | 40,678 | 47 28 20 13 7 4 2 1 1 0 0 0 | 83 74 65 63 51 42 34 28 22 20 15 13 | 91 88 87 86 79 77 73 65 63 59 53 50 |
| 5 | no | 18,582 | 59 46 35 29 18 10 6 4 2 1 1 0 | 89 84 78 76 67 61 53 47 42 39 31 28 | 95 93 93 92 89 87 85 81 79 76 72 70 |
| 4 | yes | 3,903 | 30 15 9 6 2 1 1 0 0 0 0 0 | 70 59 46 44 31 24 18 14 11 10 6 5 | 83 77 75 73 63 59 55 45 42 38 32 30 |
| 4 | no | 1,733 | 33 22 14 12 4 1 0 0 0 0 0 0 | 77 67 58 54 42 35 28 22 20 18 12 10 | 88 85 84 82 75 72 68 61 59 55 49 46 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.61, 0.74, 0.95, 1.16 | 0.67, 0.86, 1.05, 1.16 | 0.86, 0.95, 1.0, 1.16 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 0.98, 0.98, 1.0, 0.98 | 0.96, 0.92, 0.94, 0.85 | 0.85, 0.82, 0.87, 0.74 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Faerie Macabre | 5, 2, 4, 6, 7 | 2, 4, 6, 8, 9 | 4, 6, 8, 9, 11 | 5, 7, 9, 10, 12 |
| Kill | 0, 3, 7, 10, 12 | 3, 7, 10, 13, 16 | 7, 10, 13, 16, 20 | 10, 13, 16, 19, 22 |
| Orcish Bowmasters | 0, 3, 15, 13, 9 | 3, 12, 10, 10, 8 | 14, 10, 9, 9, 8 | 11, 10, 9, 10, 9 |
| Discard | 0, 0, 0, 0, 0 | 77, 18, 17, 20, 25 | 81, 30, 32, 39, 45 | 84, 44, 48, 56, 62 |
| Reanimate | 0, 0, 0, 0, 0 | 32, 27, 24, 22, 23 | 42, 34, 31, 32, 34 | 48, 40, 39, 41, 45 |
| Dauthi Voidwalker | 0, 0, 0, 0, 0 | 4, 4, 6, 7, 8 | 7, 8, 10, 12, 15 | 11, 12, 15, 19, 23 |
| Sheoldred, the Apocalypse | 0, 0, 0, 0, 0 | 0, 3, 8, 14, 16 | 4, 10, 18, 25, 31 | 12, 19, 29, 39, 47 |

The runs are in `research/decks/mono_black_scam/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
