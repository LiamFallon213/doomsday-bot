# Izzet Tempo: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 4.2 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/izzet_tempo/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Izzet Tempo (https://moxfield.com/decks/JPxdKCfWnUCkWuSuQlTI0w), from Metaconfluence's tier list: 4 Dragon's Rage Channeler, 4 Hydroponics Architect, 1 Lithomantic Barrage, 4 Ponder, 4 Treasure Cruise, 4 Brainstorm, 4 Daze, 4 Force of Will, 4 Lightning Bolt, 3 Cori-Steel Cutter, 4 Mishra's Bauble, 4 Flooded Strand, 1 Island, 1 Mountain, 1 Polluted Delta, 4 Scalding Tarn, 4 Steam Vents, 4 Strip Mine, 1 Thundering Falls.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 19 14 13 0 0 0 0 0 0 0 0 | 90 75 61 49 32 22 16 8 5 3 1 1 |
| 1 | normal | 57 35 13 11 3 1 1 0 0 0 0 0 | 88 72 65 50 38 30 20 14 9 6 3 2 | 97 92 89 85 76 70 64 54 48 43 36 31 |
| 2 | normal | 82 70 56 45 31 21 15 8 4 3 2 1 | 96 92 88 82 76 70 62 56 50 44 37 33 | 99 97 96 95 92 89 87 82 79 76 71 67 |
| 3 | normal | 93 87 80 73 64 54 48 39 31 26 20 16 | 99 97 95 92 89 86 82 78 74 70 65 61 | 100 99 99 98 97 96 94 92 90 88 86 83 |
| 4 | normal | 97 93 89 84 78 71 65 58 50 44 38 32 | 99 98 98 96 95 93 90 87 85 81 78 75 | 100 100 99 99 98 98 97 96 95 94 92 91 |
| 0 | keeps Lightning Bolt up | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 11 5 5 0 0 0 0 0 0 0 0 | 90 66 51 38 21 11 7 4 3 2 1 0 |
| 1 | keeps Lightning Bolt up | 57 12 5 5 0 0 0 0 0 0 0 0 | 89 59 46 34 19 10 7 4 3 2 1 1 | 97 83 78 71 57 49 40 31 26 21 17 14 |
| 2 | keeps Lightning Bolt up | 82 60 41 31 15 6 4 2 1 1 0 0 | 96 86 81 72 60 50 41 31 25 20 16 13 | 99 94 92 90 83 79 74 66 61 56 50 45 |
| 3 | keeps Lightning Bolt up | 93 84 74 66 55 41 32 23 16 12 9 6 | 99 95 93 89 84 78 72 66 60 54 48 44 | 100 98 97 97 94 92 90 85 83 80 75 72 |
| 4 | keeps Lightning Bolt up | 96 92 86 80 73 64 57 49 41 35 29 24 | 99 98 97 95 93 89 85 81 76 72 67 63 | 100 99 99 99 98 97 96 93 92 90 87 85 |
| 0 | post-board | 42 0 0 0 0 0 0 0 0 0 0 0 | 58 18 13 12 0 0 0 0 0 0 0 0 | 86 67 51 39 24 16 11 5 3 2 1 0 |
| 1 | post-board | 54 34 12 9 3 1 1 0 0 0 0 0 | 85 66 59 42 30 24 15 10 6 4 2 2 | 97 92 88 80 70 61 52 42 36 30 24 20 |
| 2 | post-board | 76 63 49 37 25 16 11 5 3 2 1 1 | 96 90 84 76 66 59 50 43 36 31 25 21 | 99 98 97 94 90 87 82 76 71 65 59 55 |
| 3 | post-board | 93 85 77 67 56 47 38 28 22 16 12 9 | 99 98 96 93 90 85 80 74 68 62 57 51 | 100 99 99 98 97 96 95 92 90 88 84 81 |
| 4 | post-board | 97 93 87 80 72 64 55 46 38 31 25 20 | 100 99 98 97 95 92 89 85 81 76 72 67 | 100 100 99 99 98 98 97 96 95 93 91 89 |
| 0 | their best creature is gone | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 19 14 13 0 0 0 0 0 0 0 0 | 90 75 61 49 32 22 16 8 5 3 1 1 |
| 1 | their best creature is gone | 51 8 5 4 0 0 0 0 0 0 0 0 | 75 46 37 29 12 8 5 2 1 1 0 0 | 92 80 74 67 52 45 38 28 23 19 14 12 |
| 2 | their best creature is gone | 74 49 40 30 13 8 5 2 1 1 0 0 | 92 80 76 69 55 50 43 35 31 26 21 17 | 97 92 90 88 80 76 72 66 61 58 52 48 |
| 3 | their best creature is gone | 89 76 68 61 48 37 31 21 15 12 8 6 | 97 91 89 85 78 74 69 63 59 54 48 44 | 99 97 96 95 91 89 86 82 79 77 73 70 |
| 4 | their best creature is gone | 94 86 81 76 66 57 51 42 34 28 23 18 | 98 95 94 92 87 85 81 76 73 69 64 60 | 100 98 98 97 95 94 93 90 88 86 83 81 |
| 0 | their best two are gone | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 19 14 13 0 0 0 0 0 0 0 0 | 90 75 61 49 32 22 16 8 5 3 1 1 |
| 1 | their best two are gone | 51 4 4 4 0 0 0 0 0 0 0 0 | 74 43 34 27 9 6 3 1 0 0 0 0 | 91 80 73 65 49 42 35 26 21 17 12 10 |
| 2 | their best two are gone | 70 36 33 22 7 4 3 1 0 0 0 0 | 88 72 66 61 44 39 34 26 23 20 16 13 | 95 88 85 82 72 67 63 55 51 47 42 39 |
| 3 | their best two are gone | 86 64 58 52 33 25 20 11 6 5 3 2 | 95 85 82 78 67 62 58 50 46 43 38 33 | 98 94 92 90 84 81 78 72 69 66 62 59 |
| 4 | their best two are gone | 92 77 73 68 54 46 40 29 22 18 14 10 | 97 91 89 87 79 75 72 65 61 57 52 48 | 99 96 95 94 90 88 86 82 79 77 73 71 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 17 12 11 0 0 0 0 0 0 0 0 | 90 72 58 46 29 20 14 7 4 3 1 1 |
| 1 | 55 22 9 8 2 1 0 0 0 0 0 0 | 84 61 52 40 26 20 13 8 6 4 2 1 | 96 87 82 76 65 58 51 41 36 31 25 21 |
| 2 | 79 61 48 37 22 14 10 5 3 2 1 1 | 95 87 82 75 65 59 51 44 38 33 27 24 | 98 95 93 91 86 82 79 73 69 65 60 56 |
| 3 | 92 82 74 67 56 45 39 30 22 18 14 10 | 98 94 92 89 84 80 75 70 65 61 56 52 | 99 98 97 96 94 92 90 87 85 82 79 76 |
| 4 | 96 90 85 81 73 65 58 50 42 37 31 26 | 99 97 96 95 91 89 86 82 79 75 71 67 | 100 99 99 98 97 96 95 93 92 90 88 86 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 5.2, 4.9, 4.5, 4.7 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.9, 0.74, 0.67, 0.86 | 0.82, 0.67, 0.61, 0.82 | 0.86, 0.64, 0.58, 0.7 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Cori-Steel Cutter | 2.5, x2.01 | 4.5, x2.01 | 2.5, x4.95 |
| Dragon's Rage Channeler | 2.5, x1 | 3.5, x1.35 | 3.5, x1.82 |
| Hydroponics Architect | 1, x1 | 2, x1.11 | 3, x1.11 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.43 | 1.74 | 1.87 |
| keeps Lightning Bolt up | 0.98, 0.98, 0.96, 0.98 | 0.77, 0.79, 0.84, 0.92 | 0.67, 0.79, 0.85, 0.92 |
| post-board | 0.82, 0.76, 0.73, 0.7 | 0.71, 0.64, 0.63, 0.67 | 0.64, 0.7, 0.73, 0.77 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 1.5, 0.8 and 0.3 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 36, 40, 48, 53, 60 | 44, 51, 58, 64, 71 | 55, 61, 68, 74, 80 | 63, 70, 77, 82, 87 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 15, 24, 24, 28, 29 | 33, 39, 42, 47, 51 | 46, 52, 57, 64, 66 |
| Daze | 0, 41, 49, 55, 63 | 45, 53, 60, 67, 72 | 56, 64, 72, 78, 82 | 66, 74, 80, 85, 88 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 45, 22, 22, 24, 23 | 57, 40, 44, 47, 48 | 67, 56, 61, 63, 64 |
| Kill | 0, 44, 58, 68, 77 | 15, 21, 14, 13, 9 | 12, 9, 8, 6, 4 | 7, 6, 5, 4, 3 |
| Strip Mine | 0, 0, 0, 0, 0 | 42, 41, 36, 33, 38 | 50, 48, 44, 44, 47 | 55, 55, 54, 52, 55 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 33, 10, 13, 18 | 50, 40, 22, 27, 31 | 55, 48, 34, 39, 42 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 35, 41, 49, 52, 54 | 44, 52, 58, 60, 63 | 55, 59, 64, 68, 71 | 60, 65, 70, 75, 78 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 14, 24, 23, 25, 25 | 31, 35, 36, 39, 42 | 41, 44, 46, 52, 56 |
| Daze | 0, 39, 46, 50, 56 | 43, 50, 55, 58, 63 | 53, 58, 63, 67, 71 | 60, 65, 70, 73, 76 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 44, 21, 19, 18, 18 | 54, 34, 34, 35, 34 | 61, 46, 46, 48, 46 |
| Spell Pierce | 0, 10, 12, 14, 16 | 13, 16, 17, 19, 21 | 17, 20, 21, 23, 25 | 20, 23, 25, 27, 29 |
| Spell Pierce, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 13, 6, 5, 5, 5 | 17, 11, 10, 11, 10 | 21, 15, 15, 16, 16 |
| Flusterstorm | 0, 10, 12, 14, 16 | 13, 16, 17, 19, 21 | 17, 20, 21, 23, 26 | 20, 23, 25, 28, 30 |
| Flusterstorm, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 14, 7, 5, 5, 5 | 18, 11, 10, 10, 10 | 21, 15, 15, 15, 15 |
| Kill | 0, 44, 56, 64, 69 | 14, 19, 11, 8, 5 | 9, 6, 4, 3, 1 | 3, 3, 2, 1, 1 |
| Strip Mine | 0, 0, 0, 0, 0 | 41, 41, 35, 32, 36 | 49, 47, 42, 39, 43 | 54, 53, 49, 47, 50 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0, 0 | 42, 33, 9, 11, 14 | 49, 39, 18, 22, 24 | 54, 45, 28, 31, 33 |
| Harbinger of the Seas | 0, 0, 0, 0, 0 | 0, 0, 34, 29, 20 | 0, 34, 50, 45, 39 | 39, 48, 62, 57, 52 |

