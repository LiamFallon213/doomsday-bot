# Dimir Reanimator: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 4.0 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/dimir_reanimator/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Dimir Reanimator - Muxus (https://moxfield.com/decks/75nm6ymfAUWONYNjhmjCjw), from Metaconfluence's tier list: 1 Atraxa, Grand Unifier, 4 Deathrite Shaman, 4 Hydroponics Architect, 2 Orcish Bowmasters, 2 Ponder, 4 Reanimate, 2 Treasure Cruise, 4 Brainstorm, 4 Daze, 4 Entomb, 4 Fatal Push, 4 Force of Will, 1 Mystical Tutor, 1 Breeding Pool, 1 Flooded Strand, 1 Island, 4 Misty Rainforest, 4 Polluted Delta, 3 Strip Mine, 1 Swamp, 1 Undercity Sewers, 4 Watery Grave.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 73 52 37 22 16 13 9 4 1 0 0 0 |
| 1 | normal | 6 4 1 0 0 0 0 0 0 0 0 0 | 72 53 39 26 20 15 9 5 2 1 0 0 | 94 88 84 75 67 59 50 42 34 29 24 20 |
| 2 | normal | 46 26 11 3 1 0 0 0 0 0 0 0 | 88 84 70 64 51 45 33 26 17 12 7 4 | 96 93 91 88 80 77 72 65 60 55 48 43 |
| 3 | normal | 65 44 24 11 4 1 0 0 0 0 0 0 | 91 89 76 72 58 54 39 35 25 21 14 11 | 97 94 93 91 84 81 77 70 66 61 52 48 |
| 4 | normal | 72 53 32 17 7 2 1 0 0 0 0 0 | 93 91 80 77 65 61 46 42 30 27 19 16 | 98 96 95 94 88 85 82 75 71 68 58 54 |
| 0 | keeps Fatal Push up | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 47 33 23 14 10 8 6 3 1 0 0 0 |
| 1 | keeps Fatal Push up | 3 2 1 0 0 0 0 0 0 0 0 0 | 46 33 24 16 12 9 6 3 1 0 0 0 | 74 65 59 51 44 38 32 26 22 18 15 12 |
| 2 | keeps Fatal Push up | 30 16 7 2 0 0 0 0 0 0 0 0 | 73 64 52 45 35 30 22 17 11 8 4 3 | 90 84 80 76 68 63 58 51 46 41 35 31 |
| 3 | keeps Fatal Push up | 53 34 18 8 3 1 0 0 0 0 0 0 | 86 82 70 65 53 48 35 31 21 18 11 9 | 95 92 90 87 80 77 72 65 61 56 49 45 |
| 4 | keeps Fatal Push up | 67 48 28 14 6 2 0 0 0 0 0 0 | 92 89 77 73 61 57 44 39 28 25 17 14 | 97 95 94 92 85 82 79 72 69 65 56 52 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 80 60 48 29 21 15 9 5 1 0 0 0 |
| 1 | post-board | 6 5 2 1 0 0 0 0 0 0 0 0 | 78 60 48 31 24 18 10 6 2 1 0 0 | 96 92 89 82 75 68 60 50 42 35 28 24 |
| 2 | post-board | 55 37 18 7 2 1 0 0 0 0 0 0 | 93 90 80 74 63 57 43 36 24 18 12 8 | 98 96 95 94 88 86 82 76 72 68 60 55 |
| 3 | post-board | 76 60 39 23 11 4 1 0 0 0 0 0 | 95 94 85 83 73 69 55 51 38 35 24 21 | 98 97 96 96 90 89 86 81 78 75 66 63 |
| 4 | post-board | 81 67 47 31 16 8 3 1 0 0 0 0 | 96 95 88 85 76 74 60 56 44 41 29 26 | 99 98 97 97 92 90 88 84 81 78 70 67 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 73 52 37 22 16 13 9 4 1 0 0 0 |
| 1 | their best creature is gone | 2 1 0 0 0 0 0 0 0 0 0 0 | 39 20 17 15 13 10 3 1 0 0 0 0 | 78 71 60 50 42 34 28 22 18 16 14 13 |
| 2 | their best creature is gone | 18 6 2 0 0 0 0 0 0 0 0 0 | 70 63 50 44 33 28 18 12 6 4 2 1 | 88 83 78 72 66 60 55 48 42 37 33 29 |
| 3 | their best creature is gone | 35 18 7 2 1 0 0 0 0 0 0 0 | 76 71 58 52 38 34 24 20 13 10 7 5 | 91 87 82 78 71 66 60 53 47 42 36 31 |
| 4 | their best creature is gone | 44 25 12 4 1 0 0 0 0 0 0 0 | 82 77 65 60 46 40 30 25 17 14 10 8 | 94 90 86 83 77 72 67 60 54 49 43 37 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 73 52 37 22 16 13 9 4 1 0 0 0 |
| 1 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 36 17 15 13 12 9 3 0 0 0 0 0 | 77 69 58 47 39 31 26 20 16 15 13 13 |
| 2 | their best two are gone | 3 1 0 0 0 0 0 0 0 0 0 0 | 54 42 32 27 23 19 12 7 2 1 0 0 | 80 74 65 57 51 44 39 34 29 27 24 23 |
| 3 | their best two are gone | 12 5 2 0 0 0 0 0 0 0 0 0 | 59 49 37 31 23 20 14 11 6 4 3 2 | 83 77 68 61 53 47 42 36 31 27 23 21 |
| 4 | their best two are gone | 18 8 3 1 0 0 0 0 0 0 0 0 | 67 57 44 38 28 24 18 15 10 8 5 4 | 87 82 75 68 60 54 49 42 36 32 28 25 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 66 48 33 20 15 12 8 4 1 0 0 0 |
| 1 | 4 2 1 0 0 0 0 0 0 0 0 0 | 56 39 29 20 16 12 7 3 1 0 0 0 | 84 77 71 62 54 47 39 33 27 23 19 16 |
| 2 | 33 18 7 2 0 0 0 0 0 0 0 0 | 78 72 59 53 42 36 26 20 12 9 5 3 | 92 87 84 80 73 68 63 56 51 46 40 36 |
| 3 | 52 33 18 8 3 1 0 0 0 0 0 0 | 85 81 68 63 50 46 33 29 20 17 11 9 | 94 91 88 85 78 74 70 63 58 54 46 42 |
| 4 | 61 43 25 12 5 2 0 0 0 0 0 0 | 88 85 74 70 57 53 40 36 26 23 15 13 | 96 94 91 89 83 80 76 69 65 60 52 48 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 5.4, 4.5, 4.1, 4.2 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.45, 0.45, 0.43, 0.5 | 0.74, 0.52, 0.47, 0.58 | 0.86, 0.55, 0.5, 0.58 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Atraxa, Grand Unifier | 7, x0.9 | 14, x1 | 14, x1 |
| Deathrite Shaman | 2, x0.67 | 3.5, x0.9 | 4.5, x1.11 |
| Hydroponics Architect | 1, x1 | 2, x1 | 3, x1 |
| Orcish Bowmasters | 2, x0.82 | 4, x1 | 6, x0.9 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.26 | 1.43 | 1.53 |
| keeps Fatal Push up | 1.0, 1.04, 1.0, 0.98 | 0.82, 0.85, 0.9, 0.9 | 0.74, 0.84, 0.9, 0.94 |
| post-board | 1.93, 2.41, 2.32, 2.41 | 1.46, 1.49, 1.52, 1.52 | 1.49, 1.58, 1.52, 1.49 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 1.6, 0.9 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 32, 35, 38, 44, 48 | 38, 45, 52, 57, 61 | 46, 56, 62, 67, 70 | 59, 66, 71, 75, 79 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 14, 20, 27, 26, 25 | 28, 36, 42, 43, 45 | 45, 48, 55, 58, 61 |
| Daze | 0, 39, 46, 54, 58 | 43, 52, 59, 64, 67 | 53, 62, 68, 73, 75 | 64, 71, 76, 79, 81 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 44, 21, 24, 23, 21 | 54, 38, 41, 40, 40 | 64, 51, 54, 54, 54 |
| Kill | 0, 35, 40, 48, 54 | 36, 43, 50, 57, 62 | 45, 52, 60, 65, 70 | 54, 61, 67, 72, 76 |
| Orcish Bowmasters | 0, 0, 9, 2, 1 | 0, 17, 9, 3, 2 | 18, 11, 4, 2, 2 | 13, 5, 2, 2, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 33, 31, 26, 24, 29 | 36, 36, 32, 31, 35 | 41, 41, 38, 38, 42 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 33, 25, 6, 8, 11 | 37, 30, 14, 17, 20 | 41, 35, 22, 25, 29 |
| Reanimate | 0, 0, 0, 0, 0 | 45, 54, 58, 56, 58 | 62, 66, 66, 65, 67 | 68, 72, 73, 72, 74 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 33, 37, 41, 47, 52 | 40, 48, 55, 60, 63 | 49, 60, 65, 68, 72 | 61, 68, 73, 76, 78 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 15, 23, 30, 28, 28 | 28, 40, 46, 46, 47 | 45, 53, 58, 60, 62 |
| Daze | 0, 39, 46, 52, 56 | 42, 47, 54, 59, 62 | 50, 56, 61, 66, 68 | 58, 62, 67, 71, 74 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 43, 16, 17, 16, 15 | 50, 29, 30, 29, 29 | 58, 39, 40, 40, 41 |
| Stern Scolding | 0, 36, 40, 46, 50 | 43, 51, 56, 59, 60 | 53, 62, 65, 67, 69 | 64, 70, 72, 74, 75 |
| Orcish Bowmasters | 0, 0, 20, 5, 0 | 0, 30, 16, 5, 1 | 33, 21, 7, 2, 1 | 24, 9, 3, 1, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 34, 31, 26, 24, 28 | 37, 35, 32, 30, 33 | 41, 40, 38, 36, 39 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 33, 25, 6, 7, 8 | 36, 30, 13, 15, 16 | 40, 34, 20, 23, 24 |
| Reanimate | 0, 0, 0, 0, 0 | 44, 53, 56, 54, 55 | 60, 64, 64, 62, 62 | 66, 70, 70, 68, 68 |

