"""Write one deck's results and weights as readable files: research/decks/<deck>/data.md for game 1, and post_board/data.md there.

    python research/deck_report.py "UBx Tempo"      or: all
"""
import collections
import csv
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent), str(pathlib.Path(__file__).resolve().parent)]
from doomsday_bot import clock, metagame, odds  # noqa: E402
from doomsday_bot.clock_weights import WEIGHTS  # noqa: E402
from weights import BOARDED, DECKS, KEPT, WHEN, load, misses, read, slug  # noqa: E402

LIVES = range(3, 15)
BOMBS = {"Sneak and Show": "Atraxa, Emrakul or Omniscience", "Golgari Lands": "Marit Lage", "Simic Nadu": "Atraxa", "Dimir Doomsday": "their own Doomsday, already resolved,", "Dimir Reanimator": "Atraxa"}
# What the simulator plays in a simpler way than the real cards, for each deck
NOTES = {
    "Sneak and Show": ["Show and Tell also lets you put a card in. With a Thassa's Oracle in hand and few enough cards left, you'd win on their turn, so Doomfish counts Show and Tell as a dead card for them then. show_and_tell.csv has how much that slows them down.",
                       "Casting Emrakul with Omniscience counts as a win, because they attack for 15 on the extra turn."],
    "Temur Eldrazi": ["Devourer of Destiny's opening hand ability isn't used.", "Eye of Ugin's own ability and Echoing Cavern's aren't used: they cost too much this early."],
    "UBx Tempo": ["Tamiyo never flips. She has no power either way."],
    "Mono-Red Stompy": ["Fury, Pyrokinesis and Shatterskull Smashing never kill your creatures here.", "The Reflection from Fable only copies their best nontoken creature."],
    "Izzet Lurrus": ["Lurrus isn't cast. It costs six mana in all, so it's rare this early.", "They only point Lightning Bolt and Illuminating Lash at you once Doomsday has resolved."],
    "Azorius Blink": ["Phelia only ever blinks a warped Quantum Riddler, which is what the deck is built to do.", "Tamiyo never flips."],
    "Mono-White Stompy": ["Gemstone Caverns never starts in play.", "Haliya is never warped, Jennifer Walters never transforms and Essence Reliquary isn't used."],
    "Simic Nadu": ["Springheart Nantuko only makes 1/1 Insects. It never copies a creature.", "Creatures given haste by Lightning Greaves don't tap for mana that turn, so the longest turns are a little short."],
    "Golgari Midrange": ["Barrowgoyf counts a sorcery in your graveyard when Doomsday resolves, and an instant too after that.", "Sheoldred takes 2 for your draw step each turn. Doomfish counts the other cards you draw: with her in play, Brainstorm costs you 6 life."],
    "Mono-Black Scam": ["Sheoldred takes 2 for your draw step each turn. Doomfish counts the other cards you draw: with her in play, Brainstorm costs you 6 life.", "Boggart Trawler and Dauthi Voidwalker exiling your graveyard is counted as a card they have, not as damage."],
    "Golgari Lands": ["Marit Lage is made as soon as they can, and attacks a turn later.", "Ba Sing Se and Boseiju only make mana."],
    "Izzet Affinity": ["Maps never explore.", "Arcbound Ravager only sacrifices everything when they go all in."],
    "Dimir Doomsday": ["When their own Doomsday resolves, they win on their next turn if they have two mana, or the same turn with three blue mana and a card that draws."],
    "Izzet Tempo": ["They only point Lightning Bolt at you once Doomsday has resolved."],
    "Jund Midrange": ["Amped Raptor's free spell isn't counted when they go all in, so those turns are a little low.", "Lurrus isn't cast."],
    "Mono-Black Aggro": ["Super Shredder only grows from their own permanents leaving, not from your fetches.", "Dauthi Voidwalker never casts a card of yours."],
    "Daze Shredder": ["Super Shredder only grows from their own permanents leaving, not from your fetches.", "Lurrus isn't cast."],
    "Golgari Fleshraker": ["Basking Broodscale with Ghost Lantern and a way to start counts as a win as soon as they can finish with it.", "Tezzeret only searches, for a Ghost Lantern first. He never uses his other abilities."],
    "Misson Breach": ["Brain Freeze kills you with one other spell that turn: two copies mill the five cards you have left. It also counts Underworld Breach with Brain Freeze in their graveyard. This is nearly all of their clock.",
                      "They can also cast Brain Freeze on your own turn, when your spells add to its count. That isn't in the clock: Doomfish counts it like any other card they might have."],
    "Dimir Reanimator": ["They only Entomb Atraxa.", "Post-board, they bring in 3 Psychic Frog for 2 Treasure Cruise and 1 Ponder in one game in four. With Frog in play, they discard an Atraxa they drew to it when they can Reanimate it."],
    "Mardu Energy": ["Amped Raptor's free spell isn't counted when they go all in, so those turns are a little low.", "Ajani only flips when they have Goblin Bombardment or a second Ajani, and Ocelot Pride never gets the city's blessing."],
}


