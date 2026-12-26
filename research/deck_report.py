"""Write one deck's results and weights as a readable file, research/decks/<deck>/data.md.

    python research/deck_report.py "UBx Tempo"      or: all
"""
import collections
import csv
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent), str(pathlib.Path(__file__).resolve().parent)]
from doomsday_bot import clock, metagame, odds  # noqa: E402
from doomsday_bot.clock_weights import WEIGHTS  # noqa: E402
from weights import BOARDED, DECKS, WHEN, load, misses, slug  # noqa: E402

LIVES = range(3, 15)
BOMBS = {"Sneak and Show": "Atraxa, Emrakul or Omniscience", "Golgari Lands": "Marit Lage", "Simic Nadu": "Atraxa", "Dimir Doomsday": "their own Doomsday, already resolved,", "Dimir Reanimator": "Atraxa"}
# What the simulator plays in a simpler way than the real cards, for each deck
NOTES = {
    "Sneak and Show": ["Show and Tell also lets you put a card in. With a Thassa's Oracle in hand and few enough cards left, you'd win on their turn, so the solver counts Show and Tell as a dead card for them then. show_and_tell.csv has how much that slows them down.",
                       "Casting Emrakul with Omniscience counts as a win, because they attack for 15 on the extra turn."],
    "Temur Eldrazi": ["Devourer of Destiny's opening hand ability isn't used.", "Eye of Ugin's own ability and Echoing Cavern's aren't used: they cost too much this early."],
    "UBx Tempo": ["Tamiyo never flips. She has no power either way."],
    "Mono-Red Stompy": ["Fury, Pyrokinesis and Shatterskull Smashing never kill your creatures here.", "The Reflection from Fable only copies their best nontoken creature."],
    "Izzet Lurrus": ["Lurrus isn't cast. It costs six mana in all, so it's rare this early.", "They only point Lightning Bolt and Illuminating Lash at you once Doomsday has resolved."],
    "Azorius Blink": ["Phelia only ever blinks a warped Quantum Riddler, which is what the deck is built to do.", "Tamiyo never flips."],
    "Mono-White Stompy": ["Gemstone Caverns never starts in play.", "Haliya is never warped, Jennifer Walters never transforms and Essence Reliquary isn't used."],
    "Simic Nadu": ["Springheart Nantuko only makes 1/1 Insects. It never copies a creature.", "Creatures given haste by Lightning Greaves don't tap for mana that turn, so the longest turns are a little short."],
    "Golgari Midrange": ["Barrowgoyf counts a sorcery in your graveyard when Doomsday resolves, and an instant too after that.", "Sheoldred takes 2 for your draw step each turn. The solver counts the other cards you draw: with her in play, Brainstorm costs you 6 life."],
    "Mono-Black Scam": ["Sheoldred takes 2 for your draw step each turn. The solver counts the other cards you draw: with her in play, Brainstorm costs you 6 life.", "Boggart Trawler and Dauthi Voidwalker exiling your graveyard is counted as a card they have, not as damage."],
    "Golgari Lands": ["Marit Lage is made as soon as they can, and attacks a turn later.", "Ba Sing Se and Boseiju only make mana."],
    "Izzet Affinity": ["Maps never explore.", "Arcbound Ravager only sacrifices everything when they go all in."],
    "Dimir Doomsday": ["When their own Doomsday resolves, they win on their next turn if they have two mana, or the same turn with three blue mana and a card that draws."],
    "Izzet Tempo": ["They only point Lightning Bolt at you once Doomsday has resolved."],
    "Jund Midrange": ["Amped Raptor's free spell isn't counted when they go all in, so those turns are a little low.", "Lurrus isn't cast."],
    "Mono-Black Aggro": ["Super Shredder only grows from their own permanents leaving, not from your fetches.", "Dauthi Voidwalker never casts a card of yours."],
    "Daze Shredder": ["Super Shredder only grows from their own permanents leaving, not from your fetches.", "Lurrus isn't cast."],
    "Golgari Fleshraker": ["Basking Broodscale with Ghost Lantern and a way to start counts as a win as soon as they can finish with it.", "Tezzeret only searches, for a Ghost Lantern first. He never uses his other abilities."],
    "Misson Breach": ["Brain Freeze kills you with one other spell that turn: two copies mill the five cards you have left. It also counts Underworld Breach with Brain Freeze in their graveyard. This is nearly all of their clock.",
                      "They can also cast Brain Freeze on your own turn, when your spells add to its count. That isn't in the clock: the solver counts it like any other card they might have."],
    "Dimir Reanimator": ["They only Entomb Atraxa."],
    "Mardu Energy": ["Amped Raptor's free spell isn't counted when they go all in, so those turns are a little low.", "Ajani only flips when they have Goblin Bombardment or a second Ajani, and Ocelot Pride never gets the city's blessing."],
}


