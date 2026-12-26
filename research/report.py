"""Write the simulation results and the weights as one readable file for each deck.

    python research/report.py mardu           research/mardu_energy_data.md
    python research/report.py reanimator      research/dimir_reanimator_data.md
"""
import collections
import csv

from fit import DECK, FULL, GROUPS, ROOT, STUDY, WHEN, WHICH, clock, load, pool
from fit import HAS_DATA
from doomsday_bot import metagame
from doomsday_bot.clock_weights import WEIGHTS

OUT = ROOT / "research" / f"{DECK.lower().replace(' ', '_')}_data.md"
MARDU = WHICH == "mardu"
SHORT, REMOVAL = ("Mardu", "Swords") if MARDU else ("Reanimator", "Fatal Push")
HOLDS = STUDY["holds"]
rows, W, deck = load(), WEIGHTS[DECK], metagame.deck_named(DECK)
LIVES = range(3, 15)
out = []
say = out.append


def pct(ge, lives=LIVES):
    v = [round(100 * ge[L - 1]) for L in lives]
    return f"all {v[0]}" if len(set(v)) == 1 else " ".join(map(str, v))



def table(head, body):
    say("| " + " | ".join(head) + " |")
    say("|" + "---|" * len(head))
    for r in body:
        say("| " + " | ".join(str(x) for x in r) + " |")
    say("")


COMMON = """- You don't do anything. Your own removal, discard and blockers aren't in it, apart from the "dealt with" and "blocker" cases. If you have a way to stop a creature, you're a bit safer than this says.
- They play well for speed: each turn they pick the play that does the most damage, or builds the most if they can't kill you.
- Bowmasters pings from cards you draw during your line aren't in these numbers. The solver counts them if Bowmasters is already in play, but not one they flash in.
- Life you pay during the line isn't in these numbers. The solver looks up the lower life total when you pay before giving them a turn.
- Strip Mine is only played as a land here. The solver plays out Strip Mine on your lands separately, as its own cost.
"""
COUNTERS = "" if MARDU else """- They never let Doomsday resolve if they can help it (Liam), so if it did, they had no Force of Will or Daze they could use. The plain Daze row is for when you had a land left to pay for it: then Daze couldn't have stopped Doomsday, and they could still be holding it. On an upkeep or end step board, they've had one turn more than you've given them (`STOPS_DOOMSDAY` in odds.py).
"""
LEFT_OUT = COMMON + ("""- Amped Raptor's free spell isn't counted on the turn they go all in, so those turns are a little too low.
""" if MARDU else """- They only Entomb and Reanimate Atraxa. They could also Reanimate a creature that died, or Entomb something else when she's stuck in their hand.
- They never use Force of Will, Daze or Fatal Push during the simulated turns, so they hold those a bit more often here than in a real game.
- A Deathrite Shaman they play while you're waiting could exile an Oracle from your graveyard a turn later. The solver only plays that out for one that's already in play.
- Daze never returns one of their Islands, so they aren't slowed down by it.
""")
total = sum(r["n"] for r in rows if r["k"] == 1 and r["family"] in ("game", "game_answered", "board", "board_variant"))
say(f"""# {DECK}: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about {total / 1e6:.0f} million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that {SHORT} has done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data goes from 1 to 20 damage, over 1 to 4 turns, for {len(rows):,} rows. It's `research/{WHICH}_clock.csv` in the doomsday-bot repo. Which cards they have is in `{WHICH}_cards.csv`, next to it.

## The deck

{deck['list_title']} ({deck['list']}), from Metaconfluence's tier list: """ + ", ".join(f"{n} {c}" for n, c, _ in deck["main"]) + """.

## How the solver uses the weights

    need   = your life + what slows them down - the damage their board does by itself
    killed = the chance they find that much more, from the "finds" tables

"The damage their board does" is added up card by card, plus the extras for cards that work together. If you haven't said what they have in play, it uses the "typical" table instead.""" + ("" if MARDU else " That table never has Atraxa in play already, because you'd see her: list her if she is.") + "\n")

