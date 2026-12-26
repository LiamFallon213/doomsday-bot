# Temur Eldrazi: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 6.5 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/temur_eldrazi/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Temur Eldrazi - Eldritch (https://moxfield.com/decks/Kc1W-meuj0KleK3h-_0HTw), from Metaconfluence's tier list: 2 Devourer of Destiny, 4 Eldrazi Linebreaker, 4 Faceless Agent, 4 Glaring Fleshraker, 4 It That Heralds the End, 2 Sire of Seven Deaths, 4 Sowing Mycospawn, 4 Thought-Knot Seer, 4 Kozilek's Command, 4 Echoes of Eternity, 4 Ancient Tomb, 4 Cavern of Souls, 4 Echoing Cavern, 4 Eldrazi Temple, 3 Eye of Ugin, 4 Petrified Hamlet, 1 Yavimaya, Cradle of Growth.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 70 64 61 54 49 40 34 29 25 20 |
| 1 | normal | 21 16 4 4 3 3 0 0 0 0 0 0 | 84 80 64 59 55 49 45 35 30 25 22 17 | 97 97 93 92 90 89 87 84 81 79 75 73 |
| 2 | normal | 84 80 66 59 54 43 37 31 19 16 14 13 | 98 98 94 93 92 91 88 85 83 80 76 74 | 99 99 99 99 98 98 98 97 97 97 96 95 |
| 3 | normal | 98 97 94 92 88 85 80 77 70 68 63 59 | 100 100 100 100 99 99 99 98 98 98 97 96 | 100 100 100 100 100 100 100 100 100 100 100 100 |
| 4 | normal | 100 98 97 96 92 89 86 83 79 75 71 67 | 100 100 100 100 100 100 100 100 100 100 99 98 | 100 100 100 100 100 100 100 100 100 100 100 100 |
| 0 | post-board | 0 0 0 0 0 0 0 0 0 0 0 0 | 20 17 3 2 2 2 0 0 0 0 0 0 | 84 80 62 56 53 48 44 36 30 26 22 17 |
| 1 | post-board | 19 16 3 3 2 2 0 0 0 0 0 0 | 80 75 57 50 47 42 38 31 26 23 19 14 | 95 93 89 87 85 84 81 78 75 72 67 65 |
| 2 | post-board | 78 74 57 51 47 38 32 27 17 14 12 11 | 96 94 89 88 86 85 82 78 76 73 68 65 | 99 99 98 98 97 96 96 95 94 93 92 91 |
| 3 | post-board | 94 93 86 84 80 75 70 65 58 56 51 48 | 99 99 98 98 97 97 96 95 94 93 91 90 | 100 100 100 100 99 99 99 99 99 99 98 98 |
| 4 | post-board | 98 95 93 91 85 80 76 72 67 62 57 53 | 100 100 99 99 99 98 98 98 97 97 94 94 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| 0 | their best creature is gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 70 64 61 54 49 40 34 29 25 20 |
| 1 | their best creature is gone | 14 14 0 0 0 0 0 0 0 0 0 0 | 76 71 52 44 40 34 29 27 21 18 15 10 | 96 95 90 88 87 85 81 78 74 71 66 63 |
| 2 | their best creature is gone | 42 38 18 16 12 11 6 4 3 2 2 2 | 91 87 75 70 66 62 59 50 47 42 37 34 | 98 98 96 96 95 94 93 92 90 88 85 83 |
| 3 | their best creature is gone | 79 75 67 63 56 50 42 37 31 27 24 22 | 98 98 95 94 92 91 89 86 84 82 79 77 | 100 100 100 100 99 99 99 99 98 98 97 96 |
| 4 | their best creature is gone | 90 87 83 79 72 68 62 56 51 46 41 38 | 100 100 99 99 98 98 97 96 95 94 92 91 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| 0 | their best two are gone | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 70 64 61 54 49 40 34 29 25 20 |
| 1 | their best two are gone | 14 14 0 0 0 0 0 0 0 0 0 0 | 75 71 52 44 39 33 29 26 21 18 14 10 | 95 94 89 88 86 85 81 77 74 71 66 63 |
| 2 | their best two are gone | 32 30 8 5 2 2 1 1 0 0 0 0 | 86 81 64 56 51 47 44 38 35 31 26 23 | 97 97 95 95 93 92 90 88 86 83 78 76 |
| 3 | their best two are gone | 46 39 30 25 20 18 15 14 11 10 8 8 | 95 92 83 80 74 69 66 61 58 54 50 47 | 99 99 99 99 98 97 96 96 95 94 91 89 |
| 4 | their best two are gone | 59 52 46 40 35 32 28 26 23 21 19 18 | 98 97 94 93 89 85 82 79 77 73 69 67 | 99 99 99 99 98 98 98 98 97 97 96 96 |

What the solver ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0 0 0 0 0 0 0 0 0 0 0 0 | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 70 64 61 54 49 40 34 29 25 20 |
| 1 | 19 16 3 3 2 2 0 0 0 0 0 0 | 81 78 61 54 51 44 40 33 27 23 19 15 | 97 96 92 91 89 88 85 82 79 76 72 70 |
| 2 | 70 67 51 45 41 33 27 23 14 12 10 9 | 96 94 88 85 83 82 79 74 71 68 64 61 | 99 99 98 98 97 97 96 96 95 94 92 91 |
| 3 | 90 89 84 81 77 73 67 64 58 54 50 47 | 99 99 97 97 96 96 95 93 93 92 90 89 | 100 100 100 100 100 100 99 99 99 99 99 98 |
| 4 | 95 93 91 89 84 81 77 73 69 65 61 57 | 100 100 99 99 99 98 98 98 97 97 96 95 | 100 100 100 100 100 100 100 100 100 100 100 99 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.8, 6.1, 5.4, 4.5, 3.9 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 0.74, 0.52, 0.5, 0.52 | 0.74, 0.47, 0.47, 0.52 | 0.86, 0.5, 0.52, 0.47 |

## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Devourer of Destiny | 6, x1.35 | 12, x1.11 | 14, x1 |
| Echoes of Eternity | 1, x2.23 | 0, x6.69 | 0, x1.82 |
| Eldrazi Linebreaker | 5.5, x11.02 | 10, x3.67 | 13.5, x1.22 |
| Faceless Agent | 2.5, x1.11 | 4, x1.11 | 6, x1.11 |
| Glaring Fleshraker | 3.5, x6.05 | 4.5, x5.47 | 6, x6.69 |
| It That Heralds the End | 4, x1 | 6, x1.35 | 6.5, x1.49 |
| Sire of Seven Deaths | 7, x1.35 | 14, x1 | 14, x1 |
| Sowing Mycospawn | 3.5, x1.11 | 6, x1.11 | 9, x1.11 |
| Thought-Knot Seer | 4.5, x1.11 | 8, x1 | 12, x1 |

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.54 | 1.78 | 1.87 |
| post-board | 0.98, 0.94, 0.9, 0.9 | 0.82, 0.76, 0.7, 0.58 | 0.67, 0.55, 0.4, 0.33 |