def pct(ge, lives=LIVES):
    v = [round(100 * ge[L - 1]) for L in lives]
    return f"all {v[0]}" if len(set(v)) == 1 else " ".join(map(str, v))


def mulligans(name):
    """What they mulligan for post-board (Liam's rules, in clock.cpp), and what that does to their hand."""
    rows = [r for r in csv.DictReader(open(DECKS / "mulligans.csv", encoding="utf-8")) if r["deck"] == name]
    if not rows[0]["looks_for"]:
        return "They have too few cards against Doomsday to mulligan for, so they keep normal hands.", rows
    five = "always keep a five" if "counter" in rows[0]["looks_for"] else "ship one five in four"
    extra = {"Mardu Energy": " Strip Mine counts, and so does discard. On the draw they only keep a hand for discard alone half the time.", "Golgari Lands": " Strip Mine counts."}
    return f"They know you're on Doomsday, so they mulligan for {rows[0]['looks_for']} they can use early (Liam). They ship a seven and a six without it, and {five}.{extra.get(name, '')}", rows


def table(head, body):
    return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "".join("| " + " | ".join(str(x) for x in r) + " |\n" for r in body)


def post_report(name):
    """Post-board games have their own file, next to their data."""
    W, folder = WEIGHTS[name], f"research/decks/{slug(name)}/post_board"
    rows = [r for f in ("games", "boards") for r in read(name, f, True)]
    total = sum(int(r["games"]) for r in rows if r["turns"] == "1" and r["family"] in ("game", "board_variant"))
    swap = BOARDED.get(name, {})
    ins, outs = [f"{n} {c}" for c, n in swap.items() if n > 0], [f"{-n} {c}" for c, n in swap.items() if n < 0]
    leave = [c for c, n in swap.items() if n < 0 and c in KEPT]
    mix = "none, about half or all of it in 15%, 50% and 35%" if name == "Dimir Reanimator" else "none, about half or all of it in 35%, 45% and 20%"
    stay = f" They don't always side out all of their {" and ".join(leave)}, because of your Deathrite Shaman (Liam): they leave {mix} of these games, and bring in fewer cards then. The split is a guess." if leave else ""
    how, hands = mulligans(name)
    line = lambda t, l: " ".join(f"{clock.look(t[l], L) * 100:.0f}" for L in LIVES)  # noqa: E731
    out = [f"""# {name}, post-board

From about {total / 1e6:.1f} million simulated post-board games, kept apart from game 1 (`../data.md`), where they keep ordinary hands because Lurrus makes you look like a fair deck. Every number is a percentage of games. "3 to 14 life" means twelve numbers, for 3, 4, 5, ... 14 life.

## Their hands

{how}

""" + table(["On the", "Seven", "Six", "Five", "Four", "Cards on average", "Has one"], [[r["on_the"], *(f"{float(r[c]):.0f}%" for c in ("seven", "six", "five", "four")), r["cards"], f"{float(r['has_one']):.0f}%" if r["looks_for"] else "-"] for r in hands]) + f"""
With 0, 1, 2, 3 and 4 or more lands, they hold {", ".join(f"{v:.1f}" for v in W["hand"][1])} cards when Doomsday resolves. In game 1 it's {", ".join(f"{v:.1f}" for v in W["hand"][0])}.

{f"They take out {', '.join(outs)} for {', '.join(ins)}. Nobody has checked that against real sideboarding.{stay}" if swap else "They don't change their deck."}

## How soon they kill you

When you don't know their board, at 3 to 14 life. "0 lands" is when you went first and they haven't had a turn.

"""]
    out.append(table(["Lands", "Game", "1 turn", "2 turns", "3 turns"], [[l, game, *(line(W[k]["cases"]["post-board"] if post else W[k]["typical"], l) for k in (1, 2, 3))] for l in range(5) for post, game in ((True, "post-board"), (False, "game 1"))]))
    out.append("\n### By the hand they kept\n\nThey have two lands when Doomsday resolves. If they mulligan more or less than this in real games, these can be mixed again without simulating. `games.csv` has them for every number of lands (`game_lands_kept`).\n\n")
    kept, body = [r for r in csv.DictReader(open(DECKS / slug(name) / "post_board" / "games.csv", encoding="utf-8")) if r["family"] == "game_lands_kept" and " lands=2 " in r["scenario"] and int(r["scenario"][2]) in WHEN], []
    for q in (7, 6, 5, 4):
        for f in ("found", "missed"):
            by = [[r for r in kept if f" kept={q} {f} " in r["scenario"] and r["turns"] == str(k)] for k in (1, 2, 3)]
            if by[0]:
                w = [[int(r["games"]) * WHEN[int(r["scenario"][2])] for r in b] for b in by]
                body.append([q, "yes" if f == "found" else "no", f"{sum(int(r['games']) for r in by[0]):,}", *(" ".join(str(round(100 * sum(x * float(r[f"ge{L}"]) for x, r in zip(ww, b)) / sum(ww))) for L in LIVES) for ww, b in zip(w, by))])
    out.append(table(["Cards kept", "Had what they wanted", "Games", "1 turn", "2 turns", "3 turns"], body))
    out.append(f"""
### If you say how many cards they hold

Each card over their average multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Left blank, nothing changes.

""" + table(["", "1 turn", "2 turns", "3 turns"], [["each card over the average", *(", ".join(map(str, W[k]["each card in hand over the average"][1])) for k in (1, 2, 3))]]) + """
### When you list their board

What post-board multiplies the odds by, compared with the same board in game 1. They also have fewer cards left, which Doomfish takes off by itself.

""" + table(["", "1 turn", "2 turns", "3 turns"], [["post-board", *(", ".join(map(str, W[k]["on a board you can see"]["post-board"])) for k in (1, 2, 3))]]) + """
## Cards: how often they have each one for you

With 0, 1, 2, 3 and 4 or more lands. Permanents already in play don't count, because you'd see them.

""" + table(["Card", "Now", "After 1 turn", "After 2 turns", "After 3 turns"], [[c, *(", ".join(f"{v:.0f}" for v in row) for row in by)] for c, by in W["has post-board"].items()]))
    counters = [t for t in odds.STOPS_DOOMSDAY if t + clock.NONE_THEN in W["has post-board"]]
    if counters:
        out.append(stopped(name, True))
    out.append(f"\nThe runs are in `{folder}/`: `games.csv`, `boards.csv` and `cards.csv`. `../games.csv` and the rest may still have post-board rows from before they mulliganed. Doomfish doesn't use those.\n")
    (DECKS / slug(name) / "post_board" / "data.md").write_text("\n".join(out).replace("\n\n\n", "\n\n"), encoding="utf-8")