say("## The weights now\n\n### Damage from each permanent\n")
table(["In play", "1 turn", "2 turns", "3 turns"], [[c, *(W[k]["damage"][c] for k in (1, 2, 3))] for c in FULL.values()]
      + [["Each card in hand after four", *(W[k]["each card in hand after four"] for k in (1, 2, 3))]])
if MARDU:
    say("Goblin Bombardment shows 0 because its damage is in the \"only Bombardment\" and \"Bombardment and creatures\" finds tables, not here.\n")
say("### Extra damage for cards that work together\n")
table(["Together", "1 turn", "2 turns", "3 turns"], [[c, *(W[k]["extra"][c] for k in (1, 2, 3))] for c in W[1]["extra"]])
say("### Modifiers: damage they lose\n\nThe four numbers are for 1, 2, 3 and 4 or more lands. Below zero means they do more.\n")
table(["When", "1 turn", "2 turns", "3 turns"],
      [[f"{name.replace('removal', REMOVAL)} (you don't know their board)", *(", ".join(map(str, W[k]["slower"][name])) for k in (1, 2, 3))] for name in W[1]["slower"]]
      + [[f"{name.replace('removal', REMOVAL)} (you can see their board)", *(", ".join(map(str, W[k]["slower on a board you can see"][name])) for k in (1, 2, 3))] for name in W[1]["slower on a board you can see"]])
say("### Finds: how often they get 0, 1, 2, ... 12 more damage than the board does\n")
table(["Board", "Lands", "1 turn", "2 turns", "3 turns"],
      [[g, l, *(" ".join(map(str, W[k]["finds"][g][l - 1][:13])) for k in (1, 2, 3))] for g in GROUPS for l in (1, 2, 3, 4)])
say("### Typical: when you don't know their board (3 to 14 life)\n\nBefore the judgement calls below.\n")
table(["Lands", "1 turn", "2 turns", "3 turns"], [[l, *(" ".join(map(str, W[k]["typical"][l - 1][3:15])) for k in (1, 2, 3))] for l in (1, 2, 3, 4)])
say("What the solver ends up using, after them:\n")
table(["Lands", "1 turn", "2 turns", "3 turns"],
      [[l, *(" ".join(str(round(100 * clock.kill_chance(DECK, k, L, l))) for L in LIVES) for k in (1, 2, 3))] for l in (1, 2, 3, 4)])

def has_table(post):
    table(["Card", "Now", "After 1 turn", "After 2 turns", "After 3 turns"],
          [[name, *(", ".join(map(str, row)) for row in by_turn)] for name, by_turn in W["has post-board" if post else "has"].items()])


say("### Cards: how often they have each one for you\n\nIn percent, with 1, 2, 3, and 4 or more lands, from millions more games. " + (
    "Strip Mine, Ragavan (dashed) and discard count once they've had a turn to use them. "
    "The others have to be in their hand. Exile is Swords to Plowshares and Kill is Galvanic Discharge. Games with Ragavan already in play don't count for Ragavan.\n" if MARDU else
    "Strip Mine and Reanimate (on an Oracle in your graveyard) count once they've had a turn to use them. The others have to be in their hand, with what they need: "
    "another blue card to exile for Force of Will, an Island for Daze, black mana for Fatal Push (Kill). Games where Atraxa is already in play don't count.\n"))