def pct(ge, lives=LIVES):
    v = [round(100 * ge[L - 1]) for L in lives]
    return f"all {v[0]}" if len(set(v)) == 1 else " ".join(map(str, v))


def report(name):
    rows, W, deck, out = load(name), WEIGHTS[name], metagame.deck_named(name), []
    say = out.append

    def table(head, body):
        say("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
        for r in body:
            say("| " + " | ".join(str(x) for x in r) + " |")
        say("")
    removal = next((c for c in ("Fatal Push", "Swords to Plowshares", "Lightning Bolt", "Galvanic Blast") if any(c == x for _, x, _ in deck["main"])), None)
    total = sum(r["n"] for r in rows if r["k"] == 1 and r["family"] in ("game", "game_answered", "board", "board_variant"))
    folder = f"research/decks/{slug(name)}"
    say(f"""# {name}: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about {total / 1e6:.1f} million simulated games. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `{folder}/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

{deck['list_title']} ({deck['list']}), from Metaconfluence's tier list: """ + ", ".join(f"{n} {c}" for n, c, _ in deck["main"]) + """.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. The solver reads these straight from the games.
""")
    said = lambda case: case.replace("holds up removal", f"keeps {removal} up") if removal else case  # noqa: E731
    read = lambda t, l: " ".join(f"{clock.look(t[l], L) * 100:.0f}" for L in LIVES)  # noqa: E731
    table(["Lands", "Case", "1 turn", "2 turns", "3 turns"], [[l, "normal", *(read(W[k]["typical"], l) for k in (1, 2, 3))] for l in range(5)]
          + [[l, said(case), *(read(W[k]["cases"][case], l) for k in (1, 2, 3))] for case in W[1]["cases"] for l in range(5)])
    say("What the solver ends up using, after the judgement calls below:\n")
    table(["Lands", "1 turn", "2 turns", "3 turns"], [[l, *(" ".join(str(round(100 * clock.kill_chance(name, k, L, l))) for L in LIVES) for k in (1, 2, 3))] for l in range(5)])
    say("""### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold """ + ", ".join(f"{v:.1f}" for v in W["hand"][0]) + """ cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.
""")
    table(["", "1 turn", "2 turns", "3 turns"], [["each card over the average", *(", ".join(map(str, W[k]["each card in hand over the average"])) for k in (1, 2, 3))]])
    if name == clock.SHOW_DECK:
        say("""### If Show and Tell is a dead card for them

With a Thassa's Oracle in your hand and two cards or fewer in your library (one more for each Narcomoeba you have), their Show and Tell wins you the game. This is how much of their chance of killing you is left when that's so for the last one, two or three of the turns you give them. The full data is in `show_and_tell.csv`.
""")
        table(["Lands", "1 turn", "2 turns", "3 turns"], [["3 or more" if l == 3 else l, *(", ".join(f"{100 * v:.0f}%" for v in clock.WITHOUT_SHOW[l][k]) for k in (1, 2, 3))] for l in (1, 2, 3)])
    m = misses(name)
    say("""## When you list their board

With three or fewer permanents that hurt you, the solver uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds
""")
    say("Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.\n")
    table(["In play", "1 turn", "2 turns", "3 turns"], [[c, *(f"{W[k]['damage'][c]:g}, x{W[k]['odds'][c]:g}" for k in (1, 2, 3))] for c in W[1]["damage"]])
    say("### What multiplies the odds on a board you list\n\nWith 1, 2, 3 and 4 or more lands. 1 means no change.\n")
    table(["When", "1 turn", "2 turns", "3 turns"], [["each card in hand after four", *(W[k]["each card in hand after four"] for k in (1, 2, 3))]]
          + [[said(n), *(", ".join(map(str, W[k]["on a board you can see"][n])) for k in (1, 2, 3))] for n in W[1]["on a board you can see"] if removal or n != "holds up removal"])
    avg = lambda k: (lambda x: f"{sum(x) / len(x):.1f}" if x else "0.0")([v[0] for v in m if v[3] == k])  # noqa: E731
    if m:
        say(f"To see how good those estimates are, I worked out every board of three from two of its permanents. They're {avg(1)}, {avg(2)} and {avg(3)} points off the real games on average, after 1, 2 and 3 turns.\n".replace("I worked out every board of three", "every board of three was worked out"))

    say("""## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.
""")
    for post in (False, True):
        if post:
            say("Post-board:\n")
        table(["Card", "Now", "After 1 turn", "After 2 turns", "After 3 turns"], [[c, *(", ".join(f"{v:.0f}" for v in row) for row in by)] for c, by in W["has post-board" if post else "has"].items()])
    counters = [t for t in odds.STOPS_DOOMSDAY if t + clock.NONE_THEN in W["has"]]
    use = [r for r in csv.DictReader(open(DECKS / slug(name) / "cards.csv", encoding="utf-8")) if (r["post"], r["strips_early"], r["hand"], r["turns_given"]) == ("0", "0", "all", "0") and r["turns_had"] != "0"]
    if counters:
        n = [int(r["games"]) * WHEN[int(r["turns_had"])] for r in use]
        late = sum(int(r["late_games"]) * WHEN[int(r["turns_had"])] for r in use)
        say(f"They could have stopped Doomsday itself in {round(100 * (1 - late / sum(n)))}% of these games. The \"if they couldn't stop Doomsday\" rows leave those games out, and those are the ones the solver uses.\n")
    swap = BOARDED.get(name, {})
    ins, outs = [f"{n} {c}" for c, n in swap.items() if n > 0], [f"{-n} {c}" for c, n in swap.items() if n < 0]
    say("## Judgement calls (not simulated)\n")
    say("\n".join(x for x in [
        "- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.",
        "- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board." if counters else "",
        "- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards." if counters else "",
        f"- They play around you by keeping a mana up for {removal} {round(100 * clock.HOLDS_UP)}% of the time (`HOLDS_UP` in clock.py)." if removal else "",
        f"- They fire off Strip Mine as soon as they can {round(100 * clock.STRIP_USED)}% of the time, and otherwise still have it (`STRIP_USED`)." if "Strip Mine" in W["has"] else "",
        f"- When you don't say what they have, you've dealt with none of their creatures {round(100 * clock.DEALT_WITH[0])}% of the time, one {round(100 * clock.DEALT_WITH[1])}%, and two {round(100 * clock.DEALT_WITH[2])}% (`DEALT_WITH`).",
        f"- Doomsday resolves after 1, 2, 3 or 4 of their turns {', '.join(f'{round(100 * v)}%' for v in WHEN.values())} of the time (`WHEN` in weights.py).",
        f"- At least a {round(100 * clock.SAFEST)}% chance of surviving the first turn is always left, and half that for each turn after.",
        f"- Post-board, they take out {', '.join(outs)} for {', '.join(ins)}. Nobody has checked that against real sideboarding." if swap else ""] if x) + "\n")
    say("## What the simulation leaves out\n")
    say("\n".join(["- You don't do anything: your own removal, discard and blockers aren't in it.",
                   "- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.",
                   "- Bowmasters pings from cards you draw aren't here. The solver counts them if Bowmasters is already in play.",
                   *(["- " + n for n in NOTES.get(name, [])])]) + "\n")
    say("""## Changing the weights

To make this deck faster or slower, add it to `ADJUST` in `doomsday_bot/clock.py`: `{"%s": 1}` adds a damage a turn. The judgement calls are there too. The tables themselves are in `clock_weights.py`, and `python research/weights.py "%s" --write` makes them again from the saved games. Then raise `SCORING` in `engine.py` and run `python tools/build_sandbox.py`.

## Data 1: whole games

They play from an opening hand, Doomsday resolves after that many of their turns, then you give them more. 3 to 14 life. Games they'd already won are left out.
""" % (name, name))
    games, count = collections.defaultdict(dict), collections.Counter()
    for r in rows:
        if r["family"] in ("game", "game_bomb_out"):
            games[r["family"], r["scenario"]][r["k"]] = r["ge"]
            if r["k"] == 1:
                count[r["family"], r["scenario"]] = r["n"]
    body = []
    for (fam, s), by in games.items():
        t, play, pol, post = s.split()[:4]
        if fam == "game" and (pol == "taps_out" or post == "g1"):
            body.append([t[2:], "first" if play == "play" else "second", f"keeps {removal} up" if pol == "holds_removal" else "taps out", "yes" if post == "post" else "no", *(pct(by[k]) for k in (1, 2, 3))])
    table(["Turns they'd had", "They went", "Mana", "Post-board", "1 turn", "2 turns", "3 turns"], body)
    bombs = [(s, by) for (fam, s), by in games.items() if fam == "game_bomb_out" and s.endswith("taps_out g1")]
    if bombs:
        say(f"Those games don't have {BOMBS.get(name, 'their biggest threat')} in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:\n")
        table(["Turns they'd had", "They went", "How often", "1 turn", "2 turns"], [[s[2], "first" if " play " in s else "second", f"{100 * count['game_bomb_out', s] / (count['game_bomb_out', s] + count['game', s]):.0f}%", pct(by[1]), pct(by[2])] for s, by in bombs])
    say("## Data 2: set boards\n\nThese permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.\n")
    boards = collections.defaultdict(dict)
    for r in rows:
        if r["family"] == "board" and r["hand"] == 4 and len(r["cards"]) < 3:
            boards[" + ".join(r["cards"]) or "nothing", len(r["cards"]), r["lands"]][r["k"]] = r["ge"]
    table(["In play", "Lands", "1 turn", "2 turns", "3 turns"], [[n, l, *(pct(by[k]) for k in (1, 2, 3))] for (n, c, l), by in sorted(boards.items(), key=lambda x: x[0][1])])
    path = DECKS / slug(name) / "data.md"
    path.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {path.relative_to(DECKS.parent.parent)}: {path.stat().st_size // 1024} KB")


def overview():
    """Every deck on one page: research/decks/README.md."""
    names = sorted((d["name"] for d in metagame.DECKS if d["name"] in WEIGHTS), key=lambda d: -sum(clock.kill_chance(d, k, L, 2) for k in (1, 2) for L in (4, 6, 8, 10, 12)))
    total = sum(metagame.TIER_WEIGHTS[d["tier"]] for d in metagame.DECKS)
    share = {d["name"]: metagame.TIER_WEIGHTS[d["tier"]] / total for d in metagame.DECKS}
    out = ["""# How soon each deck kills you after Doomsday

From simulated games of every deck on Metaconfluence's Timeless tier list. These are the solver's own numbers when you don't list their board: how often you're dead, in percent, if you give them that many turns. They have two lands, and each cell is for **4, 6, 8, 10 and 12 life**. The fastest decks come first.

| Deck | Share of the field | You give 1 turn | You give 2 turns |
|---|---|---|---|"""]
    cell = lambda d, k: ", ".join(f"{100 * clock.kill_chance(d, k, L, 2):.0f}" for L in (4, 6, 8, 10, 12))  # noqa: E731
    out += [f"| [{d}]({slug(d)}/data.md) | {100 * share[d]:.0f}% | {cell(d, 1)} | {cell(d, 2)} |" for d in names]
    avg = lambda k: ", ".join(f"{100 * sum(share[d] * clock.kill_chance(d, k, L, 2) for d in names) / sum(share[d] for d in names):.0f}" for L in (4, 6, 8, 10, 12))  # noqa: E731
    out.append(f"| **The whole field** | | **{avg(1)}** | **{avg(2)}** |")
    out.append("""
## What they have after one turn

How often they have each card for you, in percent, after you've given them one turn. They had two lands when Doomsday resolved, in game 1. Counterspells that could have stopped Doomsday only count if they've found one since.

| Deck | Cards |
|---|---|""")
    for d in names:
        has, row = WEIGHTS[d]["has"], []
        for t in has:
            if t.endswith(clock.NONE_THEN) or t.startswith("Strip Mine, "):
                continue
            row.append((clock.has_chance(d, t, 1, 2, False, True), t))
        out.append(f"| {d} | " + (", ".join(f"{t} {100 * p:.0f}" for p, t in sorted(row, reverse=True) if p >= 0.015) or "none the solver looks for") + " |")
    out.append("""
Each deck's folder has its own `data.md` with everything in readable tables, and the runs behind it: `games.csv`, `boards.csv` and `cards.csv`. What the simulation leaves out is in there too.
""")
    (DECKS / "README.md").write_text("\n".join(out), encoding="utf-8")
    print("Wrote research/decks/README.md")


if __name__ == "__main__":
    for d in [d["name"] for d in metagame.DECKS if (DECKS / slug(d["name"]) / "boards.csv").exists()] if sys.argv[1] == "all" else sys.argv[1:]:
        report(d)
    overview()
