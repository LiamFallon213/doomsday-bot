# Azorius Blink: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 4.3 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/azorius_blink/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Azorius Blink (https://moxfield.com/decks/BH7HvUPpnUCekYgHQC7kOw), from Metaconfluence's tier list: 4 Hydroponics Architect, 3 Phelia, Exuberant Shepherd, 3 Quantum Riddler, 3 Tamiyo, Inquisitive Student, 2 Ponder, 2 Prismatic Ending, 2 Treasure Cruise, 4 Brainstorm, 4 Daze, 4 Force of Will, 4 Stifle, 4 Swords to Plowshares, 4 Flooded Strand, 4 Hallowed Fountain, 1 Island, 1 Meticulous Archive, 2 Misty Rainforest, 1 Plains, 2 Polluted Delta, 1 Scalding Tarn, 4 Strip Mine, 1 Watery Grave.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 13 0 0 0 0 0 0 0 0 0 0 |
| 1 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 14 1 0 0 0 0 0 0 0 0 0 | 74 57 43 27 24 18 15 6 4 4 1 0 |
| 2 | normal | 15 2 2 2 2 1 0 0 0 0 0 0 | 60 56 32 28 20 18 17 8 6 2 1 1 | 85 70 66 60 47 41 36 29 27 24 20 15 |
| 3 | normal | 39 21 16 15 15 7 2 0 0 0 0 0 | 70 67 46 44 31 29 26 23 22 14 11 7 | 93 85 79 76 64 55 52 42 38 35 30 28 |
| 4 | normal | 48 32 26 26 25 22 13 7 5 5 3 1 | 86 85 65 63 45 43 35 32 31 26 25 19 | 96 92 90 88 80 76 72 63 60 55 49 45 |
| 0 | keeps Swords to Plowshares up | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 14 8 0 0 0 0 0 0 0 0 0 0 |
| 1 | keeps Swords to Plowshares up | 0 0 0 0 0 0 0 0 0 0 0 0 | 14 9 0 0 0 0 0 0 0 0 0 0 | 53 38 27 17 15 11 9 4 3 3 0 0 |
| 2 | keeps Swords to Plowshares up | 10 1 1 1 1 0 0 0 0 0 0 0 | 44 38 20 17 12 10 10 5 4 1 1 0 | 76 61 54 44 36 31 27 20 18 16 13 9 |
| 3 | keeps Swords to Plowshares up | 30 14 10 10 10 5 1 0 0 0 0 0 | 64 60 40 37 26 24 22 17 16 10 8 5 | 88 76 70 66 53 47 44 35 32 29 26 23 |
| 4 | keeps Swords to Plowshares up | 44 28 23 22 22 17 9 5 3 3 2 0 | 77 74 55 52 38 36 31 28 27 22 20 15 | 94 88 83 80 70 64 60 52 48 44 39 36 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 20 12 0 0 0 0 0 0 0 0 0 0 |
| 1 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 20 13 1 0 0 0 0 0 0 0 0 0 | 71 60 49 30 22 16 13 5 4 3 1 0 |
| 2 | post-board | 14 2 2 1 1 1 0 0 0 0 0 0 | 63 60 35 31 18 16 13 7 5 2 1 1 | 91 84 77 69 57 49 43 34 29 25 20 16 |
| 3 | post-board | 52 29 18 15 14 7 2 1 0 0 0 0 | 85 84 66 63 44 41 28 25 20 16 14 8 | 97 94 91 89 81 76 72 64 56 51 44 38 |
| 4 | post-board | 69 51 35 26 23 20 15 11 7 5 2 1 | 94 94 82 81 67 66 50 48 37 34 28 23 | 99 97 96 95 90 88 85 80 76 73 66 62 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 13 0 0 0 0 0 0 0 0 0 0 |
| 1 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 1 0 0 0 0 0 0 0 0 0 0 0 | 42 38 21 15 14 14 14 2 0 0 0 0 |
| 2 | their best creature is gone | 2 1 0 0 0 0 0 0 0 0 0 0 | 13 7 2 2 1 1 1 1 1 0 0 0 | 45 34 24 18 15 13 12 5 4 3 2 1 |
| 3 | their best creature is gone | 16 7 2 1 0 0 0 0 0 0 0 0 | 30 26 18 17 12 10 7 6 5 3 2 1 | 71 60 43 39 33 25 24 17 15 13 9 8 |
| 4 | their best creature is gone | 26 23 13 6 5 4 2 1 0 0 0 0 | 60 57 36 35 26 26 19 17 13 10 8 6 | 83 76 68 65 60 56 51 46 41 38 28 25 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 13 0 0 0 0 0 0 0 0 0 0 |
| 1 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 39 36 19 14 14 14 14 2 0 0 0 0 |
| 2 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 3 1 0 0 0 0 0 0 0 0 0 0 | 29 26 15 12 11 11 10 2 1 0 0 0 |
| 3 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 8 5 1 1 0 0 0 0 0 0 0 0 | 52 47 21 18 12 9 8 3 2 2 1 0 |
| 4 | their best two are gone | 5 4 2 1 0 0 0 0 0 0 0 0 | 41 38 10 9 5 5 4 3 2 2 1 0 | 69 63 50 46 42 38 31 25 20 17 8 6 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 20 12 0 0 0 0 0 0 0 0 0 0 |
| 1 | 0 0 0 0 0 0 0 0 0 0 0 0 | 14 9 1 0 0 0 0 0 0 0 0 0 | 59 47 33 21 19 15 13 5 3 3 0 0 |
| 2 | 10 2 1 1 1 1 0 0 0 0 0 0 | 42 38 21 18 13 11 11 5 4 1 1 1 | 70 57 50 44 35 30 27 20 18 16 13 10 |
| 3 | 29 15 11 10 10 5 1 0 0 0 0 0 | 55 52 36 33 24 22 19 16 16 10 8 5 | 84 75 65 62 51 44 41 33 29 27 23 21 |
| 4 | 39 27 21 19 18 16 9 4 3 3 2 0 | 75 73 53 51 37 35 29 26 24 20 19 14 | 91 86 81 79 71 66 62 54 50 46 40 36 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.6, 5.7, 5.2, 5.2, 5.6 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.3, 0.82, 1.65, 1.65 | 0.7, 0.61, 1.0, 1.28 | 0.9, 0.67, 0.86, 1.28 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Hydroponics Architect | 1, x1 | 2, x0.9 | 3, x0.9 |
| Phelia, Exuberant Shepherd | 2.5, x0.67 | 4.5, x1.49 | 6, x1.82 |
| Quantum Riddler | 4, x1 | 8, x1 | 12, x0.82 |
| Tamiyo, Inquisitive Student | 0, x1 | 0, x1 | 0, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.0 | 1.32 | 1.38 |
| keeps Swords to Plowshares up | 0.98, 1.0, 0.96, 0.98 | 0.8, 0.85, 0.92, 0.73 | 0.77, 0.89, 0.79, 0.71 |
| post-board | 1.0, 0.98, 1.0, 0.98 | 0.98, 1.35, 1.62, 1.22 | 1.17, 1.75, 1.79, 1.43 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 1.5, 0.2 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 35, 42, 50, 58, 66 | 48, 52, 60, 68, 75 | 54, 60, 69, 76, 82 | 61, 68, 76, 83, 88 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 21, 20, 24, 26, 30 | 31, 34, 40, 47, 52 | 42, 48, 55, 63, 68 |
| Daze | 0, 39, 48, 56, 63 | 46, 50, 59, 66, 72 | 53, 59, 68, 74, 80 | 60, 67, 75, 81, 86 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 48, 19, 22, 22, 24 | 55, 33, 38, 41, 46 | 62, 46, 53, 57, 62 |
| Stifle | 0, 33, 42, 51, 60 | 38, 42, 52, 62, 69 | 46, 52, 62, 70, 77 | 54, 61, 70, 78, 84 |
| Exile | 0, 31, 41, 51, 60 | 35, 42, 52, 62, 69 | 46, 51, 62, 70, 77 | 54, 61, 70, 78, 84 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 38, 36, 34, 37 | 47, 45, 45, 45, 47 | 52, 53, 54, 53, 54 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 31, 11, 15, 18 | 48, 39, 23, 28, 32 | 53, 46, 34, 40, 43 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 36, 43, 52, 59, 64 | 48, 53, 60, 67, 71 | 54, 59, 67, 73, 77 | 60, 66, 73, 79, 82 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 20, 20, 21, 23, 22 | 30, 31, 35, 40, 39 | 39, 43, 48, 53, 53 |
| Daze | 0, 39, 47, 54, 60 | 45, 48, 56, 63, 68 | 52, 56, 64, 70, 74 | 59, 63, 70, 76, 80 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 50, 17, 19, 20, 20 | 56, 30, 34, 35, 38 | 62, 42, 46, 49, 50 |
| Force of Negation | 19, 23, 28, 32, 36 | 27, 30, 35, 39, 42 | 31, 35, 40, 45, 49 | 36, 40, 46, 51, 55 |
| Force of Negation, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 10, 10, 11, 11, 11 | 16, 17, 19, 21, 21 | 21, 23, 27, 31, 30 |
| Stern Scolding | 0, 26, 34, 41, 47 | 36, 39, 44, 50, 55 | 42, 46, 52, 57, 62 | 48, 52, 58, 64, 68 |
| Stifle | 0, 30, 39, 47, 54 | 35, 38, 48, 56, 63 | 44, 47, 56, 64, 70 | 51, 55, 64, 71, 76 |
| Strip Mine | 0, 0, 0, 0, 0 | 43, 40, 36, 35, 38 | 48, 46, 44, 44, 46 | 53, 53, 52, 52, 54 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 32, 11, 14, 16 | 47, 38, 22, 26, 29 | 52, 45, 32, 37, 40 |
| Harbinger of the Seas | 0, 0, 0, 0, 0 | 0, 0, 36, 32, 24 | 0, 37, 51, 44, 38 | 40, 49, 60, 54, 50 |