has_table(False)
say("Post-board:\n")
has_table(True)
if not MARDU:
    late = [{**r, "late": int(r["late_games"]) / int(r["games"])} for r in csv.DictReader(open(HAS_DATA)) if r["strips_early"] == "0" and r["post"] == "0"]
    could, green = ([sum(float(r[c]) * int(r["games"]) * WHEN[int(r["turns_had"])] for r in late if r["turns_given"] == k and r["lands"] in ls)
                     / sum(int(r["games"]) * WHEN[int(r["turns_had"])] for r in late if r["turns_given"] == k and r["lands"] in ls) for k, ls in where]
                    for c, where in (("late", [("0", "1234")]), ("deathrite_with_green", [("0", l) for l in "1234"])))
    say(f"""They could have stopped Doomsday itself with Force of Will or Daze in {round(100 * (1 - could[0]))}% of these games. The "if they couldn't stop Doomsday" rows leave those games out, and those are the ones the solver uses (see the judgement calls).

They have a Deathrite Shaman and green mana, so it can exile an Oracle from your graveyard, in {", ".join(str(round(100 * g)) for g in green)}% of games when Doomsday resolves (1, 2, 3, and 4 or more lands).
""")
say("""## Judgement calls (not simulated)

""" + f"""- They fire off Strip Mine as soon as they can {round(100 * clock.STRIP_USED)}% of the time, and otherwise still have it (`STRIP_USED` in clock.py). The solver mixes the two Strip Mine tables that way.
{COUNTERS}- They play around you by keeping a mana up for {"Swords to Plowshares" if MARDU else "Fatal Push"} {round(100 * clock.holds_up("Mardu Energy" if MARDU else "Dimir Reanimator"))}% of the time (`HOLDS_UP` and `TAPS_OUT` in clock.py).
- When you don't say what they have, you've dealt with none of their creatures {round(100 * clock.DEALT_WITH[0])}% of the time, one {round(100 * clock.DEALT_WITH[1])}%, and two {round(100 * clock.DEALT_WITH[2])}% (`DEALT_WITH` in clock.py).
- Doomsday resolves after 1, 2, 3 or 4 of their turns {", ".join(f"{round(100 * v)}%" for v in WHEN.values())} of the time (`WHEN` in fit.py). It only affects the typical and cards tables.
- At least a {round(100 * clock.SAFEST)}% chance of surviving the first turn is always left, and half that for each turn after.
- {"Post-board, they swap 2 Galvanic Discharge and 2 Static Prison for 4 Thoughtseize." if MARDU else "Post-board, they swap 4 Fatal Push and 2 Treasure Cruise for 4 Stern Scolding and 2 Orcish Bowmasters."} Nobody has checked that against real sideboarding.

## What the simulation leaves out

{LEFT_OUT}
## Changing the weights

In the repo: edit `doomsday_bot/clock_weights.py`, then run `python research/fit.py {WHICH} --check` to see how far the new weights are from this data. `python research/fit.py {WHICH} --write` fits them again from scratch. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`. By hand: work out `need` for a board below, look it up in the finds table, and compare it with the board's own row.
""")
miss = collections.defaultdict(list)
for r in rows:
    if r["family"] == "board" and r["hand"] == 4 and r["blockers"] == 0 and r["k"] < 4:
        w = W[r["k"]]
        d, c = clock.board_damage(w, r["cards"], r["lands"]), clock.finds(w, r["cards"], r["lands"])
        miss[r["k"], len(r["cards"])] += [100 * abs(clock.look(c, L - d) - r["ge"][L - 1]) for L in range(4, 13)]
say("How far the weights are from the simulated boards below, on average, in points at 4 to 12 life:\n")
table(["Their permanents", "1 turn", "2 turns", "3 turns"], [[n, *(f"{sum(miss[k, n]) / len(miss[k, n]):.1f}" for k in (1, 2, 3))] for n in (0, 1, 2, 3)])

say("## Data 1: whole games\n\nThey play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life.\n")
games, hers, count = collections.defaultdict(dict), collections.defaultdict(dict), collections.Counter()
for r in rows:
    if r["family"] in ("game", "game_atraxa_out"):
        (games if r["family"] == "game" else hers)[r["scenario"]][r["k"]] = r["ge"]
body = []
for name, by in games.items():
    t, play, pol, post = name.split()
    if pol == "taps_out" or post == "g1":  # (keeping removal up post-board is only in the CSV)
        body.append([t[2:], "first" if play == "play" else "second", f"holds {REMOVAL}" if pol == HOLDS else "taps out", "yes" if post == "post" else "no", *(pct(by[k]) for k in (1, 2, 3))])
table(["Turns they'd had", "They went", "Mana", "Post-board", "1 turn", "2 turns", "3 turns"], body)

