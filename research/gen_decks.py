"""Write research/decks.h: the facts the simulator needs about every card and deck.

    python research/gen_decks.py path/to/forge/checkout research/decks.h

Costs, types and power come from Forge's card files (github.com/Card-Forge/forge), the lists from metagame.py and what
counts as each threat from odds.py, so none of them is typed in twice."""
import json, pathlib, re, sys, unicodedata
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from doomsday_bot import metagame, odds
FORGE = pathlib.Path(sys.argv[1])
def slug(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9]+", "_", n.replace("'", "").replace(",", ""))).strip("_")
def files():
    out = {}
    for f in FORGE.glob("forge-gui/res/cardsfolder/*/*.txt"): out[f.stem] = f
    return out
FILES = files()
BIT = dict(W=1, U=2, B=4, R=8, G=16, C=32)
ANY = 63
BASIC = dict(Plains=1, Island=2, Swamp=4, Mountain=8, Forest=16)
TYPES = dict(Land=1, Creature=2, Artifact=4, Enchantment=8, Planeswalker=16, Instant=32, Sorcery=64, Kindred=128)
FLAGS = dict(FLY=1, HASTE=2, DOUBLE=4, LEGEND=8, ELDRAZI=16, FETCH=32, SHOCK=64, TAPPED=128, MDFC=256, HUMAN=512)
# lands: what they tap for. CREATURE: colors only for creature spells. ELD: the second mana only for Eldrazi.
LANDS = {"Ancient Tomb": 32, "Strip Mine": 32, "Eldrazi Temple": 32, "Petrified Hamlet": 32, "Library of Alexandria": 32, "Field of the Dead": 32, "Thespian's Stage": 32,
         "Blast Zone": 32, "Ghost Quarter": 32, "Eye of Ugin": 0, "Dark Depths": 0, "Cavern of Souls": ANY, "Echoing Cavern": ANY, "Gemstone Caverns": 32,
         "Great Furnace": 8, "Seat of the Synod": 2, "Vault of Whispers": 4, "Sokenzan, Crucible of Defiance": 8, "Takenuma, Abandoned Mire": 4, "Boseiju, Who Endures": 16,
         "Fiery Islet": 10, "Spirebluff Canal": 10, "Darkslick Shores": 6, "Branchloft Pathway": 1, "Nurturing Peatland": 20, "Llanowar Wastes": 20 | 32,
         "Ba Sing Se": 16, "Bojuka Bog": 4, "Yavimaya, Cradle of Growth": 16, "Urborg, Tomb of Yawgmoth": 4}
FETCH = {"Misty Rainforest": 18, "Polluted Delta": 6, "Scalding Tarn": 10, "Flooded Strand": 3, "Arid Mesa": 9, "Bloodstained Mire": 12, "Marsh Flats": 5,
         "Verdant Catacombs": 20, "Windswept Heath": 17, "Wooded Foothills": 24}
ALWAYS_TAPPED = {"Field of the Dead", "Bojuka Bog"}
def facts(name):
    s = slug(name).lower()
    f = FILES.get(s) or next(FILES[x] for x in sorted(FILES) if x.startswith(s + "_"))
    faces = f.read_text(encoding="utf-8").split("ALTERNATE")
    def g(face, k): return next((l.split(":", 1)[1].strip() for l in face.split("\n") if l.startswith(k + ":")), "")
    a = faces[0]; types, text, cost = g(a, "Types"), g(a, "Oracle"), g(a, "ManaCost")
    t = sum(v for k, v in TYPES.items() if k in types.split())
    generic, pips = 0, []
    for x in ([] if cost in ("", "no cost") else cost.split()):
        if x.isdigit(): generic += int(x)
        elif x == "X" or "P" in x: pass
        else: pips.append(sum(BIT[ch] for ch in x))
    color = 0 if "Devoid" in text.split("\\n")[0] or t & 1 else sum({b for p in pips for b in (1, 2, 4, 8, 16) if p & b})
    pt = g(a, "PT").split("/") if g(a, "PT") else ["0", "0"]
    num = lambda v: int(re.sub(r"\D", "", v) or 0)
    fl = 0
    lines = [l.strip() for l in re.sub(r"\([^)]*\)", "", text).split("\\n")]
    words = {w.strip().lower() for l in lines for w in l.split(",")}
    fl |= FLAGS["FLY"] * ("flying" in words) | FLAGS["HASTE"] * ("haste" in words) | FLAGS["DOUBLE"] * ("double strike" in words)
    fl |= FLAGS["LEGEND"] * ("Legendary" in types) | FLAGS["ELDRAZI"] * ("Eldrazi" in types or "changeling" in text.lower()[:12] or "changeling" in words) | FLAGS["HUMAN"] * ("Human" in types)
    mask = 0
    if t & 1:
        if name in FETCH: fl |= FLAGS["FETCH"]; mask = FETCH[name]
        elif name in LANDS: mask = LANDS[name]
        else:
            mask = sum(v for k, v in BASIC.items() if k in types.split()); assert mask, name
            fl |= FLAGS["SHOCK"] * ("pay 2 life" in text)
        fl |= FLAGS["TAPPED"] * ((" enters tapped." in text and "unless" not in text) or name in ALWAYS_TAPPED)
        kinds = sum(v for k, v in BASIC.items() if k in types.split())
    else:
        kinds = 0
        if len(faces) > 1 and g(faces[1], "Types").startswith("Land"):
            fl |= FLAGS["MDFC"]; mask = BIT[re.search(r"Add \{(\w)\}", g(faces[1], "Oracle")).group(1)]
    return dict(mv=generic + len(pips), generic=generic, pips=pips, types=t, color=color, pow=num(pt[0]), flags=fl, mask=mask, kinds=kinds)
