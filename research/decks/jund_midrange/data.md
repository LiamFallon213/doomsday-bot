# Jund Midrange: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 5.7 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/jund_midrange/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Jund Midrange (https://moxfield.com/decks/8gLw5oZMIEyjpd0dnrc-dA), from Metaconfluence's tier list: 4 Wrenn and Six, 4 Amped Raptor, 4 Deathrite Shaman, 4 Orcish Bowmasters, 3 Ragavan, Nimble Pilferer, 4 Inquisition of Kozilek, 1 Molten Collapse, 3 Thoughtseize, 4 Fatal Push, 1 Once Upon a Time, 1 Surgical Extraction, 4 Lightning Bolt, 2 Mishra's Bauble, 1 Soul-Guide Lantern, 1 Blood Crypt, 3 Bloodstained Mire, 1 Commercial District, 1 Mountain, 1 Overgrown Tomb, 1 Raucous Theater, 1 Stomping Ground, 4 Strip Mine, 1 Swamp, 1 Underground Mortuary, 1 Verdant Catacombs, 4 Wooded Foothills.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 34 0 0 0 0 0 0 0 0 0 0 0 | 59 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 3 1 0 0 0 |
| 1 | normal | 54 21 17 8 3 2 1 1 0 0 0 0 | 87 72 59 42 29 20 12 8 5 4 3 2 | 97 95 91 85 76 67 56 46 37 29 22 18 |
| 2 | normal | 84 73 58 41 30 18 11 6 4 2 1 0 | 98 95 92 87 80 71 63 53 43 35 28 21 | 99 98 98 97 94 92 89 85 81 76 70 65 |
| 3 | normal | 95 90 81 71 58 44 32 21 13 8 4 2 | 99 98 97 95 92 88 83 77 71 63 55 48 | 100 99 99 99 97 97 95 93 91 89 85 82 |
| 4 | normal | 97 93 88 78 67 54 41 30 20 12 7 4 | 99 99 98 97 94 92 88 84 77 72 65 57 | 100 100 99 99 98 98 97 95 94 92 89 87 |
| 0 | keeps Fatal Push up | 34 0 0 0 0 0 0 0 0 0 0 0 | 55 22 17 7 0 0 0 0 0 0 0 0 | 80 65 54 38 25 14 6 2 1 0 0 0 |
| 1 | keeps Fatal Push up | 50 15 12 5 2 1 0 0 0 0 0 0 | 76 56 45 30 20 13 8 5 3 2 1 1 | 91 82 76 68 58 49 40 31 25 19 14 11 |
| 2 | keeps Fatal Push up | 74 56 44 30 20 13 8 4 2 1 1 0 | 92 84 77 69 61 52 44 37 29 23 18 14 | 97 94 92 88 84 79 74 68 64 58 52 47 |
| 3 | keeps Fatal Push up | 90 82 71 60 47 36 25 17 10 6 3 2 | 98 95 92 89 84 79 73 66 60 52 45 38 | 99 98 97 96 94 93 90 87 85 81 77 73 |
| 4 | keeps Fatal Push up | 95 90 83 74 62 50 38 27 18 11 6 3 | 99 98 97 95 92 89 85 80 73 67 60 53 | 100 99 99 99 98 97 96 94 92 90 86 84 |
| 0 | post-board | 34 0 0 0 0 0 0 0 0 0 0 0 | 58 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 4 1 0 0 0 |
| 1 | post-board | 53 21 17 7 3 2 1 1 0 0 0 0 | 87 72 59 42 29 19 12 8 5 4 3 2 | 97 95 91 85 76 67 56 45 37 29 22 17 |
| 2 | post-board | 84 73 59 41 30 18 11 6 4 2 1 1 | 98 95 92 87 80 71 62 53 43 35 28 22 | 99 98 98 97 94 92 89 85 81 76 70 65 |
| 3 | post-board | 95 90 81 71 58 44 32 21 13 8 4 2 | 99 98 97 95 92 88 83 77 71 63 55 48 | 100 99 99 99 97 97 95 93 91 89 85 82 |
| 4 | post-board | 97 93 87 78 67 54 41 29 19 12 7 4 | 99 99 98 97 94 92 88 83 77 72 64 57 | 100 100 100 99 98 98 97 95 94 92 89 87 |
| 0 | their best creature is gone | 34 0 0 0 0 0 0 0 0 0 0 0 | 59 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 3 1 0 0 0 |
| 1 | their best creature is gone | 47 7 5 4 1 1 0 0 0 0 0 0 | 82 59 45 24 11 6 3 2 2 1 1 1 | 96 92 87 77 64 53 39 26 18 11 7 4 |
| 2 | their best creature is gone | 68 48 33 22 13 7 4 2 1 1 0 0 | 92 82 75 62 50 41 31 24 17 13 9 7 | 97 95 92 88 82 76 69 60 53 46 38 33 |
| 3 | their best creature is gone | 85 75 61 47 35 23 14 8 5 2 1 0 | 96 93 88 82 75 68 59 51 42 35 28 22 | 99 97 96 94 90 88 84 78 74 69 62 57 |
| 4 | their best creature is gone | 90 82 71 57 44 31 21 13 7 4 2 1 | 97 96 92 88 82 76 68 60 52 44 36 29 | 99 98 97 96 93 91 88 83 80 76 69 65 |
| 0 | their best two are gone | 34 0 0 0 0 0 0 0 0 0 0 0 | 59 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 3 1 0 0 0 |
| 1 | their best two are gone | 46 5 4 3 0 0 0 0 0 0 0 0 | 81 58 43 22 9 5 2 1 1 0 0 0 | 96 91 86 76 63 51 38 24 17 9 5 3 |
| 2 | their best two are gone | 58 33 19 12 6 3 1 1 0 0 0 0 | 87 71 63 46 32 23 14 10 6 4 3 2 | 95 91 87 80 72 64 54 43 35 27 20 16 |
| 3 | their best two are gone | 73 58 40 29 19 10 5 3 1 0 0 0 | 90 83 76 64 54 45 34 27 20 14 10 7 | 97 93 91 86 78 73 66 58 51 44 37 32 |
| 4 | their best two are gone | 80 67 50 37 26 15 9 5 2 1 0 0 | 93 89 82 72 63 54 43 35 27 20 15 11 | 98 95 93 90 83 79 73 65 59 52 45 39 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 34 0 0 0 0 0 0 0 0 0 0 0 | 58 28 21 9 0 0 0 0 0 0 0 0 | 90 78 68 50 33 20 8 3 1 0 0 0 |
| 1 | 51 15 12 6 2 1 1 0 0 0 0 0 | 83 64 52 34 22 14 9 6 4 3 2 1 | 95 91 86 78 68 58 47 36 29 22 16 12 |
| 2 | 76 61 47 32 23 14 8 5 3 1 1 0 | 94 88 83 74 66 57 48 40 32 25 20 15 | 98 96 94 92 88 84 79 73 68 62 56 51 |
| 3 | 90 83 72 60 48 35 25 16 10 6 3 2 | 97 95 93 89 84 79 72 66 59 51 44 37 | 99 98 97 96 94 92 90 86 83 80 75 71 |
| 4 | 94 88 81 70 58 46 34 24 15 9 5 3 | 98 97 95 93 89 85 80 74 67 61 54 47 | 100 99 99 98 96 95 93 90 88 86 81 78 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 5.4, 4.2, 3.0, 2.7 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.86, 0.78, 0.78, 0.82 | 0.86, 0.74, 0.67, 0.67 | 0.9, 0.74, 0.61, 0.64 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Amped Raptor | 2, x1 | 4, x0.9 | 6, x0.9 |
| Deathrite Shaman | 2, x0.74 | 2.5, x1.35 | 4.5, x1 |
| Orcish Bowmasters | 2, x1.35 | 4, x1.22 | 6, x1.11 |
| Ragavan, Nimble Pilferer | 2, x0.82 | 4.5, x0.67 | 6, x0.82 |
| Wrenn and Six | 1, x1 | 2, x0.9 | 2.5, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.41 | 1.65 | 1.69 |
| keeps Fatal Push up | 0.98, 1.0, 1.0, 1.0 | 0.85, 0.89, 0.92, 0.98 | 0.8, 0.84, 0.9, 0.96 |
| post-board | 1.0, 1.0, 1.0, 1.0 | 1.0, 1.0, 1.0, 1.0 | 1.0, 1.0, 1.0, 0.98 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 2.1, 0.3 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Surgical Extraction | 10, 12, 13, 14, 15 | 12, 14, 15, 16, 16 | 14, 15, 17, 17, 18 | 15, 17, 18, 19, 20 |
| Kill | 0, 61, 71, 75, 77 | 43, 48, 51, 53, 53 | 46, 49, 53, 56, 57 | 49, 53, 57, 59, 60 |
| Orcish Bowmasters | 0, 0, 33, 11, 1 | 0, 23, 12, 2, 0 | 22, 8, 3, 0, 0 | 7, 3, 1, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 39, 36, 32, 36 | 48, 44, 41, 37, 40 | 52, 49, 46, 42, 45 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 30, 7, 8, 8 | 48, 35, 14, 15, 16 | 52, 39, 20, 22, 23 |
| Ragavan | 0, 0, 0, 0, 0 | 10, 26, 21, 11, 9 | 37, 36, 28, 19, 17 | 45, 43, 35, 26, 25 |
| Discard | 0, 0, 0, 0, 0 | 52, 37, 31, 20, 17 | 68, 50, 43, 34, 31 | 76, 60, 53, 44, 43 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 11, 13, 8, 4, 2 | 15, 15, 10, 6, 5 | 18, 18, 12, 8, 7 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Surgical Extraction | 27, 32, 35, 38, 39 | 31, 36, 39, 41, 42 | 36, 40, 43, 45, 46 | 40, 44, 46, 48, 50 |
| Kill | 0, 51, 60, 64, 66 | 28, 31, 31, 32, 32 | 27, 29, 32, 33, 34 | 29, 32, 34, 36, 37 |
| Orcish Bowmasters | 0, 0, 33, 11, 1 | 0, 22, 12, 2, 0 | 22, 8, 3, 0, 0 | 7, 3, 1, 0, 0 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 39, 37, 32, 36 | 48, 44, 42, 37, 40 | 52, 48, 46, 41, 44 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 30, 7, 8, 8 | 48, 35, 14, 15, 15 | 52, 39, 20, 22, 22 |
| Ragavan | 0, 0, 0, 0, 0 | 11, 25, 21, 11, 9 | 37, 36, 28, 19, 17 | 45, 43, 34, 26, 25 |
| Discard | 0, 0, 0, 0, 0 | 52, 37, 31, 20, 17 | 68, 51, 43, 34, 31 | 76, 61, 53, 45, 43 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 11, 13, 8, 4, 2 | 15, 15, 10, 6, 5 | 18, 18, 13, 8, 7 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 2 Fatal Push for 2 Surgical Extraction. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Amped Raptor's free spell isn't counted when they go all in, so those turns are a little low.
- Lurrus isn't cast.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Jund Midrange": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Jund Midrange" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | 34 0 0 0 0 0 0 0 0 0 0 0 | 59 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 3 1 0 0 0 |
| 1 | second | taps out | no | 52 16 14 4 1 0 0 0 0 0 0 0 | 88 72 59 40 26 16 8 4 2 1 0 0 | 98 96 93 87 79 69 58 46 37 27 20 15 |
| 2 | second | taps out | no | 83 70 55 36 25 14 7 3 1 1 0 0 | 98 95 91 86 78 68 59 49 38 30 22 16 | 99 98 98 96 94 92 89 85 80 75 69 63 |
| 3 | second | taps out | no | 95 91 82 71 58 44 31 21 13 7 4 2 | 99 98 97 95 92 89 84 78 72 64 56 48 | 100 99 99 99 98 97 96 94 92 90 86 83 |
| 4 | second | taps out | no | 98 95 92 85 76 64 52 40 28 19 12 7 | 100 99 98 98 96 95 92 89 84 80 74 68 | 100 100 100 99 99 98 98 97 96 95 93 91 |
| 0 | first | taps out | no | 34 0 0 0 0 0 0 0 0 0 0 0 | 59 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 4 1 0 0 0 |
| 1 | first | taps out | no | 47 14 11 3 1 0 0 0 0 0 0 0 | 85 66 53 34 22 12 6 3 1 0 0 0 | 97 93 89 81 71 61 50 38 30 22 16 11 |
| 2 | first | taps out | no | 78 63 47 29 19 9 4 2 1 0 0 0 | 96 92 86 79 71 60 50 40 30 23 16 11 | 99 97 96 94 90 88 83 77 72 66 59 53 |
| 3 | first | taps out | no | 92 85 74 61 48 33 22 13 7 4 2 1 | 98 97 94 92 88 83 76 70 62 53 45 37 | 99 99 98 98 95 94 93 89 87 84 79 76 |
| 4 | first | taps out | no | 97 93 87 78 67 54 41 29 19 12 7 4 | 99 99 97 96 94 91 88 83 77 71 64 57 | 100 99 99 99 98 97 96 94 93 92 88 86 |
| 0 | second | keeps Fatal Push up | no | 34 0 0 0 0 0 0 0 0 0 0 0 | 54 22 17 7 0 0 0 0 0 0 0 0 | 81 65 54 38 25 14 6 2 1 0 0 0 |
| 1 | second | keeps Fatal Push up | no | 50 12 10 4 1 0 0 0 0 0 0 0 | 77 58 45 29 18 11 6 3 1 0 0 0 | 93 85 80 71 60 51 41 32 25 18 13 9 |
| 2 | second | keeps Fatal Push up | no | 73 54 41 26 17 10 5 2 1 0 0 0 | 92 83 77 68 59 49 41 33 26 20 14 10 | 97 94 92 88 83 79 73 68 62 56 51 45 |
| 3 | second | keeps Fatal Push up | no | 89 79 69 57 45 33 23 15 9 5 3 1 | 97 93 91 87 82 76 71 64 57 50 43 36 | 99 97 96 95 93 91 88 85 82 79 74 71 |
| 4 | second | keeps Fatal Push up | no | 95 89 83 75 65 54 43 32 23 15 9 5 | 98 97 95 93 91 88 84 80 75 69 63 57 | 99 99 98 97 96 95 94 92 91 89 86 84 |
| 0 | first | keeps Fatal Push up | no | 34 0 0 0 0 0 0 0 0 0 0 0 | 54 22 17 7 0 0 0 0 0 0 0 0 | 80 64 54 38 25 14 6 2 1 0 0 0 |
| 1 | first | keeps Fatal Push up | no | 45 11 9 3 0 0 0 0 0 0 0 0 | 74 53 41 26 16 9 5 2 1 0 0 0 | 90 81 75 66 55 46 36 28 22 16 11 8 |
| 2 | first | keeps Fatal Push up | no | 69 49 37 22 14 7 3 1 0 0 0 0 | 89 79 72 63 54 44 36 28 21 16 11 8 | 95 91 88 84 78 73 68 61 56 50 44 39 |
| 3 | first | keeps Fatal Push up | no | 85 74 62 50 37 27 18 11 6 3 1 1 | 95 90 86 81 76 70 63 56 49 42 35 29 | 97 95 94 92 89 86 83 79 76 72 67 64 |
| 4 | first | keeps Fatal Push up | no | 92 85 77 68 57 45 34 24 16 10 6 3 | 97 95 92 90 86 82 78 73 67 61 54 48 | 99 97 97 96 94 92 90 88 86 84 80 77 |
| 0 | second | taps out | yes | 34 0 0 0 0 0 0 0 0 0 0 0 | 59 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 4 1 0 0 0 |
| 1 | second | taps out | yes | 52 16 13 4 1 0 0 0 0 0 0 0 | 88 73 59 39 26 16 8 4 2 1 0 0 | 98 96 93 87 79 69 58 46 37 27 20 15 |
| 2 | second | taps out | yes | 83 70 55 36 25 14 7 3 1 0 0 0 | 98 94 91 85 78 69 59 48 38 30 22 16 | 99 98 98 96 94 92 89 85 80 75 69 63 |
| 3 | second | taps out | yes | 95 91 82 71 58 44 32 21 13 7 4 2 | 99 98 97 95 92 89 84 79 72 65 57 49 | 100 99 99 99 98 97 96 94 92 90 86 84 |
| 4 | second | taps out | yes | 98 95 91 84 76 64 52 40 28 19 12 7 | 100 99 99 98 96 95 92 89 84 80 74 67 | 100 100 100 99 99 98 98 97 96 95 92 91 |
| 0 | first | taps out | yes | 34 0 0 0 0 0 0 0 0 0 0 0 | 58 30 23 9 0 0 0 0 0 0 0 0 | 93 82 73 54 36 21 9 3 1 0 0 0 |
| 1 | first | taps out | yes | 47 14 11 3 1 0 0 0 0 0 0 0 | 84 66 53 34 22 12 6 3 1 0 0 0 | 97 93 89 82 71 61 50 38 30 22 15 11 |
| 2 | first | taps out | yes | 78 63 47 29 19 9 4 2 1 0 0 0 | 96 92 87 79 70 59 50 40 30 22 16 11 | 99 97 96 94 90 88 83 77 72 66 59 53 |
| 3 | first | taps out | yes | 92 86 74 61 47 33 22 13 7 4 2 1 | 98 97 94 92 88 83 76 70 62 54 45 37 | 99 99 98 98 96 95 93 89 87 84 79 76 |
| 4 | first | taps out | yes | 96 92 87 77 67 54 41 29 19 12 7 4 | 99 99 97 96 94 91 87 83 77 71 64 57 | 100 99 99 99 98 97 96 94 93 92 88 86 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | 30 1 1 1 0 0 0 0 0 0 0 0 | 66 41 29 11 4 1 0 0 0 0 0 0 | 90 82 74 60 48 35 24 14 8 4 2 1 |
| nothing | 2 | 34 10 5 2 0 0 0 0 0 0 0 0 | 78 58 47 25 14 7 2 1 0 0 0 0 | 94 89 83 74 66 54 43 32 23 16 10 6 |
| nothing | 3 | 38 16 8 3 1 0 0 0 0 0 0 0 | 83 69 58 38 25 16 7 3 1 0 0 0 | 95 92 87 80 74 65 56 45 37 28 20 15 |
| nothing | 4 | 43 20 12 6 1 1 0 0 0 0 0 0 | 85 74 64 47 34 24 13 7 3 1 0 0 | 96 94 89 84 79 71 63 53 45 37 30 23 |
| Deathrite Shaman | 1 | 46 29 19 3 1 0 0 0 0 0 0 0 | 98 90 78 60 38 21 9 4 1 0 0 0 | 100 99 98 95 90 83 75 63 50 39 27 18 |
| Amped Raptor | 1 | 60 44 31 1 1 1 0 0 0 0 0 0 | 100 100 89 85 66 40 29 11 3 2 0 0 | 100 100 100 100 95 93 89 81 72 58 45 33 |
| Ragavan, Nimble Pilferer | 1 | 55 33 32 6 2 2 0 0 0 0 0 0 | 100 100 90 84 70 44 34 19 9 5 2 1 | 100 100 100 100 96 94 90 83 75 65 54 44 |
| Orcish Bowmasters | 1 | 63 56 34 6 1 1 0 0 0 0 0 0 | 100 100 90 88 69 55 38 22 10 5 2 1 | 100 100 100 100 96 95 91 84 76 67 55 44 |
| Wrenn and Six | 1 | 42 20 1 1 0 0 0 0 0 0 0 0 | 89 82 61 40 24 10 4 1 0 0 0 0 | 99 94 93 89 81 71 60 48 34 24 15 9 |
| Deathrite Shaman | 2 | 58 41 29 7 3 1 0 0 0 0 0 0 | 99 95 88 76 58 40 24 12 6 2 1 0 | 100 100 99 98 95 92 87 79 69 59 48 37 |
| Amped Raptor | 2 | 69 50 33 10 5 2 0 0 0 0 0 0 | 100 100 94 90 76 57 45 24 13 7 2 1 | 100 100 100 100 97 96 93 89 82 72 63 52 |
| Ragavan, Nimble Pilferer | 2 | 61 37 35 12 4 4 0 0 0 0 0 0 | 100 100 92 87 77 56 47 30 17 11 5 2 | 100 100 100 100 97 95 91 86 80 71 64 55 |
| Orcish Bowmasters | 2 | 73 68 40 14 9 3 0 0 0 0 0 0 | 100 100 95 93 80 70 53 39 23 13 7 2 | 100 100 100 100 98 97 95 91 84 78 70 61 |
| Wrenn and Six | 2 | 49 32 12 5 2 0 0 0 0 0 0 0 | 93 90 77 60 48 27 15 7 2 1 0 0 | 100 96 95 92 87 80 73 65 54 44 34 25 |
| Deathrite Shaman | 3 | 66 50 33 11 5 2 0 0 0 0 0 0 | 100 98 92 83 70 56 39 24 14 7 3 1 | 100 100 100 99 97 95 91 86 78 70 62 52 |
| Amped Raptor | 3 | 73 55 39 17 8 3 1 0 0 0 0 0 | 100 100 96 93 82 67 57 37 24 15 6 3 | 100 100 100 100 98 98 95 92 85 78 72 62 |
| Ragavan, Nimble Pilferer | 3 | 62 39 36 15 5 4 1 0 0 0 0 0 | 100 100 94 89 80 63 53 37 24 16 8 4 | 100 100 100 100 97 96 93 88 83 75 68 59 |
| Orcish Bowmasters | 3 | 75 70 45 23 16 6 1 0 0 0 0 0 | 100 100 96 94 84 75 61 49 35 23 15 8 | 100 100 100 100 98 98 96 93 88 83 77 69 |
| Wrenn and Six | 3 | 56 39 17 8 3 1 0 0 0 0 0 0 | 93 92 81 68 58 38 26 15 7 3 1 0 | 100 97 96 94 89 82 76 71 62 53 44 36 |
| Deathrite Shaman | 4 | 71 54 35 16 9 4 1 0 0 0 0 0 | 100 99 94 88 77 63 49 35 22 13 7 3 | 100 100 100 100 98 97 94 90 84 77 70 61 |
| Amped Raptor | 4 | 74 57 41 19 11 5 2 1 0 0 0 0 | 100 100 97 93 85 72 61 44 31 20 10 6 | 100 100 100 100 99 98 96 93 88 82 75 67 |
| Ragavan, Nimble Pilferer | 4 | 64 41 37 16 6 5 1 0 0 0 0 0 | 100 100 95 89 82 67 57 43 30 21 11 7 | 100 100 100 100 97 96 93 89 84 77 71 63 |
| Orcish Bowmasters | 4 | 77 72 49 28 20 8 3 1 0 0 0 0 | 100 100 97 94 86 79 67 55 42 31 21 13 | 100 100 100 100 99 98 96 94 90 86 80 74 |
| Wrenn and Six | 4 | 59 44 21 12 5 1 1 0 0 0 0 0 | 95 94 83 71 63 45 34 22 12 7 3 1 | 100 97 97 95 91 85 80 75 65 57 49 42 |
| Deathrite Shaman + Deathrite Shaman | 1 | 96 59 33 20 3 1 0 0 0 0 0 0 | 100 100 98 93 82 67 46 26 13 5 2 1 | 100 100 100 100 100 98 96 93 87 80 70 59 |
| Deathrite Shaman + Amped Raptor | 1 | 100 96 47 30 20 3 1 0 0 0 0 0 | 100 100 100 100 98 89 77 59 38 21 9 4 | 100 100 100 100 100 100 100 99 98 95 90 82 |
| Deathrite Shaman + Ragavan, Nimble Pilferer | 1 | 100 98 47 34 28 5 3 2 0 0 0 0 | 100 100 100 100 99 94 83 69 51 34 20 11 | 100 100 100 100 100 100 100 100 99 97 93 88 |
| Deathrite Shaman + Orcish Bowmasters | 1 | 100 97 66 36 23 6 1 0 0 0 0 0 | 100 100 100 100 98 93 82 68 50 33 20 10 | 100 100 100 100 100 100 100 100 98 96 92 87 |
| Deathrite Shaman + Wrenn and Six | 1 | 83 40 27 15 2 1 0 0 0 0 0 0 | 100 99 96 88 74 57 36 20 9 4 1 0 | 100 100 100 100 99 97 93 88 81 72 62 51 |
| Amped Raptor + Amped Raptor | 1 | 100 100 60 44 31 1 1 1 0 0 0 0 | 100 100 100 100 100 100 89 84 65 38 28 11 | 100 100 100 100 100 100 100 100 100 100 96 93 |
| Amped Raptor + Ragavan, Nimble Pilferer | 1 | 100 100 56 34 34 7 3 3 0 0 0 0 | 100 100 100 100 100 100 90 84 70 45 35 19 | 100 100 100 100 100 100 100 100 100 100 96 94 |
| Amped Raptor + Orcish Bowmasters | 1 | 100 100 65 57 35 6 1 1 0 0 0 0 | 100 100 100 100 100 100 91 89 69 55 38 23 | 100 100 100 100 100 100 100 100 100 100 96 95 |
| Amped Raptor + Wrenn and Six | 1 | 91 59 41 20 1 1 1 0 0 0 0 0 | 100 100 100 99 88 82 62 39 23 9 4 1 | 100 100 100 100 100 100 99 94 93 88 80 70 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 1 | 100 100 61 54 38 12 7 4 1 0 0 0 | 100 100 100 100 100 100 91 88 73 61 44 30 | 100 100 100 100 100 100 100 100 100 100 97 95 |
| Ragavan, Nimble Pilferer + Wrenn and Six | 1 | 90 51 35 25 5 3 1 0 0 0 0 0 | 100 100 100 98 87 81 64 43 32 17 8 4 | 100 100 100 100 100 100 98 93 92 88 79 71 |
| Orcish Bowmasters + Orcish Bowmasters | 1 | 100 100 67 56 38 11 2 1 0 0 0 0 | 100 100 100 100 100 100 91 89 70 57 41 25 | 100 100 100 100 100 100 100 100 100 100 96 95 |
| Orcish Bowmasters + Wrenn and Six | 1 | 92 67 53 25 5 1 1 0 0 0 0 0 | 100 100 100 99 91 86 68 54 35 20 10 5 | 100 100 100 100 100 100 99 95 95 90 83 75 |
| Deathrite Shaman + Deathrite Shaman | 2 | 99 76 41 29 13 3 1 0 0 0 0 0 | 100 100 100 97 92 82 67 49 32 18 9 4 | 100 100 100 100 100 100 99 98 95 91 86 79 |
| Deathrite Shaman + Amped Raptor | 2 | 100 99 58 42 30 6 2 1 0 0 0 0 | 100 100 100 100 99 95 87 74 56 39 23 12 | 100 100 100 100 100 100 100 100 99 98 95 92 |
| Deathrite Shaman + Ragavan, Nimble Pilferer | 2 | 100 99 52 36 32 8 3 2 0 0 0 0 | 100 100 100 100 100 97 88 77 63 46 32 20 | 100 100 100 100 100 100 100 100 100 99 95 92 |
| Deathrite Shaman + Orcish Bowmasters | 2 | 100 99 73 53 34 15 4 2 0 0 0 0 | 100 100 100 100 99 96 89 80 66 51 36 23 | 100 100 100 100 100 100 100 100 99 98 96 93 |
| Deathrite Shaman + Wrenn and Six | 2 | 97 58 42 28 6 2 1 0 0 0 0 0 | 100 100 99 94 86 74 58 41 26 13 6 3 | 100 100 100 100 100 99 96 93 89 83 75 66 |
| Amped Raptor + Amped Raptor | 2 | 100 100 70 51 33 10 5 2 0 0 0 0 | 100 100 100 100 100 100 93 89 75 55 44 22 | 100 100 100 100 100 100 100 100 100 100 97 96 |
| Amped Raptor + Ragavan, Nimble Pilferer | 2 | 100 100 60 36 34 12 4 4 0 0 0 0 | 100 100 100 100 100 100 92 86 75 54 44 28 | 100 100 100 100 100 100 100 100 100 100 96 94 |
| Amped Raptor + Orcish Bowmasters | 2 | 100 100 72 67 39 14 10 3 0 0 0 0 | 100 100 100 100 100 100 94 91 78 68 50 36 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Amped Raptor + Wrenn and Six | 2 | 99 69 48 32 11 5 2 0 0 0 0 0 | 100 100 100 100 92 90 75 57 46 26 14 7 | 100 100 100 100 100 100 100 96 95 92 85 78 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 2 | 100 100 63 56 40 15 10 4 1 0 0 0 | 100 100 100 100 100 100 93 89 78 65 50 38 | 100 100 100 100 100 100 100 100 100 100 97 96 |
| Ragavan, Nimble Pilferer + Wrenn and Six | 2 | 98 60 37 33 11 3 3 0 0 0 0 0 | 100 100 100 100 90 87 75 55 46 29 17 10 | 100 100 100 100 100 100 99 94 93 91 82 75 |
| Orcish Bowmasters + Orcish Bowmasters | 2 | 100 100 75 66 45 18 10 5 1 0 0 0 | 100 100 100 100 100 100 95 93 80 71 54 40 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Orcish Bowmasters + Wrenn and Six | 2 | 99 74 66 38 15 10 3 0 0 0 0 0 | 100 100 100 100 93 92 77 69 52 39 24 14 | 100 100 100 100 100 100 100 96 96 93 87 80 |
| Deathrite Shaman + Deathrite Shaman | 3 | 100 89 53 37 24 5 3 1 0 0 0 0 | 100 100 100 99 96 89 78 65 48 33 20 12 | 100 100 100 100 100 100 100 99 98 95 92 87 |
| Deathrite Shaman + Amped Raptor | 3 | 100 100 68 51 34 12 5 3 0 0 0 0 | 100 100 100 100 100 97 91 82 68 52 36 22 | 100 100 100 100 100 100 100 100 100 99 97 94 |
| Deathrite Shaman + Ragavan, Nimble Pilferer | 3 | 100 100 60 39 36 12 5 4 1 0 0 0 | 100 100 100 100 100 98 91 83 71 55 42 28 | 100 100 100 100 100 100 100 100 100 100 96 94 |
| Deathrite Shaman + Orcish Bowmasters | 3 | 100 100 76 63 41 19 9 4 1 0 0 0 | 100 100 100 100 100 98 93 86 75 62 49 34 | 100 100 100 100 100 100 100 100 100 99 98 96 |
| Deathrite Shaman + Wrenn and Six | 3 | 100 68 51 33 12 6 3 0 0 0 0 0 | 100 100 99 96 89 81 68 53 39 25 14 7 | 100 100 100 100 100 99 98 95 93 88 81 74 |
| Amped Raptor + Amped Raptor | 3 | 100 100 73 55 39 17 9 3 0 0 0 0 | 100 100 100 100 100 100 95 91 81 65 54 34 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Amped Raptor + Ragavan, Nimble Pilferer | 3 | 100 100 62 39 36 15 5 4 1 0 0 0 | 100 100 100 100 100 100 93 87 78 60 51 35 | 100 100 100 100 100 100 100 100 100 100 97 96 |
| Amped Raptor + Orcish Bowmasters | 3 | 100 100 75 70 45 23 16 5 1 0 0 0 | 100 100 100 100 100 100 96 93 83 73 59 47 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Amped Raptor + Wrenn and Six | 3 | 100 74 56 39 17 9 3 0 0 0 0 0 | 100 100 100 100 94 92 79 65 56 36 24 14 | 100 100 100 100 100 100 100 97 96 94 89 82 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 3 | 100 100 65 58 42 19 14 6 2 1 0 0 | 100 100 100 100 100 100 95 90 81 70 57 45 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Ragavan, Nimble Pilferer + Wrenn and Six | 3 | 100 63 40 37 16 5 5 1 0 0 0 0 | 100 100 100 100 90 88 77 59 53 36 23 16 | 100 100 100 100 100 100 100 94 93 91 84 77 |
| Orcish Bowmasters + Orcish Bowmasters | 3 | 100 100 76 67 48 24 15 7 2 0 0 0 | 100 100 100 100 100 100 96 94 83 75 62 49 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Orcish Bowmasters + Wrenn and Six | 3 | 100 76 71 46 23 16 6 1 1 0 0 0 | 100 100 100 100 94 94 81 75 60 48 34 23 | 100 100 100 100 100 100 100 97 97 94 90 84 |
| Deathrite Shaman + Deathrite Shaman | 4 | 100 96 64 46 32 11 4 2 0 0 0 0 | 100 100 100 99 98 94 87 76 62 46 32 20 | 100 100 100 100 100 100 100 100 99 98 95 93 |
| Deathrite Shaman + Amped Raptor | 4 | 100 100 73 55 36 17 9 4 1 0 0 0 | 100 100 100 100 100 99 94 87 75 61 46 32 | 100 100 100 100 100 100 100 100 100 100 98 96 |
| Deathrite Shaman + Ragavan, Nimble Pilferer | 4 | 100 100 62 40 37 14 5 5 1 0 0 0 | 100 100 100 100 100 99 92 86 76 60 48 35 | 100 100 100 100 100 100 100 100 100 100 97 95 |
| Deathrite Shaman + Orcish Bowmasters | 4 | 100 100 77 69 47 24 15 7 2 1 0 0 | 100 100 100 100 100 99 95 90 80 69 56 43 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Deathrite Shaman + Wrenn and Six | 4 | 100 73 55 37 18 10 4 1 0 0 0 0 | 100 100 99 98 92 86 75 61 48 34 23 13 | 100 100 100 100 100 100 99 96 95 92 85 79 |
| Amped Raptor + Amped Raptor | 4 | 100 100 75 58 43 20 12 5 2 1 0 0 | 100 100 100 100 100 100 96 92 84 69 59 41 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Amped Raptor + Ragavan, Nimble Pilferer | 4 | 100 100 65 42 38 16 6 5 1 0 0 0 | 100 100 100 100 100 100 94 88 81 65 55 40 | 100 100 100 100 100 100 100 100 100 100 97 96 |
| Amped Raptor + Orcish Bowmasters | 4 | 100 100 77 72 48 27 19 7 3 1 0 0 | 100 100 100 100 100 100 96 94 85 77 64 51 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Amped Raptor + Wrenn and Six | 4 | 100 74 58 43 20 12 6 1 1 0 0 0 | 100 100 100 100 93 92 81 69 61 42 31 20 | 100 100 100 100 100 100 100 96 96 94 89 83 |
| Ragavan, Nimble Pilferer + Orcish Bowmasters | 4 | 100 100 67 61 45 21 15 8 3 1 0 0 | 100 100 100 100 100 100 95 91 84 73 61 49 | 100 100 100 100 100 100 100 100 100 100 98 97 |
| Ragavan, Nimble Pilferer + Wrenn and Six | 4 | 100 64 42 38 16 6 5 1 0 0 0 0 | 100 100 100 100 91 89 79 63 56 38 27 19 | 100 100 100 100 100 100 100 95 94 92 86 79 |
| Orcish Bowmasters + Orcish Bowmasters | 4 | 100 100 77 69 50 28 19 9 3 1 0 0 | 100 100 100 100 100 100 97 94 86 78 66 54 | 100 100 100 100 100 100 100 100 100 100 99 98 |
| Orcish Bowmasters + Wrenn and Six | 4 | 100 77 72 48 28 20 8 3 1 0 0 0 | 100 100 100 100 95 95 83 78 64 54 40 29 | 100 100 100 100 100 100 100 97 97 95 91 85 |