To see how good those estimates are, every board of three was worked out from two of its permanents. They're 1.8, 0.0 and 0.0 points off the real games on average, after 1, 2 and 3 turns.

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Exile | 0, 0, 2, 16, 24 | 0, 2, 13, 16, 13 | 2, 14, 14, 10, 7 | 16, 14, 10, 6, 5 |
| Discard | 0, 0, 0, 0, 0 | 0, 19, 36, 33, 19 | 21, 43, 48, 44, 31 | 46, 54, 58, 53, 41 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Discard | 0, 0, 0, 0, 0 | 0, 19, 36, 35, 18 | 21, 42, 48, 44, 28 | 46, 52, 56, 50, 36 |
| Chalice of the Void | 0, 0, 0, 0, 0 | 18, 22, 30, 20, 9 | 36, 38, 36, 27, 17 | 51, 44, 42, 33, 24 |
| Disruptor Flute | 0, 0, 0, 0, 0 | 10, 14, 19, 16, 11 | 20, 23, 23, 20, 15 | 29, 26, 26, 23, 19 |

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they take out 4 Kozilek's Command, 2 Devourer of Destiny for 4 Chalice of the Void, 2 Disruptor Flute. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.
- Devourer of Destiny's opening hand ability isn't used.
- Eye of Ugin's own ability and Echoing Cavern's aren't used: they cost too much this early.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Temur Eldrazi": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Temur Eldrazi" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 70 64 61 54 49 40 34 29 25 20 |
| 1 | second | taps out | no | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 70 64 60 54 49 39 34 29 25 19 | 98 98 96 95 94 93 91 88 86 84 80 78 |
| 2 | second | taps out | no | 86 82 69 62 57 45 39 32 19 16 14 13 | 98 98 95 94 94 93 91 88 85 83 80 78 | 100 100 99 99 99 98 98 98 98 97 97 96 |
| 3 | second | taps out | no | 97 96 93 92 88 85 81 78 72 69 65 61 | 99 99 99 99 98 98 98 98 97 97 96 95 | 100 100 100 100 99 99 99 99 99 99 99 99 |
| 4 | second | taps out | no | 97 97 95 95 92 91 87 86 81 79 75 71 | 99 99 98 98 98 98 98 98 97 97 96 96 | 100 100 99 99 99 99 99 99 99 99 99 99 |
| 0 | first | taps out | no | all 0 | 22 17 4 3 3 3 0 0 0 0 0 0 | 87 84 69 64 60 54 49 40 34 29 25 20 |
| 1 | first | taps out | no | 19 14 3 3 3 3 0 0 0 0 0 0 | 81 77 60 54 51 44 40 31 26 21 18 14 | 97 96 92 91 89 88 85 82 79 76 71 69 |
| 2 | first | taps out | no | 79 74 59 51 46 35 29 24 13 11 9 8 | 97 96 92 90 89 88 84 81 78 75 70 68 | 99 99 98 98 97 97 97 96 96 95 94 93 |
| 3 | first | taps out | no | 94 93 89 86 82 77 72 69 61 58 53 49 | 99 99 97 97 97 97 96 95 94 94 92 91 | 99 99 99 99 99 99 99 98 98 98 98 98 |
| 4 | first | taps out | no | 95 95 92 91 88 86 82 80 74 71 66 62 | 99 99 98 97 97 97 97 96 95 95 94 93 | 100 100 99 99 99 99 99 98 98 98 98 98 |
| 0 | second | taps out | yes | all 0 | 21 17 3 2 2 2 0 0 0 0 0 0 | 84 80 62 56 53 48 44 36 30 26 22 17 |
| 1 | second | taps out | yes | 20 17 3 2 2 2 0 0 0 0 0 0 | 84 79 62 55 52 47 42 36 30 26 22 17 | 97 95 92 91 89 88 85 82 80 78 73 71 |
| 2 | second | taps out | yes | 80 76 60 53 49 40 33 28 17 14 12 11 | 96 95 91 89 88 87 84 81 79 76 72 69 | 99 99 98 98 98 97 97 96 95 95 93 93 |
| 3 | second | taps out | yes | 93 92 86 84 80 76 70 66 60 57 53 50 | 99 99 97 97 97 96 95 94 93 93 91 90 | 100 100 99 99 99 99 99 98 98 98 98 97 |
| 4 | second | taps out | yes | 96 95 92 90 86 83 78 76 70 66 61 57 | 99 99 98 98 97 97 96 96 95 95 93 93 | 100 100 99 99 99 99 99 99 98 98 98 98 |
| 0 | first | taps out | yes | all 0 | 21 17 3 2 2 2 0 0 0 0 0 0 | 84 80 63 57 53 48 44 36 30 26 22 17 |
| 1 | first | taps out | yes | 17 14 2 2 2 2 0 0 0 0 0 0 | 77 73 53 46 44 39 35 28 23 20 16 12 | 94 93 88 86 84 82 79 75 72 69 64 61 |
| 2 | first | taps out | yes | 73 68 50 43 39 31 25 21 11 9 8 7 | 94 92 86 83 82 80 77 72 69 67 61 58 | 98 98 96 96 95 94 93 92 91 90 88 87 |
| 3 | first | taps out | yes | 89 87 80 77 71 66 60 56 48 46 42 38 | 98 97 95 95 94 93 91 90 88 87 84 83 | 99 99 99 99 98 98 97 97 97 96 96 95 |
| 4 | first | taps out | yes | 93 92 88 86 81 76 71 68 61 57 52 48 | 98 98 96 96 96 95 94 93 92 92 89 89 | 99 99 99 99 98 98 98 98 97 97 97 96 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | 10 10 0 0 0 0 0 0 0 0 0 0 | 58 52 35 27 23 19 16 15 12 9 6 4 | 91 89 79 76 74 71 64 59 54 50 44 41 |
| nothing | 2 | 23 22 6 4 2 2 0 0 0 0 0 0 | 83 78 64 56 50 44 40 35 30 28 23 19 | 98 97 95 94 92 91 87 86 83 80 75 73 |
| nothing | 3 | 32 31 20 16 9 7 3 2 2 2 1 1 | 93 90 81 77 69 63 58 53 48 46 42 39 | 99 99 98 98 97 97 95 95 93 92 88 87 |
| nothing | 4 | 40 40 33 30 24 21 15 13 11 11 10 9 | 96 95 91 90 83 77 73 69 64 61 57 55 | 99 99 99 99 98 98 97 97 96 95 93 93 |
| It That Heralds the End | 1 | 32 12 10 10 10 10 0 0 0 0 0 0 | 100 100 81 77 74 65 64 38 32 24 22 20 | 100 100 100 100 94 93 92 91 89 84 82 79 |
| Glaring Fleshraker | 1 | 85 84 57 38 27 22 20 19 10 5 3 2 | 100 100 96 95 90 89 86 85 80 77 69 64 | 100 100 100 100 98 98 97 97 96 96 95 95 |
| Faceless Agent | 1 | 38 12 10 9 9 0 0 0 0 0 0 0 | 100 100 77 76 68 67 40 35 24 22 18 18 | 100 100 100 100 93 92 91 89 82 80 77 72 |
| Thought-Knot Seer | 1 | 100 100 39 13 10 9 9 0 0 0 0 0 | 100 100 100 100 100 100 80 78 69 68 41 36 | 100 100 100 100 100 100 100 100 100 100 93 93 |
| Eldrazi Linebreaker | 1 | 100 100 77 74 71 47 23 12 3 1 1 0 | 100 100 100 100 100 100 92 91 91 88 84 80 | 100 100 100 100 100 100 100 100 100 100 97 97 |
| Sowing Mycospawn | 1 | 100 38 13 11 10 10 0 0 0 0 0 0 | 100 100 100 100 79 77 69 68 41 37 25 23 | 100 100 100 100 100 100 100 93 92 91 90 83 |
| Sire of Seven Deaths | 1 | 100 100 100 100 100 39 13 11 10 10 0 0 | all 100 | all 100 |
| Echoes of Eternity | 1 | all 12 | 81 81 80 80 65 65 58 58 54 54 51 51 | 94 94 94 94 92 92 90 90 89 89 86 86 |
| Devourer of Destiny | 1 | 100 100 100 100 38 12 10 9 9 0 0 0 | 100 100 100 100 100 100 100 100 100 100 80 78 | all 100 |
| It That Heralds the End | 2 | 49 33 26 22 21 20 5 4 4 1 0 0 | 100 100 95 95 94 90 86 68 66 58 53 49 | 100 100 100 100 99 99 98 98 98 98 97 96 |
| Glaring Fleshraker | 2 | 96 94 76 69 58 49 42 39 25 19 15 14 | 100 100 99 99 97 97 96 96 94 92 87 85 | 100 100 100 100 100 100 99 99 99 99 99 99 |
| Faceless Agent | 2 | 54 33 27 21 20 5 4 4 2 0 0 0 | 100 100 92 91 88 85 65 63 54 50 45 42 | 100 100 100 100 98 98 98 97 96 95 94 91 |
| Thought-Knot Seer | 2 | 100 100 54 34 27 22 21 6 4 4 2 0 | 100 100 100 100 100 100 92 92 87 84 67 64 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Eldrazi Linebreaker | 2 | 100 100 95 94 93 79 62 45 27 19 15 7 | 100 100 100 100 100 100 99 98 98 98 97 97 | all 100 |
| Sowing Mycospawn | 2 | 100 56 35 27 22 21 6 4 4 2 0 0 | 100 100 100 100 93 93 89 86 67 65 56 52 | 100 100 100 100 100 100 100 98 98 98 98 96 |
| Sire of Seven Deaths | 2 | 100 100 100 100 100 55 35 28 23 22 6 4 | all 100 | all 100 |
| Echoes of Eternity | 2 | all 36 | 94 94 93 93 87 87 81 81 79 79 76 76 | 99 99 99 99 98 98 98 98 98 98 96 96 |
| Devourer of Destiny | 2 | 100 100 100 100 56 35 28 23 22 6 4 4 | 100 100 100 100 100 100 100 100 100 100 93 93 | all 100 |
| It That Heralds the End | 3 | 61 48 37 33 30 28 19 15 11 7 3 3 | 100 100 98 98 98 96 94 86 84 78 73 69 | 100 100 100 100 100 100 99 99 99 99 99 99 |
| Glaring Fleshraker | 3 | 99 97 85 82 75 69 62 56 45 38 34 31 | 100 100 100 99 99 99 98 98 97 96 94 92 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Faceless Agent | 3 | 64 48 37 32 30 20 16 13 7 3 3 2 | 100 100 96 96 94 91 81 79 73 69 64 59 | 100 100 100 100 99 99 99 99 98 98 97 96 |
| Thought-Knot Seer | 3 | 100 100 64 49 38 33 31 20 16 13 8 3 | 100 100 100 100 100 100 96 96 94 91 82 80 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Eldrazi Linebreaker | 3 | 100 100 98 97 97 92 84 73 61 49 38 27 | 100 100 100 100 100 100 100 99 99 99 99 99 | all 100 |
| Sowing Mycospawn | 3 | 100 65 50 38 33 31 21 17 13 7 3 3 | 100 100 100 100 96 96 94 92 83 82 76 71 | 100 100 100 100 100 100 100 99 99 99 99 98 |
| Sire of Seven Deaths | 3 | 100 100 100 100 100 65 49 38 33 31 21 17 | all 100 | all 100 |
| Echoes of Eternity | 3 | all 51 | 97 97 97 97 94 94 91 91 90 90 88 88 | 99 99 99 99 99 99 99 99 99 99 98 98 |
| Devourer of Destiny | 3 | 100 100 100 100 66 50 39 34 31 21 17 14 | 100 100 100 100 100 100 100 100 100 100 97 96 | all 100 |
| It That Heralds the End | 4 | 67 56 44 40 37 34 30 27 24 20 15 13 | 100 100 99 99 98 98 97 94 93 89 85 83 | 100 100 100 100 100 100 100 100 99 99 99 99 |
| Glaring Fleshraker | 4 | 99 98 91 90 84 81 76 71 62 55 51 47 | 100 100 100 99 99 99 99 98 98 98 97 96 | 100 100 100 100 100 100 100 100 100 100 100 99 |
| Faceless Agent | 4 | 69 57 43 39 36 31 28 24 20 15 13 12 | 100 100 98 98 97 95 90 90 85 80 76 72 | 100 100 100 100 99 99 99 99 99 99 98 98 |
| Thought-Knot Seer | 4 | 100 100 70 58 45 41 38 33 29 26 21 16 | 100 100 100 100 100 100 98 97 97 95 91 90 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Eldrazi Linebreaker | 4 | 100 100 99 98 98 97 94 89 84 76 66 56 | 100 100 100 100 100 100 100 100 99 99 99 99 | all 100 |
| Sowing Mycospawn | 4 | 100 70 58 44 40 37 33 29 26 21 16 14 | 100 100 100 100 98 98 97 96 92 91 86 82 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| Sire of Seven Deaths | 4 | 100 100 100 100 100 72 59 45 41 38 33 29 | all 100 | all 100 |
| Echoes of Eternity | 4 | all 59 | 98 98 98 98 97 97 95 95 95 95 92 92 | all 99 |
| Devourer of Destiny | 4 | 100 100 100 100 71 58 44 41 37 33 29 26 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| It That Heralds the End + It That Heralds the End | 1 | 100 100 100 100 27 27 12 12 11 11 11 11 | 100 100 100 100 100 100 100 100 100 100 79 79 | all 100 |
| It That Heralds the End + Glaring Fleshraker | 1 | 100 100 100 88 84 64 48 32 30 22 21 18 | 100 100 100 100 100 100 100 100 97 96 91 90 | all 100 |
| It That Heralds the End + Faceless Agent | 1 | 100 100 100 33 33 11 11 10 10 10 0 0 | 100 100 100 100 100 100 100 100 80 78 74 66 | all 100 |
| It That Heralds the End + Thought-Knot Seer | 1 | 100 100 100 100 100 33 33 11 11 10 10 10 | all 100 | all 100 |
| It That Heralds the End + Eldrazi Linebreaker | 1 | 100 100 100 100 100 100 75 75 72 68 42 41 | all 100 | all 100 |
| It That Heralds the End + Sowing Mycospawn | 1 | 100 100 100 100 33 33 12 12 10 10 10 0 | 100 100 100 100 100 100 100 100 100 100 82 80 | all 100 |
| It That Heralds the End + Sire of Seven Deaths | 1 | 100 100 100 100 100 100 100 100 34 34 11 11 | all 100 | all 100 |
| It That Heralds the End + Echoes of Eternity | 1 | 51 51 12 12 12 12 12 12 12 12 12 12 | 100 100 85 85 80 80 79 79 78 78 74 74 | 100 100 100 100 95 95 94 94 94 94 94 94 |
| It That Heralds the End + Devourer of Destiny | 1 | 100 100 100 100 100 100 100 33 33 11 11 10 | all 100 | all 100 |
| Glaring Fleshraker + Glaring Fleshraker | 1 | 100 100 90 90 90 90 88 88 65 65 54 48 | 100 100 100 100 100 100 97 97 97 97 96 96 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Glaring Fleshraker + Faceless Agent | 1 | 100 100 84 83 58 50 34 26 22 20 18 11 | 100 100 100 100 100 100 95 94 89 88 85 84 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Glaring Fleshraker + Thought-Knot Seer | 1 | 100 100 100 100 84 84 59 52 34 26 22 20 | 100 100 100 100 100 100 100 100 100 100 96 95 | all 100 |
| Glaring Fleshraker + Eldrazi Linebreaker | 1 | 100 100 100 100 100 89 85 85 85 83 82 68 | all 100 | all 100 |
| Glaring Fleshraker + Sowing Mycospawn | 1 | 100 100 100 86 85 59 52 35 27 22 20 17 | 100 100 100 100 100 100 100 100 96 95 91 90 | all 100 |
| Glaring Fleshraker + Sire of Seven Deaths | 1 | 100 100 100 100 100 100 100 86 86 59 52 34 | all 100 | all 100 |
| Glaring Fleshraker + Echoes of Eternity | 1 | 85 85 85 85 85 85 85 85 70 70 50 50 | 100 100 96 96 96 96 95 95 95 95 92 92 | 100 100 100 100 98 98 98 98 98 98 98 98 |
| Glaring Fleshraker + Devourer of Destiny | 1 | 100 100 100 100 100 100 85 85 58 51 35 27 | all 100 | all 100 |
| Faceless Agent + Faceless Agent | 1 | 100 100 38 38 12 12 10 10 0 0 0 0 | 100 100 100 100 100 100 77 77 68 67 55 52 | 100 100 100 100 100 100 100 100 100 100 92 92 |
| Faceless Agent + Thought-Knot Seer | 1 | 100 100 100 100 39 39 12 12 10 10 0 0 | 100 100 100 100 100 100 100 100 100 100 78 78 | all 100 |
| Faceless Agent + Eldrazi Linebreaker | 1 | 100 100 100 100 100 77 74 70 47 47 12 12 | all 100 | all 100 |
| Faceless Agent + Sowing Mycospawn | 1 | 100 100 100 39 39 12 12 9 9 0 0 0 | 100 100 100 100 100 100 100 100 80 80 71 70 | all 100 |
| Faceless Agent + Sire of Seven Deaths | 1 | 100 100 100 100 100 100 100 39 39 12 12 10 | all 100 | all 100 |
| Faceless Agent + Echoes of Eternity | 1 | 57 57 13 13 12 12 12 12 12 12 12 12 | 100 100 84 84 80 80 79 79 76 76 72 72 | 100 100 100 100 95 95 94 94 93 93 93 93 |
| Faceless Agent + Devourer of Destiny | 1 | 100 100 100 100 100 100 38 38 12 12 10 10 | all 100 | all 100 |
| Thought-Knot Seer + Thought-Knot Seer | 1 | 100 100 100 100 100 100 40 40 12 12 10 10 | all 100 | all 100 |
| Thought-Knot Seer + Eldrazi Linebreaker | 1 | 100 100 100 100 100 100 100 79 76 72 47 46 | all 100 | all 100 |
| Thought-Knot Seer + Sowing Mycospawn | 1 | 100 100 100 100 100 39 39 12 12 10 10 0 | all 100 | all 100 |
| Thought-Knot Seer + Sire of Seven Deaths | 1 | 100 100 100 100 100 100 100 100 100 40 40 12 | all 100 | all 100 |
| Thought-Knot Seer + Echoes of Eternity | 1 | 100 100 56 56 13 13 12 12 12 12 12 12 | 100 100 100 100 100 100 85 85 80 80 79 79 | 100 100 100 100 100 100 100 100 100 100 95 95 |
| Thought-Knot Seer + Devourer of Destiny | 1 | 100 100 100 100 100 100 100 100 39 39 11 11 | all 100 | all 100 |
| Eldrazi Linebreaker + Eldrazi Linebreaker | 1 | 100 100 100 100 100 100 100 100 77 77 74 74 | all 100 | all 100 |
| Eldrazi Linebreaker + Sowing Mycospawn | 1 | 100 100 100 100 100 100 77 75 71 47 46 12 | all 100 | all 100 |
| Eldrazi Linebreaker + Sire of Seven Deaths | 1 | 100 100 100 100 100 100 100 100 100 100 79 76 | all 100 | all 100 |
| Eldrazi Linebreaker + Echoes of Eternity | 1 | 100 100 100 78 78 78 78 75 75 75 75 63 | 100 100 100 100 100 100 100 100 93 93 92 92 | all 100 |
| Eldrazi Linebreaker + Devourer of Destiny | 1 | 100 100 100 100 100 100 100 100 100 78 75 71 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 1 | 100 100 100 100 39 39 11 11 9 9 0 0 | 100 100 100 100 100 100 100 100 100 100 81 81 | all 100 |
| Sowing Mycospawn + Sire of Seven Deaths | 1 | 100 100 100 100 100 100 100 100 40 40 12 12 | all 100 | all 100 |
| Sowing Mycospawn + Echoes of Eternity | 1 | 100 56 56 12 12 11 11 11 11 11 11 11 | 100 100 100 100 85 85 81 81 80 80 77 77 | 100 100 100 100 100 100 100 95 95 94 94 93 |
| Sowing Mycospawn + Devourer of Destiny | 1 | 100 100 100 100 100 100 100 39 39 11 11 9 | all 100 | all 100 |
| Sire of Seven Deaths + Sire of Seven Deaths | 1 | all 100 | all 100 | all 100 |
| Sire of Seven Deaths + Echoes of Eternity | 1 | 100 100 100 100 100 56 56 13 13 12 12 12 | all 100 | all 100 |
| Sire of Seven Deaths + Devourer of Destiny | 1 | 100 100 100 100 100 100 100 100 100 100 100 39 | all 100 | all 100 |
| Echoes of Eternity + Echoes of Eternity | 1 | 35 35 35 35 35 35 35 12 12 12 12 12 | 85 85 85 85 85 85 85 82 82 82 68 68 | 95 95 95 95 95 95 95 94 94 94 92 92 |
| Echoes of Eternity + Devourer of Destiny | 1 | 100 100 100 100 56 56 13 13 12 12 12 12 | 100 100 100 100 100 100 100 100 100 100 85 85 | all 100 |
| Devourer of Destiny + Devourer of Destiny | 1 | 100 100 100 100 100 100 100 100 100 100 39 39 | all 100 | all 100 |
| It That Heralds the End + It That Heralds the End | 2 | 100 100 100 100 44 44 26 24 20 20 20 19 | 100 100 100 100 100 100 100 100 100 100 96 96 | all 100 |
| It That Heralds the End + Glaring Fleshraker | 2 | 100 100 100 98 96 83 73 61 54 45 43 36 | 100 100 100 100 100 100 100 100 100 99 98 98 | all 100 |
| It That Heralds the End + Faceless Agent | 2 | 100 100 100 50 50 28 27 21 21 20 5 4 | 100 100 100 100 100 100 100 100 95 95 94 90 | all 100 |
| It That Heralds the End + Thought-Knot Seer | 2 | 100 100 100 100 100 50 50 29 27 22 21 20 | all 100 | all 100 |
| It That Heralds the End + Eldrazi Linebreaker | 2 | 100 100 100 100 100 100 95 95 94 93 79 71 | all 100 | all 100 |
| It That Heralds the End + Sowing Mycospawn | 2 | 100 100 100 100 51 51 29 28 22 21 21 6 | 100 100 100 100 100 100 100 100 100 100 96 95 | all 100 |
| It That Heralds the End + Sire of Seven Deaths | 2 | 100 100 100 100 100 100 100 100 49 49 28 27 | all 100 | all 100 |
| It That Heralds the End + Echoes of Eternity | 2 | 69 69 39 39 37 37 36 36 36 36 36 36 | 100 100 96 96 95 95 95 95 95 95 92 92 | 100 100 100 100 99 99 99 99 99 99 99 99 |
| It That Heralds the End + Devourer of Destiny | 2 | 100 100 100 100 100 100 100 49 49 28 27 21 | all 100 | all 100 |
| Glaring Fleshraker + Glaring Fleshraker | 2 | 100 100 97 97 97 97 95 95 79 79 75 73 | 100 100 100 100 100 100 99 99 99 99 99 99 | all 100 |
| Glaring Fleshraker + Faceless Agent | 2 | 100 100 96 94 76 73 60 54 47 42 35 26 | 100 100 100 100 100 100 99 98 97 97 96 96 | all 100 |
| Glaring Fleshraker + Thought-Knot Seer | 2 | 100 100 100 100 96 94 76 74 61 55 47 43 | 100 100 100 100 100 100 100 100 100 100 99 98 | all 100 |
| Glaring Fleshraker + Eldrazi Linebreaker | 2 | 100 100 100 100 100 97 96 96 96 96 95 90 | all 100 | all 100 |
| Glaring Fleshraker + Sowing Mycospawn | 2 | 100 100 100 96 94 77 74 61 55 48 43 35 | 100 100 100 100 100 100 100 100 99 99 97 97 | all 100 |
| Glaring Fleshraker + Sire of Seven Deaths | 2 | 100 100 100 100 100 100 100 96 94 77 75 62 | all 100 | all 100 |
| Glaring Fleshraker + Echoes of Eternity | 2 | 96 96 96 96 95 95 95 95 85 85 75 75 | 100 100 99 99 99 99 99 99 99 99 97 97 | all 100 |
| Glaring Fleshraker + Devourer of Destiny | 2 | 100 100 100 100 100 100 96 95 77 75 61 56 | all 100 | all 100 |
| Faceless Agent + Faceless Agent | 2 | 100 100 54 54 30 29 21 21 5 4 4 4 | 100 100 100 100 100 100 91 91 88 84 71 69 | 100 100 100 100 100 100 100 100 100 100 98 98 |
| Faceless Agent + Thought-Knot Seer | 2 | 100 100 100 100 56 56 31 29 22 21 6 5 | 100 100 100 100 100 100 100 100 100 100 92 92 | all 100 |
| Faceless Agent + Eldrazi Linebreaker | 2 | 100 100 100 100 100 95 94 92 79 71 44 41 | all 100 | all 100 |
| Faceless Agent + Sowing Mycospawn | 2 | 100 100 100 54 54 29 28 20 20 6 4 4 | 100 100 100 100 100 100 100 100 92 92 88 85 | all 100 |
| Faceless Agent + Sire of Seven Deaths | 2 | 100 100 100 100 100 100 100 55 55 30 29 21 | all 100 | all 100 |
| Faceless Agent + Echoes of Eternity | 2 | 72 72 40 40 36 36 36 36 36 36 36 36 | 100 100 94 94 93 93 93 93 91 91 85 85 | 100 100 100 100 99 99 98 98 98 98 98 98 |
| Faceless Agent + Devourer of Destiny | 2 | 100 100 100 100 100 100 55 55 29 28 21 21 | all 100 | all 100 |
| Thought-Knot Seer + Thought-Knot Seer | 2 | 100 100 100 100 100 100 56 56 31 30 22 22 | all 100 | all 100 |
| Thought-Knot Seer + Eldrazi Linebreaker | 2 | 100 100 100 100 100 100 100 94 94 92 78 70 | all 100 | all 100 |
| Thought-Knot Seer + Sowing Mycospawn | 2 | 100 100 100 100 100 57 57 31 30 22 22 6 | all 100 | all 100 |
| Thought-Knot Seer + Sire of Seven Deaths | 2 | 100 100 100 100 100 100 100 100 100 57 57 32 | all 100 | all 100 |
| Thought-Knot Seer + Echoes of Eternity | 2 | 100 100 75 75 42 42 38 38 37 37 37 37 | 100 100 100 100 100 100 95 95 94 94 93 93 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Thought-Knot Seer + Devourer of Destiny | 2 | 100 100 100 100 100 100 100 100 56 56 31 29 | all 100 | all 100 |
| Eldrazi Linebreaker + Eldrazi Linebreaker | 2 | 100 100 100 100 100 100 100 100 95 95 95 95 | all 100 | all 100 |
| Eldrazi Linebreaker + Sowing Mycospawn | 2 | 100 100 100 100 100 100 95 94 92 78 71 46 | all 100 | all 100 |
| Eldrazi Linebreaker + Sire of Seven Deaths | 2 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 | all 100 |
| Eldrazi Linebreaker + Echoes of Eternity | 2 | 100 100 100 95 95 94 94 93 93 93 93 91 | 100 100 100 100 100 100 100 100 99 99 99 99 | all 100 |
| Eldrazi Linebreaker + Devourer of Destiny | 2 | 100 100 100 100 100 100 100 100 100 95 95 93 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 2 | 100 100 100 100 57 57 32 30 22 21 6 5 | 100 100 100 100 100 100 100 100 100 100 93 93 | all 100 |
| Sowing Mycospawn + Sire of Seven Deaths | 2 | 100 100 100 100 100 100 100 100 56 56 30 29 | all 100 | all 100 |
| Sowing Mycospawn + Echoes of Eternity | 2 | 100 74 74 41 41 37 37 37 37 37 37 37 | 100 100 100 100 95 95 94 94 94 94 92 92 | 100 100 100 100 100 100 100 99 99 99 99 99 |
| Sowing Mycospawn + Devourer of Destiny | 2 | 100 100 100 100 100 100 100 56 56 30 29 21 | all 100 | all 100 |
| Sire of Seven Deaths + Sire of Seven Deaths | 2 | all 100 | all 100 | all 100 |
| Sire of Seven Deaths + Echoes of Eternity | 2 | 100 100 100 100 100 74 74 41 41 37 37 37 | all 100 | all 100 |
| Sire of Seven Deaths + Devourer of Destiny | 2 | 100 100 100 100 100 100 100 100 100 100 100 57 | all 100 | all 100 |
| Echoes of Eternity + Echoes of Eternity | 2 | 55 55 55 55 55 55 55 39 39 39 39 39 | 96 96 96 96 95 95 95 94 94 94 85 85 | 99 99 99 99 99 99 99 99 99 99 98 98 |
| Echoes of Eternity + Devourer of Destiny | 2 | 100 100 100 100 73 73 42 42 37 37 37 37 | 100 100 100 100 100 100 100 100 100 100 95 95 | all 100 |
| Devourer of Destiny + Devourer of Destiny | 2 | 100 100 100 100 100 100 100 100 100 100 56 56 | all 100 | all 100 |
| It That Heralds the End + It That Heralds the End | 3 | 100 100 100 100 57 57 38 37 30 29 28 27 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| It That Heralds the End + Glaring Fleshraker | 3 | 100 100 100 99 98 90 84 77 73 64 61 52 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| It That Heralds the End + Faceless Agent | 3 | 100 100 100 60 60 40 39 30 29 27 18 14 | 100 100 100 100 100 100 100 100 98 98 98 97 | all 100 |
| It That Heralds the End + Thought-Knot Seer | 3 | 100 100 100 100 100 62 62 40 39 31 30 28 | all 100 | all 100 |
| It That Heralds the End + Eldrazi Linebreaker | 3 | 100 100 100 100 100 100 99 99 97 97 93 89 | all 100 | all 100 |
| It That Heralds the End + Sowing Mycospawn | 3 | 100 100 100 100 62 62 40 39 31 30 28 19 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| It That Heralds the End + Sire of Seven Deaths | 3 | 100 100 100 100 100 100 100 100 61 61 39 38 | all 100 | all 100 |
| It That Heralds the End + Echoes of Eternity | 3 | 73 73 54 54 51 51 51 51 51 51 51 51 | 100 100 98 98 98 98 98 98 98 98 96 96 | 100 100 100 100 100 100 99 99 99 99 99 99 |
| It That Heralds the End + Devourer of Destiny | 3 | 100 100 100 100 100 100 100 62 62 41 40 31 | all 100 | all 100 |
| Glaring Fleshraker + Glaring Fleshraker | 3 | 100 100 99 99 99 99 97 97 87 87 86 85 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Glaring Fleshraker + Faceless Agent | 3 | 100 100 98 97 84 83 75 72 65 60 50 43 | 100 100 100 100 100 100 100 99 99 99 98 98 | all 100 |
| Glaring Fleshraker + Thought-Knot Seer | 3 | 100 100 100 100 98 97 85 84 76 73 66 61 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Glaring Fleshraker + Eldrazi Linebreaker | 3 | 100 100 100 100 100 99 99 99 98 98 98 96 | all 100 | all 100 |
| Glaring Fleshraker + Sowing Mycospawn | 3 | 100 100 100 99 97 85 84 77 74 66 61 53 | 100 100 100 100 100 100 100 100 100 99 99 99 | all 100 |
| Glaring Fleshraker + Sire of Seven Deaths | 3 | 100 100 100 100 100 100 100 99 97 86 85 77 | all 100 | all 100 |
| Glaring Fleshraker + Echoes of Eternity | 3 | 99 99 99 99 98 98 98 98 89 89 84 84 | 100 100 100 100 100 100 99 99 99 99 99 99 | all 100 |
| Glaring Fleshraker + Devourer of Destiny | 3 | 100 100 100 100 100 100 99 98 87 86 78 75 | all 100 | all 100 |
| Faceless Agent + Faceless Agent | 3 | 100 100 64 64 41 40 30 29 18 16 12 11 | 100 100 100 100 100 100 95 95 94 91 82 82 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Faceless Agent + Thought-Knot Seer | 3 | 100 100 100 100 65 65 42 41 30 29 19 17 | 100 100 100 100 100 100 100 100 100 100 96 96 | all 100 |
| Faceless Agent + Eldrazi Linebreaker | 3 | 100 100 100 100 100 99 98 97 92 87 73 69 | all 100 | all 100 |
| Faceless Agent + Sowing Mycospawn | 3 | 100 100 100 64 64 42 41 30 29 19 17 13 | 100 100 100 100 100 100 100 100 96 96 94 92 | all 100 |
| Faceless Agent + Sire of Seven Deaths | 3 | 100 100 100 100 100 100 100 64 64 41 40 30 | all 100 | all 100 |
| Faceless Agent + Echoes of Eternity | 3 | 77 77 55 55 51 51 51 51 51 51 51 51 | 100 100 97 97 97 97 97 97 96 96 92 92 | 100 100 100 100 99 99 99 99 99 99 99 99 |
| Faceless Agent + Devourer of Destiny | 3 | 100 100 100 100 100 100 65 65 43 42 31 30 | all 100 | all 100 |
| Thought-Knot Seer + Thought-Knot Seer | 3 | 100 100 100 100 100 100 66 66 44 42 32 31 | all 100 | all 100 |
| Thought-Knot Seer + Eldrazi Linebreaker | 3 | 100 100 100 100 100 100 100 98 98 97 91 86 | all 100 | all 100 |
| Thought-Knot Seer + Sowing Mycospawn | 3 | 100 100 100 100 100 65 65 42 41 31 30 21 | all 100 | all 100 |
| Thought-Knot Seer + Sire of Seven Deaths | 3 | 100 100 100 100 100 100 100 100 100 65 65 43 | all 100 | all 100 |
| Thought-Knot Seer + Echoes of Eternity | 3 | 100 100 78 78 57 57 52 52 52 52 52 52 | 100 100 100 100 100 100 97 97 97 97 97 97 | all 100 |
| Thought-Knot Seer + Devourer of Destiny | 3 | 100 100 100 100 100 100 100 100 67 67 44 43 | all 100 | all 100 |
| Eldrazi Linebreaker + Eldrazi Linebreaker | 3 | 100 100 100 100 100 100 100 100 98 98 98 98 | all 100 | all 100 |
| Eldrazi Linebreaker + Sowing Mycospawn | 3 | 100 100 100 100 100 100 98 98 97 92 87 74 | all 100 | all 100 |
| Eldrazi Linebreaker + Sire of Seven Deaths | 3 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 | all 100 |
| Eldrazi Linebreaker + Echoes of Eternity | 3 | 100 100 100 98 98 97 97 97 97 97 97 97 | all 100 | all 100 |
| Eldrazi Linebreaker + Devourer of Destiny | 3 | 100 100 100 100 100 100 100 100 100 98 98 97 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 3 | 100 100 100 100 65 65 42 41 30 30 20 17 | 100 100 100 100 100 100 100 100 100 100 96 96 | all 100 |
| Sowing Mycospawn + Sire of Seven Deaths | 3 | 100 100 100 100 100 100 100 100 67 67 43 42 | all 100 | all 100 |
| Sowing Mycospawn + Echoes of Eternity | 3 | 100 79 79 57 57 52 52 52 52 52 52 52 | 100 100 100 100 98 98 97 97 97 97 96 96 | 100 100 100 100 100 100 100 100 100 99 99 99 |
| Sowing Mycospawn + Devourer of Destiny | 3 | 100 100 100 100 100 100 100 66 66 44 43 33 | all 100 | all 100 |
| Sire of Seven Deaths + Sire of Seven Deaths | 3 | all 100 | all 100 | all 100 |
| Sire of Seven Deaths + Echoes of Eternity | 3 | 100 100 100 100 100 78 78 57 57 52 52 51 | all 100 | all 100 |
| Sire of Seven Deaths + Devourer of Destiny | 3 | 100 100 100 100 100 100 100 100 100 100 100 66 | all 100 | all 100 |
| Echoes of Eternity + Echoes of Eternity | 3 | 63 63 63 63 63 63 63 56 56 56 56 56 | 98 98 98 98 98 98 98 97 97 97 93 93 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Echoes of Eternity + Devourer of Destiny | 3 | 100 100 100 100 78 78 57 57 52 52 52 52 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| Devourer of Destiny + Devourer of Destiny | 3 | 100 100 100 100 100 100 100 100 100 100 66 66 | all 100 | all 100 |
| It That Heralds the End + It That Heralds the End | 4 | 100 100 100 100 64 64 47 46 38 37 34 34 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| It That Heralds the End + Glaring Fleshraker | 4 | 100 100 100 100 99 94 91 87 84 78 75 67 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| It That Heralds the End + Faceless Agent | 4 | 100 100 100 67 67 47 47 37 36 33 30 26 | 100 100 100 100 100 100 100 100 99 99 98 98 | all 100 |
| It That Heralds the End + Thought-Knot Seer | 4 | 100 100 100 100 100 68 68 50 49 39 38 36 | all 100 | all 100 |
| It That Heralds the End + Eldrazi Linebreaker | 4 | 100 100 100 100 100 100 99 99 98 98 97 95 | all 100 | all 100 |
| It That Heralds the End + Sowing Mycospawn | 4 | 100 100 100 100 68 68 49 48 38 37 34 31 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| It That Heralds the End + Sire of Seven Deaths | 4 | 100 100 100 100 100 100 100 100 68 68 49 48 | all 100 | all 100 |
| It That Heralds the End + Echoes of Eternity | 4 | 77 77 64 64 60 60 60 60 59 59 59 59 | 100 100 99 99 99 99 99 99 99 99 98 98 | 100 100 100 100 100 100 100 100 99 99 99 99 |
| It That Heralds the End + Devourer of Destiny | 4 | 100 100 100 100 100 100 100 68 68 50 49 38 | all 100 | all 100 |
| Glaring Fleshraker + Glaring Fleshraker | 4 | 100 100 99 99 99 99 98 98 92 92 92 91 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Glaring Fleshraker + Faceless Agent | 4 | 100 100 99 98 90 90 84 83 78 73 66 59 | 100 100 100 100 100 100 100 99 99 99 99 98 | all 100 |
| Glaring Fleshraker + Thought-Knot Seer | 4 | 100 100 100 100 99 98 91 91 85 84 79 74 | 100 100 100 100 100 100 100 100 100 100 100 99 | all 100 |
| Glaring Fleshraker + Eldrazi Linebreaker | 4 | 100 100 100 100 100 100 99 99 99 99 99 98 | all 100 | all 100 |
| Glaring Fleshraker + Sowing Mycospawn | 4 | 100 100 100 99 98 91 90 85 84 78 74 67 | 100 100 100 100 100 100 100 100 100 99 99 99 | all 100 |
| Glaring Fleshraker + Sire of Seven Deaths | 4 | 100 100 100 100 100 100 100 99 98 92 91 86 | all 100 | all 100 |
| Glaring Fleshraker + Echoes of Eternity | 4 | 99 99 99 99 98 98 98 98 93 93 91 91 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Glaring Fleshraker + Devourer of Destiny | 4 | 100 100 100 100 100 100 99 98 92 92 86 84 | all 100 | all 100 |
| Faceless Agent + Faceless Agent | 4 | 100 100 69 69 49 48 36 35 30 28 24 22 | 100 100 100 100 100 100 97 97 97 95 91 90 | 100 100 100 100 100 100 100 100 100 100 99 99 |
| Faceless Agent + Thought-Knot Seer | 4 | 100 100 100 100 70 70 50 49 38 37 31 29 | 100 100 100 100 100 100 100 100 100 100 97 97 | all 100 |
| Faceless Agent + Eldrazi Linebreaker | 4 | 100 100 100 100 100 99 99 98 97 95 89 86 | all 100 | all 100 |
| Faceless Agent + Sowing Mycospawn | 4 | 100 100 100 71 71 51 50 38 37 31 29 24 | 100 100 100 100 100 100 100 100 97 97 97 96 | all 100 |
| Faceless Agent + Sire of Seven Deaths | 4 | 100 100 100 100 100 100 100 71 71 51 51 38 | all 100 | all 100 |
| Faceless Agent + Echoes of Eternity | 4 | 77 77 63 63 57 57 57 57 56 56 56 56 | 100 100 98 98 98 98 98 98 97 97 95 95 | 100 100 100 100 99 99 99 99 99 99 99 99 |
| Faceless Agent + Devourer of Destiny | 4 | 100 100 100 100 100 100 71 71 51 50 38 37 | all 100 | all 100 |
| Thought-Knot Seer + Thought-Knot Seer | 4 | 100 100 100 100 100 100 72 72 52 51 39 39 | all 100 | all 100 |
| Thought-Knot Seer + Eldrazi Linebreaker | 4 | 100 100 100 100 100 100 100 99 99 98 97 95 | all 100 | all 100 |
| Thought-Knot Seer + Sowing Mycospawn | 4 | 100 100 100 100 100 71 71 51 51 39 38 32 | all 100 | all 100 |
| Thought-Knot Seer + Sire of Seven Deaths | 4 | 100 100 100 100 100 100 100 100 100 72 72 52 | all 100 | all 100 |
| Thought-Knot Seer + Echoes of Eternity | 4 | 100 100 81 81 66 66 60 60 60 60 59 59 | 100 100 100 100 100 100 99 99 98 98 98 98 | all 100 |
| Thought-Knot Seer + Devourer of Destiny | 4 | 100 100 100 100 100 100 100 100 72 72 52 52 | all 100 | all 100 |
| Eldrazi Linebreaker + Eldrazi Linebreaker | 4 | 100 100 100 100 100 100 100 100 99 99 99 99 | all 100 | all 100 |
| Eldrazi Linebreaker + Sowing Mycospawn | 4 | 100 100 100 100 100 100 99 99 98 97 95 90 | all 100 | all 100 |
| Eldrazi Linebreaker + Sire of Seven Deaths | 4 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 | all 100 |
| Eldrazi Linebreaker + Echoes of Eternity | 4 | 100 100 100 99 99 98 98 98 98 98 98 98 | all 100 | all 100 |
| Eldrazi Linebreaker + Devourer of Destiny | 4 | 100 100 100 100 100 100 100 100 100 99 99 98 | all 100 | all 100 |
| Sowing Mycospawn + Sowing Mycospawn | 4 | 100 100 100 100 71 71 51 51 39 38 33 30 | 100 100 100 100 100 100 100 100 100 100 98 98 | all 100 |
| Sowing Mycospawn + Sire of Seven Deaths | 4 | 100 100 100 100 100 100 100 100 71 71 51 50 | all 100 | all 100 |
| Sowing Mycospawn + Echoes of Eternity | 4 | 100 80 80 66 66 60 60 59 59 59 59 59 | 100 100 100 100 98 98 98 98 98 98 97 97 | all 100 |
| Sowing Mycospawn + Devourer of Destiny | 4 | 100 100 100 100 100 100 100 72 72 52 51 39 | all 100 | all 100 |
| Sire of Seven Deaths + Sire of Seven Deaths | 4 | all 100 | all 100 | all 100 |
| Sire of Seven Deaths + Echoes of Eternity | 4 | 100 100 100 100 100 80 80 67 67 61 61 61 | all 100 | all 100 |
| Sire of Seven Deaths + Devourer of Destiny | 4 | 100 100 100 100 100 100 100 100 100 100 100 73 | all 100 | all 100 |
| Echoes of Eternity + Echoes of Eternity | 4 | 67 67 67 67 67 67 67 63 63 63 63 63 | 99 99 99 99 99 99 99 98 98 98 96 96 | all 100 |
| Echoes of Eternity + Devourer of Destiny | 4 | 100 100 100 100 81 81 67 67 61 61 61 61 | 100 100 100 100 100 100 100 100 100 100 99 99 | all 100 |
| Devourer of Destiny + Devourer of Destiny | 4 | 100 100 100 100 100 100 100 100 100 100 71 71 | all 100 | all 100 |