if not MARDU:
    say("Atraxa isn't in play yet in any of those games. Here's how often she already is when Doomsday resolves, tapping out in game 1, and how those games go:\n")
    for r in rows:
        if r["k"] == 1 and r["family"] in ("game", "game_atraxa_out"):
            count[r["family"], r["scenario"]] = r["n"]
    table(["Turns they'd had", "They went", "Atraxa is out", "1 turn", "2 turns"], [[name[2], "first" if " play " in name else "second",
          f"{100 * count['game_atraxa_out', name] / (count['game_atraxa_out', name] + count['game', name]):.0f}%", pct(by[1]), pct(by[2])]
          for name, by in hers.items() if name.endswith("taps_out g1")])

say("## Data 2: by lands, power on board and turns they'd had\n\nTapping out, game 1, going first and second together. Only cases seen in at least 2,000 games. 3 to 14 life.\n")
cells = collections.defaultdict(list)
for r in rows:
    if r["family"] == "game_lands_power" and r["t"] and r["k"] < 4 and r["lands"]:
        cells[r["t"], r["lands"], int(r["scenario"].split("power=")[1]), r["k"]].append(r)
body = []
for t, l, p, k in cells:
    if k == 1 and sum(r["n"] for r in cells[t, l, p, 1]) >= 2000:
        body.append([t, l, "8+" if p == 8 else p, f"{sum(r['n'] for r in cells[t, l, p, 1]):,}", *(pct(pool(cells[t, l, p, j])) for j in (1, 2, 3))])
table(["Turns they'd had", "Lands", "Power", "Games", "1 turn", "2 turns", "3 turns"], sorted(body, key=lambda b: (b[0], b[1], str(b[2]))))

say(f"## Data 3: set boards\n\nThese permanents ready to attack, {'no energy saved up' if MARDU else 'a graveyard from a real game'}, four random cards in hand. 3 to 14 life. \"All 100\" means all twelve are 100.\n")
boards = collections.defaultdict(dict)
for r in rows:
    if r["family"] == "board" and r["hand"] == 4 and r["blockers"] == 0:
        boards[r["scenario"].split(" lands=")[0], r["lands"]][r["k"]] = r["ge"]
order = sorted(boards, key=lambda b: (0 if b[0] == "nothing" else b[0].count(" + ") + 1))
few = [b for b in order if " + " not in b[0]]
table(["In play", "Lands", "1 turn", "2 turns", "3 turns"], [[n, l, *(pct(boards[n, l][k]) for k in (1, 2, 3))] for n, l in few])
more = [b for b in order if " + " in b[0]]
least = min(boards[b][3][L - 1] for b in more for L in LIVES)
if least > 0.8:
    say(f"With two or three permanents, 3 turns kills you at least {int(100 * least)}% of the time in every case here, so it's left out.\n")
upto = (1, 2) if least > 0.8 else (1, 2, 3)
table(["In play", "Lands", "1 turn", "2 turns", "3 turns"][:2 + len(upto)], [[n, l, *(pct(boards[n, l][k]) for k in upto)] for n, l in more])

say("## Data 4: what changes a set board\n\nThe same for no permanents and for one. 3 to 14 life. Pairs are in the CSV.\n")
kinds = {"hand=2 blockers=0": "2 cards in hand", "hand=6 blockers=0": "6 cards in hand", "hand=4 blockers=1": "you have a blocker", f"hand=4 {HOLDS}": f"keeps {REMOVAL} up", "hand=4 post": "post-board"}
other = collections.defaultdict(dict)
for r in rows:
    if r["family"].startswith("board") and len(r["cards"]) < 2:
        name, rest = r["scenario"].split(" lands=")
        if rest[2:] in kinds and not (name == "nothing" and "blockers=1" in rest):
            other[name, r["lands"], kinds[rest[2:]]][r["k"]] = r["ge"]
table(["In play", "Lands", "Changed", "1 turn", "2 turns"], [[*c, *(pct(by[k]) for k in (1, 2))] for c, by in sorted(other.items(), key=lambda x: (x[0][0] != "nothing", x[0][0], x[0][2], x[0][1]))])

OUT.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}: {OUT.stat().st_size // 1024} KB")
