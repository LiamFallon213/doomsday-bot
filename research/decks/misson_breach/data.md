# Misson Breach: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 1.4 million simulated games. This is game 1: post-board games, where they mulligan for hate or a counterspell, are in `post_board/data.md`. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `research/decks/misson_breach/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

Misson Storm - Dem (https://moxfield.com/decks/kUaiAY5myHuI25wtV39AlA), from Metaconfluence's tier list: 1 Thassa's Oracle, 4 Boomerang Basics, 3 Brain Freeze, 4 Force of Will, 4 Repeal, 4 Chrome Mox, 4 Engineered Explosives, 4 Experimental Synthesizer, 4 Mox Opal, 4 The One Ring, 4 Anthropological Mission, 4 Underworld Breach, 4 Ancient Tomb, 4 Fiery Islet, 4 Seat of the Synod, 4 Spirebluff Canal.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. Doomfish reads these straight from the games.

| Lands | Case | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 0 | normal | 14 14 14 14 14 14 14 14 14 14 14 14 | 22 22 22 22 22 22 22 22 22 22 22 22 | 36 36 36 36 36 36 36 36 36 36 36 36 |
| 1 | normal | 16 16 16 16 16 16 16 16 16 16 16 16 | 32 32 32 32 32 32 32 32 32 32 32 32 | 53 53 53 53 53 53 53 53 53 53 53 53 |
| 2 | normal | 27 27 27 27 27 27 27 27 27 27 27 27 | 53 53 53 53 53 53 53 53 53 53 53 53 | 73 73 73 73 73 73 73 73 73 73 73 73 |
| 3 | normal | 49 49 49 49 49 49 49 49 49 49 49 49 | 72 72 72 72 72 72 72 72 72 72 72 72 | 84 84 84 84 84 84 84 84 84 84 84 84 |
| 4 | normal | 69 69 69 69 69 69 69 69 69 69 69 69 | 84 84 84 84 84 84 84 84 84 84 84 84 | 90 90 90 90 90 90 90 90 90 90 90 90 |
| 0 | their best creature is gone | 14 14 14 14 14 14 14 14 14 14 14 14 | 22 22 22 22 22 22 22 22 22 22 22 22 | 36 36 36 36 36 36 36 36 36 36 36 36 |
| 1 | their best creature is gone | 16 16 16 16 16 16 16 16 16 16 16 16 | 32 32 32 32 32 32 32 32 32 32 32 32 | 53 53 53 53 53 53 53 53 53 53 53 53 |
| 2 | their best creature is gone | 27 27 27 27 27 27 27 27 27 27 27 27 | 53 53 53 53 53 53 53 53 53 53 53 53 | 73 73 73 73 73 73 73 73 73 73 73 73 |
| 3 | their best creature is gone | 49 49 49 49 49 49 49 49 49 49 49 49 | 72 72 72 72 72 72 72 72 72 72 72 72 | 84 84 84 84 84 84 84 84 84 84 84 84 |
| 4 | their best creature is gone | 70 70 70 70 70 70 70 70 70 70 70 70 | 83 83 83 83 83 83 83 83 83 83 83 83 | 90 90 90 90 90 90 90 90 90 90 90 90 |
| 0 | their best two are gone | 14 14 14 14 14 14 14 14 14 14 14 14 | 22 22 22 22 22 22 22 22 22 22 22 22 | 36 36 36 36 36 36 36 36 36 36 36 36 |
| 1 | their best two are gone | 16 16 16 16 16 16 16 16 16 16 16 16 | 32 32 32 32 32 32 32 32 32 32 32 32 | 53 53 53 53 53 53 53 53 53 53 53 53 |
| 2 | their best two are gone | 27 27 27 27 27 27 27 27 27 27 27 27 | 53 53 53 53 53 53 53 53 53 53 53 53 | 73 73 73 73 73 73 73 73 73 73 73 73 |
| 3 | their best two are gone | 49 49 49 49 49 49 49 49 49 49 49 49 | 72 72 72 72 72 72 72 72 72 72 72 72 | 84 84 84 84 84 84 84 84 84 84 84 84 |
| 4 | their best two are gone | 69 69 69 69 69 69 69 69 69 69 69 69 | 83 83 83 83 83 83 83 83 83 83 83 83 | 90 90 90 90 90 90 90 90 90 90 90 90 |

What Doomfish ends up using, after the judgement calls below:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 14 14 14 14 14 14 14 14 14 14 14 14 | 22 22 22 22 22 22 22 22 22 22 22 22 | 36 36 36 36 36 36 36 36 36 36 36 36 |
| 1 | 16 16 16 16 16 16 16 16 16 16 16 16 | 32 32 32 32 32 32 32 32 32 32 32 32 | 53 53 53 53 53 53 53 53 53 53 53 53 |
| 2 | 27 27 27 27 27 27 27 27 27 27 27 27 | 53 53 53 53 53 53 53 53 53 53 53 53 | 73 73 73 73 73 73 73 73 73 73 73 73 |
| 3 | 49 49 49 49 49 49 49 49 49 49 49 49 | 72 72 72 72 72 72 72 72 72 72 72 72 | 84 84 84 84 84 84 84 84 84 84 84 84 |
| 4 | 69 69 69 69 69 69 69 69 69 69 69 69 | 84 84 84 84 84 84 84 84 84 84 84 84 | 90 90 90 90 90 90 90 90 90 90 90 90 |

### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold 6.9, 5.5, 4.6, 4.5, 5.3 cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.

|  | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card over the average | 1.0, 0.95, 1.22, 1.57 | 0.95, 1.0, 1.22, 1.49 | 1.0, 1.0, 1.28, 1.49 |

### If you aim Thought Scour at them

It puts two more cards in their graveyard. These are the same games with and without those cards, right after Doomsday: how often they've killed you, in percent. The full data is in `scour.csv`.

| Game | Your life | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| 1 | 4 | 27.1 to 27.8 | 48.4 to 49.4 | 67.0 to 68.2 |
| 1 | 6 | 27.1 to 27.8 | 48.4 to 49.4 | 67.0 to 68.2 |
| 1 | 8 | 27.1 to 27.8 | 48.4 to 49.4 | 67.0 to 68.2 |
| 1 | 11 | 27.1 to 27.8 | 48.4 to 49.4 | 67.0 to 68.2 |
| post-board | 4 | 21.9 to 22.1 | 46.6 to 46.9 | 67.2 to 67.4 |
| post-board | 6 | 21.4 to 21.7 | 39.7 to 40.1 | 62.2 to 62.5 |
| post-board | 8 | 21.4 to 21.7 | 38.4 to 38.8 | 56.4 to 56.9 |
| post-board | 11 | 21.4 to 21.7 | 38.0 to 38.4 | 55.0 to 55.5 |

## When you list their board

With three or fewer permanents that hurt you, Doomfish uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds

Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|

### What multiplies the odds on a board you list

With 1, 2, 3 and 4 or more lands. 1 means no change.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| each card in hand after four | 1.34 | 1.46 | 1.53 |

## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Force of Will | 34, 39, 37, 44, 60 | 34, 36, 38, 49, 66 | 32, 39, 45, 55, 68 | 36, 46, 51, 58, 70 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0, 0 | 11, 10, 17, 27, 36 | 14, 20, 30, 39, 45 | 21, 31, 40, 45, 50 |
| Brain Freeze | 0, 16, 43, 51, 64 | 3, 26, 30, 28, 41 | 20, 24, 23, 27, 41 | 20, 20, 23, 28, 42 |
| Bounce | 0, 2, 9, 8, 9 | 1, 9, 10, 13, 19 | 10, 10, 12, 17, 22 | 10, 12, 15, 18, 23 |


And how often they can still cast that removal after a turn spent killing you as fast as they can (`open.csv`):

| Card | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|
| Bounce | 0, 1, 4, 14, 38 | 0, 2, 10, 26, 41 | 2, 7, 22, 37, 44 |
| Bounce, post-board | 0, 0, 2, 9, 22 | 0, 1, 5, 13, 24 | 1, 4, 11, 20, 33 |

They could have stopped Doomsday itself in 42% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones Doomfish uses.

## Judgement calls (not simulated)

- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.
- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards.
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH`).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in weights.py).
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.

## What the simulation leaves out

- You don't do anything: your own removal, discard and blockers aren't in it.
- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.
- Bowmasters pings from cards you draw aren't here. Doomfish counts them if Bowmasters is already in play.
- Brain Freeze kills you with one other spell that turn: two copies mill the five cards you have left. It also counts Underworld Breach with Brain Freeze in their graveyard. This is nearly all of their clock.
- They can also cast Brain Freeze on your own turn, when your spells add to its count. That isn't in the clock: Doomfish counts it like any other card they might have.

## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"Misson Breach": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "Misson Breach" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.

| Turns they'd had | They went | Mana | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|
| 0 | second | taps out | all 14 | all 22 | all 36 |
| 1 | second | taps out | all 16 | all 33 | all 56 |
| 2 | second | taps out | all 27 | all 54 | all 74 |
| 3 | second | taps out | all 49 | all 72 | all 84 |
| 4 | second | taps out | all 68 | all 83 | all 91 |
| 0 | first | taps out | all 14 | all 22 | all 36 |
| 1 | first | taps out | all 13 | all 26 | all 47 |
| 2 | first | taps out | all 21 | all 44 | all 65 |
| 3 | first | taps out | all 39 | all 63 | all 78 |
| 4 | first | taps out | all 57 | all 76 | all 86 |

## Data 2: set boards

These permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 11 | all 22 | all 36 |
| nothing | 2 | all 24 | all 47 | all 66 |
| nothing | 3 | all 41 | all 69 | all 84 |
| nothing | 4 | all 59 | all 81 | all 91 |
