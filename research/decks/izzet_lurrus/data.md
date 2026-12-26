# Izzet Lurrus: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 4.9 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/izzet_lurrus/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Izzet Lurrus - Numby (https://moxfield.com/decks/iVlVg6xsOEKaolC2DrgN8Q), from Metaconfluence's tier list: 4 Dragon's Rage Channeler, 4 Hydroponics Architect, 2 Ragavan, Nimble Pilferer, 1 Illuminating Lash, 1 Molten Collapse, 4 Treasure Cruise, 4 Brainstorm, 4 Daze, 4 Lightning Bolt, 4 Pyrokinesis, 4 Cori-Steel Cutter, 4 Mishra's Bauble, 1 Blood Crypt, 1 Misty Rainforest, 4 Polluted Delta, 4 Scalding Tarn, 4 Steam Vents, 4 Strip Mine, 1 Thundering Falls, 1 Watery Grave.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 43 0 0 0 0 0 0 0 0 0 0 0 | 63 32 26 16 0 0 0 0 0 0 0 0 | 94 83 73 56 41 29 18 10 6 3 2 1 |
| 1 | normal | 62 45 24 13 6 4 2 1 1 0 0 0 | 93 82 75 60 49 39 28 21 14 10 7 5 | 98 95 93 89 84 78 71 64 58 51 44 39 |
| 2 | normal | 87 75 63 51 37 28 19 12 8 5 3 2 | 98 94 91 87 81 75 69 62 56 50 44 38 | 99 98 98 96 94 92 90 86 83 80 76 73 |
| 3 | normal | 95 88 82 74 65 56 48 40 33 27 22 17 | 99 98 96 94 92 88 84 80 76 72 68 64 | 100 99 99 99 98 97 96 94 93 91 88 86 |
| 4 | normal | 97 94 90 86 79 73 66 59 52 46 40 35 | 100 99 98 98 96 94 92 90 87 84 81 78 | 100 100 100 100 99 99 98 97 97 96 94 93 |
| 0 | keeps Lightning Bolt up | 42 0 0 0 0 0 0 0 0 0 0 0 | 62 17 10 6 0 0 0 0 0 0 0 0 | 94 75 64 48 30 17 10 6 3 2 1 0 |
| 1 | keeps Lightning Bolt up | 62 17 10 6 1 1 0 0 0 0 0 0 | 93 68 58 42 27 16 10 7 4 3 2 1 | 98 86 83 76 66 58 48 40 33 27 22 18 |
| 2 | keeps Lightning Bolt up | 87 67 52 38 20 11 6 3 2 1 1 1 | 97 90 85 77 68 58 48 38 32 25 21 17 | 99 95 94 92 87 84 79 73 68 63 57 52 |
| 3 | keeps Lightning Bolt up | 94 86 78 69 58 46 36 26 19 14 10 7 | 99 96 95 91 88 82 77 71 64 58 52 47 | 100 98 98 97 95 94 92 89 87 84 80 77 |
| 4 | keeps Lightning Bolt up | 97 93 88 82 74 66 58 49 42 36 29 24 | 100 99 98 96 94 92 88 84 80 76 71 66 | 100 100 99 99 98 98 97 95 94 92 90 88 |
| 0 | post-board | 41 0 0 0 0 0 0 0 0 0 0 0 | 57 25 21 12 0 0 0 0 0 0 0 0 | 90 79 67 50 34 23 14 8 5 2 1 1 |
| 1 | post-board | 57 39 22 12 6 4 2 1 1 0 0 0 | 89 77 69 55 44 33 24 18 11 8 6 4 | 97 93 91 86 80 74 67 60 53 47 41 35 |
| 2 | post-board | 84 71 60 47 34 25 17 10 7 5 3 2 | 96 93 90 85 79 73 66 60 53 47 41 36 | 99 98 97 96 93 91 88 85 82 78 74 71 |
| 3 | post-board | 93 87 80 72 63 55 47 38 32 26 21 17 | 98 97 96 93 90 87 83 79 75 71 67 62 | 100 99 99 98 97 96 95 93 91 90 87 85 |
| 4 | post-board | 96 92 88 83 77 70 63 55 49 43 37 32 | 99 99 98 97 95 93 91 88 85 82 79 75 | 100 100 99 99 99 98 98 96 96 95 93 92 |
| 0 | their best creature is gone | 43 0 0 0 0 0 0 0 0 0 0 0 | 63 32 26 16 0 0 0 0 0 0 0 0 | 94 83 73 56 41 29 18 10 6 3 2 1 |
| 1 | their best creature is gone | 58 12 9 8 2 1 1 0 0 0 0 0 | 77 54 45 34 17 14 8 4 4 3 2 2 | 93 84 79 70 59 52 43 35 29 23 18 15 |
| 2 | their best creature is gone | 78 58 47 36 22 14 10 5 3 2 2 1 | 93 84 80 73 64 58 51 44 39 33 27 23 | 98 94 93 90 85 82 78 72 68 64 60 56 |
| 3 | their best creature is gone | 90 79 72 64 53 43 36 27 20 16 12 9 | 97 93 91 88 82 78 74 68 64 60 55 50 | 99 98 97 96 93 92 90 86 84 81 78 76 |
| 4 | their best creature is gone | 95 88 83 78 70 62 56 46 39 33 27 22 | 99 97 95 94 90 88 85 81 78 74 70 66 | 100 99 98 98 97 96 95 93 92 90 88 86 |
| 0 | their best two are gone | 43 0 0 0 0 0 0 0 0 0 0 0 | 63 32 26 16 0 0 0 0 0 0 0 0 | 94 83 73 56 41 29 18 10 6 3 2 1 |
| 1 | their best two are gone | 57 8 7 6 1 0 0 0 0 0 0 0 | 76 51 42 32 13 10 6 2 2 1 1 1 | 92 83 77 68 56 48 40 31 25 20 15 12 |
| 2 | their best two are gone | 74 45 40 29 14 10 5 2 1 1 0 0 | 90 77 73 66 53 49 42 34 30 25 20 17 | 96 91 89 85 78 74 69 63 59 55 51 47 |
| 3 | their best two are gone | 87 69 63 55 40 33 26 16 11 9 5 4 | 95 88 86 81 73 69 64 57 53 49 44 40 | 98 95 94 92 88 86 83 79 76 72 69 66 |
| 4 | their best two are gone | 92 81 77 71 59 52 46 35 29 24 18 14 | 98 93 92 89 84 81 77 72 68 64 60 56 | 99 97 97 96 94 92 90 88 85 83 80 78 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 43 0 0 0 0 0 0 0 0 0 0 0 | 62 28 22 14 0 0 0 0 0 0 0 0 | 94 81 70 54 38 26 16 9 5 3 1 1 |
| 1 | 61 29 17 10 4 2 1 1 0 0 0 0 | 88 70 62 48 35 27 18 13 9 7 4 3 | 97 90 86 80 72 65 58 50 44 37 32 27 |
| 2 | 84 67 55 43 29 20 13 8 5 3 2 2 | 96 90 86 80 72 66 58 51 45 39 33 29 | 99 96 95 93 89 87 83 78 75 71 66 62 |
| 3 | 93 84 77 69 59 50 41 32 26 21 16 12 | 98 96 94 91 87 83 79 74 69 65 60 55 | 100 98 98 97 96 94 93 90 88 86 83 80 |
| 4 | 96 92 87 82 75 67 61 52 45 39 33 28 | 99 98 97 96 94 91 89 85 82 79 75 71 | 100 99 99 99 98 97 97 95 94 93 91 89 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 5.2, 4.7, 4.2, 4.5 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.0, 0.74, 0.7, 0.9 | 0.9, 0.67, 0.64, 0.86 | 0.9, 0.58, 0.61, 0.78 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Cori-Steel Cutter | 2.5, x1.82 | 3.5, x2.72 | 2.5, x3 |
| Dragon's Rage Channeler | 1.5, x1.22 | 2, x1.82 | 3, x1.65 |
| Hydroponics Architect | 1, x1 | 2, x1.11 | 3, x1.22 |
| Ragavan, Nimble Pilferer | 2, x1.22 | 4, x1.35 | 5, x2.46 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.51 | 1.78 | 1.87 |
| keeps Lightning Bolt up | 0.98, 0.98, 0.98, 0.98 | 0.8, 0.82, 0.85, 0.89 | 0.73, 0.77, 0.82, 0.87 |
| post-board | 1.04, 1.0, 0.94, 0.92 | 1.04, 0.98, 0.9, 0.89 | 1.0, 0.92, 0.87, 0.92 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 1.8, 0.8 and 0.1 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 41, 48, 53, 62 | 44, 52, 58, 65, 72 | 54, 62, 69, 76, 81 | 62, 71, 78, 83, 87 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 44, 20, 19, 25, 27 | 54, 35, 41, 49, 51 | 62, 51, 58, 64, 67 |
| Kill | 30, 60, 64, 69, 79 | 35, 34, 28, 33, 37 | 28, 28, 32, 35, 38 | 27, 31, 35, 39, 43 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 41, 37, 34, 39 | 50, 47, 44, 44, 48 | 55, 55, 54, 54, 57 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 33, 10, 13, 19 | 50, 39, 21, 28, 33 | 54, 47, 34, 40, 46 |
| Ragavan | 0, 0, 0, 0, 0 | 8, 7, 9, 9, 12 | 30, 16, 19, 22, 27 | 36, 25, 30, 35, 40 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Daze | 0, 41, 47, 51, 60 | 44, 52, 56, 62, 68 | 53, 60, 67, 72, 77 | 60, 69, 75, 79, 83 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 44, 21, 19, 25, 24 | 53, 35, 40, 47, 46 | 60, 50, 55, 60, 60 |
| Spell Pierce | 0, 12, 13, 14, 18 | 13, 17, 17, 20, 23 | 17, 21, 23, 26, 30 | 20, 25, 28, 32, 35 |
| Spell Pierce, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 13, 6, 5, 7, 7 | 17, 10, 12, 14, 15 | 20, 16, 19, 21, 22 |
| Flusterstorm | 0, 12, 13, 14, 18 | 13, 17, 17, 20, 24 | 17, 21, 23, 26, 30 | 20, 26, 28, 32, 36 |
| Flusterstorm, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 13, 6, 5, 7, 7 | 17, 11, 12, 15, 15 | 20, 16, 18, 21, 22 |
| Kill | 0, 43, 52, 60, 68 | 13, 12, 8, 7, 5 | 4, 5, 5, 3, 2 | 4, 4, 3, 2, 2 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 40, 34, 32, 40 | 49, 45, 42, 42, 48 | 54, 52, 51, 51, 55 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 32, 9, 13, 19 | 49, 38, 20, 27, 32 | 53, 46, 32, 38, 42 |
| Ragavan | 0, 0, 0, 0, 0 | 9, 8, 9, 10, 12 | 29, 16, 19, 22, 25 | 35, 25, 29, 33, 37 |
| Discard | 0, 0, 0, 0, 0 | 8, 14, 8, 8, 11 | 24, 23, 17, 20, 24 | 30, 30, 28, 31, 35 |
| Graveyard artifact | 0, 0, 0, 0, 0 | 24, 24, 17, 11, 12 | 30, 29, 24, 21, 22 | 34, 35, 32, 30, 32 |