They could have stopped Doomsday itself in 76% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- They play around you by keeping a mana up for Swords to Plowshares 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Swords to Plowshares, 2 Prismatic Ending, 2 Treasure Cruise for 2 Force of Negation, 3 Harbinger of the Seas, 3 Stern Scolding. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Phelia only ever blinks a warped Quantum Riddler, which is what the deck is built to do.
- Tamiyo never flips.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Azorius Blink": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Azorius Blink" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | all 0 | 22 13 0 0 0 0 0 0 0 0 0 0 |
| 1 | second | taps out | no | all 0 | 22 13 0 0 0 0 0 0 0 0 0 0 | 75 59 45 28 26 19 17 7 5 5 1 0 |
| 2 | second | taps out | no | 13 0 0 0 0 0 0 0 0 0 0 0 | 61 56 32 27 19 17 17 7 5 1 0 0 | 85 72 67 60 48 42 37 30 28 25 21 15 |
| 3 | second | taps out | no | 41 22 16 16 16 7 1 0 0 0 0 0 | 72 69 49 46 34 32 28 25 24 15 12 7 | 94 87 81 78 67 58 55 46 41 38 33 31 |
| 4 | second | taps out | no | 52 36 28 27 27 24 15 8 5 5 3 1 | 88 86 68 66 48 46 38 35 33 29 28 21 | 97 93 91 89 81 77 73 65 61 57 50 47 |
| 0 | first | taps out | no | all 0 | all 0 | 22 13 0 0 0 0 0 0 0 0 0 0 |
| 1 | first | taps out | no | all 0 | 18 10 0 0 0 0 0 0 0 0 0 0 | 71 53 39 23 21 15 14 5 4 4 0 0 |
| 2 | first | taps out | no | 10 0 0 0 0 0 0 0 0 0 0 0 | 55 50 26 21 15 13 13 5 3 0 0 0 | 82 66 61 54 40 35 30 23 22 19 16 11 |
| 3 | first | taps out | no | 34 17 13 13 13 5 0 0 0 0 0 0 | 67 64 42 39 27 25 22 19 19 11 8 5 | 92 82 76 72 59 50 47 37 33 30 26 24 |
| 4 | first | taps out | no | 46 29 23 22 22 19 11 5 4 4 2 0 | 83 81 60 58 40 38 31 29 28 23 22 16 | 95 89 87 85 74 70 66 56 52 48 42 39 |
| 0 | second | keeps Swords to Plowshares up | no | all 0 | all 0 | 14 8 0 0 0 0 0 0 0 0 0 0 |
| 1 | second | keeps Swords to Plowshares up | no | all 0 | 14 8 0 0 0 0 0 0 0 0 0 0 | 55 40 28 17 16 11 10 4 3 3 0 0 |
| 2 | second | keeps Swords to Plowshares up | no | 8 0 0 0 0 0 0 0 0 0 0 0 | 44 37 20 16 11 10 10 4 3 0 0 0 | 77 62 55 45 37 32 28 20 18 16 12 9 |
| 3 | second | keeps Swords to Plowshares up | no | 29 14 10 10 10 4 0 0 0 0 0 0 | 63 60 40 37 27 25 22 17 16 9 8 5 | 87 75 70 65 54 48 44 36 33 30 26 23 |
| 4 | second | keeps Swords to Plowshares up | no | 45 29 23 22 22 17 9 5 3 3 2 0 | 76 74 55 53 39 37 31 29 27 22 20 15 | 93 86 83 79 70 64 60 52 48 44 39 36 |
| 0 | first | keeps Swords to Plowshares up | no | all 0 | all 0 | 15 8 0 0 0 0 0 0 0 0 0 0 |
| 1 | first | keeps Swords to Plowshares up | no | all 0 | 13 7 0 0 0 0 0 0 0 0 0 0 | 53 37 25 15 14 10 9 3 2 2 0 0 |
| 2 | first | keeps Swords to Plowshares up | no | 7 0 0 0 0 0 0 0 0 0 0 0 | 41 35 17 14 10 9 9 3 2 0 0 0 | 73 57 49 41 32 27 23 17 15 13 11 7 |
| 3 | first | keeps Swords to Plowshares up | no | 25 11 9 9 9 3 0 0 0 0 0 0 | 57 54 34 31 21 20 18 14 13 8 6 4 | 83 70 64 59 47 41 37 29 27 24 21 19 |
| 4 | first | keeps Swords to Plowshares up | no | 38 24 19 18 18 14 7 4 2 2 1 0 | 71 68 48 46 32 31 26 23 22 18 17 12 | 90 82 77 73 62 56 53 44 41 37 32 30 |
| 0 | second | taps out | yes | all 0 | all 0 | 20 12 0 0 0 0 0 0 0 0 0 0 |
| 1 | second | taps out | yes | all 0 | 20 12 0 0 0 0 0 0 0 0 0 0 | 73 63 52 32 23 16 15 6 4 4 1 0 |
| 2 | second | taps out | yes | 12 0 0 0 0 0 0 0 0 0 0 0 | 65 61 35 31 17 15 13 6 4 1 0 0 | 92 86 79 71 59 51 44 35 29 25 20 16 |
| 3 | second | taps out | yes | 52 28 17 15 15 6 1 0 0 0 0 0 | 86 85 68 64 45 42 29 25 21 16 14 8 | 97 95 92 90 83 78 74 66 59 53 46 40 |
| 4 | second | taps out | yes | 73 56 39 28 24 22 16 11 7 5 3 1 | 95 94 84 83 70 69 54 52 40 37 30 25 | 99 97 97 95 91 89 87 81 78 75 68 64 |
| 0 | first | taps out | yes | all 0 | all 0 | 20 12 0 0 0 0 0 0 0 0 0 0 |
| 1 | first | taps out | yes | all 0 | 16 9 0 0 0 0 0 0 0 0 0 0 | 68 56 44 26 19 13 12 4 3 3 0 0 |
| 2 | first | taps out | yes | 9 0 0 0 0 0 0 0 0 0 0 0 | 58 54 28 25 14 12 11 4 3 0 0 0 | 89 80 72 63 50 42 36 28 23 19 16 12 |
| 3 | first | taps out | yes | 44 22 14 12 12 4 0 0 0 0 0 0 | 81 80 59 55 36 34 23 20 17 12 11 6 | 96 91 88 85 75 70 65 56 48 43 37 31 |
| 4 | first | taps out | yes | 64 46 31 22 20 18 12 9 5 4 2 0 | 92 91 77 75 60 58 43 41 31 28 24 19 | 98 95 94 93 86 83 80 73 69 65 58 54 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | all 0 | 26 21 9 5 4 4 4 0 0 0 0 0 |
| nothing | 2 | all 0 | 4 0 0 0 0 0 0 0 0 0 0 0 | 37 33 16 12 9 9 9 2 1 0 0 0 |
| nothing | 3 | all 0 | 9 0 0 0 0 0 0 0 0 0 0 0 | 61 58 29 26 14 13 12 4 3 0 0 0 |
| nothing | 4 | all 0 | 40 31 0 0 0 0 0 0 0 0 0 0 | 74 73 54 51 42 41 34 25 18 12 3 0 |
| Hydroponics Architect | 1 | all 0 | 39 18 0 0 0 0 0 0 0 0 0 0 | 100 60 53 24 21 9 5 5 5 5 1 0 |
| Phelia, Exuberant Shepherd | 1 | 29 12 0 0 0 0 0 0 0 0 0 0 | 100 100 62 42 32 27 21 5 5 2 2 0 | 100 100 100 100 74 70 55 46 44 34 29 20 |
| Quantum Riddler | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 45 18 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 64 48 |
| Tamiyo, Inquisitive Student | 1 | all 0 | all 0 | 26 22 9 5 4 4 4 1 0 0 0 0 |
| Hydroponics Architect | 2 | all 0 | 52 31 4 0 0 0 0 0 0 0 0 0 | 100 66 60 37 34 17 13 10 10 10 3 1 |
| Phelia, Exuberant Shepherd | 2 | 28 11 0 0 0 0 0 0 0 0 0 0 | 100 100 69 52 43 38 33 13 9 4 4 1 | 100 100 100 100 76 73 59 51 49 42 38 27 |
| Quantum Riddler | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 57 31 4 0 0 0 | 100 100 100 100 100 100 100 100 100 100 67 49 |
| Tamiyo, Inquisitive Student | 2 | all 0 | 4 0 0 0 0 0 0 0 0 0 0 0 | 37 33 17 13 9 9 9 3 1 0 0 0 |
| Hydroponics Architect | 3 | all 0 | 55 33 7 0 0 0 0 0 0 0 0 0 | 100 80 76 60 58 26 24 14 14 13 4 3 |
| Phelia, Exuberant Shepherd | 3 | 28 11 0 0 0 0 0 0 0 0 0 0 | 100 100 71 55 45 41 36 16 9 6 4 1 | 100 100 100 100 82 79 68 62 60 49 45 34 |
| Quantum Riddler | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 60 36 9 0 0 0 | 100 100 100 100 100 100 100 100 100 100 80 64 |
| Tamiyo, Inquisitive Student | 3 | all 0 | 10 0 0 0 0 0 0 0 0 0 0 0 | 63 60 30 28 16 15 14 5 4 1 0 0 |
| Hydroponics Architect | 4 | all 0 | 73 59 40 33 0 0 0 0 0 0 0 0 | 100 87 85 75 74 54 51 43 42 36 26 19 |
| Phelia, Exuberant Shepherd | 4 | 29 11 0 0 0 0 0 0 0 0 0 0 | 100 100 80 67 59 55 51 20 14 7 5 1 | 100 100 100 100 86 84 74 69 66 60 57 46 |
| Quantum Riddler | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 76 58 38 29 0 0 | 100 100 100 100 100 100 100 100 100 100 86 74 |
| Tamiyo, Inquisitive Student | 4 | all 0 | 41 32 0 0 0 0 0 0 0 0 0 0 | 76 74 56 53 43 42 36 26 19 12 3 0 |
| Hydroponics Architect + Hydroponics Architect | 1 | all 0 | 100 100 33 17 0 0 0 0 0 0 0 0 | 100 100 100 100 53 48 21 19 7 5 5 5 |
| Hydroponics Architect + Phelia, Exuberant Shepherd | 1 | 100 29 12 0 0 0 0 0 0 0 0 0 | 100 100 100 100 58 42 32 28 21 5 5 2 | 100 100 100 100 100 100 100 72 68 56 47 46 |
| Hydroponics Architect + Quantum Riddler | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 40 17 0 0 | all 100 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 1 | all 0 | 40 18 0 0 0 0 0 0 0 0 0 0 | 100 62 54 25 21 9 5 5 5 5 1 0 |
| Phelia, Exuberant Shepherd + Quantum Riddler | 1 | 100 100 100 100 29 12 0 0 0 0 0 0 | 100 100 100 100 100 100 100 59 39 28 23 16 | 100 100 100 100 100 100 100 100 100 100 100 74 |
| Phelia, Exuberant Shepherd + Tamiyo, Inquisitive Student | 1 | 28 11 0 0 0 0 0 0 0 0 0 0 | 100 100 62 42 32 27 21 5 5 2 2 0 | 100 100 100 100 74 70 56 47 45 35 29 20 |
| Quantum Riddler + Quantum Riddler | 1 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Quantum Riddler + Tamiyo, Inquisitive Student | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 47 19 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 65 49 |
| Hydroponics Architect + Hydroponics Architect | 2 | all 0 | 100 100 45 30 2 0 0 0 0 0 0 0 | 100 100 100 100 59 54 34 32 16 13 11 11 |
| Hydroponics Architect + Phelia, Exuberant Shepherd | 2 | 100 29 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 66 52 42 38 33 12 9 4 | 100 100 100 100 100 100 100 75 71 59 51 49 |
| Hydroponics Architect + Quantum Riddler | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 51 30 3 0 | all 100 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 2 | all 0 | 52 31 4 0 0 0 0 0 0 0 0 0 | 100 66 60 37 34 18 14 11 11 11 3 1 |
| Phelia, Exuberant Shepherd + Quantum Riddler | 2 | 100 100 100 100 28 10 0 0 0 0 0 0 | 100 100 100 100 100 100 100 65 45 35 30 24 | 100 100 100 100 100 100 100 100 100 100 100 76 |
| Phelia, Exuberant Shepherd + Tamiyo, Inquisitive Student | 2 | 29 11 0 0 0 0 0 0 0 0 0 0 | 100 100 70 53 43 39 34 14 9 4 4 1 | 100 100 100 100 77 74 60 52 49 43 39 29 |
| Quantum Riddler + Quantum Riddler | 2 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Quantum Riddler + Tamiyo, Inquisitive Student | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 58 32 5 0 0 0 | 100 100 100 100 100 100 100 100 100 100 69 50 |
| Hydroponics Architect + Hydroponics Architect | 3 | all 0 | 100 100 48 34 5 0 0 0 0 0 0 0 | 100 100 100 100 77 74 60 59 24 22 14 14 |
| Hydroponics Architect + Phelia, Exuberant Shepherd | 3 | 100 29 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 67 54 44 41 36 16 10 5 | 100 100 100 100 100 100 100 80 76 67 61 59 |
| Hydroponics Architect + Quantum Riddler | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 55 35 8 0 | all 100 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 3 | all 0 | 56 35 8 0 0 0 0 0 0 0 0 0 | 100 81 78 62 60 29 26 15 15 14 4 3 |
| Phelia, Exuberant Shepherd + Quantum Riddler | 3 | 100 100 100 100 29 11 0 0 0 0 0 0 | 100 100 100 100 100 100 100 68 49 38 33 27 | 100 100 100 100 100 100 100 100 100 100 100 83 |
| Phelia, Exuberant Shepherd + Tamiyo, Inquisitive Student | 3 | 28 11 0 0 0 0 0 0 0 0 0 0 | 100 100 71 54 45 41 36 18 10 5 4 1 | 100 100 100 100 83 79 68 62 59 49 46 34 |
| Quantum Riddler + Quantum Riddler | 3 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Quantum Riddler + Tamiyo, Inquisitive Student | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 61 37 10 0 0 0 | 100 100 100 100 100 100 100 100 100 100 81 65 |
| Hydroponics Architect + Hydroponics Architect | 4 | all 0 | 100 100 69 58 37 32 0 0 0 0 0 0 | 100 100 100 100 85 83 73 73 51 48 42 42 |
| Hydroponics Architect + Phelia, Exuberant Shepherd | 4 | 100 28 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 77 65 58 55 51 19 14 6 | 100 100 100 100 100 100 100 84 82 73 69 67 |
| Hydroponics Architect + Quantum Riddler | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 71 56 36 28 | all 100 |
| Hydroponics Architect + Tamiyo, Inquisitive Student | 4 | all 0 | 74 59 40 32 0 0 0 0 0 0 0 0 | 100 88 85 75 74 55 52 44 43 37 27 19 |
| Phelia, Exuberant Shepherd + Quantum Riddler | 4 | 100 100 100 100 29 12 0 0 0 0 0 0 | 100 100 100 100 100 100 100 76 61 53 49 44 | 100 100 100 100 100 100 100 100 100 100 100 86 |
| Phelia, Exuberant Shepherd + Tamiyo, Inquisitive Student | 4 | 28 11 0 0 0 0 0 0 0 0 0 0 | 100 100 80 67 60 56 53 20 15 7 6 1 | 100 100 100 100 86 84 74 70 68 62 59 48 |
| Quantum Riddler + Quantum Riddler | 4 | 100 100 100 100 100 100 0 0 0 0 0 0 | all 100 | all 100 |
| Quantum Riddler + Tamiyo, Inquisitive Student | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 76 58 38 29 0 0 | 100 100 100 100 100 100 100 100 100 100 86 75 |