def stopped(name, post):
    use = [r for r in read(name, "cards", post) if (r["strips_early"], r["hand"], r["turns_given"]) == ("0", "all", "0") and r["turns_had"] != "0"]
    n, late = (sum(int(r[g]) * WHEN[int(r["turns_had"])] for r in use) for g in ("games", "late_games"))
    return f"They could have stopped Doomsday itself in {round(100 * (1 - late / n))}% of these games. The \"if they couldn't stop Doomsday\" rows leave those games out, and those are the ones Doomfish uses.\n"


def report(name):
    rows, W, deck, out = load(name), WEIGHTS[name], metagame.deck_named(name), []
    say = out.append

    def show(head, body):
        say(table(head, body))
    removal = next((c for c in ("Fatal Push", "Swords to Plowshares", "Lightning Bolt", "Galvanic Blast") if any(c == x for _, x, _ in deck["main"])), None)
    total = sum(r["n"] for r in rows if r["k"] == 1 and r["family"] in ("game", "game_answered", "board", "board_variant") and not r["scenario"].endswith("post") and " post" not in r["scenario"])
    folder = f"research/decks/{slug(name)}"
    say(f"""# {name}: how soon it kills you after Doomsday

Data and weights for the Doomsday Daily solver, from about {total / 1e6:.1f} million simulated games. This is game 1: post-board games, where they mulligan for hate or a counterspell, are in `post_board/data.md`. Use this file to check or change the weights **without simulating again**.

- **Every number here** is the chance, in percent, that they've done at least that much damage. Read it as "the chance you're dead at that life total".
- **"3 to 14 life"** means the twelve numbers are for 3, 4, 5, ... 14 life, in that order. Your life is what's left after Doomsday and anything else you pay.
- **"1 turn", "2 turns", "3 turns"** is how many turns you give them before you win.
- The full data is in the doomsday-bot repo: `{folder}/games.csv` (whole games), `boards.csv` (set boards) and `cards.csv` (which cards they have). It goes from 1 to 20 damage.

## The deck

{deck['list_title']} ({deck['list']}), from Metaconfluence's tier list: """ + ", ".join(f"{n} {c}" for n, c, _ in deck["main"]) + """.

## Typical games: when you don't know their board

3 to 14 life. "0 lands" is when you went first and they haven't had a turn. Doomfish reads these straight from the games.
""")
    said = lambda case: case.replace("holds up removal", f"keeps {removal} up") if removal else case  # noqa: E731
    read = lambda t, l: " ".join(f"{clock.look(t[l], L) * 100:.0f}" for L in LIVES)  # noqa: E731
    show(["Lands", "Case", "1 turn", "2 turns", "3 turns"], [[l, "normal", *(read(W[k]["typical"], l) for k in (1, 2, 3))] for l in range(5)]
          + [[l, said(case), *(read(W[k]["cases"][case], l) for k in (1, 2, 3))] for case in W[1]["cases"] if case != "post-board" for l in range(5)])
    say("What Doomfish ends up using, after the judgement calls below:\n")
    show(["Lands", "1 turn", "2 turns", "3 turns"], [[l, *(" ".join(str(round(100 * clock.kill_chance(name, k, L, l))) for L in LIVES) for k in (1, 2, 3))] for l in range(5)])
    say("""### If you say how many cards they hold

With 0, 1, 2, 3 and 4 or more lands, they hold """ + ", ".join(f"{v:.1f}" for v in W["hand"][0]) + """ cards on average when Doomsday resolves. Each card over that multiplies the odds that they kill you by the number here, with 1, 2, 3 and 4 or more lands. Less than 1 means a full hand is slower, because more of it isn't in play yet. Left blank, nothing changes.
""")
    show(["", "1 turn", "2 turns", "3 turns"], [["each card over the average", *(", ".join(map(str, W[k]["each card in hand over the average"][0])) for k in (1, 2, 3))]])
    say("""### If you aim Thought Scour at them

It puts two more cards in their graveyard. These are the same games with and without those cards, right after Doomsday: how often they've killed you, in percent. The full data is in `scour.csv`.
""")
    with open(DECKS / slug(name) / "scour.csv", encoding="utf-8") as f:
        scoured = [r for r in csv.DictReader(f) if r["turns_given"] != "0"]
    show(["Game", "Your life", "1 turn", "2 turns", "3 turns"], [["post-board" if p == "1" else "1", v, *(f"{float(r[f'life{v}']):.1f} to {float(r[f'milled{v}']):.1f}" for r in scoured if r["post"] == p)] for p in "01" for v in (4, 6, 8, 11)])
    if name == clock.SHOW_DECK:
        say("""### If Show and Tell is a dead card for them

With a Thassa's Oracle in your hand and two cards or fewer in your library (one more for each Narcomoeba you have), their Show and Tell wins you the game. This is how much of their chance of killing you is left when that's so for the last one, two or three of the turns you give them. The full data is in `show_and_tell.csv`.
""")
        show(["Lands", "1 turn", "2 turns", "3 turns"], [["3 or more" if l == 3 else l, *(", ".join(f"{100 * v:.0f}%" for v in clock.WITHOUT_SHOW[l][k]) for k in (1, 2, 3))] for l in (1, 2, 3)])
    m = misses(name)
    say("""## When you list their board

With three or fewer permanents that hurt you, Doomfish uses the games that started from that very board (Data 2 below). A bigger board starts from three of them and adds what the others do: some damage, and a change to the odds that they kill you.

### What each permanent adds
""")
    say("Damage, then what it multiplies the odds by. Most cards just attack, but some mostly make a big turn likelier.\n")
    show(["In play", "1 turn", "2 turns", "3 turns"], [[c, *(f"{W[k]['damage'][c]:g}, x{W[k]['odds'][c]:g}" for k in (1, 2, 3))] for c in W[1]["damage"]])
    say("### What multiplies the odds on a board you list\n\nWith 1, 2, 3 and 4 or more lands. 1 means no change.\n")
    show(["When", "1 turn", "2 turns", "3 turns"], [["each card in hand after four", *(W[k]["each card in hand after four"] for k in (1, 2, 3))]]
          + [[said(n), *(", ".join(map(str, W[k]["on a board you can see"][n])) for k in (1, 2, 3))] for n in W[1]["on a board you can see"] if removal and n == "holds up removal"])
    avg = lambda k: (lambda x: f"{sum(x) / len(x):.1f}" if x else "0.0")([v[0] for v in m if v[3] == k])  # noqa: E731
    if m:
        say(f"To see how good those estimates are, I worked out every board of three from two of its permanents. They're {avg(1)}, {avg(2)} and {avg(3)} points off the real games on average, after 1, 2 and 3 turns.\n".replace("I worked out every board of three", "every board of three was worked out"))

    say("""## Cards: how often they have each one for you

In percent, with 0, 1, 2, 3 and 4 or more lands. Cards they'd play on their own turn count once they've had a turn to use them. The rest have to be in their hand, with what they need: the mana, another card to exile, an Island for Daze. Permanents already in play don't count, because you'd see them.
""")
    show(["Card", "Now", "After 1 turn", "After 2 turns", "After 3 turns"], [[c, *(", ".join(f"{v:.0f}" for v in row) for row in by)] for c, by in W["has"].items()])
    left = [(t + end, W[key][t]) for key, end in (("mana left", ""), ("mana left post-board", ", post-board")) for t in W[key]]
    if left:
        say("\nAnd how often they can still cast that removal after a turn spent killing you as fast as they can (`open.csv`):\n")
        show(["Card", "After 1 turn", "After 2 turns", "After 3 turns"], [[t, *(", ".join(map(str, row)) for row in by)] for t, by in left])
    counters = [t for t in odds.STOPS_DOOMSDAY if t + clock.NONE_THEN in W["has"]]
    if counters:
        say(stopped(name, False))
    say("## Judgement calls (not simulated)\n")
    say("\n".join(x for x in [
        "- They play close to their fastest. How much they want each card was tuned by playing thousands of games and keeping the changes that killed you sooner. Discard and cards that lock you out kept their value, because real players cast those whatever it does to their clock.",
        "- Counting cards is the exception: decks with counterspells look for one first once Doomsday has resolved, before adding to their board." if counters else "",
        "- They never let Doomsday resolve if they can help it (Liam), so if it did, they had nothing that could stop it. They can still find something afterwards." if counters else "",
        f"- They play around you by keeping a mana up for {removal} {round(100 * clock.holds_up(name))}% of the time (`HOLDS_UP` and `TAPS_OUT` in clock.py)." if removal else "",
        f"- They fire off Strip Mine as soon as they can {round(100 * clock.STRIP_USED)}% of the time, and otherwise still have it (`STRIP_USED`)." if "Strip Mine" in W["has"] else "",
        f"- When you don't say what they have, you've dealt with none of their creatures {round(100 * clock.DEALT_WITH[0])}% of the time, one {round(100 * clock.DEALT_WITH[1])}%, and two {round(100 * clock.DEALT_WITH[2])}% (`DEALT_WITH`).",
        f"- Doomsday resolves after 1, 2, 3 or 4 of their turns {', '.join(f'{round(100 * v)}%' for v in WHEN.values())} of the time (`WHEN` in weights.py).",
        f"- At least a {round(100 * clock.SAFEST)}% chance of surviving the first turn is always left, and half that for each turn after."] if x) + "\n")
    say("## What the simulation leaves out\n")
    say("\n".join(["- You don't do anything: your own removal, discard and blockers aren't in it.",
                   "- Counterspells and removal stay in their hand. They never pay for Daze by returning a land.",
                   "- Bowmasters pings from cards you draw aren't here. Doomfish counts them if Bowmasters is already in play.",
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
        if fam == "game" and post == "g1":
            body.append([t[2:], "first" if play == "play" else "second", f"keeps {removal} up" if pol == "holds_removal" else "taps out", *(pct(by[k]) for k in (1, 2, 3))])
    show(["Turns they'd had", "They went", "Mana", "1 turn", "2 turns", "3 turns"], body)
    bombs = [(s, by) for (fam, s), by in games.items() if fam == "game_bomb_out" and s.endswith("taps_out g1")]
    if bombs:
        say(f"Those games don't have {BOMBS.get(name, 'their biggest threat')} in play yet, because you'd see it. Here's how often they do, tapping out in game 1, and how those games go:\n")
        show(["Turns they'd had", "They went", "How often", "1 turn", "2 turns"], [[s[2], "first" if " play " in s else "second", f"{100 * count['game_bomb_out', s] / (count['game_bomb_out', s] + count['game', s]):.0f}%", pct(by[1]), pct(by[2])] for s, by in bombs])
    say("## Data 2: set boards\n\nThese permanents ready to attack, four random cards in hand, and lands, a graveyard, Moxes and so on from real games. 3 to 14 life. Boards with three permanents are in `boards.csv`.\n")
    boards = collections.defaultdict(dict)
    for r in rows:
        if r["family"] == "board" and r["hand"] == 4 and len(r["cards"]) < 3:
            boards[" + ".join(r["cards"]) or "nothing", len(r["cards"]), r["lands"]][r["k"]] = r["ge"]
    show(["In play", "Lands", "1 turn", "2 turns", "3 turns"], [[n, l, *(pct(by[k]) for k in (1, 2, 3))] for (n, c, l), by in sorted(boards.items(), key=lambda x: x[0][1])])
    path = DECKS / slug(name) / "data.md"
    path.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {path.relative_to(DECKS.parent.parent)}: {path.stat().st_size // 1024} KB")


def overview():
    """Every deck on one page: research/decks/README.md."""
    names = sorted((d["name"] for d in metagame.DECKS if d["name"] in WEIGHTS), key=lambda d: -sum(clock.kill_chance(d, k, L, 2) for k in (1, 2) for L in (4, 6, 8, 10, 12)))
    total = sum(metagame.TIER_WEIGHTS[d["tier"]] for d in metagame.DECKS)
    share = {d["name"]: metagame.TIER_WEIGHTS[d["tier"]] / total for d in metagame.DECKS}
    out = ["""# How soon each deck kills you after Doomsday

From simulated games of every deck on Metaconfluence's Timeless tier list. These are Doomfish's own numbers when you don't list their board: how often you're dead, in percent, if you give them that many turns. They have two lands, and each cell is for **4, 6, 8, 10 and 12 life**. The fastest decks come first.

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
        out.append(f"| {d} | " + (", ".join(f"{t} {100 * p:.0f}" for p, t in sorted(row, reverse=True) if p >= 0.015) or "none Doomfish looks for") + " |")
    out.append("""
Each deck's folder has its own `data.md` with everything in readable tables, and the runs behind it: `games.csv`, `boards.csv` and `cards.csv`. What the simulation leaves out is in there too.
""")
    (DECKS / "README.md").write_text("\n".join(out), encoding="utf-8")
    print("Wrote research/decks/README.md")


def post_overview():
    """Every deck's post-board games side by side with game 1, in research/decks/POST_BOARD.md."""
    names = [d["name"] for d in metagame.DECKS]
    out = ["""# Post-board: what changes when they know you're on Doomsday

In game 1 every deck keeps ordinary hands, because Lurrus makes you look like a fair deck. Post-board they mulligan for something that stops you (Liam's rules):

- **Decks with Force of Will or Daze** look for a free counterspell, or a one-mana one or discard. They ship a seven and a six without it, and keep any five.
- **The rest** look for hate they can cast by their second turn: Chalice of the Void, Blood Moon, Magus of the Moon, Thalia, Anointed Peacekeeper, Disruptor Flute, Thought-Knot Seer, Juggernaut Peddler, Mai, Warping Wail, Endurance or discard. They ship a seven and a six without it, and one five in four. They never ship a four.
- **Strip Mine** counts as hate for Mardu Energy and Golgari Lands. On the draw, Mardu only keeps a hand for discard alone half the time.
- **A combo deck** also keeps a hand that can win first.
- **Izzet Affinity and Golgari Fleshraker** have too few of these cards to look for, so they keep ordinary hands.
- **Cheap removal** (Fatal Push, Swords to Plowshares and the like) isn't for Oracle, it's for your Deathrite Shaman, so they often leave some in. How much is up to the pilot. In each game they leave in none, about half or all of what they'd cut, 35%, 45% and 20% of the time, and bring in fewer cards to make room. Dimir Reanimator keeps more, 15%, 50% and 35%, because an active Deathrite shuts it off. The percentages are guesses.
- **Dimir Reanimator** always brings in 2 Force of Negation, which Muxus's list doesn't have, so it has them here instead of 2 of its 4 Stern Scolding. In one game in four, 3 Psychic Frog also come in for 2 Treasure Cruise and 1 Ponder, and Frog can discard Atraxa for Reanimate. "Sometimes, but not most of them" is Liam's; the one in four, and what comes out, are guesses.

## Their hands

| Deck | Looks for | Seven | Six | Five | Four | Has one |
|---|---|---|---|---|---|---|"""]
    for d in names:
        r = mulligans(d)[1]
        avg = lambda c: sum(float(x[c]) for x in r) / 2  # noqa: E731
        out.append(f"| {d} | {r[0]['looks_for'] or 'nothing'} | " + " | ".join(f"{avg(c):.0f}%" for c in ("seven", "six", "five", "four")) + f" | {f'{avg("has_one"):.0f}%' if r[0]['looks_for'] else '-'} |")
    out.append("""
## How soon they kill you

How often you're dead, in percent, at **4, 8 and 12 life** when they have two lands and you don't list their board.

| Deck | Give 1 turn: game 1 | Post-board | Give 2 turns: game 1 | Post-board |
|---|---|---|---|---|""")
    cell = lambda d, k, post: ", ".join(f"{100 * clock.kill_chance(d, k, L, 2, post=post):.0f}" for L in (4, 8, 12))  # noqa: E731
    out += [f"| {d} | " + " | ".join(cell(d, k, post) for k in (1, 2) for post in (False, True)) + " |" for d in names]
    share = {d["name"]: metagame.TIER_WEIGHTS[d["tier"]] for d in metagame.DECKS}
    field = lambda k, post: ", ".join(f"{100 * sum(share[d] * clock.kill_chance(d, k, L, 2, post=post) for d in names) / sum(share.values()):.0f}" for L in (4, 8, 12))  # noqa: E731
    out.append("| **The whole field** | " + " | ".join(f"**{field(k, post)}**" for k in (1, 2) for post in (False, True)) + " |")
    out.append("""
## What they have after one turn

They've had one turn when Doomsday resolves, and you give them one more. Post-board, in percent, with game 1 in brackets where the card is in both. Counterspells that could have stopped Doomsday only count if they've found one since. A card can go down post-board, because they've often used it on you before Doomsday, or they side it out.

| Deck | Cards |
|---|---|""")
    for d in names:
        row = []
        for t in WEIGHTS[d]["has post-board"]:
            if t.endswith(clock.NONE_THEN) or t.startswith("Strip Mine, "):
                continue
            row.append((clock.has_chance(d, t, 1, 1, True, True), clock.has_chance(d, t, 1, 1, False, True), t))
        out.append(f"| {d} | " + (", ".join(f"{t} {100 * p:.0f}{f' ({100 * g:.0f})' if g is not None else ''}" for p, g, t in sorted(row, key=lambda x: -x[0]) if p >= 0.015) or "none Doomfish looks for") + " |")
    out.append("""
Each deck's `post_board` folder has its own `data.md` and the runs behind it. They're split by how many cards were kept and whether the hand had what they wanted, so how much they mulligan can be changed without simulating again.
""")
    (DECKS / "POST_BOARD.md").write_text("\n".join(out), encoding="utf-8")
    print("Wrote research/decks/POST_BOARD.md")


if __name__ == "__main__":
    for d in [d["name"] for d in metagame.DECKS if (DECKS / slug(d["name"]) / "boards.csv").exists()] if sys.argv[1] == "all" else sys.argv[1:]:
        report(d)
        post_report(d)
    overview()
    post_overview()
