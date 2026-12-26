# Dimir Reanimator: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about 21 million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that Reanimator has done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data goes from 1 to 20 damage, over 1 to 4 turns, for 3,276 rows. It's `research/reanimator_clock.csv` in the doomsday-bot repo. Which cards they have is in `reanimator_cards.csv`, next to it.

## The deck

Dimir Reanimator - Muxus (https://moxfield.com/decks/75nm6ymfAUWONYNjhmjCjw), from Metaconfluence's tier list: 1 Atraxa, Grand Unifier, 4 Deathrite Shaman, 4 Hydroponics Architect, 2 Orcish Bowmasters, 2 Ponder, 4 Reanimate, 2 Treasure Cruise, 4 Brainstorm, 4 Daze, 4 Entomb, 4 Fatal Push, 4 Force of Will, 1 Mystical Tutor, 1 Breeding Pool, 1 Flooded Strand, 1 Island, 4 Misty Rainforest, 4 Polluted Delta, 3 Strip Mine, 1 Swamp, 1 Undercity Sewers, 4 Watery Grave.

## How the solver uses the weights

    need   = your life + what slows them down - the damage their board does by itself
    killed = the chance they find that much more, from the "finds" tables

"The damage their board does" is added up card by card, plus the extras for cards that work together. If you haven't said what they have in play, it uses the "typical" table instead. That table never has Atraxa in play already, because you'd see her: list her if she is.

## The weights now

### Damage from each permanent

| In play | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Deathrite Shaman | 1.9 | 3.0 | 3.9 |
| Hydroponics Architect | 1.0 | 2.0 | 3.0 |
| Orcish Bowmasters | 2.0 | 3.9 | 5.5 |
| Atraxa, Grand Unifier | 7.0 | 14.0 | 21.0 |
| Each card in hand after four | 0.0 | 0.4 | 0.5 |

### Extra damage for cards that work together

| Together | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| Deathrite Shaman, each land after the first | 0.0 | 0.0 | 0.0 |
| Two Deathrite Shamans with one land | -0.9 | -0.9 | -0.9 |

### Modifiers: damage they lose

The four numbers are for 1, 2, 3 and 4 or more lands. Below zero means they do more.

| When | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| holds up Fatal Push (you don't know their board) | 0.0, 0.5, 0.4, 0.3 | 1.0, 1.1, 0.9, 0.8 | 1.7, 1.7, 1.4, 1.2 |
| post-board (you don't know their board) | 0.0, -0.3, -0.7, -0.8 | -0.4, -1.0, -1.6, -1.7 | -1.0, -1.6, -1.9, -1.9 |
| their best creature is gone (you don't know their board) | 0.0, 1.7, 1.6, 1.6 | 2.0, 2.7, 2.7, 2.7 | 2.9, 3.7, 3.8, 3.8 |
| their best two are gone (you don't know their board) | 0.0, 2.8, 3.0, 3.0 | 2.0, 4.6, 4.9, 4.9 | 2.8, 6.1, 6.9, 7.0 |
| you have a blocker (you don't know their board) | 0.0, 0.6, 0.7, 0.7 | 0.6, 1.1, 1.5, 1.6 | 1.2, 1.8, 2.1, 2.2 |
| holds up Fatal Push (you can see their board) | 0.0, 0.0, 0.0, 0.0 | 0.0, 0.0, 0.0, 0.0 | 0.0, 0.0, 0.0, 0.0 |
| post-board (you can see their board) | -0.1, -0.2, -0.2, -0.2 | -0.8, -0.9, -1.0, -1.1 | -1.1, -1.3, -1.2, -1.1 |
| you have a blocker (you can see their board) | 0.8, 0.7, 0.7, 0.7 | 0.5, 0.4, 0.5, 0.4 | 1.2, 1.2, 1.2, 1.2 |

### Finds: how often they get 0, 1, 2, ... 12 more damage than the board does

| Board | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | 100 11 0 0 0 0 0 0 0 0 0 0 0 | 100 68 49 23 8 7 6 6 3 1 0 0 0 | 100 84 78 66 55 43 32 25 18 15 11 9 8 |
| nothing | 2 | 100 20 0 0 0 0 0 0 0 0 0 0 0 | 100 77 61 42 23 17 14 14 10 6 3 0 0 | 100 88 85 74 69 58 48 40 33 29 23 20 18 |
| nothing | 3 | 100 22 0 0 0 0 0 0 0 0 0 0 0 | 100 81 67 49 33 26 20 19 17 15 9 3 1 | 100 91 88 79 74 65 56 49 43 39 33 29 26 |
| nothing | 4 | 100 25 1 0 0 0 0 0 0 0 0 0 0 | 100 84 71 55 40 32 26 24 22 20 14 8 5 | 100 92 89 81 77 68 60 54 48 45 39 36 32 |
| one creature | 1 | 98 9 2 0 0 0 0 0 0 0 0 0 0 | 100 72 48 22 11 9 8 7 3 1 0 0 0 | 100 90 81 69 57 45 35 28 21 17 13 11 10 |
| one creature | 2 | 100 17 3 0 0 0 0 0 0 0 0 0 0 | 100 82 63 42 27 19 16 15 10 7 3 1 0 | 100 93 87 78 70 60 51 43 36 31 26 23 20 |
| one creature | 3 | 100 20 4 0 0 0 0 0 0 0 0 0 0 | 100 85 69 50 36 26 22 20 18 15 9 4 1 | 100 95 90 82 76 67 59 52 45 41 36 32 28 |
| one creature | 4 | 100 23 5 0 0 0 0 0 0 0 0 0 0 | 100 87 72 55 42 33 28 25 23 21 15 9 5 | 100 95 91 84 78 70 63 56 50 46 41 38 35 |
| more creatures | 1 | 98 10 1 0 0 0 0 0 0 0 0 0 0 | 100 74 45 22 13 10 9 7 4 1 0 0 0 | 100 95 83 72 58 46 36 29 24 19 16 13 11 |
| more creatures | 2 | 98 13 2 0 0 0 0 0 0 0 0 0 0 | 100 83 61 39 26 20 17 15 10 6 3 1 0 | 100 96 89 80 70 60 50 44 37 32 28 24 22 |
| more creatures | 3 | 98 15 3 0 0 0 0 0 0 0 0 0 0 | 100 85 67 48 34 27 23 21 18 14 8 4 1 | 100 97 91 84 75 67 58 52 46 42 38 34 30 |
| more creatures | 4 | 99 18 5 0 0 0 0 0 0 0 0 0 0 | 100 87 71 54 41 33 28 26 24 21 15 9 4 | 100 97 92 86 78 71 63 57 52 47 44 40 37 |
| Atraxa | 1 | 100 9 1 0 0 0 0 0 0 0 0 0 0 | 100 73 45 17 1 1 0 0 0 0 0 0 0 | 100 60 36 22 13 8 5 3 2 1 1 0 0 |
| Atraxa | 2 | 100 15 3 0 0 0 0 0 0 0 0 0 0 | 100 80 57 35 11 4 0 0 0 0 0 0 0 | 100 60 36 22 13 8 5 3 2 1 1 0 0 |
| Atraxa | 3 | 100 18 4 0 0 0 0 0 0 0 0 0 0 | 100 81 60 41 18 9 2 1 1 0 0 0 0 | 100 60 36 22 13 8 5 3 2 1 1 0 0 |
| Atraxa | 4 | 100 20 5 0 0 0 0 0 0 0 0 0 0 | 100 82 62 43 21 12 4 2 1 1 1 0 0 | 100 60 36 22 13 8 5 3 2 1 1 0 0 |

### Typical: when you don't know their board (3 to 14 life)

Before the judgement calls below.

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 1 | 6 3 0 0 0 0 0 0 0 0 0 0 | 75 57 42 28 22 17 12 6 2 0 0 0 | 94 88 84 74 65 56 48 41 34 30 26 23 |
| 2 | 49 27 10 2 0 0 0 0 0 0 0 0 | 89 83 70 61 48 39 29 22 15 10 7 4 | 97 94 91 87 81 77 69 63 57 50 44 39 |
| 3 | 67 43 23 10 3 1 0 0 0 0 0 0 | 93 88 78 70 58 50 39 33 25 20 15 11 | 98 96 94 91 86 81 76 70 64 58 52 47 |
| 4 | 72 49 27 12 5 1 0 0 0 0 0 0 | 95 90 82 74 63 54 43 36 28 23 18 14 | 99 97 95 93 88 84 79 74 68 62 56 51 |

What the solver ends up using, after them:

| Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 1 | 6 3 0 0 0 0 0 0 0 0 0 0 | 61 45 33 23 18 13 8 3 1 0 0 0 | 86 78 72 63 55 47 40 35 29 26 23 20 |
| 2 | 36 18 6 1 0 0 0 0 0 0 0 0 | 78 69 58 49 38 30 22 16 11 7 5 3 | 90 87 82 77 71 66 59 53 48 42 37 33 |
| 3 | 53 32 17 7 2 1 0 0 0 0 0 0 | 84 77 67 58 49 41 32 26 20 15 11 8 | 93 90 86 82 77 72 66 61 55 50 45 40 |
| 4 | 58 38 20 9 3 1 0 0 0 0 0 0 | 87 80 72 63 53 44 36 29 23 19 14 11 | 94 92 89 85 80 75 70 65 59 54 48 44 |

### Cards: how often they have each one for you

In percent, with 1, 2, 3, and 4 or more lands, from millions more games. Strip Mine and Reanimate (on an Oracle in your graveyard) count once they've had a turn to use them. The others have to be in their hand, with what they need: another blue card to exile for Force of Will, an Island for Daze, black mana for Fatal Push (Kill). Games where Atraxa is already in play don't count.

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Strip Mine | 0, 0, 0, 0 | 32, 28, 25, 29 | 40, 35, 35, 39 | 47, 44, 44, 48 |
| Force of Will | 39, 43, 46, 49 | 51, 55, 59, 63 | 61, 65, 70, 73 | 69, 74, 78, 81 |
| Daze | 37, 46, 52, 58 | 47, 56, 62, 67 | 58, 65, 70, 75 | 67, 73, 77, 81 |
| Kill | 33, 40, 47, 53 | 39, 47, 56, 62 | 47, 57, 65, 70 | 57, 66, 72, 77 |
| Orcish Bowmasters | 27, 11, 2, 1 | 19, 6, 3, 3 | 12, 4, 2, 2 | 7, 3, 2, 1 |
| Reanimate | 0, 0, 0, 0 | 47, 50, 52, 53 | 57, 60, 62, 62 | 66, 68, 69, 70 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0 | 26, 6, 7, 9 | 33, 13, 17, 20 | 40, 22, 27, 32 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0 | 27, 27, 29, 28 | 42, 43, 47, 48 | 54, 57, 61, 64 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0 | 17, 18, 19, 21 | 33, 35, 37, 39 | 48, 49, 51, 53 |

Post-board:

| Card | Now | After 1 turn | After 2 turns | After 3 turns |
|---|---|---|---|---|
| Strip Mine | 0, 0, 0, 0 | 32, 28, 25, 28 | 40, 36, 33, 37 | 46, 43, 41, 44 |
| Force of Will | 39, 46, 49, 52 | 52, 56, 60, 64 | 61, 66, 70, 72 | 70, 74, 77, 79 |
| Daze | 37, 44, 50, 55 | 42, 51, 57, 60 | 50, 58, 63, 66 | 57, 65, 69, 72 |
| Orcish Bowmasters | 46, 23, 6, 0 | 34, 11, 3, 1 | 19, 5, 2, 1 | 9, 3, 1, 0 |
| Reanimate | 0, 0, 0, 0 | 47, 48, 52, 52 | 56, 59, 60, 59 | 65, 66, 67, 66 |
| Stern Scolding | 33, 39, 45, 51 | 51, 54, 58, 62 | 62, 65, 68, 70 | 70, 72, 75, 77 |
| Strip Mine, used as soon as they can | 0, 0, 0, 0 | 26, 6, 6, 7 | 33, 12, 13, 16 | 39, 19, 21, 25 |
| Force of Will, if they couldn't stop Doomsday | 0, 0, 0, 0 | 26, 26, 29, 29 | 41, 43, 47, 48 | 53, 56, 61, 62 |
| Daze, if they couldn't stop Doomsday | 0, 0, 0, 0 | 14, 14, 14, 13 | 26, 26, 27, 27 | 37, 38, 39, 39 |

They could have stopped Doomsday itself with Force of Will or Daze in 66% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses (see the judgement calls).

They have a Deathrite Shaman and green mana, so it can exile an Oracle from your graveyard, in 1, 24, 42, 51% of games when Doomsday resolves (1, 2, 3, and 4 or more lands).

## Judgement calls (not simulated)

- They fire off Strip Mine as soon as they can 50% of the time, and otherwise still have it (`STRIP_USED` in clock.py). The solver mixes the two Strip Mine tables that way.
- They never let Doomsday resolve if they can help it (Liam), so if it did, they had no Force of Will or Daze they could use. The plain Daze row is for when you had a land left to pay for it: then Daze couldn't have stopped Doomsday, and they could still be holding it. On an upkeep or end step board, they've had one turn more than you've given them (`STOPS_DOOMSDAY` in odds.py).
- They play around you by keeping a mana up for Fatal Push 25% of the time (`HOLDS_UP` in clock.py).
- When you don't say what they have, you've dealt with none of their creatures 70% of the time, one 25%, and two 5% (`DEALT_WITH` in clock.py).
- Doomsday resolves after 1, 2, 3 or 4 of their turns 20%, 35%, 30%, 15% of the time (`WHEN` in fit.py). It only affects the typical and cards tables.
- At least a 2% chance of surviving the first turn is always left, and half that for each turn after.
- Post-board, they swap 4 Fatal Push and 2 Treasure Cruise for 4 Stern Scolding and 2 Orcish Bowmasters. Nobody has checked that against real sideboarding.

## What the simulation leaves out

- You don't do anything. Your own removal, discard and blockers aren't in it, apart from the "dealt with" and "blocker" cases. If you have a way to stop a creature, you're a bit safer than this says.
- They play well for speed: each turn they pick the play that does the most damage, or builds the most if they can't kill you.
- Bowmasters pings from cards you draw during your line aren't in these numbers. The solver counts them if Bowmasters is already in play, but not one they flash in.
- Life you pay during the line isn't in these numbers. The solver looks up the lower life total when you pay before giving them a turn.
- Strip Mine is only played as a land here. The solver plays out Strip Mine on your lands separately, as its own cost.
- They only Entomb and Reanimate Atraxa. They could also Reanimate a creature that died, or Entomb something else when she's stuck in their hand.
- They never use Force of Will, Daze or Fatal Push during the simulated turns, so they hold those a bit more often here than in a real game.
- A Deathrite Shaman they play while you're waiting could exile an Oracle from your graveyard a turn later. The solver only plays that out for one that's already in play.
- Daze never returns one of their Islands, so they aren't slowed down by it.

## Changing the weights

In the repo: edit `doomsday_bot/clock_weights.py`, then run `python research/fit.py reanimator --check` to see how far the new weights are from this data. `python research/fit.py reanimator --write` fits them again from scratch. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`. By hand: work out `need` for a board below, look it up in the finds table, and compare it with the board's own row.

How far the weights are from the simulated boards below, on average, in points at 4 to 12 life:

| Their permanents | 1 turn | 2 turns | 3 turns |
|---|---|---|---|
| 0 | 0.0 | 0.2 | 0.2 |
| 1 | 0.4 | 1.4 | 1.2 |
| 2 | 1.3 | 1.6 | 0.9 |
| 3 | 1.8 | 1.0 | 0.1 |

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life.

| Turns they'd had | They went | Mana | Post-board | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 0 | second | taps out | no | all 0 | all 0 | 76 57 41 27 22 18 13 6 1 0 0 0 |
| 1 | second | taps out | no | all 0 | 76 57 41 27 22 17 13 6 1 0 0 0 | 94 90 85 76 67 58 50 42 35 31 27 25 |
| 2 | second | taps out | no | 48 25 7 1 0 0 0 0 0 0 0 0 | 90 84 71 61 48 39 29 21 14 10 6 4 | 98 95 92 89 83 78 71 65 58 51 45 40 |
| 3 | second | taps out | no | 70 47 25 11 3 1 0 0 0 0 0 0 | 94 90 82 74 63 54 43 36 27 22 16 12 | 99 97 95 93 89 85 80 74 69 63 57 52 |
| 4 | second | taps out | no | 79 59 37 19 8 3 1 0 0 0 0 0 | 96 93 87 80 71 62 52 44 35 29 22 18 | 99 98 97 95 92 89 85 81 75 70 64 59 |
| 0 | first | taps out | no | all 0 | all 0 | 75 57 41 27 22 17 13 6 1 0 0 0 |
| 1 | first | taps out | no | all 0 | 71 50 34 22 18 13 10 4 1 0 0 0 | 92 86 80 68 59 49 41 34 28 25 22 20 |
| 2 | first | taps out | no | 40 19 5 0 0 0 0 0 0 0 0 0 | 86 78 64 53 40 30 22 15 10 6 4 2 | 96 92 89 84 76 71 62 55 48 42 36 31 |
| 3 | first | taps out | no | 62 38 18 6 2 0 0 0 0 0 0 0 | 91 86 75 66 53 45 34 27 20 15 11 7 | 98 95 92 89 83 78 72 66 59 53 47 42 |
| 4 | first | taps out | no | 73 50 28 13 4 1 0 0 0 0 0 0 | 94 90 82 74 63 54 43 35 27 21 16 12 | 99 97 95 92 88 84 79 73 67 61 55 49 |
| 0 | second | holds Fatal Push | no | all 0 | all 0 | 52 39 29 20 17 13 9 4 1 0 0 0 |
| 1 | second | holds Fatal Push | no | all 0 | 52 39 29 20 17 13 9 4 1 0 0 0 | 84 75 67 58 51 44 38 32 27 23 21 19 |
| 2 | second | holds Fatal Push | no | 32 16 5 0 0 0 0 0 0 0 0 0 | 80 68 57 46 36 29 22 16 10 6 4 2 | 93 89 85 79 72 66 59 52 46 41 36 32 |
| 3 | second | holds Fatal Push | no | 59 38 19 7 2 1 0 0 0 0 0 0 | 88 82 73 64 53 45 35 28 21 16 11 8 | 95 93 90 87 82 78 72 66 60 54 48 43 |
| 4 | second | holds Fatal Push | no | 72 52 31 15 6 2 0 0 0 0 0 0 | 92 88 81 74 64 56 45 37 29 23 18 13 | 97 95 94 92 88 84 80 75 69 64 58 52 |
| 0 | first | holds Fatal Push | no | all 0 | all 0 | 52 39 29 20 17 13 9 4 1 0 0 0 |
| 1 | first | holds Fatal Push | no | all 0 | 51 36 26 17 14 10 7 3 1 0 0 0 | 81 71 63 53 46 38 32 27 22 19 17 16 |
| 2 | first | holds Fatal Push | no | 29 14 3 0 0 0 0 0 0 0 0 0 | 75 64 51 41 31 24 17 12 8 5 3 1 | 90 84 80 73 65 59 51 45 39 34 29 25 |
| 3 | first | holds Fatal Push | no | 52 31 14 5 1 0 0 0 0 0 0 0 | 84 77 66 57 45 37 28 22 16 12 8 5 | 93 89 86 82 76 70 63 57 51 45 39 35 |
| 4 | first | holds Fatal Push | no | 65 43 24 10 3 1 0 0 0 0 0 0 | 89 84 75 66 56 47 37 29 22 17 12 9 | 96 93 90 87 83 77 72 66 60 54 48 43 |
| 0 | second | taps out | yes | all 0 | all 0 | 82 64 51 33 25 19 13 7 2 0 0 0 |
| 1 | second | taps out | yes | all 0 | 82 64 51 33 25 19 13 7 2 0 0 0 | 97 94 90 83 76 68 60 51 43 37 31 28 |
| 2 | second | taps out | yes | 58 37 14 3 0 0 0 0 0 0 0 0 | 94 90 81 72 61 52 40 31 21 15 9 6 | 99 97 95 93 89 86 81 76 70 64 58 52 |
| 3 | second | taps out | yes | 81 64 41 23 10 3 1 0 0 0 0 0 | 97 95 89 85 76 70 59 52 41 34 26 21 | 99 98 97 96 93 91 88 83 79 75 69 65 |
| 4 | second | taps out | yes | 88 75 56 37 21 10 4 1 0 0 0 0 | 98 97 93 89 83 77 68 61 51 45 36 30 | 99 99 98 97 95 93 91 88 84 81 76 71 |
| 0 | first | taps out | yes | all 0 | all 0 | 82 64 51 33 25 19 13 7 2 0 0 0 |
| 1 | first | taps out | yes | all 0 | 78 57 44 27 20 15 9 5 1 0 0 0 | 95 91 86 77 68 59 51 41 34 29 24 21 |
| 2 | first | taps out | yes | 50 30 10 2 0 0 0 0 0 0 0 0 | 91 86 74 64 51 42 30 22 15 10 6 3 | 98 95 93 90 84 80 73 67 60 54 47 41 |
| 3 | first | taps out | yes | 74 54 31 15 5 1 0 0 0 0 0 0 | 95 92 84 78 68 61 48 41 31 25 18 14 | 99 97 95 93 89 86 82 77 72 66 60 55 |
| 4 | first | taps out | yes | 83 67 46 28 14 5 2 0 0 0 0 0 | 97 94 89 84 76 70 59 52 42 35 27 22 | 99 98 97 96 92 90 87 83 79 74 68 63 |

Atraxa isn't in play yet in any of those games. Here's how often she already is when Doomsday resolves, tapping out in game 1, and how those games go:

| Turns they'd had | They went | Atraxa is out | 1 turn | 2 turns |
|---|---|---|---|---|
| 2 | second | 21% | 100 100 100 100 100 83 57 21 6 0 0 0 | all 100 |
| 3 | second | 35% | 100 100 100 100 100 98 92 75 53 30 14 4 | all 100 |
| 4 | second | 46% | 100 100 100 100 100 100 98 93 83 65 44 25 | all 100 |
| 2 | first | 17% | 100 100 100 100 100 78 49 16 4 0 0 0 | all 100 |
| 3 | first | 29% | 100 100 100 100 100 97 89 68 46 22 9 2 | all 100 |
| 4 | first | 40% | 100 100 100 100 100 99 97 89 75 55 33 17 | all 100 |

## Data 2: by lands, power on board and turns they'd had

Tapping out, game 1, going first and second together. Only cases seen in at least 2,000 games. 3 to 14 life.

| Turns they'd had | Lands | Power | Games | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|---|---|
| 1 | 1 | 0 | 310,574 | all 0 | 53 31 30 28 28 19 10 1 0 0 0 0 | 83 77 70 59 52 44 41 36 33 31 29 29 |
| 1 | 1 | 1 | 487,786 | all 0 | 86 68 43 22 14 13 13 7 2 0 0 0 | 100 95 90 81 70 59 48 40 31 26 21 18 |
| 2 | 1 | 0 | 7,071 | all 0 | 48 39 38 37 37 17 9 1 0 0 0 0 | 75 66 61 56 53 47 44 41 39 38 38 38 |
| 2 | 1 | 1 | 18,452 | all 0 | 87 63 38 24 18 17 16 12 5 1 0 0 | 100 95 90 80 68 57 48 42 34 28 24 20 |
| 2 | 1 | 2 | 15,802 | 75 4 0 0 0 0 0 0 0 0 0 0 | 100 100 88 55 23 13 5 4 4 3 1 0 | 100 100 100 100 95 86 69 52 38 31 26 19 |
| 2 | 1 | 3 | 6,012 | 100 95 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 98 55 12 6 1 0 0 0 | 100 100 100 100 100 100 100 100 89 66 43 25 |
| 2 | 2 | 0 | 65,070 | all 0 | 48 35 30 27 27 21 14 6 1 0 0 0 | 73 68 63 56 53 47 44 39 35 33 31 29 |
| 2 | 2 | 1 | 206,433 | 5 0 0 0 0 0 0 0 0 0 0 0 | 81 66 46 33 27 23 22 18 12 6 2 0 | 100 91 84 74 64 57 50 47 42 38 33 30 |
| 2 | 2 | 2 | 201,326 | 65 17 0 0 0 0 0 0 0 0 0 0 | 100 100 83 67 39 27 19 15 13 11 8 4 | 100 100 100 100 91 85 71 59 49 43 37 32 |
| 2 | 2 | 3 | 106,776 | 100 77 16 1 0 0 0 0 0 0 0 0 | 100 100 100 100 89 72 41 24 16 11 9 7 | 100 100 100 100 100 100 100 94 88 72 60 48 |
| 2 | 2 | 4 | 21,724 | 100 100 100 9 2 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 74 32 15 11 6 | 100 100 100 100 100 100 100 100 100 100 100 87 |
| 3 | 1 | 1 | 4,698 | all 0 | 84 63 40 29 22 21 21 14 5 1 0 0 | 100 93 87 78 66 58 51 46 39 33 28 25 |
| 3 | 1 | 2 | 7,520 | 72 4 0 0 0 0 0 0 0 0 0 0 | 100 100 87 62 33 22 15 13 12 9 3 1 | 100 100 100 100 94 87 76 63 53 45 39 31 |
| 3 | 1 | 3 | 5,313 | 100 85 4 0 0 0 0 0 0 0 0 0 | 100 100 100 100 94 62 26 17 10 7 7 5 | 100 100 100 100 100 100 100 97 88 71 56 42 |
| 3 | 2 | 0 | 2,672 | all 0 | 32 21 19 17 17 11 6 2 0 0 0 0 | 64 56 49 44 41 34 31 26 22 21 19 19 |
| 3 | 2 | 1 | 13,033 | 2 0 0 0 0 0 0 0 0 0 0 0 | 78 58 38 29 25 23 22 16 8 3 1 0 | 100 89 80 69 60 53 47 44 39 35 31 28 |
| 3 | 2 | 2 | 26,051 | 67 9 0 0 0 0 0 0 0 0 0 0 | 100 100 84 63 38 30 24 22 21 16 10 4 | 100 100 100 100 92 84 70 59 51 46 43 38 |
| 3 | 2 | 3 | 26,315 | 100 75 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 88 66 36 26 21 18 17 13 | 100 100 100 100 100 100 100 94 86 71 59 49 |
| 3 | 2 | 4 | 17,342 | 100 100 83 16 1 0 0 0 0 0 0 0 | 100 100 100 100 100 100 91 69 35 21 16 12 | 100 100 100 100 100 100 100 100 100 100 96 87 |
| 3 | 2 | 5 | 5,929 | 100 100 100 88 19 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 94 71 32 15 | all 100 |
| 3 | 3 | 0 | 19,980 | all 0 | 32 24 22 21 21 17 14 7 2 1 0 0 | 61 56 49 44 41 38 36 32 28 26 24 23 |
| 3 | 3 | 1 | 88,997 | 2 0 0 0 0 0 0 0 0 0 0 0 | 78 55 32 24 21 19 19 16 13 8 3 1 | 100 90 79 65 54 46 41 38 34 32 30 27 |
| 3 | 3 | 2 | 127,544 | 66 11 0 0 0 0 0 0 0 0 0 0 | 100 100 82 61 34 25 20 18 18 15 13 8 | 100 100 100 100 90 81 66 55 46 41 37 34 |
| 3 | 3 | 3 | 106,744 | 100 71 14 1 0 0 0 0 0 0 0 0 | 100 100 100 100 85 64 35 25 20 17 16 14 | 100 100 100 100 100 100 100 92 82 67 54 45 |
| 3 | 3 | 4 | 59,757 | 100 100 80 20 2 0 0 0 0 0 0 0 | 100 100 100 100 100 100 88 69 36 25 18 15 | 100 100 100 100 100 100 100 100 100 100 94 84 |
| 3 | 3 | 5 | 20,680 | 100 100 100 86 25 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 92 73 39 23 | all 100 |
| 3 | 3 | 6 | 4,406 | 100 100 100 100 94 37 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 96 83 | all 100 |
| 4 | 1 | 2 | 2,991 | 70 4 0 0 0 0 0 0 0 0 0 0 | 100 100 85 62 37 29 22 20 20 14 7 2 | 100 100 100 100 94 87 78 66 58 52 48 40 |
| 4 | 1 | 3 | 2,929 | 100 84 4 0 0 0 0 0 0 0 0 0 | 100 100 100 100 93 65 34 25 17 14 14 10 | 100 100 100 100 100 100 100 96 88 75 63 53 |
| 4 | 2 | 1 | 4,310 | 1 0 0 0 0 0 0 0 0 0 0 0 | 75 53 32 24 20 19 18 13 7 3 0 0 | 100 89 80 68 57 50 45 42 37 33 28 24 |
| 4 | 2 | 2 | 10,537 | 68 6 0 0 0 0 0 0 0 0 0 0 | 100 100 83 57 33 26 22 20 19 14 8 3 | 100 100 100 100 92 81 67 55 47 43 40 36 |
| 4 | 2 | 3 | 13,143 | 100 78 10 0 0 0 0 0 0 0 0 0 | 100 100 100 100 89 64 35 28 23 20 20 15 | 100 100 100 100 100 100 100 95 84 69 57 48 |
| 4 | 2 | 4 | 11,823 | 100 100 83 13 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 91 66 35 26 21 18 | 100 100 100 100 100 100 100 100 100 100 95 85 |
| 4 | 2 | 5 | 6,884 | 100 100 100 89 16 1 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 93 69 34 22 | all 100 |
| 4 | 2 | 6 | 2,460 | 100 100 100 100 93 18 1 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 95 70 | all 100 |
| 4 | 3 | 1 | 11,453 | 2 0 0 0 0 0 0 0 0 0 0 0 | 77 51 28 21 19 18 17 14 10 5 2 1 | 100 90 77 63 52 45 40 37 34 32 28 25 |
| 4 | 3 | 2 | 25,533 | 70 6 0 0 0 0 0 0 0 0 0 0 | 100 100 84 56 30 22 19 17 17 14 11 6 | 100 100 100 100 92 79 63 51 43 38 35 32 |
| 4 | 3 | 3 | 30,769 | 100 77 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 87 60 31 24 19 17 17 14 | 100 100 100 100 100 100 100 94 80 63 51 42 |
| 4 | 3 | 4 | 25,871 | 100 100 83 15 1 0 0 0 0 0 0 0 | 100 100 100 100 100 100 90 65 33 24 19 18 | 100 100 100 100 100 100 100 100 100 100 95 82 |
| 4 | 3 | 5 | 14,940 | 100 100 100 88 20 2 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 93 67 34 23 | all 100 |
| 4 | 3 | 6 | 5,909 | 100 100 100 100 91 25 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 94 71 | all 100 |
| 4 | 4 | 0 | 9,136 | all 0 | 30 22 21 20 19 17 15 9 4 2 1 0 | 60 55 48 42 39 37 35 31 28 26 23 22 |
| 4 | 4 | 1 | 46,499 | 4 0 0 0 0 0 0 0 0 0 0 0 | 82 57 33 24 20 18 18 16 14 10 6 3 | 100 92 81 68 57 48 42 39 35 33 31 28 |
| 4 | 4 | 2 | 74,035 | 69 10 0 0 0 0 0 0 0 0 0 0 | 100 100 84 61 34 25 20 18 17 16 14 11 | 100 100 100 100 92 81 68 56 47 41 37 34 |
| 4 | 4 | 3 | 70,393 | 100 74 13 1 0 0 0 0 0 0 0 0 | 100 100 100 100 86 63 34 25 19 17 16 15 | 100 100 100 100 100 100 100 93 82 67 54 45 |
| 4 | 4 | 4 | 46,712 | 100 100 80 16 2 0 0 0 0 0 0 0 | 100 100 100 100 100 100 89 65 35 25 19 17 | 100 100 100 100 100 100 100 100 100 100 94 83 |
| 4 | 4 | 5 | 21,261 | 100 100 100 84 21 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 91 68 36 25 | all 100 |
| 4 | 4 | 6 | 6,816 | 100 100 100 100 89 25 2 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 100 93 71 | all 100 |

## Data 3: set boards

These permanents ready to attack, a graveyard from a real game, four random cards in hand. 3 to 14 life. "All 100" means all twelve are 100.

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| nothing | 1 | all 0 | 23 8 7 6 6 3 1 0 0 0 0 0 | 66 55 43 32 25 18 15 11 9 8 7 7 |
| nothing | 2 | all 0 | 42 23 17 14 14 10 6 3 0 0 0 0 | 74 69 58 48 40 33 29 23 20 18 16 15 |
| nothing | 3 | all 0 | 49 33 26 20 19 17 15 9 3 1 0 0 | 79 74 65 56 49 43 39 33 29 26 24 22 |
| nothing | 4 | all 0 | 55 40 32 26 24 22 20 14 8 5 1 0 | 81 77 68 60 54 48 45 39 36 32 30 28 |
| Deathrite | 1 | all 0 | 97 81 45 21 12 11 10 7 3 1 0 0 | 100 100 95 84 70 54 43 33 25 20 17 15 |
| Architect | 1 | all 0 | 66 49 23 8 7 6 6 3 1 0 0 0 | 100 85 79 67 57 45 34 28 20 16 12 9 |
| Bowmasters | 1 | 6 5 0 0 0 0 0 0 0 0 0 0 | 100 100 64 48 19 13 7 7 7 3 2 0 | 100 100 100 100 81 77 62 54 39 33 25 18 |
| Atraxa | 1 | 100 100 100 100 100 12 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite | 2 | 11 0 0 0 0 0 0 0 0 0 0 0 | 99 93 68 45 29 19 17 15 11 7 2 1 | 100 100 98 92 80 71 60 51 42 35 30 27 |
| Architect | 2 | all 0 | 75 61 42 23 18 14 14 10 6 3 0 0 | 100 89 85 76 70 60 51 43 36 32 26 22 |
| Bowmasters | 2 | 10 8 0 0 0 0 0 0 0 0 0 0 | 100 100 74 59 37 27 18 16 15 9 7 2 | 100 100 100 100 86 83 70 66 53 48 38 33 |
| Atraxa | 2 | 100 100 100 100 100 20 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite | 3 | 17 0 0 0 0 0 0 0 0 0 0 0 | 100 94 74 54 39 27 23 21 19 15 9 4 | 100 100 98 94 85 77 67 59 51 45 40 36 |
| Architect | 3 | all 0 | 80 67 49 33 26 20 19 17 14 9 4 2 | 100 92 89 81 76 67 59 52 46 42 36 32 |
| Bowmasters | 3 | 12 10 0 0 0 0 0 0 0 0 0 0 | 100 100 78 63 44 34 24 22 19 17 15 8 | 100 100 100 100 89 87 75 72 60 56 46 43 |
| Atraxa | 3 | 100 100 100 100 100 22 0 0 0 0 0 0 | all 100 | all 100 |
| Deathrite | 4 | 21 0 0 0 0 0 0 0 0 0 0 0 | 100 95 76 59 45 34 28 25 24 21 17 10 | 100 100 98 94 86 79 70 63 56 50 45 41 |
| Architect | 4 | 1 0 0 0 0 0 0 0 0 0 0 0 | 82 70 55 39 33 26 24 22 20 14 8 5 | 100 93 90 83 79 71 63 57 51 48 42 38 |
| Bowmasters | 4 | 13 12 0 0 0 0 0 0 0 0 0 0 | 100 100 81 68 50 40 32 28 25 22 20 13 | 100 100 100 100 90 88 78 75 64 60 51 48 |
| Atraxa | 4 | 100 100 100 100 100 23 1 0 0 0 0 0 | all 100 | all 100 |

| In play | Lands | 1 turn | 2 turns | 3 turns |
|---|---|---|---|---|
| Deathrite + Deathrite | 1 | 88 8 0 0 0 0 0 0 0 0 0 0 | 100 100 98 82 45 24 14 13 12 9 4 2 | 100 100 100 100 100 94 82 67 52 41 33 27 |
| Deathrite + Architect | 1 | 89 0 0 0 0 0 0 0 0 0 0 0 | 100 100 96 78 43 22 12 11 10 6 3 1 | 100 100 100 100 100 95 84 69 56 45 36 27 |
| Deathrite + Bowmasters | 1 | 100 90 3 0 0 0 0 0 0 0 0 0 | 100 100 100 100 97 79 40 21 16 11 10 7 | 100 100 100 100 100 100 100 100 94 82 66 51 |
| Deathrite + Atraxa | 1 | 100 100 100 100 100 100 88 0 0 0 0 0 | all 100 | all 100 |
| Architect + Architect | 1 | 12 0 0 0 0 0 0 0 0 0 0 0 | 100 100 64 49 23 8 7 7 7 3 1 0 | 100 100 100 100 82 78 67 57 45 34 29 20 |
| Architect + Bowmasters | 1 | 100 6 5 0 0 0 0 0 0 0 0 0 | 100 100 100 100 61 48 19 13 7 7 7 3 | 100 100 100 100 100 100 100 81 77 63 56 41 |
| Architect + Atraxa | 1 | 100 100 100 100 100 100 11 0 0 0 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters | 1 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 59 41 13 7 7 7 | 100 100 100 100 100 100 100 100 100 100 78 72 |
| Bowmasters + Atraxa | 1 | 100 100 100 100 100 100 100 6 6 0 0 0 | all 100 | all 100 |
| Deathrite + Deathrite | 2 | 100 60 0 0 0 0 0 0 0 0 0 0 | 100 100 100 95 79 54 34 22 18 17 14 9 | 100 100 100 100 100 98 92 83 72 61 51 44 |
| Deathrite + Architect | 2 | 100 12 0 0 0 0 0 0 0 0 0 0 | 100 100 100 93 67 45 29 20 18 16 11 7 | 100 100 100 100 100 98 93 82 73 62 54 46 |
| Deathrite + Bowmasters | 2 | 100 100 8 3 0 0 0 0 0 0 0 0 | 100 100 100 100 99 92 64 40 28 22 18 15 | 100 100 100 100 100 100 100 100 97 91 78 67 |
| Deathrite + Atraxa | 2 | 100 100 100 100 100 100 100 11 0 0 0 0 | all 100 | all 100 |
| Architect + Architect | 2 | 20 0 0 0 0 0 0 0 0 0 0 0 | 100 100 74 62 42 24 19 15 15 10 6 3 | 100 100 100 100 88 84 76 70 60 50 44 37 |
| Architect + Bowmasters | 2 | 100 11 9 0 0 0 0 0 0 0 0 0 | 100 100 100 100 71 59 36 28 17 16 14 9 | 100 100 100 100 100 100 100 87 84 72 68 55 |
| Architect + Atraxa | 2 | 100 100 100 100 100 100 21 0 0 0 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters | 2 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 69 51 28 19 15 15 | 100 100 100 100 100 100 100 100 100 100 83 80 |
| Bowmasters + Atraxa | 2 | 100 100 100 100 100 100 100 10 10 0 0 0 | all 100 | all 100 |
| Deathrite + Deathrite | 3 | 100 65 2 0 0 0 0 0 0 0 0 0 | 100 100 100 95 83 65 46 32 25 22 21 18 | 100 100 100 100 100 98 94 87 79 70 61 54 |
| Deathrite + Architect | 3 | 100 17 0 0 0 0 0 0 0 0 0 0 | 100 100 100 94 72 54 39 28 24 22 19 15 | 100 100 100 100 100 98 94 85 78 69 62 54 |
| Deathrite + Bowmasters | 3 | 100 100 10 5 0 0 0 0 0 0 0 0 | 100 100 100 100 100 93 70 50 36 30 24 22 | 100 100 100 100 100 100 100 100 98 93 82 73 |
| Deathrite + Atraxa | 3 | 100 100 100 100 100 100 100 17 0 0 0 0 | all 100 | all 100 |
| Architect + Architect | 3 | 23 0 0 0 0 0 0 0 0 0 0 0 | 100 100 78 67 48 32 26 20 19 17 15 9 | 100 100 100 100 90 87 81 76 67 58 52 46 |
| Architect + Bowmasters | 3 | 100 12 11 0 0 0 0 0 0 0 0 0 | 100 100 100 100 75 64 43 35 25 22 20 17 | 100 100 100 100 100 100 100 90 87 77 74 62 |
| Architect + Atraxa | 3 | 100 100 100 100 100 100 22 0 0 0 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters | 3 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 73 57 35 25 20 19 | 100 100 100 100 100 100 100 100 100 100 86 83 |
| Bowmasters + Atraxa | 3 | 100 100 100 100 100 100 100 12 11 0 0 0 | all 100 | all 100 |
| Deathrite + Deathrite | 4 | 100 78 10 0 0 0 0 0 0 0 0 0 | 100 100 100 96 85 70 53 40 32 27 26 24 | 100 100 100 100 100 98 94 88 80 73 65 58 |
| Deathrite + Architect | 4 | 100 22 0 0 0 0 0 0 0 0 0 0 | 100 100 100 95 75 59 46 34 29 26 24 22 | 100 100 100 100 100 99 95 87 81 72 66 59 |
| Deathrite + Bowmasters | 4 | 100 100 14 8 0 0 0 0 0 0 0 0 | 100 100 100 100 100 94 73 55 42 35 29 26 | 100 100 100 100 100 100 100 100 98 93 84 76 |
| Deathrite + Atraxa | 4 | 100 100 100 100 100 100 100 22 0 0 0 0 | all 100 | all 100 |
| Architect + Architect | 4 | 26 1 0 0 0 0 0 0 0 0 0 0 | 100 100 81 71 55 40 34 27 25 23 20 15 | 100 100 100 100 92 89 83 79 71 63 58 52 |
| Architect + Bowmasters | 4 | 100 14 13 0 0 0 0 0 0 0 0 0 | 100 100 100 100 79 68 49 40 31 28 25 22 | 100 100 100 100 100 100 100 91 89 80 77 66 |
| Architect + Atraxa | 4 | 100 100 100 100 100 100 24 1 0 0 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters | 4 | 100 100 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 77 62 41 31 26 25 | 100 100 100 100 100 100 100 100 100 100 88 86 |
| Bowmasters + Atraxa | 4 | 100 100 100 100 100 100 100 12 12 0 0 0 | all 100 | all 100 |
| Deathrite + Deathrite + Architect | 1 | 100 88 9 0 0 0 0 0 0 0 0 0 | 100 100 100 100 98 79 44 24 15 13 12 8 | 100 100 100 100 100 100 100 100 93 82 67 54 |
| Deathrite + Deathrite + Bowmasters | 1 | 100 100 89 12 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 98 80 40 22 18 13 | 100 100 100 100 100 100 100 100 100 100 100 92 |
| Deathrite + Deathrite + Atraxa | 1 | 100 100 100 100 100 100 100 88 8 0 0 0 | all 100 | all 100 |
| Deathrite + Architect + Architect | 1 | 100 88 0 0 0 0 0 0 0 0 0 0 | 100 100 100 100 97 77 42 22 13 12 11 6 | 100 100 100 100 100 100 100 100 94 83 68 55 |
| Deathrite + Architect + Bowmasters | 1 | 100 100 90 3 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 96 76 37 22 16 12 | 100 100 100 100 100 100 100 100 100 100 100 94 |
| Deathrite + Architect + Atraxa | 1 | 100 100 100 100 100 100 100 87 0 0 0 0 | all 100 | all 100 |
| Deathrite + Bowmasters + Bowmasters | 1 | 100 100 100 88 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 96 76 33 13 | all 100 |
| Deathrite + Bowmasters + Atraxa | 1 | 100 100 100 100 100 100 100 100 89 3 0 0 | all 100 | all 100 |
| Architect + Architect + Bowmasters | 1 | 100 100 6 5 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 59 49 19 13 7 7 | 100 100 100 100 100 100 100 100 100 100 79 76 |
| Architect + Architect + Atraxa | 1 | 100 100 100 100 100 100 100 12 0 0 0 0 | all 100 | all 100 |
| Architect + Bowmasters + Bowmasters | 1 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 56 41 12 7 | all 100 |
| Architect + Bowmasters + Atraxa | 1 | 100 100 100 100 100 100 100 100 6 6 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters + Atraxa | 1 | 100 100 100 100 100 100 100 100 100 0 0 0 | all 100 | all 100 |
| Deathrite + Deathrite + Architect | 2 | 100 100 60 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 95 79 53 34 23 19 17 | 100 100 100 100 100 100 100 100 98 93 84 74 |
| Deathrite + Deathrite + Bowmasters | 2 | 100 100 100 58 3 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 94 77 49 31 25 | 100 100 100 100 100 100 100 100 100 100 100 97 |
| Deathrite + Deathrite + Atraxa | 2 | 100 100 100 100 100 100 100 100 59 0 0 0 | all 100 | all 100 |
| Deathrite + Architect + Architect | 2 | 100 100 12 0 0 0 0 0 0 0 0 0 | 100 100 100 100 99 93 65 45 30 20 18 16 | 100 100 100 100 100 100 100 100 98 92 80 72 |
| Deathrite + Architect + Bowmasters | 2 | 100 100 100 8 3 0 0 0 0 0 0 0 | 100 100 100 100 100 100 99 92 63 41 28 23 | 100 100 100 100 100 100 100 100 100 100 100 98 |
| Deathrite + Architect + Atraxa | 2 | 100 100 100 100 100 100 100 100 12 0 0 0 | all 100 | all 100 |
| Deathrite + Bowmasters + Bowmasters | 2 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 99 91 59 33 | all 100 |
| Deathrite + Bowmasters + Atraxa | 2 | 100 100 100 100 100 100 100 100 100 8 4 0 | all 100 | all 100 |
| Architect + Architect + Bowmasters | 2 | 100 100 11 9 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 68 59 35 29 18 17 | 100 100 100 100 100 100 100 100 100 100 84 82 |
| Architect + Architect + Atraxa | 2 | 100 100 100 100 100 100 100 21 0 0 0 0 | all 100 | all 100 |
| Architect + Bowmasters + Bowmasters | 2 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 66 52 27 19 | all 100 |
| Architect + Bowmasters + Atraxa | 2 | 100 100 100 100 100 100 100 100 11 10 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters + Atraxa | 2 | 100 100 100 100 100 100 100 100 100 0 0 0 | all 100 | all 100 |
| Deathrite + Deathrite + Architect | 3 | 100 100 65 2 0 0 0 0 0 0 0 0 | 100 100 100 100 100 95 83 64 46 33 26 23 | 100 100 100 100 100 100 100 100 98 94 88 80 |
| Deathrite + Deathrite + Bowmasters | 3 | 100 100 100 63 5 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 95 81 61 42 33 | 100 100 100 100 100 100 100 100 100 100 100 98 |
| Deathrite + Deathrite + Atraxa | 3 | 100 100 100 100 100 100 100 100 64 2 0 0 | all 100 | all 100 |
| Deathrite + Architect + Architect | 3 | 100 100 17 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 93 69 54 39 28 24 22 | 100 100 100 100 100 100 100 100 98 93 84 76 |
| Deathrite + Architect + Bowmasters | 3 | 100 100 100 11 5 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 93 68 50 37 31 | 100 100 100 100 100 100 100 100 100 100 100 98 |
| Deathrite + Architect + Atraxa | 3 | 100 100 100 100 100 100 100 100 17 0 0 0 | all 100 | all 100 |
| Deathrite + Bowmasters + Bowmasters | 3 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 91 64 42 | all 100 |
| Deathrite + Bowmasters + Atraxa | 3 | 100 100 100 100 100 100 100 100 100 11 7 0 | all 100 | all 100 |
| Architect + Architect + Bowmasters | 3 | 100 100 12 11 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 72 64 42 35 25 23 | 100 100 100 100 100 100 100 100 100 100 88 86 |
| Architect + Architect + Atraxa | 3 | 100 100 100 100 100 100 100 23 0 0 0 0 | all 100 | all 100 |
| Architect + Bowmasters + Bowmasters | 3 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 70 56 34 25 | all 100 |
| Architect + Bowmasters + Atraxa | 3 | 100 100 100 100 100 100 100 100 12 12 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters + Atraxa | 3 | 100 100 100 100 100 100 100 100 100 0 0 0 | all 100 | all 100 |
| Deathrite + Deathrite + Architect | 4 | 100 100 79 10 0 0 0 0 0 0 0 0 | 100 100 100 100 100 96 85 71 53 41 32 28 | 100 100 100 100 100 100 100 100 98 95 90 83 |
| Deathrite + Deathrite + Bowmasters | 4 | 100 100 100 76 10 3 0 0 0 0 0 0 | 100 100 100 100 100 100 100 95 83 67 49 38 | 100 100 100 100 100 100 100 100 100 100 100 97 |
| Deathrite + Deathrite + Atraxa | 4 | 100 100 100 100 100 100 100 100 78 10 0 0 | all 100 | all 100 |
| Deathrite + Architect + Architect | 4 | 100 100 23 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 94 74 59 46 35 30 27 | 100 100 100 100 100 100 100 100 98 94 86 80 |
| Deathrite + Architect + Bowmasters | 4 | 100 100 100 14 8 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 94 72 55 42 36 | 100 100 100 100 100 100 100 100 100 100 100 98 |
| Deathrite + Architect + Atraxa | 4 | 100 100 100 100 100 100 100 100 22 0 0 0 | all 100 | all 100 |
| Deathrite + Bowmasters + Bowmasters | 4 | 100 100 100 100 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 100 93 68 47 | all 100 |
| Deathrite + Bowmasters + Atraxa | 4 | 100 100 100 100 100 100 100 100 100 13 10 0 | all 100 | all 100 |
| Architect + Architect + Bowmasters | 4 | 100 100 14 13 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 77 69 48 42 32 29 | 100 100 100 100 100 100 100 100 100 100 90 89 |
| Architect + Architect + Atraxa | 4 | 100 100 100 100 100 100 100 24 1 0 0 0 | all 100 | all 100 |
| Architect + Bowmasters + Bowmasters | 4 | 100 100 100 0 0 0 0 0 0 0 0 0 | 100 100 100 100 100 100 100 100 74 61 40 31 | all 100 |
| Architect + Bowmasters + Atraxa | 4 | 100 100 100 100 100 100 100 100 13 13 0 0 | all 100 | all 100 |
| Bowmasters + Bowmasters + Atraxa | 4 | 100 100 100 100 100 100 100 100 100 0 0 0 | all 100 | all 100 |

## Data 4: what changes a set board

The same for no permanents and for one. 3 to 14 life. Pairs are in the CSV.

| In play | Lands | Changed | 1 turn | 2 turns |
|---|---|---|---|---|
| nothing | 1 | 2 cards in hand | all 0 | 9 2 2 2 2 1 0 0 0 0 0 0 |
| nothing | 2 | 2 cards in hand | all 0 | 22 9 7 7 7 4 3 1 0 0 0 0 |
| nothing | 3 | 2 cards in hand | all 0 | 28 15 12 10 10 9 7 3 1 0 0 0 |
| nothing | 4 | 2 cards in hand | all 0 | 31 19 16 13 12 11 10 6 2 1 0 0 |
| nothing | 1 | 6 cards in hand | all 0 | 36 15 13 12 12 7 2 0 0 0 0 0 |
| nothing | 2 | 6 cards in hand | all 0 | 59 39 29 22 22 17 11 5 1 0 0 0 |
| nothing | 3 | 6 cards in hand | all 0 | 66 50 39 31 28 25 22 16 8 4 1 0 |
| nothing | 4 | 6 cards in hand | all 0 | 73 59 49 41 36 33 30 24 16 10 3 1 |
| nothing | 1 | keeps Fatal Push up | all 0 | 18 6 6 5 5 3 1 0 0 0 0 0 |
| nothing | 2 | keeps Fatal Push up | all 0 | 39 21 16 13 13 9 5 2 0 0 0 0 |
| nothing | 3 | keeps Fatal Push up | all 0 | 46 30 23 18 17 15 12 7 3 1 0 0 |
| nothing | 4 | keeps Fatal Push up | all 0 | 53 37 30 25 23 20 18 12 7 4 1 0 |
| nothing | 1 | post-board | all 0 | 32 10 9 6 6 4 1 0 0 0 0 0 |
| nothing | 2 | post-board | all 0 | 55 32 24 15 14 12 7 4 1 1 0 0 |
| nothing | 3 | post-board | all 0 | 61 42 32 23 19 17 16 11 5 3 1 0 |
| nothing | 4 | post-board | all 0 | 66 50 41 31 26 23 21 17 11 8 3 1 |
| Architect | 1 | 2 cards in hand | all 0 | 44 28 9 3 3 2 2 1 0 0 0 0 |
| Architect | 2 | 2 cards in hand | all 0 | 55 40 22 9 7 6 6 4 3 1 0 0 |
| Architect | 3 | 2 cards in hand | all 0 | 60 45 28 15 12 10 10 9 7 3 1 0 |
| Architect | 4 | 2 cards in hand | all 0 | 64 49 32 19 16 13 13 12 10 6 3 1 |
| Architect | 1 | 6 cards in hand | all 0 | 79 63 35 15 13 12 12 7 2 0 0 0 |
| Architect | 2 | 6 cards in hand | all 0 | 87 76 58 39 29 23 22 17 11 5 1 0 |
| Architect | 3 | 6 cards in hand | 1 0 0 0 0 0 0 0 0 0 0 0 | 89 80 66 50 40 31 29 25 22 15 7 3 |
| Architect | 4 | 6 cards in hand | 2 0 0 0 0 0 0 0 0 0 0 0 | 92 84 72 58 50 41 37 33 30 24 16 10 |
| Architect | 1 | keeps Fatal Push up | all 0 | 60 42 18 6 6 5 5 3 1 0 0 0 |
| Architect | 2 | keeps Fatal Push up | all 0 | 74 59 38 21 16 13 13 9 5 2 0 0 |
| Architect | 3 | keeps Fatal Push up | all 0 | 77 64 46 29 23 18 17 15 12 7 3 1 |
| Architect | 4 | keeps Fatal Push up | 1 0 0 0 0 0 0 0 0 0 0 0 | 82 69 53 38 31 25 23 21 18 13 7 4 |
| Architect | 1 | post-board | all 0 | 75 55 32 11 10 7 7 4 1 0 0 0 |
| Architect | 2 | post-board | all 0 | 84 72 55 32 24 15 15 12 7 4 1 1 |
| Architect | 3 | post-board | 2 0 0 0 0 0 0 0 0 0 0 0 | 86 75 61 42 34 23 20 18 16 11 5 3 |
| Architect | 4 | post-board | 5 0 0 0 0 0 0 0 0 0 0 0 | 88 78 66 50 42 32 27 24 22 18 12 9 |
| Architect | 1 | you have a blocker | all 0 | 66 49 12 7 7 7 7 3 1 0 0 0 |
| Architect | 2 | you have a blocker | all 0 | 76 62 31 21 15 15 15 10 6 2 0 0 |
| Architect | 3 | you have a blocker | all 0 | 80 66 40 29 20 19 19 17 15 7 3 0 |
| Architect | 4 | you have a blocker | 1 0 0 0 0 0 0 0 0 0 0 0 | 83 71 48 36 27 25 24 22 20 13 7 2 |
| Atraxa | 1 | 2 cards in hand | 100 100 100 100 100 5 0 0 0 0 0 0 | all 100 |
| Atraxa | 2 | 2 cards in hand | 100 100 100 100 100 12 0 0 0 0 0 0 | all 100 |
| Atraxa | 3 | 2 cards in hand | 100 100 100 100 100 13 0 0 0 0 0 0 | all 100 |
| Atraxa | 4 | 2 cards in hand | 100 100 100 100 100 14 0 0 0 0 0 0 | all 100 |
| Atraxa | 1 | 6 cards in hand | 100 100 100 100 100 16 0 0 0 0 0 0 | all 100 |
| Atraxa | 2 | 6 cards in hand | 100 100 100 100 100 28 0 0 0 0 0 0 | all 100 |
| Atraxa | 3 | 6 cards in hand | 100 100 100 100 100 29 1 0 0 0 0 0 | all 100 |
| Atraxa | 4 | 6 cards in hand | 100 100 100 100 100 32 2 0 0 0 0 0 | all 100 |
| Atraxa | 1 | keeps Fatal Push up | 100 100 100 100 100 11 0 0 0 0 0 0 | all 100 |
| Atraxa | 2 | keeps Fatal Push up | 100 100 100 100 100 19 0 0 0 0 0 0 | all 100 |
| Atraxa | 3 | keeps Fatal Push up | 100 100 100 100 100 21 0 0 0 0 0 0 | all 100 |
| Atraxa | 4 | keeps Fatal Push up | 100 100 100 100 100 23 1 0 0 0 0 0 | all 100 |
| Atraxa | 1 | post-board | 100 100 100 100 100 21 0 0 0 0 0 0 | all 100 |
| Atraxa | 2 | post-board | 100 100 100 100 100 36 0 0 0 0 0 0 | all 100 |
| Atraxa | 3 | post-board | 100 100 100 100 100 39 2 0 0 0 0 0 | all 100 |
| Atraxa | 4 | post-board | 100 100 100 100 100 41 5 0 0 0 0 0 | all 100 |
| Atraxa | 1 | you have a blocker | 100 100 100 100 100 11 0 0 0 0 0 0 | all 100 |
| Atraxa | 2 | you have a blocker | 100 100 100 100 100 20 0 0 0 0 0 0 | all 100 |
| Atraxa | 3 | you have a blocker | 100 100 100 100 100 22 0 0 0 0 0 0 | all 100 |
| Atraxa | 4 | you have a blocker | 100 100 100 100 100 23 1 0 0 0 0 0 | all 100 |
| Bowmasters | 1 | 2 cards in hand | 3 3 0 0 0 0 0 0 0 0 0 0 | 100 100 43 28 7 5 2 2 2 1 1 0 |
| Bowmasters | 2 | 2 cards in hand | 6 6 0 0 0 0 0 0 0 0 0 0 | 100 100 53 37 18 14 7 7 7 4 3 1 |
| Bowmasters | 3 | 2 cards in hand | 7 7 0 0 0 0 0 0 0 0 0 0 | 100 100 58 42 23 18 11 11 10 8 7 3 |
| Bowmasters | 4 | 2 cards in hand | 8 8 0 0 0 0 0 0 0 0 0 0 | 100 100 62 47 27 22 15 14 13 11 10 5 |
| Bowmasters | 1 | 6 cards in hand | 8 5 0 0 0 0 0 0 0 0 0 0 | 100 100 76 63 31 20 12 12 12 5 3 0 |
| Bowmasters | 2 | 6 cards in hand | 14 9 0 0 0 0 0 0 0 0 0 0 | 100 100 85 73 53 41 28 25 22 15 12 5 |
| Bowmasters | 3 | 6 cards in hand | 16 12 0 0 0 0 0 0 0 0 0 0 | 100 100 88 78 61 49 37 32 28 25 23 14 |
| Bowmasters | 4 | 6 cards in hand | 18 16 0 0 0 0 0 0 0 0 0 0 | 100 100 91 82 68 57 47 42 37 33 31 22 |
| Bowmasters | 1 | keeps Fatal Push up | 6 4 0 0 0 0 0 0 0 0 0 0 | 100 100 58 42 16 10 6 6 6 2 1 0 |
| Bowmasters | 2 | keeps Fatal Push up | 10 8 0 0 0 0 0 0 0 0 0 0 | 100 100 71 56 32 24 15 14 13 7 5 2 |
| Bowmasters | 3 | keeps Fatal Push up | 12 10 0 0 0 0 0 0 0 0 0 0 | 100 100 75 61 40 31 22 19 17 14 13 6 |
| Bowmasters | 4 | keeps Fatal Push up | 13 12 0 0 0 0 0 0 0 0 0 0 | 100 100 79 66 47 38 29 26 23 20 18 11 |
| Bowmasters | 1 | post-board | 16 14 0 0 0 0 0 0 0 0 0 0 | 100 100 71 58 31 23 8 8 6 4 3 0 |
| Bowmasters | 2 | post-board | 29 24 0 0 0 0 0 0 0 0 0 0 | 100 100 82 71 52 43 25 21 15 11 10 5 |
| Bowmasters | 3 | post-board | 31 28 1 1 0 0 0 0 0 0 0 0 | 100 100 85 74 58 50 35 29 22 20 18 12 |
| Bowmasters | 4 | post-board | 35 33 2 2 0 0 0 0 0 0 0 0 | 100 100 87 77 62 55 42 36 28 26 22 17 |
| Bowmasters | 1 | you have a blocker | all 0 | 63 45 13 7 6 6 6 3 1 0 0 0 |
| Bowmasters | 2 | you have a blocker | all 0 | 73 57 30 20 14 14 14 9 6 1 0 0 |
| Bowmasters | 3 | you have a blocker | all 0 | 77 62 38 27 20 19 19 16 14 6 2 0 |
| Bowmasters | 4 | you have a blocker | all 0 | 81 66 45 33 26 24 24 21 19 11 6 1 |
| Deathrite | 1 | 2 cards in hand | all 0 | 98 68 22 9 5 4 4 2 1 0 0 0 |
| Deathrite | 2 | 2 cards in hand | 5 0 0 0 0 0 0 0 0 0 0 0 | 100 90 47 25 13 8 8 7 5 3 1 0 |
| Deathrite | 3 | 2 cards in hand | 11 0 0 0 0 0 0 0 0 0 0 0 | 100 90 53 33 21 13 12 11 10 7 4 1 |
| Deathrite | 4 | 2 cards in hand | 14 0 0 0 0 0 0 0 0 0 0 0 | 100 89 55 37 25 16 14 13 12 11 8 4 |
| Deathrite | 1 | 6 cards in hand | all 0 | 97 85 59 31 20 19 18 13 6 1 0 0 |
| Deathrite | 2 | 6 cards in hand | 16 0 0 0 0 0 0 0 0 0 0 0 | 99 95 79 58 41 30 27 25 19 11 4 1 |
| Deathrite | 3 | 6 cards in hand | 21 0 0 0 0 0 0 0 0 0 0 0 | 100 96 85 70 55 42 35 32 29 24 16 8 |
| Deathrite | 4 | 6 cards in hand | 29 1 0 0 0 0 0 0 0 0 0 0 | 100 97 88 75 62 50 42 38 35 33 27 18 |
| Deathrite | 1 | keeps Fatal Push up | all 0 | 95 69 37 17 10 9 9 6 3 1 0 0 |
| Deathrite | 2 | keeps Fatal Push up | 12 0 0 0 0 0 0 0 0 0 0 0 | 99 90 64 40 25 17 16 14 9 5 2 0 |
| Deathrite | 3 | keeps Fatal Push up | 16 0 0 0 0 0 0 0 0 0 0 0 | 99 92 70 50 35 26 22 20 17 12 7 3 |
| Deathrite | 4 | keeps Fatal Push up | 21 0 0 0 0 0 0 0 0 0 0 0 | 100 94 75 57 44 33 27 25 23 20 15 8 |
| Deathrite | 1 | post-board | all 0 | 97 83 54 30 14 12 10 7 4 1 0 0 |
| Deathrite | 2 | post-board | 21 0 0 0 0 0 0 0 0 0 0 0 | 100 96 77 56 38 23 18 16 12 8 4 2 |
| Deathrite | 3 | post-board | 31 0 0 0 0 0 0 0 0 0 0 0 | 100 97 81 65 51 35 26 22 20 17 12 7 |
| Deathrite | 4 | post-board | 39 2 0 0 0 0 0 0 0 0 0 0 | 100 97 83 69 57 42 33 27 24 23 19 14 |
| Deathrite | 1 | you have a blocker | all 0 | 80 61 23 11 11 10 10 5 3 0 0 0 |
| Deathrite | 2 | you have a blocker | 11 0 0 0 0 0 0 0 0 0 0 0 | 94 87 54 32 18 17 17 13 9 3 1 0 |
| Deathrite | 3 | you have a blocker | 16 0 0 0 0 0 0 0 0 0 0 0 | 94 88 64 45 28 23 22 20 18 11 6 1 |
| Deathrite | 4 | you have a blocker | 22 0 0 0 0 0 0 0 0 0 0 0 | 94 88 69 52 35 26 24 23 22 17 12 5 |