They could have stopped Doomsday itself in 64% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Fatal Push, 2 Treasure Cruise for 4 Stern Scolding, 2 Orcish Bowmasters. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- They only Entomb Atraxa.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Dimir Reanimator": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Dimir Reanimator" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | all 0 | 73 52 37 22 17 13 9 4 1 0 0 0 |
| 1 | second | taps out | no | all 0 | 72 52 37 23 17 13 9 4 1 0 0 0 | 94 89 86 77 69 61 51 43 34 29 24 20 |
| 2 | second | taps out | no | 46 25 9 2 0 0 0 0 0 0 0 0 | 89 85 72 65 53 46 34 27 17 12 7 4 | 97 94 92 90 83 79 74 68 63 58 50 46 |
| 3 | second | taps out | no | 68 47 27 13 5 1 0 0 0 0 0 0 | 92 90 79 75 62 58 43 39 28 24 16 13 | 98 95 94 93 87 84 81 74 70 65 57 52 |
| 4 | second | taps out | no | 77 60 40 23 11 4 1 0 0 0 0 0 | 95 93 85 82 71 68 53 49 37 33 23 20 | 98 97 96 95 91 89 86 80 77 74 65 61 |
| 0 | first | taps out | no | all 0 | all 0 | 73 53 38 23 17 13 9 4 1 0 0 0 |
| 1 | first | taps out | no | all 0 | 68 47 32 20 15 11 7 3 1 0 0 0 | 92 85 81 70 60 51 42 34 28 23 19 17 |
| 2 | first | taps out | no | 39 20 6 1 0 0 0 0 0 0 0 0 | 85 80 64 57 44 37 25 19 12 8 4 2 | 95 91 89 86 76 72 66 59 53 48 41 36 |
| 3 | first | taps out | no | 60 39 19 8 2 0 0 0 0 0 0 0 | 89 86 72 68 54 49 34 30 20 17 11 8 | 96 93 91 89 81 78 74 66 61 57 48 43 |
| 4 | first | taps out | no | 71 52 31 16 7 2 0 0 0 0 0 0 | 92 91 80 76 63 59 44 40 29 26 17 14 | 98 95 94 93 87 84 81 73 70 66 56 52 |
| 0 | second | keeps Fatal Push up | no | all 0 | all 0 | 47 33 23 14 10 8 6 3 1 0 0 0 |
| 1 | second | keeps Fatal Push up | no | all 0 | 47 33 23 14 11 8 5 3 1 0 0 0 | 78 69 62 53 46 40 33 28 22 18 15 12 |
| 2 | second | keeps Fatal Push up | no | 29 15 6 1 0 0 0 0 0 0 0 0 | 73 63 52 44 35 30 22 17 11 7 4 2 | 90 85 81 77 70 65 59 52 47 42 36 32 |
| 3 | second | keeps Fatal Push up | no | 51 33 18 8 3 1 0 0 0 0 0 0 | 84 79 68 64 52 48 36 31 22 18 11 9 | 93 89 87 85 78 75 71 65 61 57 50 46 |
| 4 | second | keeps Fatal Push up | no | 65 49 31 17 8 3 1 0 0 0 0 0 | 88 85 76 72 62 58 46 42 31 27 19 16 | 95 93 91 89 84 81 78 73 69 66 59 55 |
| 0 | first | keeps Fatal Push up | no | all 0 | all 0 | 48 33 23 14 10 8 6 3 1 0 0 0 |
| 1 | first | keeps Fatal Push up | no | all 0 | 47 32 22 13 10 8 5 2 0 0 0 0 | 76 66 60 51 43 36 29 24 19 16 13 11 |
| 2 | first | keeps Fatal Push up | no | 27 13 4 1 0 0 0 0 0 0 0 0 | 70 61 48 41 31 26 17 13 8 5 3 2 | 86 80 76 71 63 58 52 45 40 36 30 26 |
| 3 | first | keeps Fatal Push up | no | 46 28 13 5 2 0 0 0 0 0 0 0 | 79 74 61 56 44 40 28 24 16 13 8 6 | 90 85 83 80 72 68 64 57 52 48 40 36 |
| 4 | first | keeps Fatal Push up | no | 58 41 24 12 5 1 0 0 0 0 0 0 | 84 81 69 65 54 50 37 34 24 20 13 11 | 93 89 87 85 78 75 71 64 61 57 49 45 |
| 0 | second | taps out | yes | all 0 | all 0 | 80 60 48 29 21 15 9 5 1 0 0 0 |
| 1 | second | taps out | yes | all 0 | 79 59 48 29 22 15 9 5 1 0 0 0 | 97 93 91 84 77 71 62 52 43 35 28 24 |
| 2 | second | taps out | yes | 55 36 16 5 1 0 0 0 0 0 0 0 | 94 91 82 75 65 58 44 36 24 18 11 7 | 98 97 96 94 90 87 84 79 74 70 63 58 |
| 3 | second | taps out | yes | 79 63 42 25 12 4 1 0 0 0 0 0 | 96 95 87 85 76 73 59 55 42 38 27 23 | 99 98 97 96 92 90 88 84 81 78 71 67 |
| 4 | second | taps out | yes | 86 74 57 40 23 12 5 2 0 0 0 0 | 97 96 91 89 82 80 68 65 53 50 37 34 | 99 98 98 97 94 93 92 88 86 84 77 74 |
| 0 | first | taps out | yes | all 0 | all 0 | 80 60 48 29 21 15 9 5 1 0 0 0 |
| 1 | first | taps out | yes | all 0 | 75 53 42 24 18 13 6 3 1 0 0 0 | 95 90 86 78 69 61 52 42 34 28 22 19 |
| 2 | first | taps out | yes | 48 30 11 3 0 0 0 0 0 0 0 0 | 91 87 74 67 56 48 33 26 17 12 7 4 | 97 95 93 91 84 81 76 70 65 60 51 46 |
| 3 | first | taps out | yes | 72 55 33 17 7 2 0 0 0 0 0 0 | 94 92 82 79 68 64 49 45 32 28 18 15 | 98 96 95 94 88 86 84 78 74 71 62 58 |
| 4 | first | taps out | yes | 81 67 47 30 16 7 2 1 0 0 0 0 | 96 95 87 85 76 73 60 56 43 40 28 25 | 99 98 97 96 92 90 88 83 81 78 70 66 |

