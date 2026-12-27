# Azorius Blink, post-board

From about 2.3 million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

They know you're on Doomsday, so they mulligan for a free counterspell they can use early (Liam). They ship a seven and a six without it, and always keep a five.

| On the | Seven | Six | Five | Four | Cards on average | Has one |
|---|---|---|---|---|---|---|
| play | 60% | 24% | 16% | 0% | 6.43 | 95% |
| draw | 60% | 24% | 16% | 0% | 6.43 | 95% |

With 0, 1, 2, 3 and 4 or more lands, they hold 6.4, 5.6, 5.2, 5.0, 4.9 cards when Doomsday resolves. In game 1 it's 6.6, 5.7, 5.2, 5.2, 5.6.

They take out 4 Swords to Plowshares, 2 Prismatic Ending, 2 Treasure Cruise for 2 Force of Negation, 3 Harbinger of the Seas, 3 Stern Scolding. Nobody has checked that against real sideboarding. They don't always side out all of their Swords to Plowshares, because of your Deathrite Shaman (Liam): they leave none, about half or all of it in 35%, 45% and 20% of these games, and bring in fewer cards then. The split is a guess.

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

| Lands | Game | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 9 0 0 0 0 0 0 0 0 0 0 |
| 0 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 13 0 0 0 0 0 0 0 0 0 0 |
| 1 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 16 10 1 0 0 0 0 0 0 0 0 0 | 62 51 40 24 17 12 10 4 2 2 0 0 |
| 1 | game 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 14 1 0 0 0 0 0 0 0 0 0 | 74 57 43 27 24 18 15 6 4 4 1 0 |
| 2 | post-board | 12 2 2 2 2 1 0 0 0 0 0 0 | 54 51 28 25 14 13 11 5 4 2 1 1 | 84 76 67 59 47 40 34 27 22 19 16 13 |
| 2 | game 1 | 15 2 2 2 2 1 0 0 0 0 0 0 | 60 56 32 28 20 18 17 8 6 2 1 1 | 85 70 66 60 47 41 36 29 27 24 20 15 |
| 3 | post-board | 42 23 12 10 10 4 2 1 0 0 0 0 | 77 76 55 52 34 32 22 19 16 12 10 6 | 93 89 84 81 71 65 60 52 45 40 34 29 |
| 3 | game 1 | 39 21 16 15 15 7 2 0 0 0 0 0 | 70 67 46 44 31 29 26 23 22 14 11 7 | 93 85 79 76 64 55 52 42 38 35 30 28 |
| 4 | post-board | 56 39 25 18 16 15 10 6 3 2 1 0 | 88 88 70 69 54 52 38 35 27 24 20 16 | 96 93 91 90 82 79 75 69 64 60 53 48 |
| 4 | game 1 | 48 32 26 26 25 22 13 7 5 5 3 1 | 86 85 65 63 45 43 35 32 31 26 25 19 | 96 92 90 88 80 76 72 63 60 55 49 45 |

### By the hand they kept

They have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).

| Cards kept | Had what they wanted | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 7 | yes | 134,280 | 12 2 1 1 1 1 0 0 0 0 0 0 | 55 52 29 26 14 13 11 5 4 2 1 1 | 85 77 69 61 49 41 36 28 23 20 16 13 |
| 6 | yes | 56,632 | 12 2 2 2 2 1 0 0 0 0 0 0 | 54 51 28 25 14 13 11 5 4 2 1 1 | 84 75 67 58 46 39 33 26 22 19 15 12 |
| 5 | yes | 28,931 | 9 3 2 2 2 1 0 0 0 0 0 0 | 46 44 24 21 12 12 11 4 4 2 1 1 | 77 68 58 51 38 32 27 21 18 15 13 10 |
| 5 | no | 10,160 | 12 2 2 2 2 1 0 0 0 0 0 0 | 57 54 33 30 17 16 14 7 5 2 1 1 | 87 79 72 64 52 45 39 31 26 23 20 16 |

### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.95, 0.86, 1.22, 1.35 | 0.82, 0.64, 0.74, 0.9 | 0.9, 0.67, 0.7, 0.82 |

### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| post-board | 1.0, 1.04, 1.02, 1.0 | 0.98, 1.35, 1.62, 1.04 | 1.11, 1.68, 1.68, 1.4 |

## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 50, 56, 62, 66, 70 | 59, 62, 68, 72, 75 | 63, 67, 73, 77, 80 | 68, 72, 78, 81, 84 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 18, 17, 21, 26, 34 | 27, 30, 36, 44, 49 | 36, 42, 47, 56, 62 |
| Daze | 0, 52, 60, 66, 70 | 56, 59, 66, 71, 75 | 62, 65, 72, 76, 80 | 67, 70, 77, 81, 84 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 87, 14, 15, 16, 16 | 89, 26, 28, 31, 33 | 90, 38, 41, 43, 46 |
| Force of Negation | 28, 32, 37, 40, 44 | 34, 37, 42, 45, 49 | 38, 41, 46, 50, 54 | 42, 46, 51, 55, 59 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 9, 9, 11, 13, 17 | 14, 16, 19, 23, 28 | 20, 23, 27, 31, 36 |
| Stern Scolding | 0, 17, 22, 24, 26 | 19, 21, 26, 28, 30 | 22, 25, 29, 32, 34 | 25, 28, 33, 36, 38 |
| Stifle | 0, 30, 39, 46, 52 | 33, 38, 47, 54, 60 | 42, 46, 55, 62, 67 | 49, 54, 62, 69, 73 |
| Exile | 0, 12, 17, 21, 24 | 13, 17, 21, 25, 29 | 18, 21, 26, 29, 33 | 22, 25, 29, 33, 36 |
| Strip Mine | 0, 0, 0, 0, 0 | 38, 34, 32, 31, 34 | 43, 42, 40, 39, 43 | 49, 49, 48, 47, 50 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 38, 28, 11, 12, 14 | 43, 35, 21, 23, 27 | 49, 42, 30, 34, 37 |
| Harbinger of the Seas | 0, 0, 0, 0, 0 | 0, 0, 28, 21, 14 | 0, 29, 43, 32, 27 | 33, 41, 53, 43, 38 |

They could have stopped Doomsday itself in 97% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

The runs are in `research/decks/azorius_blink/post_board/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.