names = []
for d in metagame.DECKS:
    for z in ("main", "side"):
        for _, c, _ in d[z]:
            if c not in names: names.append(c)
for t in odds.THREATS.values():
    for c in t:
        if c not in names: names.append(c)
names.append("Thieving Magpie")
out = ["/* Written by research/gen_decks.py. Don't edit: it's every card's facts, every deck list and what counts as each threat. */", "enum Card : unsigned short {"]
out += ["  " + ", ".join(slug(n) for n in names[i:i + 8]) + "," for i in range(0, len(names), 8)]
TOKENS = [("Spawn", 0, 2, FLAGS["ELDRAZI"]), ("Army", 0, 2, 0), ("Monk", 1, 2, 0), ("Goblin", 2, 2, 0), ("Reflection", 2, 10, 0), ("Zombie", 2, 2, 0), ("Drone", 1, 6, 1), ("Map", 0, 4, 0),
          ("Munitions", 0, 4, 0), ("Treasure", 0, 4, 0), ("Clue", 0, 4, 0), ("Marit_Lage", 20, 2, 9), ("Insect", 1, 2, 0), ("Spirit", 1, 2, 2), ("Bent_Land", 0, 3, 2), ("Cat_Warrior", 2, 2, 0), ("Cat", 1, 2, 0)]
out += ["  " + ", ".join("T_" + t[0] for t in TOKENS) + ", NCARDS", "};", "struct Fact { const char *name; int mv, generic, np; unsigned char pip[4]; int types, color, pow, flags, mask, kinds; };",
        "static const Fact F[NCARDS] = {"]
for n in names:
    x = facts(n); p = (x["pips"] + [0] * 4)[:4]
    assert len(x["pips"]) <= 4, n
    out.append(f'  {{{json.dumps(n, ensure_ascii=False)}, {x["mv"]}, {x["generic"]}, {len(x["pips"])}, {{{",".join(map(str, p))}}}, {x["types"]}, {x["color"]}, {x["pow"]}, {x["flags"]}, {x["mask"]}, {x["kinds"]}}},')
for t in TOKENS: out.append(f'  {{"{t[0].replace("_", " ")}", 0, 0, 0, {{0,0,0,0}}, {t[2]}, {0 if t[0] in ("Spawn","Drone","Map","Munitions","Treasure","Clue","Spirit") else 64}, {t[1]}, {t[3]}, 0, 0}},')
out += ["};", "struct Slot { unsigned short c; unsigned char main, side; };", "struct DeckList { const char *name; int n; Slot s[48]; };", f"static const DeckList DECKS[{len(metagame.DECKS)}] = {{"]
for d in metagame.DECKS:
    m = {}
    for i, z in enumerate(("main", "side")):
        for n, c, _ in d[z]: m.setdefault(c, [0, 0])[i] += n
    out.append(f'  {{"{d["name"]}", {len(m)}, {{' + ", ".join(f"{{{slug(c)},{a},{b}}}" for c, (a, b) in m.items()) + "}},")
out += ["};", "struct Way { unsigned short c; unsigned char cost, pitch; };", "struct Threat { const char *name; int held, n; Way w[12]; };", f"static const Threat THREATS[{len(odds.THREATS)}] = {{"]
for t, ways in odds.THREATS.items():
    out.append(f'  {{"{t}", {int(t in odds.HELD)}, {len(ways)}, {{' + ", ".join(f"{{{slug(c)},{cost},{BIT.get(p, 0)}}}" for c, (cost, p) in ways.items()) + "}},")
out += ["};", f"enum {{ NDECKS = {len(metagame.DECKS)}, NTHREATS = {len(odds.THREATS)} }};",
        "static int stops_doomsday(const char *t) { return " + " || ".join(f'!strcmp(t, "{t}")' for t in odds.STOPS_DOOMSDAY) + "; }", ""]
pathlib.Path(sys.argv[2]).write_text("\n".join(out), encoding="utf-8")
print(len(names), "cards")