They could have stopped Doomsday itself in 71% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- They play around you by keeping a mana up for Lightning Bolt 25% of the time (`HOLDS_UP` in clock.py).
- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED`).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 1 Lithomantic Barrage, 2 Treasure Cruise, 2 Ponder for 1 Flusterstorm, 1 Spell Pierce, 3 Harbinger of the Seas. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- They only point Lightning Bolt at you once Doomsday has resolved.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Izzet Tempo": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Izzet Tempo" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 19 14 13 0 0 0 0 0 0 0 0 | 90 75 61 49 32 22 16 8 5 3 1 1 |
| 1 | second | taps out | no | 57 33 11 11 2 0 0 0 0 0 0 0 | 90 74 67 52 39 31 20 13 9 6 2 1 | 98 94 92 88 80 74 68 58 52 46 39 34 |
| 2 | second | taps out | no | 83 72 58 47 32 20 14 6 3 2 1 0 | 97 94 91 85 79 73 66 59 53 46 39 34 | 99 98 97 96 94 92 90 85 82 79 75 71 |
| 3 | second | taps out | no | 95 89 83 76 68 58 50 42 33 27 21 16 | 99 98 97 95 92 89 86 82 78 74 70 66 | 100 99 99 99 98 97 96 94 93 91 89 87 |
| 4 | second | taps out | no | 98 95 92 88 83 77 71 64 57 51 45 38 | 100 99 99 98 97 95 93 91 89 86 83 81 | 100 100 100 99 99 99 98 97 97 96 95 94 |
| 0 | first | taps out | no | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 19 13 13 0 0 0 0 0 0 0 0 | 90 74 61 48 32 22 16 8 5 3 1 1 |
| 1 | first | taps out | no | 53 28 8 8 1 0 0 0 0 0 0 0 | 85 65 58 41 28 22 14 8 5 3 1 1 | 96 90 86 80 69 62 55 45 39 33 27 22 |
| 2 | first | taps out | no | 76 63 48 36 22 13 9 3 2 1 0 0 | 95 89 84 76 68 61 53 46 39 33 27 23 | 99 96 95 93 88 85 81 75 71 67 62 58 |
| 3 | first | taps out | no | 90 82 73 64 54 43 36 27 20 16 11 8 | 98 95 93 89 85 80 75 70 65 60 55 50 | 99 98 98 97 95 93 92 88 86 84 80 77 |
| 4 | first | taps out | no | 96 91 86 80 73 64 57 50 41 36 30 24 | 99 98 97 95 93 90 87 84 80 77 73 69 | 100 99 99 99 98 97 96 95 93 92 90 88 |
| 0 | second | keeps Lightning Bolt up | no | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 11 5 5 0 0 0 0 0 0 0 0 | 90 66 51 38 21 11 7 4 3 2 1 0 |
| 1 | second | keeps Lightning Bolt up | no | 55 11 5 5 0 0 0 0 0 0 0 0 | 90 65 51 39 21 11 8 4 3 2 1 0 | 98 89 85 78 65 57 47 37 30 25 20 17 |
| 2 | second | keeps Lightning Bolt up | no | 83 61 43 33 14 5 3 1 1 0 0 0 | 97 88 83 74 63 54 44 33 27 22 17 14 | 99 94 93 91 85 82 77 70 65 60 54 49 |
| 3 | second | keeps Lightning Bolt up | no | 94 83 74 65 54 40 31 23 15 12 8 5 | 99 94 92 88 84 78 72 66 60 54 49 44 | 100 97 96 96 92 91 89 85 83 80 75 72 |
| 4 | second | keeps Lightning Bolt up | no | 98 91 86 81 74 66 58 50 42 36 31 25 | 100 97 96 93 91 88 85 81 77 73 68 64 | 100 98 98 97 96 95 94 92 90 89 86 84 |
| 0 | first | keeps Lightning Bolt up | no | 42 0 0 0 0 0 0 0 0 0 0 0 | 61 11 5 5 0 0 0 0 0 0 0 0 | 90 66 51 38 21 11 7 4 3 2 1 0 |
| 1 | first | keeps Lightning Bolt up | no | 51 10 4 4 0 0 0 0 0 0 0 0 | 85 55 42 30 15 8 5 3 2 1 0 0 | 96 83 77 68 54 45 36 27 21 18 14 11 |
| 2 | first | keeps Lightning Bolt up | no | 76 51 33 24 10 4 2 1 0 0 0 0 | 95 82 75 64 51 42 33 24 19 15 11 9 | 99 91 89 86 77 73 67 58 53 47 41 36 |
| 3 | first | keeps Lightning Bolt up | no | 90 75 62 53 41 28 21 14 9 7 4 3 | 98 90 87 81 74 67 60 52 46 41 35 31 | 99 95 94 93 88 85 82 76 72 69 63 60 |
| 4 | first | keeps Lightning Bolt up | no | 95 86 78 71 62 52 44 36 28 24 19 15 | 99 94 93 89 85 81 76 70 65 60 55 51 | 100 97 96 96 93 92 90 86 84 81 78 75 |
| 0 | second | taps out | yes | 42 0 0 0 0 0 0 0 0 0 0 0 | 58 18 13 12 0 0 0 0 0 0 0 0 | 86 67 51 39 24 16 11 5 3 2 1 0 |
| 1 | second | taps out | yes | 54 33 9 8 2 0 0 0 0 0 0 0 | 86 67 60 43 30 25 15 9 6 3 1 1 | 97 93 90 83 74 64 55 45 38 32 26 21 |
| 2 | second | taps out | yes | 77 65 51 38 25 15 10 4 2 1 0 0 | 97 92 86 78 69 62 52 45 38 32 26 21 | 99 98 98 96 93 90 85 80 75 69 63 59 |
| 3 | second | taps out | yes | 94 87 79 69 58 48 38 29 22 16 11 8 | 99 98 97 94 91 87 82 77 71 65 59 54 | 100 99 99 99 98 97 96 94 92 90 86 84 |
| 4 | second | taps out | yes | 98 95 91 85 78 71 63 54 46 38 31 25 | 100 99 99 98 96 95 92 90 86 83 78 75 | 100 100 100 99 99 99 98 97 97 95 94 93 |
| 0 | first | taps out | yes | 42 0 0 0 0 0 0 0 0 0 0 0 | 58 18 12 12 0 0 0 0 0 0 0 0 | 86 68 52 39 24 16 11 5 3 2 1 0 |
| 1 | first | taps out | yes | 50 28 6 6 1 0 0 0 0 0 0 0 | 81 58 50 34 22 17 9 5 3 2 1 0 | 95 89 84 74 62 52 42 32 27 21 16 13 |
| 2 | first | taps out | yes | 70 56 40 28 17 10 6 2 1 1 0 0 | 94 86 79 68 57 49 40 33 26 21 16 13 | 99 96 95 92 86 82 75 68 62 55 49 44 |
| 3 | first | taps out | yes | 90 79 68 57 44 34 26 18 12 9 6 4 | 98 96 93 89 84 78 71 64 57 50 44 39 | 100 98 98 97 95 93 91 87 85 81 76 72 |
| 4 | first | taps out | yes | 96 91 84 76 66 57 48 39 31 24 19 15 | 99 98 97 96 93 90 85 81 76 71 65 61 | 100 99 99 99 98 97 96 94 93 91 88 86 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | 32 1 1 1 0 0 0 0 0 0 0 0 | 59 32 22 17 6 3 2 1 1 0 0 0 | 85 70 60 51 37 31 25 18 14 10 8 6 |
| nothing | 2 | 41 7 7 4 0 0 0 0 0 0 0 0 | 72 53 40 35 19 14 11 6 4 3 2 1 | 91 82 76 68 58 51 44 36 30 26 21 17 |
| nothing | 3 | 50 15 14 11 1 1 0 0 0 0 0 0 | 82 69 57 51 36 27 23 16 11 9 6 4 | 94 89 85 79 72 66 60 53 47 42 36 32 |
| nothing | 4 | 60 24 18 17 4 2 2 0 0 0 0 0 | 86 74 64 58 45 35 30 22 16 13 10 8 | 96 91 88 83 76 71 66 59 54 49 43 38 |
| Dragon's Rage Channeler | 1 | 54 36 17 16 1 0 0 0 0 0 0 0 | 93 79 73 61 51 41 34 20 13 10 4 2 | 100 98 96 91 85 79 73 67 60 55 48 40 |
| Hydroponics Architect | 1 | 37 33 1 1 1 0 0 0 0 0 0 0 | 87 69 63 33 24 19 6 4 3 1 1 0 | 100 96 93 88 76 65 57 44 36 29 21 17 |
| Cori-Steel Cutter | 1 | 66 48 45 29 17 16 11 5 4 2 2 1 | 90 85 84 80 71 66 61 53 48 42 35 31 | 97 95 93 91 89 88 86 84 80 77 73 69 |
| Dragon's Rage Channeler | 2 | 73 48 34 30 7 5 4 0 0 0 0 0 | 96 89 84 79 72 64 57 45 34 28 18 13 | 100 99 98 95 93 89 86 81 78 73 68 63 |
| Hydroponics Architect | 2 | 51 42 8 7 4 0 0 0 0 0 0 0 | 93 82 77 58 45 40 23 17 13 8 6 5 | 100 98 97 93 87 81 74 65 58 52 44 38 |
| Cori-Steel Cutter | 2 | 80 69 57 47 33 25 19 14 10 6 5 3 | 96 94 92 90 87 83 79 74 69 62 56 50 | 99 98 97 96 95 94 93 92 91 89 87 84 |
| Dragon's Rage Channeler | 3 | 83 58 47 44 15 12 10 1 0 0 0 0 | 98 94 91 88 83 77 72 63 52 46 35 26 | 100 99 99 98 96 94 92 90 87 84 80 76 |
| Hydroponics Architect | 3 | 59 52 15 14 11 1 0 0 0 0 0 0 | 96 90 85 73 61 56 41 30 26 17 13 11 | 100 99 98 96 92 88 84 77 72 66 59 54 |
| Cori-Steel Cutter | 3 | 92 86 71 66 53 39 33 25 18 13 10 7 | 98 97 96 95 94 91 89 85 81 76 71 66 | 99 99 99 98 98 97 97 96 95 95 93 92 |
| Dragon's Rage Channeler | 4 | 87 67 56 53 24 16 15 4 2 1 1 0 | 99 96 94 92 87 83 79 70 60 55 45 34 | 100 100 99 99 98 96 95 93 90 88 85 81 |
| Hydroponics Architect | 4 | 63 60 23 18 17 4 2 2 1 0 0 0 | 97 92 88 78 68 63 50 39 35 25 19 17 | 100 99 99 97 94 91 87 82 77 73 66 61 |
| Cori-Steel Cutter | 4 | 95 92 80 76 66 53 44 36 27 22 16 13 | 99 98 97 96 96 94 92 89 87 83 79 74 | 99 99 99 99 98 98 98 97 97 96 95 94 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 1 | 58 58 56 40 21 21 19 0 0 0 0 0 | 100 100 93 82 79 71 65 62 58 51 43 39 | 100 100 100 100 98 96 93 89 85 82 79 76 |
| Dragon's Rage Channeler + Hydroponics Architect | 1 | 54 54 36 17 16 1 0 0 0 0 0 0 | 100 100 93 81 76 64 55 43 35 22 15 11 | 100 100 100 100 98 97 93 88 84 79 73 67 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 1 | 85 73 59 50 37 30 23 15 11 9 5 4 | 100 98 92 90 87 84 78 73 70 65 60 56 | 100 100 100 99 98 95 94 92 91 90 88 85 |
| Hydroponics Architect + Hydroponics Architect | 1 | 38 38 35 1 1 1 0 0 0 0 0 0 | 100 100 86 70 65 33 25 20 6 4 3 1 | 100 100 100 100 97 93 88 75 65 57 44 37 |
| Hydroponics Architect + Cori-Steel Cutter | 1 | 83 67 48 45 30 17 15 11 5 4 2 2 | 100 98 92 89 84 81 73 68 63 56 50 44 | 100 100 100 99 98 95 93 91 89 88 86 83 |
| Cori-Steel Cutter + Cori-Steel Cutter | 1 | 91 77 66 64 53 41 35 30 23 16 12 10 | 95 93 92 90 86 83 82 79 74 71 68 65 | 99 98 97 96 95 94 93 93 91 89 87 86 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 2 | 77 77 72 62 40 39 34 7 6 5 0 0 | 100 100 97 92 89 86 82 80 77 73 67 62 | 100 100 100 100 99 98 96 95 93 91 90 88 |
| Dragon's Rage Channeler + Hydroponics Architect | 2 | 74 74 50 36 33 7 5 3 0 0 0 0 | 100 100 96 91 86 81 74 66 60 48 38 32 | 100 100 100 100 99 98 97 95 92 89 86 82 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 2 | 95 86 81 69 59 50 42 30 23 18 13 10 | 100 100 98 97 95 94 92 88 86 82 79 75 | 100 100 100 100 99 99 98 98 97 96 96 94 |
| Hydroponics Architect + Hydroponics Architect | 2 | 51 51 43 8 8 5 0 0 0 0 0 0 | 100 100 92 82 77 56 45 40 22 17 13 8 | 100 100 100 100 98 96 93 86 80 74 65 58 |
| Hydroponics Architect + Cori-Steel Cutter | 2 | 93 81 71 58 48 34 27 20 15 11 6 5 | 100 100 98 96 94 92 89 84 81 76 71 66 | 100 100 100 100 99 99 98 97 96 95 94 93 |
| Cori-Steel Cutter + Cori-Steel Cutter | 2 | 95 90 80 78 69 59 54 45 37 31 27 21 | 98 97 97 95 94 92 91 90 88 86 83 81 | 99 99 99 98 98 98 97 97 96 95 95 94 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 3 | 88 87 84 77 54 52 47 15 14 12 1 1 | 100 100 99 96 95 93 91 89 87 85 81 76 | 100 100 100 100 100 99 99 98 97 96 95 94 |
| Dragon's Rage Channeler + Hydroponics Architect | 3 | 86 84 60 50 46 16 12 10 1 1 0 0 | 100 100 98 96 93 90 85 80 76 66 56 51 | 100 100 100 100 100 99 99 98 96 95 93 91 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 3 | 98 94 91 82 78 67 61 48 37 31 24 17 | 100 100 99 99 98 97 96 94 92 90 88 85 | 100 100 100 100 100 100 99 99 99 98 98 97 |
| Hydroponics Architect + Hydroponics Architect | 3 | 62 59 53 16 15 12 1 1 0 0 0 0 | 100 100 96 90 87 72 62 58 41 32 28 18 | 100 100 100 100 99 98 97 93 89 85 78 74 |
| Hydroponics Architect + Cori-Steel Cutter | 3 | 96 91 87 72 67 54 40 33 26 19 13 10 | 100 100 99 98 97 95 94 92 89 87 83 79 | 100 100 100 100 100 100 99 99 98 97 97 96 |
| Cori-Steel Cutter + Cori-Steel Cutter | 3 | 97 96 90 89 82 78 71 61 55 48 41 35 | 99 98 98 98 97 97 96 95 94 93 92 90 | 100 99 99 99 99 99 99 98 98 98 98 97 |
| Dragon's Rage Channeler + Dragon's Rage Channeler | 4 | 91 90 89 84 62 58 55 24 20 19 5 3 | 100 100 99 97 96 95 93 92 91 89 86 81 | 100 100 100 100 100 100 99 98 98 97 96 96 |
| Dragon's Rage Channeler + Hydroponics Architect | 4 | 89 88 69 57 55 25 18 17 5 3 2 1 | 100 100 99 97 95 93 90 86 82 74 65 60 | 100 100 100 100 100 100 99 99 98 97 95 94 |
| Dragon's Rage Channeler + Cori-Steel Cutter | 4 | 99 97 95 88 85 76 71 62 51 43 36 27 | 100 100 100 99 99 98 98 97 95 94 92 90 | 100 100 100 100 100 100 100 99 99 99 99 98 |
| Hydroponics Architect + Hydroponics Architect | 4 | 69 65 62 25 20 19 5 2 2 1 0 0 | 100 100 97 93 89 79 70 66 52 42 38 28 | 100 100 100 100 99 99 98 95 92 89 83 79 |
| Hydroponics Architect + Cori-Steel Cutter | 4 | 97 95 92 81 77 66 54 45 37 28 22 17 | 100 100 99 99 98 97 96 95 93 91 88 85 | 100 100 100 100 100 100 100 99 99 98 98 98 |
| Cori-Steel Cutter + Cori-Steel Cutter | 4 | 98 97 95 93 88 85 79 73 66 58 52 46 | 99 99 99 99 98 98 98 97 96 95 95 93 | 100 99 99 99 99 99 99 99 99 99 98 98 |