Those games don't have Atraxa in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:

| Turns they'd had | They went | How often | 1 turn | 2 turns |
|---|---|---|---|---|
| 2 | second | 16% | 100 100 100 100 100 85 56 25 6 0 0 0 | all 100 |
| 3 | second | 36% | 100 100 100 100 100 98 91 72 53 31 16 5 | all 100 |
| 4 | second | 39% | 100 100 100 100 100 99 97 88 75 56 36 20 | all 100 |
| 2 | first | 14% | 100 100 100 100 100 81 47 19 4 0 0 0 | all 100 |
| 3 | first | 31% | 100 100 100 100 100 97 88 64 45 22 10 3 | all 100 |
| 4 | first | 34% | 100 100 100 100 100 99 96 84 69 47 28 13 | all 100 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 19 5 4 4 4 3 1 0 0 0 0 0 | 63 53 40 29 23 17 12 9 6 5 4 4 |
| nothing | 2 | all 0 | 41 22 17 13 13 11 6 3 0 0 0 0 | 73 69 57 47 39 33 29 23 20 18 16 15 |
| nothing | 3 | all 0 | 49 34 26 20 19 17 14 9 3 1 0 0 | 77 74 63 55 48 42 38 32 28 25 23 21 |
| nothing | 4 | all 0 | 54 39 30 24 21 20 17 13 7 3 1 0 | 79 76 65 59 52 46 41 35 31 28 26 24 |
| Deathrite Shaman | 1 | all 0 | 95 77 43 21 11 9 9 6 3 1 0 0 | 100 99 97 89 73 60 47 36 27 21 17 14 |
| Hydroponics Architect | 1 | all 0 | 65 43 19 5 5 4 4 3 1 0 0 0 | 100 83 78 64 54 41 31 25 19 14 10 7 |
| Orcish Bowmasters | 1 | 14 6 1 0 0 0 0 0 0 0 0 0 | 100 100 65 48 21 14 5 5 4 2 2 0 | 100 100 100 100 82 79 62 55 39 33 26 20 |
| Atraxa, Grand Unifier | 1 | 100 100 100 100 100 11 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman | 2 | 7 0 0 0 0 0 0 0 0 0 0 0 | 98 91 65 44 27 20 18 17 13 8 3 1 | 100 100 98 95 81 74 63 54 45 37 32 27 |
| Hydroponics Architect | 2 | all 0 | 76 60 40 22 18 14 14 11 7 3 0 0 | 100 88 84 74 69 57 49 42 35 31 25 22 |
| Orcish Bowmasters | 2 | 18 10 1 0 0 0 0 0 0 0 0 0 | 100 100 77 62 39 29 18 16 14 11 9 4 | 100 100 100 100 87 85 72 68 53 49 40 35 |
| Atraxa, Grand Unifier | 2 | 100 100 100 100 100 21 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman | 3 | 16 0 0 0 0 0 0 0 0 0 0 0 | 98 94 73 55 38 27 22 20 18 15 9 4 | 100 100 99 97 85 80 70 64 54 46 40 35 |
| Hydroponics Architect | 3 | all 0 | 81 67 49 34 27 21 19 18 15 10 4 2 | 100 90 87 78 74 64 56 50 43 39 34 30 |
| Orcish Bowmasters | 3 | 20 13 1 0 0 0 0 0 0 0 0 0 | 100 100 81 67 47 37 27 23 19 17 15 8 | 100 100 100 100 89 87 76 73 60 56 46 43 |
| Atraxa, Grand Unifier | 3 | 100 100 100 100 100 22 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman | 4 | 21 0 0 0 0 0 0 0 0 0 0 0 | 99 96 77 60 45 32 25 22 21 18 13 7 | 100 100 99 98 87 83 74 68 58 50 44 39 |
| Hydroponics Architect | 4 | 1 0 0 0 0 0 0 0 0 0 0 0 | 84 71 54 39 31 24 22 21 18 13 7 4 | 100 92 89 81 77 68 60 54 48 44 38 33 |
| Orcish Bowmasters | 4 | 22 15 1 0 0 0 0 0 0 0 0 0 | 100 100 83 70 51 41 30 26 22 20 18 12 | 100 100 100 100 90 88 78 75 62 59 49 46 |
| Atraxa, Grand Unifier | 4 | 100 100 100 100 100 23 1 0 0 0 0 0 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 1 | 87 21 0 0 0 0 0 0 0 0 0 0 | 100 100 97 85 59 33 16 10 10 9 4 1 | 100 100 100 100 100 97 94 86 74 59 45 35 |
| Deathrite Shaman + Hydroponics Architect | 1 | 87 0 0 0 0 0 0 0 0 0 0 0 | 100 100 95 75 42 22 11 10 10 7 3 1 | 100 100 100 100 99 96 88 72 61 49 38 29 |
| Deathrite Shaman + Orcish Bowmasters | 1 | 100 89 12 1 0 0 0 0 0 0 0 0 | 100 100 100 100 95 77 43 26 16 11 10 7 | 100 100 100 100 100 100 100 99 97 89 72 60 |
| Deathrite Shaman + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 88 0 0 0 0 0 | all 100 | all 100 |
| Hydroponics Architect + Hydroponics Architect | 1 | 12 0 0 0 0 0 0 0 0 0 0 0 | 100 100 60 42 19 6 5 4 4 3 1 0 | 100 100 100 100 81 76 63 54 42 32 26 20 |
| Hydroponics Architect + Orcish Bowmasters | 1 | 100 14 6 1 0 0 0 0 0 0 0 0 | 100 100 100 100 61 47 20 14 5 5 4 2 | 100 100 100 100 100 100 100 81 78 62 56 40 |
| Hydroponics Architect + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 11 0 0 0 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 1 | 100 100 15 1 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 63 44 17 10 5 4 | 100 100 100 100 100 100 100 100 100 100 80 77 |
| Orcish Bowmasters + Atraxa, Grand Unifier | 1 | 100 100 100 100 100 100 100 13 6 0 0 0 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 2 | 97 61 0 0 0 0 0 0 0 0 0 0 | 100 100 98 94 83 65 39 25 19 18 16 12 | 100 100 100 100 100 99 97 94 88 79 66 55 |
| Deathrite Shaman + Hydroponics Architect | 2 | 97 8 0 0 0 0 0 0 0 0 0 0 | 100 100 98 91 63 45 28 21 18 17 13 8 | 100 100 100 100 100 98 95 82 75 64 56 47 |
| Deathrite Shaman + Orcish Bowmasters | 2 | 100 97 18 4 0 0 0 0 0 0 0 0 | 100 100 100 100 98 91 64 44 31 23 19 17 | 100 100 100 100 100 100 100 100 98 95 80 74 |
| Deathrite Shaman + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 97 8 0 0 0 0 | all 100 | all 100 |
| Hydroponics Architect + Hydroponics Architect | 2 | 21 0 0 0 0 0 0 0 0 0 0 0 | 100 100 74 61 40 23 19 16 16 12 7 3 | 100 100 100 100 87 83 74 70 58 49 43 37 |
| Hydroponics Architect + Orcish Bowmasters | 2 | 100 18 11 1 0 0 0 0 0 0 0 0 | 100 100 100 100 74 62 38 30 19 17 15 11 | 100 100 100 100 100 100 100 87 84 72 69 56 |
| Hydroponics Architect + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 21 0 0 0 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 2 | 100 100 15 1 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 74 58 34 23 17 15 | 100 100 100 100 100 100 100 100 100 100 85 82 |
| Orcish Bowmasters + Atraxa, Grand Unifier | 2 | 100 100 100 100 100 100 100 18 11 1 0 0 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 3 | 99 85 4 0 0 0 0 0 0 0 0 0 | 100 100 99 95 90 79 55 38 27 22 21 18 | 100 100 100 100 100 100 99 96 93 88 75 67 |
| Deathrite Shaman + Hydroponics Architect | 3 | 99 17 0 0 0 0 0 0 0 0 0 0 | 100 100 97 94 72 56 40 28 23 21 19 15 | 100 100 100 100 100 99 97 86 80 72 65 56 |
| Deathrite Shaman + Orcish Bowmasters | 3 | 100 99 20 9 1 0 0 0 0 0 0 0 | 100 100 100 100 98 94 72 56 40 31 25 22 | 100 100 100 100 100 100 100 100 99 97 84 79 |
| Deathrite Shaman + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 99 16 0 0 0 0 | all 100 | all 100 |
| Hydroponics Architect + Hydroponics Architect | 3 | 26 0 0 0 0 0 0 0 0 0 0 0 | 100 100 79 67 49 34 27 21 19 17 14 9 | 100 100 100 100 89 86 78 74 64 56 51 44 |
| Hydroponics Architect + Orcish Bowmasters | 3 | 100 20 13 1 0 0 0 0 0 0 0 0 | 100 100 100 100 79 68 47 39 28 25 21 18 | 100 100 100 100 100 100 100 90 88 77 74 62 |
| Hydroponics Architect + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 23 0 0 0 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 3 | 100 100 15 1 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 78 64 41 30 23 21 | 100 100 100 100 100 100 100 100 100 100 87 85 |
| Orcish Bowmasters + Atraxa, Grand Unifier | 3 | 100 100 100 100 100 100 100 19 12 1 0 0 | all 100 | all 100 |
| Deathrite Shaman + Deathrite Shaman | 4 | 100 96 13 0 0 0 0 0 0 0 0 0 | 100 100 99 97 93 86 64 47 34 25 22 20 | 100 100 100 100 100 100 100 98 96 93 81 74 |
| Deathrite Shaman + Hydroponics Architect | 4 | 100 23 0 0 0 0 0 0 0 0 0 0 | 100 100 98 95 76 62 46 33 27 23 22 19 | 100 100 100 100 100 99 98 89 84 76 70 61 |
| Deathrite Shaman + Orcish Bowmasters | 4 | 100 100 23 13 1 0 0 0 0 0 0 0 | 100 100 100 100 98 95 75 60 44 36 28 24 | 100 100 100 100 100 100 100 100 99 98 86 82 |
| Deathrite Shaman + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 100 22 0 0 0 0 | all 100 | all 100 |
| Hydroponics Architect + Hydroponics Architect | 4 | 28 1 0 0 0 0 0 0 0 0 0 0 | 100 100 81 71 53 38 32 24 22 20 18 13 | 100 100 100 100 91 88 81 77 67 59 54 48 |
| Hydroponics Architect + Orcish Bowmasters | 4 | 100 22 15 1 0 0 0 0 0 0 0 0 | 100 100 100 100 81 71 51 42 31 27 23 21 | 100 100 100 100 100 100 100 90 88 79 77 64 |
| Hydroponics Architect + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 24 1 0 0 0 0 | all 100 | all 100 |
| Orcish Bowmasters + Orcish Bowmasters | 4 | 100 100 16 1 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 81 67 45 34 26 23 | 100 100 100 100 100 100 100 100 100 100 89 87 |
| Orcish Bowmasters + Atraxa, Grand Unifier | 4 | 100 100 100 100 100 100 100 19 12 1 0 0 | all 100 | all 100 |