They could have stopped Doomsday itself in 49% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- They play around you by keeping a mana up for Lightning Bolt 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Pyrokinesis, 1 Illuminating Lash, 1 Molten Collapse for 1 Flusterstorm, 1 Spell Pierce, 2 Thoughtseize, 2 Ghost Vacuum. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Lurrus isn't cast. It costs six mana in all, so it's rare this early.
- They only point Lightning Bolt and Illuminating Lash at you once Doomsday has resolved.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Izzet Lurrus": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Izzet Lurrus" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | 43 0 0 0 0 0 0 0 0 0 0 0 | 63 32 26 16 0 0 0 0 0 0 0 0 | 94 83 73 56 41 29 18 10 6 3 2 1 |
| 1 | second | taps out | no | 61 44 21 10 3 1 0 0 0 0 0 0 | 94 83 76 62 50 39 27 19 11 8 4 2 | 98 96 95 91 86 81 74 67 61 54 47 41 |
| 2 | second | taps out | no | 88 77 65 53 38 28 18 9 6 3 1 1 | 98 96 93 89 84 78 72 66 59 53 46 40 | 100 99 98 97 96 94 92 89 86 84 80 77 |
| 3 | second | taps out | no | 96 90 84 77 69 60 52 43 36 30 23 19 | 99 98 97 96 93 91 88 84 80 76 72 68 | 100 99 99 99 98 98 97 96 94 93 91 89 |
| 4 | second | taps out | no | 98 96 93 89 84 78 72 65 58 52 46 40 | 100 99 99 98 97 96 95 93 90 88 86 83 | 100 100 100 100 99 99 99 98 98 97 96 95 |
| 0 | first | taps out | no | 43 0 0 0 0 0 0 0 0 0 0 0 | 63 32 25 16 1 0 0 0 0 0 0 0 | 94 83 73 56 40 29 18 10 6 4 2 1 |
| 1 | first | taps out | no | 56 37 16 7 2 1 0 0 0 0 0 0 | 90 76 68 50 38 28 18 12 6 4 2 1 | 97 93 91 85 78 71 62 54 47 40 33 28 |
| 2 | first | taps out | no | 83 68 54 41 27 19 11 5 3 2 0 0 | 96 92 88 82 75 67 59 52 45 39 32 27 | 99 97 96 95 91 89 86 81 77 73 68 64 |
| 3 | first | taps out | no | 93 84 76 66 56 46 38 29 23 18 13 10 | 98 97 95 92 88 84 79 74 69 64 59 54 | 100 99 99 98 96 95 94 91 89 87 84 81 |
| 4 | first | taps out | no | 97 93 88 81 74 67 59 51 44 38 32 27 | 99 99 98 97 95 92 90 86 83 80 76 72 | 100 100 99 99 99 98 97 96 95 94 92 91 |
| 0 | second | keeps Lightning Bolt up | no | 42 0 0 0 0 0 0 0 0 0 0 0 | 62 17 10 6 0 0 0 0 0 0 0 0 | 94 75 64 48 29 17 10 6 3 2 1 0 |
| 1 | second | keeps Lightning Bolt up | no | 60 16 10 6 0 0 0 0 0 0 0 0 | 94 75 63 47 29 17 9 6 3 2 1 0 | 98 91 89 82 74 65 55 46 38 31 25 21 |
| 2 | second | keeps Lightning Bolt up | no | 88 68 54 39 19 10 4 2 1 0 0 0 | 98 91 87 79 71 61 51 40 34 26 21 17 | 99 95 94 93 88 85 81 76 71 66 60 55 |
| 3 | second | keeps Lightning Bolt up | no | 96 85 78 69 58 47 35 25 19 14 9 7 | 99 95 94 90 86 82 76 71 65 59 53 48 | 100 97 97 96 94 93 91 88 86 83 79 77 |
| 4 | second | keeps Lightning Bolt up | no | 98 93 88 83 76 69 60 52 44 38 31 26 | 100 97 97 95 93 90 87 84 80 76 72 68 | 100 98 98 98 96 96 95 93 93 91 89 87 |
| 0 | first | keeps Lightning Bolt up | no | 42 0 0 0 0 0 0 0 0 0 0 0 | 63 17 10 6 0 0 0 0 0 0 0 0 | 93 75 63 47 29 16 10 6 3 2 1 1 |
| 1 | first | keeps Lightning Bolt up | no | 56 14 7 4 0 0 0 0 0 0 0 0 | 90 66 54 37 22 12 7 4 2 1 1 0 | 97 87 83 74 64 55 44 35 29 23 18 14 |
| 2 | first | keeps Lightning Bolt up | no | 82 57 43 29 13 6 3 1 1 0 0 0 | 96 86 80 70 60 49 39 30 24 18 14 11 | 99 93 91 88 82 78 72 65 60 54 48 43 |
| 3 | first | keeps Lightning Bolt up | no | 92 77 67 56 44 33 24 16 11 8 5 4 | 98 92 90 84 79 72 65 58 51 45 39 34 | 100 96 95 94 90 88 85 81 78 74 69 65 |
| 4 | first | keeps Lightning Bolt up | no | 96 87 81 73 64 55 47 38 30 25 20 16 | 99 95 94 91 88 84 79 75 70 65 59 54 | 100 97 97 96 94 93 92 89 87 85 81 79 |
| 0 | second | taps out | yes | 41 0 0 0 0 0 0 0 0 0 0 0 | 57 25 21 12 0 0 0 0 0 0 0 0 | 90 79 67 50 34 23 14 8 5 2 1 1 |
| 1 | second | taps out | yes | 55 37 19 9 3 1 0 0 0 0 0 0 | 90 78 71 56 44 33 22 15 9 6 3 1 | 98 95 93 88 83 77 71 63 57 50 44 38 |
| 2 | second | taps out | yes | 85 72 61 47 32 23 15 7 5 2 1 1 | 97 94 91 87 81 75 69 62 55 49 42 37 | 99 98 98 97 94 93 90 87 84 81 77 74 |
| 3 | second | taps out | yes | 95 89 83 76 67 58 50 41 34 28 22 18 | 99 98 97 95 92 90 86 83 79 75 71 67 | 100 99 99 99 98 97 96 95 93 92 90 88 |
| 4 | second | taps out | yes | 98 95 92 88 82 76 70 63 56 50 44 38 | 100 99 99 98 97 95 94 92 89 87 84 81 | 100 100 100 99 99 99 99 98 97 96 95 94 |
| 0 | first | taps out | yes | 41 0 0 0 0 0 0 0 0 0 0 0 | 57 25 21 12 0 0 0 0 0 0 0 0 | 90 79 67 50 35 24 14 8 5 3 1 1 |
| 1 | first | taps out | yes | 50 31 14 7 2 1 0 0 0 0 0 0 | 85 70 61 44 33 23 14 9 5 3 1 1 | 96 90 87 81 73 66 58 50 43 36 30 25 |
| 2 | first | taps out | yes | 78 63 50 37 23 16 9 4 3 1 0 0 | 95 90 85 79 71 63 56 49 41 35 29 24 | 98 96 95 94 90 87 83 78 74 70 65 61 |
| 3 | first | taps out | yes | 91 82 73 64 53 43 35 27 21 16 12 9 | 98 96 94 90 86 81 77 72 67 62 57 52 | 99 98 98 97 96 94 92 90 87 85 82 79 |
| 4 | first | taps out | yes | 96 91 86 79 72 64 57 48 41 35 29 25 | 99 98 97 95 93 91 88 85 81 78 74 70 | 100 99 99 99 98 97 97 95 94 93 91 89 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | 40 2 2 2 0 0 0 0 0 0 0 0 | 63 39 30 19 7 5 3 1 1 0 0 0 | 88 77 67 56 44 35 27 20 15 12 9 7 |
| nothing | 2 | 43 12 12 6 0 0 0 0 0 0 0 0 | 75 59 49 38 25 19 13 8 5 4 2 1 | 93 87 81 74 65 56 49 42 36 31 26 21 |
| nothing | 3 | 52 24 21 12 1 1 1 0 0 0 0 0 | 83 70 62 53 41 32 24 17 13 10 6 5 | 95 92 87 82 75 69 63 57 51 45 39 35 |
| nothing | 4 | 61 33 27 17 4 3 2 0 0 0 0 0 | 87 76 68 60 49 40 33 25 20 15 11 9 | 96 93 90 86 80 74 69 63 57 52 47 42 |
| Dragon's Rage Channeler | 1 | 57 41 13 12 2 1 1 0 0 0 0 0 | 94 81 69 53 45 34 28 20 13 9 4 3 | 100 98 96 91 85 78 69 62 56 49 44 38 |
| Hydroponics Architect | 1 | 52 40 2 2 2 0 0 0 0 0 0 0 | 93 80 66 42 34 22 9 7 4 1 1 0 | 100 98 96 91 83 74 62 51 43 34 26 20 |
| Cori-Steel Cutter | 1 | 66 48 41 24 15 14 9 4 3 2 1 0 | 90 82 80 76 69 61 55 48 41 35 29 24 | 98 95 92 89 86 84 82 80 77 73 69 64 |
| Ragavan, Nimble Pilferer | 1 | 55 54 46 10 10 7 0 0 0 0 0 0 | 100 100 94 81 72 56 43 35 22 16 12 7 | 100 100 100 100 98 96 92 84 77 68 59 52 |
| Dragon's Rage Channeler | 2 | 72 49 30 26 8 5 3 0 0 0 0 0 | 97 89 81 73 65 57 49 40 32 25 18 13 | 100 99 98 95 92 88 84 79 74 69 64 60 |
| Hydroponics Architect | 2 | 63 45 11 11 5 0 0 0 0 0 0 0 | 96 87 78 63 52 41 27 21 14 9 6 4 | 100 99 98 95 90 84 77 69 61 54 47 41 |
| Cori-Steel Cutter | 2 | 80 70 54 41 30 22 15 10 7 4 3 2 | 96 93 90 88 85 80 75 69 63 56 48 42 | 98 97 96 96 94 93 92 90 89 87 84 81 |
| Ragavan, Nimble Pilferer | 2 | 62 58 50 15 15 11 1 1 1 0 0 0 | 100 100 95 85 78 64 52 45 33 24 20 13 | 100 100 100 100 98 97 93 88 82 75 67 61 |
| Dragon's Rage Channeler | 3 | 79 59 43 37 16 11 8 1 0 0 0 0 | 98 94 88 83 77 71 64 56 48 42 34 27 | 100 99 99 97 96 93 90 86 83 80 76 72 |
| Hydroponics Architect | 3 | 71 55 25 22 11 1 1 1 0 0 0 0 | 97 93 86 75 66 57 44 35 28 21 16 12 | 100 99 99 97 95 91 86 81 75 69 63 57 |
| Cori-Steel Cutter | 3 | 90 85 70 60 49 35 27 19 14 10 7 4 | 98 96 94 93 92 89 86 81 77 71 66 60 | 99 98 98 98 97 96 95 94 94 93 91 90 |
| Ragavan, Nimble Pilferer | 3 | 69 64 56 22 20 18 3 2 2 1 0 0 | 100 100 96 90 84 73 62 56 45 36 31 23 | 100 100 100 100 99 98 95 91 87 81 75 70 |
| Dragon's Rage Channeler | 4 | 84 68 54 47 25 17 14 4 2 2 0 0 | 98 95 92 87 83 78 72 65 58 52 44 37 | 100 100 99 98 97 95 93 90 88 85 82 79 |
| Hydroponics Architect | 4 | 75 62 35 29 19 5 3 2 0 0 0 0 | 98 95 90 81 74 65 55 47 39 30 24 19 | 100 100 99 98 96 93 90 85 81 76 71 66 |
| Cori-Steel Cutter | 4 | 94 90 79 72 60 49 39 29 21 16 11 8 | 98 97 96 95 94 92 90 87 83 79 75 69 | 99 99 99 98 98 97 97 96 96 95 94 93 |
| Ragavan, Nimble Pilferer | 4 | 73 68 64 32 23 22 6 3 3 1 0 0 | 100 100 97 92 87 78 68 62 52 43 37 29 | 100 100 100 100 99 98 96 93 89 84 79 74 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 1 | 61 61 52 28 19 19 16 1 1 1 0 0 | 100 100 94 85 75 65 59 53 47 42 37 33 | 100 100 100 100 98 97 93 89 84 78 74 70 |
| Dragon's Rage Channeler + Hydroponics Architect | 1 | 58 58 42 14 13 2 1 1 0 0 0 0 | 100 100 94 83 72 58 50 38 30 22 15 10 | 100 100 100 100 98 97 93 88 82 75 69 63 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 1 | 84 69 53 44 30 23 17 10 7 5 3 2 | 100 98 91 87 83 79 72 66 61 55 50 45 | 100 100 100 99 97 94 92 89 87 85 83 80 |
| Dragon's Rage Channeler + Ragavan, Nimble Pilferer | 1 | 100 62 61 48 24 23 9 5 4 1 0 0 | 100 100 100 100 94 85 77 68 59 51 43 36 | 100 100 100 100 100 100 100 98 97 93 89 85 |
| Hydroponics Architect + Hydroponics Architect | 1 | 52 52 40 2 2 2 0 0 0 0 0 0 | 100 100 92 80 66 42 34 22 9 8 4 2 | 100 100 100 100 98 96 91 83 74 62 52 42 |
| Hydroponics Architect + Cori-Steel Cutter | 1 | 83 67 49 43 25 15 14 9 3 3 1 1 | 100 98 92 87 82 78 71 64 58 50 44 38 | 100 100 100 99 97 95 92 89 87 85 82 79 |
| Hydroponics Architect + Ragavan, Nimble Pilferer | 1 | 100 56 54 47 11 11 8 1 0 0 0 0 | 100 100 100 100 94 82 74 59 45 39 25 19 | 100 100 100 100 100 100 100 98 97 94 87 81 |
| Cori-Steel Cutter + Cori-Steel Cutter | 1 | 87 74 61 59 46 32 29 24 16 11 9 7 | 94 90 89 88 82 78 77 73 69 65 61 57 | 98 97 96 94 92 91 90 89 87 85 83 80 |
| Cori-Steel Cutter + Ragavan, Nimble Pilferer | 1 | 99 87 76 65 54 41 29 23 17 12 8 6 | 100 100 100 100 94 91 89 86 82 76 72 66 | 100 100 100 100 100 100 100 99 97 95 94 92 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 2 | 75 75 62 46 37 34 27 7 7 4 0 0 | 100 100 97 91 86 80 75 71 67 62 57 52 | 100 100 100 100 99 98 96 94 92 89 86 84 |
| Dragon's Rage Channeler + Hydroponics Architect | 2 | 72 72 48 29 26 8 5 3 0 0 0 0 | 100 100 97 90 84 75 69 60 52 43 35 28 | 100 100 100 100 99 98 96 94 91 87 83 79 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 2 | 94 83 76 61 51 42 31 22 17 12 7 5 | 100 100 97 96 93 91 88 84 79 75 71 66 | 100 100 100 100 99 99 98 96 96 95 93 92 |
| Dragon's Rage Channeler + Ragavan, Nimble Pilferer | 2 | 100 72 69 54 34 32 15 9 7 1 1 1 | 100 100 100 100 96 90 84 77 70 63 57 49 | 100 100 100 100 100 100 100 99 98 96 93 89 |
| Hydroponics Architect + Hydroponics Architect | 2 | 64 64 45 13 13 6 0 0 0 0 0 0 | 100 100 95 87 77 61 52 41 28 22 15 10 | 100 100 100 100 99 98 95 90 85 78 70 63 |
| Hydroponics Architect + Cori-Steel Cutter | 2 | 93 81 72 56 43 31 22 15 11 7 4 3 | 100 100 97 96 92 90 86 82 77 72 66 60 | 100 100 100 100 99 98 97 96 95 93 92 91 |
| Hydroponics Architect + Ragavan, Nimble Pilferer | 2 | 100 63 59 51 17 16 12 2 1 1 0 0 | 100 100 100 100 95 88 81 68 57 51 37 28 | 100 100 100 100 100 100 100 99 98 96 91 86 |
| Cori-Steel Cutter + Cori-Steel Cutter | 2 | 94 87 78 76 64 52 48 37 28 24 19 14 | 98 96 96 94 93 90 89 86 85 82 79 75 | 99 98 98 98 97 97 96 95 95 94 93 92 |
| Cori-Steel Cutter + Ragavan, Nimble Pilferer | 2 | 100 94 84 77 61 54 42 30 24 18 12 8 | 100 100 100 100 98 96 94 92 89 85 81 76 | 100 100 100 100 100 100 100 99 99 98 97 96 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 3 | 86 83 73 62 50 45 36 15 14 10 1 1 | 100 100 98 95 92 88 85 82 79 75 72 68 | 100 100 100 100 99 99 98 97 96 94 92 90 |
| Dragon's Rage Channeler + Hydroponics Architect | 3 | 83 80 60 45 39 18 12 9 1 0 0 0 | 100 100 98 95 91 85 80 74 68 61 53 46 | 100 100 100 100 100 99 98 97 95 93 91 88 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 3 | 96 91 87 75 67 58 48 38 29 22 15 11 | 100 100 99 98 97 95 93 91 89 86 83 80 | 100 100 100 100 100 99 99 98 98 97 96 96 |
| Dragon's Rage Channeler + Ragavan, Nimble Pilferer | 3 | 100 80 77 62 44 41 22 14 12 3 2 2 | 100 100 100 100 98 93 89 84 79 74 68 61 | 100 100 100 100 100 100 100 99 99 97 95 93 |
| Hydroponics Architect + Hydroponics Architect | 3 | 75 70 55 25 23 12 2 1 1 0 0 0 | 100 100 97 93 86 75 67 58 45 37 29 20 | 100 100 100 100 99 99 97 94 91 87 82 76 |
| Hydroponics Architect + Cori-Steel Cutter | 3 | 95 89 85 69 59 48 36 28 19 14 10 7 | 100 100 99 98 96 94 93 90 87 83 79 75 | 100 100 100 100 100 99 99 98 98 97 96 95 |
| Hydroponics Architect + Ragavan, Nimble Pilferer | 3 | 100 71 66 58 23 21 18 3 2 2 0 0 | 100 100 100 100 97 92 87 77 67 61 49 39 | 100 100 100 100 100 100 100 99 99 97 94 91 |
| Cori-Steel Cutter + Cori-Steel Cutter | 3 | 95 93 87 86 77 69 63 52 44 37 30 24 | 99 98 97 96 96 95 94 92 91 90 88 86 | 100 99 99 99 98 98 98 97 97 96 96 95 |
| Cori-Steel Cutter + Ragavan, Nimble Pilferer | 3 | 100 96 91 88 70 64 53 40 34 26 19 15 | 100 100 100 100 99 98 97 95 93 91 88 84 | 100 100 100 100 100 100 100 100 99 99 98 97 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 4 | 89 87 81 73 60 55 47 25 22 17 5 3 | 100 100 99 97 94 91 89 86 84 81 78 75 | 100 100 100 100 100 99 99 98 96 95 94 93 |
| Dragon's Rage Channeler + Hydroponics Architect | 4 | 87 85 69 56 49 27 19 15 5 2 2 1 | 100 100 99 97 94 89 85 81 76 70 63 57 | 100 100 100 100 100 100 99 98 96 95 93 91 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 4 | 97 94 92 83 78 69 61 50 40 33 25 18 | 100 100 99 99 98 97 96 94 92 90 88 86 | 100 100 100 100 100 100 99 99 98 98 98 97 |
| Dragon's Rage Channeler + Ragavan, Nimble Pilferer | 4 | 100 85 82 70 54 50 30 19 17 7 4 3 | 100 100 100 100 98 95 92 88 84 79 74 68 | 100 100 100 100 100 100 100 99 99 98 96 95 |
| Hydroponics Architect + Hydroponics Architect | 4 | 79 75 61 35 29 19 6 4 2 0 0 0 | 100 100 98 95 90 81 74 65 54 46 38 30 | 100 100 100 100 100 99 98 96 94 91 86 82 |
| Hydroponics Architect + Cori-Steel Cutter | 4 | 96 93 90 79 72 61 49 39 29 21 16 12 | 100 100 100 98 97 96 95 93 91 88 86 82 | 100 100 100 100 100 100 99 99 98 98 97 96 |
| Hydroponics Architect + Ragavan, Nimble Pilferer | 4 | 100 74 68 65 31 22 21 6 3 3 1 0 | 100 100 100 100 97 93 89 80 71 65 55 46 | 100 100 100 100 100 100 100 99 99 98 95 92 |
| Cori-Steel Cutter + Cori-Steel Cutter | 4 | 98 96 93 91 86 81 73 65 57 49 41 34 | 99 98 98 98 97 97 96 95 94 94 92 91 | 100 99 99 99 99 99 99 98 98 98 97 97 |
| Cori-Steel Cutter + Ragavan, Nimble Pilferer | 4 | 100 97 93 91 78 73 62 51 42 34 25 19 | 100 100 100 100 99 98 97 95 94 93 91 87 | 100 100 100 100 100 100 100 99 99 99 98 97 |
