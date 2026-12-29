"""Timeless metagame snapshot: the opponents the daily boards are built against.

A fixed record, not fetched at runtime. To refresh it, read metaconfluence.com's
Timeless tier list and each deck's list, then update SNAPSHOT_DATE and DECKS
below (see "Updating the metagame" in the README). The bot and both sandboxes
read this same file.

Credit: the metagame snapshot is Metaconfluence's Timeless tier list
(https://metaconfluence.com/tier-lists/timeless-tier-list/), last updated
Dec 5, 2026. Every deck on it is here: A, B, C and D tiers plus the two New
Brews. Each list is the Moxfield deck that the deck's metaconfluence.com page
embeds, read Dec 24, 2026. The player who piloted or built each list is the
name after the dash in its Moxfield title ("Mardu Energy - Korae"); some lists
name no one. Both links are kept with every deck so boards can credit them.
"""

from __future__ import annotations

SNAPSHOT_DATE = "2026-12-05"
SOURCE = "https://metaconfluence.com/tier-lists/timeless-tier-list/"
SOURCE_NAME = "Metaconfluence"
READ_ON = "2026-12-24"

# How often each tier's decks show up as the day's opponent: an A-tier deck
# is four times as likely as a D-tier deck or a New Brew.
TIER_WEIGHTS = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1, "New Brew": 1}

# The decks that can have Lurrus of the Dream-Den as their companion in game 1: it's in the sideboard, and no permanent in the main deck costs
# more than two. (Dimir Reanimator has one too, but Atraxa stops it being the companion.) Before their first turn it's often all you know.
LURRUS_DECKS = ("Mardu Energy", "UBx Tempo", "Izzet Lurrus", "Dimir Doomsday", "Jund Midrange", "Mono-Black Aggro", "Daze Shredder")

# Cards in these lists that matter against a Doomsday pile, and how.
# Only cards whose effect on Doomsday is well known are listed; everything else
# is treated as ordinary board presence.
ROLES = {
    # counters (held in hand)
    "Force of Will": ("counter", "free counterspell"),
    "Force of Negation": ("counter", "free on your turn against noncreature spells"),
    "Daze": ("counter", "free soft counter unless you pay 1"),
    "Spell Pierce": ("counter", "counters a noncreature spell unless you pay 2"),
    "Flusterstorm": ("counter", "counters an instant or sorcery unless you pay 1 (storm)"),
    "Stern Scolding": ("counter", "counters a creature spell with power or toughness 2 or less, such as Thassa's Oracle"),
    "Stifle": ("counter", "counters an activated or triggered ability, such as Thassa's Oracle's"),
    "Consign to Memory": ("counter", "counters a triggered ability, such as Thassa's Oracle's"),
    # graveyard and library
    "Faerie Macabre": ("graveyard", "exiles up to two cards from a graveyard at instant speed, for free"),
    "Endurance": ("graveyard", "flash: puts a player's graveyard on the bottom of their library"),
    "Leyline of the Void": ("graveyard", "cards going to your graveyard are exiled instead"),
    "Deathrite Shaman": ("graveyard", "can exile cards from graveyards"),
    "Dauthi Voidwalker": ("graveyard", "your cards going to the graveyard are exiled with void counters instead"),
    "Tormod's Crypt": ("graveyard", "can exile your graveyard"),
    "Surgical Extraction": ("graveyard", "exiles a card in a graveyard and every copy from hand and library"),
    # hate pieces and taxes (in play)
    "Chalice of the Void": ("tax", "counters spells with mana value equal to its counters"),
    "Thalia, Guardian of Thraben": ("tax", "noncreature spells cost 1 more"),
    "Harbinger of the Seas": ("tax", "nonbasic lands are Islands"),
    "Magus of the Moon": ("tax", "nonbasic lands are Mountains"),
    "Blood Moon": ("tax", "nonbasic lands are Mountains"),
    "Pithing Needle": ("tax", "stops activated abilities of the named card"),
    "Orcish Bowmasters": ("tax", "pings and makes an Orc whenever you draw past your first card each turn"),
    "Strip Mine": ("land", "can destroy one of your lands"),
    "Thoughtseize": ("discard", "already took a card from your hand"),
    "Duress": ("discard", "already took a noncreature, nonland card from your hand"),
    "Inquisition of Kozilek": ("discard", "already took a card with mana value 3 or less from your hand"),
}

# Main deck and sideboard: (count, card, type). Types follow Moxfield's grouping.
DECKS = [
    {
        "name": "Mardu Energy", "tier": "A",
        "page": "https://metaconfluence.com/timeless-deck-list/mardu-energy/",
        "list": "https://moxfield.com/decks/fl8yBkIyv0inRz487qpELQ", "list_title": "Mardu Energy - Korae",
        "main": [
            (4, "Ajani, Nacatl Pariah", "creature"), (4, "Amped Raptor", "creature"), (4, "Guide of Souls", "creature"),
            (4, "Juggernaut Peddler", "creature"), (4, "Ocelot Pride", "creature"), (4, "Orcish Bowmasters", "creature"),
            (2, "Ragavan, Nimble Pilferer", "creature"), (2, "Galvanic Discharge", "instant"), (4, "Swords to Plowshares", "instant"),
            (3, "Goblin Bombardment", "enchantment"), (2, "Static Prison", "enchantment"),
            (4, "Arid Mesa", "land"), (1, "Blood Crypt", "land"), (3, "Bloodstained Mire", "land"), (1, "Elegant Parlor", "land"),
            (2, "Godless Shrine", "land"), (4, "Marsh Flats", "land"), (1, "Plains", "land"), (2, "Sacred Foundry", "land"),
            (4, "Strip Mine", "land"), (1, "Swamp", "land"),
        ],
        "side": [
            (4, "Library of Alexandria", "land"), (2, "Lithomantic Barrage", "sorcery"), (1, "Lurrus of the Dream-Den", "creature"),
            (3, "Prismatic Ending", "sorcery"), (1, "Static Prison", "enchantment"), (4, "Thoughtseize", "sorcery"),
        ],
    },
    {
        "name": "Dimir Reanimator", "tier": "A",
        "page": "https://metaconfluence.com/timeless-deck-list/dimir-reanimator/",
        "list": "https://moxfield.com/decks/75nm6ymfAUWONYNjhmjCjw", "list_title": "Dimir Reanimator - Muxus",
        "changed": "2 Force of Negation instead of 2 Stern Scolding in the sideboard",  # they always bring them in against you (Liam)
        "main": [
            (1, "Atraxa, Grand Unifier", "creature"), (4, "Deathrite Shaman", "creature"), (4, "Hydroponics Architect", "creature"),
            (2, "Orcish Bowmasters", "creature"), (2, "Ponder", "sorcery"), (4, "Reanimate", "sorcery"), (2, "Treasure Cruise", "sorcery"),
            (4, "Brainstorm", "instant"), (4, "Daze", "instant"), (4, "Entomb", "instant"), (4, "Fatal Push", "instant"),
            (4, "Force of Will", "instant"), (1, "Mystical Tutor", "instant"),
            (1, "Breeding Pool", "land"), (1, "Flooded Strand", "land"), (1, "Island", "land"), (4, "Misty Rainforest", "land"),
            (4, "Polluted Delta", "land"), (3, "Strip Mine", "land"), (1, "Swamp", "land"), (1, "Undercity Sewers", "land"),
            (4, "Watery Grave", "land"),
        ],
        "side": [
            (2, "Harbinger of the Seas", "creature"), (1, "Lurrus of the Dream-Den", "creature"), (2, "Orcish Bowmasters", "creature"),
            (3, "Psychic Frog", "creature"), (2, "Force of Negation", "instant"), (2, "Stern Scolding", "instant"),
            (2, "Tamiyo, Inquisitive Student", "creature"), (1, "Unable to Scream", "enchantment"),
        ],
    },
    {
        "name": "Sneak and Show", "tier": "B",
        "page": "https://metaconfluence.com/timeless-deck-list/sneak-and-show/",
        "list": "https://moxfield.com/decks/Kmy0m8MjcU26FAwU-B1W_A", "list_title": "Sneak and Show - Novos",
        "main": [
            (4, "Atraxa, Grand Unifier", "creature"), (4, "Emrakul, the Aeons Torn", "creature"),
            (4, "Ponder", "sorcery"), (4, "Show and Tell", "sorcery"), (4, "Stock Up", "sorcery"),
            (4, "Brainstorm", "instant"), (4, "Force of Will", "instant"), (2, "Mystical Tutor", "instant"),
            (1, "Sink into Stupor", "instant"), (4, "Chrome Mox", "artifact"), (2, "Vexing Bauble", "artifact"),
            (2, "Omniscience", "enchantment"), (4, "Sneak Attack", "enchantment"),
            (4, "Ancient Tomb", "land"), (1, "Island", "land"), (1, "Misty Rainforest", "land"), (1, "Mountain", "land"),
            (1, "Polluted Delta", "land"), (4, "Scalding Tarn", "land"), (4, "Steam Vents", "land"), (1, "Thundering Falls", "land"),
        ],
        "side": [
            (4, "Consumed by History", "instant"), (2, "Force of Negation", "instant"), (2, "Hexing Squelcher", "creature"),
            (2, "Into the Flood Maw", "instant"), (3, "Ragavan, Nimble Pilferer", "creature"), (2, "Vexing Bauble", "artifact"),
        ],
    },
    {
        "name": "Temur Eldrazi", "tier": "B",
        "page": "https://metaconfluence.com/timeless-deck-list/temur-eldrazi/",
        "list": "https://moxfield.com/decks/Kc1W-meuj0KleK3h-_0HTw", "list_title": "Temur Eldrazi - Eldritch",
        "main": [
            (2, "Devourer of Destiny", "creature"), (4, "Eldrazi Linebreaker", "creature"), (4, "Faceless Agent", "creature"),
            (4, "Glaring Fleshraker", "creature"), (4, "It That Heralds the End", "creature"), (2, "Sire of Seven Deaths", "creature"),
            (4, "Sowing Mycospawn", "creature"), (4, "Thought-Knot Seer", "creature"), (4, "Kozilek's Command", "instant"),
            (4, "Echoes of Eternity", "enchantment"),
            (4, "Ancient Tomb", "land"), (4, "Cavern of Souls", "land"), (4, "Echoing Cavern", "land"), (4, "Eldrazi Temple", "land"),
            (3, "Eye of Ugin", "land"), (4, "Petrified Hamlet", "land"), (1, "Yavimaya, Cradle of Growth", "land"),
        ],
        "side": [
            (1, "Blast Zone", "land"), (4, "Chalice of the Void", "artifact"), (3, "Dismember", "instant"),
            (2, "Disruptor Flute", "artifact"), (4, "Leyline of the Void", "enchantment"), (1, "Warping Wail", "instant"),
        ],
    },
    {
        "name": "UBx Tempo", "tier": "B",
        "page": "https://metaconfluence.com/timeless-deck-list/ubx-tempo/",
        "list": "https://moxfield.com/decks/RGnbufjtwUGoHLoqHbsNEA", "list_title": "UBx Tempo - Chestheir",
        "main": [
            (4, "Deathrite Shaman", "creature"), (4, "Hydroponics Architect", "creature"), (4, "Orcish Bowmasters", "creature"),
            (3, "Psychic Frog", "creature"), (2, "Tamiyo, Inquisitive Student", "creature"),
            (1, "Bloodchief's Thirst", "sorcery"), (3, "Ponder", "sorcery"), (3, "Treasure Cruise", "sorcery"),
            (4, "Brainstorm", "instant"), (4, "Daze", "instant"), (4, "Fatal Push", "instant"), (4, "Force of Will", "instant"),
            (1, "Breeding Pool", "land"), (1, "Island", "land"), (3, "Misty Rainforest", "land"), (4, "Polluted Delta", "land"),
            (2, "Scalding Tarn", "land"), (4, "Strip Mine", "land"), (1, "Swamp", "land"), (1, "Undercity Sewers", "land"),
            (3, "Watery Grave", "land"),
        ],
        "side": [
            (1, "Faerie Macabre", "creature"), (2, "Force of Negation", "instant"), (2, "Ghost Vacuum", "artifact"),
            (2, "Harbinger of the Seas", "creature"), (1, "Lurrus of the Dream-Den", "creature"), (4, "Stern Scolding", "instant"),
            (1, "Thoughtseize", "sorcery"), (2, "Unable to Scream", "enchantment"),
        ],
    },
    {
        "name": "Mono-Red Stompy", "tier": "B",
        "page": "https://metaconfluence.com/timeless-deck-list/mono-red-stompy/",
        "list": "https://moxfield.com/decks/fHL77GAS9ku9-IoYSg8Qew", "list_title": "Mono-Red Stompy - Dem",
        "main": [
            (4, "Broadside Bombardiers", "creature"), (4, "Fury", "creature"), (4, "Hexing Squelcher", "creature"),
            (3, "Magus of the Moon", "creature"), (1, "Pinnacle Monk", "creature"), (4, "Pyrogoyf", "creature"),
            (1, "Ragavan, Nimble Pilferer", "creature"), (4, "Shatterskull Smashing", "sorcery"), (4, "Sundering Eruption", "sorcery"),
            (4, "Chalice of the Void", "artifact"), (4, "Chrome Mox", "artifact"), (4, "The One Ring", "artifact"),
            (1, "Blood Moon", "enchantment"), (4, "Fable of the Mirror-Breaker", "enchantment"),
            (4, "Ancient Tomb", "land"), (2, "Great Furnace", "land"), (1, "Library of Alexandria", "land"), (3, "Mountain", "land"),
            (1, "Sokenzan, Crucible of Defiance", "land"), (3, "Strip Mine", "land"),
        ],
        "side": [
            (1, "Bonecrusher Giant", "creature"), (2, "Dismember", "instant"), (3, "Disruptor Flute", "artifact"),
            (2, "Faerie Macabre", "creature"), (2, "Goblin Cratermaker", "creature"), (3, "Lithomantic Barrage", "sorcery"),
            (2, "Pyrokinesis", "instant"),
        ],
    },
    {
        "name": "Izzet Lurrus", "tier": "C",
        "page": "https://metaconfluence.com/timeless-deck-list/izzet-lurrus/",
        "list": "https://moxfield.com/decks/iVlVg6xsOEKaolC2DrgN8Q", "list_title": "Izzet Lurrus - Numby",
        "main": [
            (4, "Dragon's Rage Channeler", "creature"), (4, "Hydroponics Architect", "creature"), (2, "Ragavan, Nimble Pilferer", "creature"),
            (1, "Illuminating Lash", "sorcery"), (1, "Molten Collapse", "sorcery"), (4, "Treasure Cruise", "sorcery"),
            (4, "Brainstorm", "instant"), (4, "Daze", "instant"), (4, "Lightning Bolt", "instant"), (4, "Pyrokinesis", "instant"),
            (4, "Cori-Steel Cutter", "artifact"), (4, "Mishra's Bauble", "artifact"),
            (1, "Blood Crypt", "land"), (1, "Misty Rainforest", "land"), (4, "Polluted Delta", "land"), (4, "Scalding Tarn", "land"),
            (4, "Steam Vents", "land"), (4, "Strip Mine", "land"), (1, "Thundering Falls", "land"), (1, "Watery Grave", "land"),
        ],
        "side": [
            (1, "Abrade", "instant"), (1, "Consumed by History", "instant"), (1, "Flusterstorm", "instant"),
            (2, "Ghost Vacuum", "artifact"), (2, "Hexing Squelcher", "creature"), (1, "Into the Flood Maw", "instant"),
            (2, "Lithomantic Barrage", "sorcery"), (1, "Lurrus of the Dream-Den", "creature"), (1, "Meltdown", "sorcery"),
            (1, "Spell Pierce", "instant"), (2, "Thoughtseize", "sorcery"),
        ],
    },
    {
        "name": "Azorius Blink", "tier": "C",
        "page": "https://metaconfluence.com/timeless-deck-list/azorius-blink/",
        "list": "https://moxfield.com/decks/BH7HvUPpnUCekYgHQC7kOw", "list_title": "Azorius Blink",
        "main": [
            (4, "Hydroponics Architect", "creature"), (3, "Phelia, Exuberant Shepherd", "creature"), (3, "Quantum Riddler", "creature"),
            (3, "Tamiyo, Inquisitive Student", "creature"), (2, "Ponder", "sorcery"), (2, "Prismatic Ending", "sorcery"),
            (2, "Treasure Cruise", "sorcery"), (4, "Brainstorm", "instant"), (4, "Daze", "instant"), (4, "Force of Will", "instant"),
            (4, "Stifle", "instant"), (4, "Swords to Plowshares", "instant"),
            (4, "Flooded Strand", "land"), (4, "Hallowed Fountain", "land"), (1, "Island", "land"), (1, "Meticulous Archive", "land"),
            (2, "Misty Rainforest", "land"), (1, "Plains", "land"), (2, "Polluted Delta", "land"), (1, "Scalding Tarn", "land"),
            (4, "Strip Mine", "land"), (1, "Watery Grave", "land"),
        ],
        "side": [
            (2, "Containment Priest", "creature"), (2, "Force of Negation", "instant"), (2, "Fragment Reality", "instant"),
            (3, "Harbinger of the Seas", "creature"), (1, "Pithing Needle", "artifact"), (1, "Prismatic Ending", "sorcery"),
            (3, "Stern Scolding", "instant"), (1, "Wrath of the Skies", "sorcery"),
        ],
    },
    {
        "name": "Mono-White Stompy", "tier": "C",
        "page": "https://metaconfluence.com/timeless-deck-list/mono-white-stompy/",
        "list": "https://moxfield.com/decks/Oxyuh2pi3kyxyf1HbTP0Iw", "list_title": "Mono-White Stompy - Dem",
        "main": [
            (4, "Anointed Peacekeeper", "creature"), (1, "Boromir, Warden of the Tower", "creature"), (1, "Haliya, Guided by Light", "creature"),
            (4, "Jennifer Walters", "creature"), (4, "Sage of the Skies", "creature"), (4, "Solitude", "creature"),
            (1, "Thalia, Heretic Cathar", "creature"), (1, "The Wandering Rescuer", "creature"), (4, "Witch Enchanter", "creature"),
            (1, "Fragment Reality", "instant"), (4, "Swords to Plowshares", "instant"),
            (4, "Chalice of the Void", "artifact"), (4, "Chrome Mox", "artifact"), (1, "Essence Reliquary", "artifact"),
            (4, "The One Ring", "artifact"),
            (4, "Ancient Tomb", "land"), (4, "Branchloft Pathway", "land"), (4, "Cavern of Souls", "land"), (1, "Gemstone Caverns", "land"),
            (4, "Library of Alexandria", "land"), (1, "Snow-Covered Plains", "land"),
        ],
        "side": [
            (2, "Armageddon", "sorcery"), (3, "Containment Priest", "creature"), (1, "Fragment Reality", "instant"),
            (2, "Invasion of Gobakhan", "battle"), (3, "Thalia, Guardian of Thraben", "creature"), (4, "Winds of Abandon", "sorcery"),
        ],
    },
    {
        "name": "Simic Nadu", "tier": "C",
        "page": "https://metaconfluence.com/timeless-deck-list/simic-nadu/",
        "list": "https://moxfield.com/decks/5B0NSpLlDEi-rucZCRsoKw", "list_title": "Simic Nadu - Trail",
        "main": [
            (4, "Badgermole Cub", "creature"), (1, "Bristly Bill, Spine Sower", "creature"), (1, "Craterhoof Behemoth", "creature"),
            (4, "Deathrite Shaman", "creature"), (4, "Delighted Halfling", "creature"), (4, "Nadu, Winged Wisdom", "creature"),
            (1, "Atraxa, Grand Unifier", "creature"), (1, "Springheart Nantuko", "creature"),
            (4, "Green Sun's Zenith", "sorcery"), (4, "Natural Order", "sorcery"),
            (2, "Legolas's Quick Reflexes", "instant"), (4, "Once Upon a Time", "instant"), (4, "Lightning Greaves", "artifact"),
            (2, "Breeding Pool", "land"), (6, "Forest", "land"), (1, "Hedge Maze", "land"), (4, "Misty Rainforest", "land"),
            (1, "Overgrown Tomb", "land"), (2, "Petrified Hamlet", "land"), (4, "Verdant Catacombs", "land"),
            (2, "Yavimaya, Cradle of Growth", "land"),
        ],
        "side": [
            (4, "Arachnogenesis", "instant"), (3, "Disruptor Flute", "artifact"), (4, "Endurance", "creature"),
            (4, "Carpet of Flowers", "enchantment"),
        ],
    },
    {
        "name": "Golgari Midrange", "tier": "C",
        "page": "https://metaconfluence.com/timeless-deck-list/golgari-midrange/",
        "list": "https://moxfield.com/decks/mvt-TmfhdUaVVkZmqqFIqA", "list_title": "Golgari Midrange - GeckoS",
        "main": [
            (4, 'Barrowgoyf', "creature"),
            (4, 'Deathrite Shaman', "creature"),
            (4, 'Grief', "creature"),
            (1, 'Sheoldred, the Apocalypse', "creature"),
            (3, 'Troll of Khazad-dûm', "creature"),
            (4, 'Wary Zone Guard', "creature"),
            (4, 'Reanimate', "sorcery"),
            (2, 'Thoughtseize', "sorcery"),
            (4, 'Dark Ritual', "instant"),
            (4, 'Fatal Push', "instant"),
            (4, 'Chrome Mox', "artifact"),
            (4, 'The One Ring', "artifact"),
            (4, 'Ancient Tomb', "land"),
            (1, 'Bloodstained Mire', "land"),
            (1, 'Marsh Flats', "land"),
            (2, 'Overgrown Tomb', "land"),
            (1, 'Polluted Delta', "land"),
            (4, 'Strip Mine', "land"),
            (2, 'Swamp', "land"),
            (1, 'Underground Mortuary', "land"),
            (1, 'Urborg, Tomb of Yawgmoth', "land"),
            (1, 'Verdant Catacombs', "land"),
        ],
        "side": [
            (3, 'Culling Ritual', "sorcery"),
            (4, 'Disruptor Flute', "artifact"),
            (4, 'Orcish Bowmasters', "creature"),
            (2, 'Thoughtseize', "sorcery"),
            (2, 'Toxic Deluge', "sorcery"),
        ],
    },
    {
        "name": "Mono-Black Scam", "tier": "C",
        "page": "https://metaconfluence.com/timeless-deck-list/mono-black-scam-2/",
        "list": "https://moxfield.com/decks/tbH5g6dYUE-MNxjRc2tSWQ", "list_title": "Mono-Black Scam - GeckoS",
        "main": [
            (4, 'Barrowgoyf', "creature"),
            (4, 'Boggart Trawler', "creature"),
            (1, 'Dauthi Voidwalker', "creature"),
            (4, 'Grief', "creature"),
            (4, 'Orcish Bowmasters', "creature"),
            (2, 'Sheoldred, the Apocalypse', "creature"),
            (4, 'Troll of Khazad-dûm', "creature"),
            (1, "Bloodchief's Thirst", "sorcery"),
            (4, 'Reanimate', "sorcery"),
            (2, 'Thoughtseize', "sorcery"),
            (4, 'Dark Ritual', "instant"),
            (4, 'Fatal Push', "instant"),
            (1, "Sheoldred's Edict", "instant"),
            (3, 'Chrome Mox', "artifact"),
            (4, 'The One Ring', "artifact"),
            (4, 'Ancient Tomb', "land"),
            (4, 'Library of Alexandria', "land"),
            (4, 'Swamp', "land"),
            (1, 'Takenuma, Abandoned Mire', "land"),
            (1, 'Urborg, Tomb of Yawgmoth', "land"),
        ],
        "side": [
            (3, 'Faerie Macabre', "creature"),
            (2, "Karn's Sylex", "artifact"),
            (3, 'Mai, Scornful Striker', "creature"),
            (1, 'Requiting Hex', "instant"),
            (1, 'The Meathook Massacre', "enchantment"),
            (2, 'Toxic Deluge', "sorcery"),
            (3, 'Vexing Bauble', "artifact"),
        ],
    },
    {
        "name": "Golgari Lands", "tier": "D",
        "page": "https://metaconfluence.com/timeless-deck-list/golgari-lands/",
        "list": "https://moxfield.com/decks/3mKX0GyXm0GrnwdBNgbzpw", "list_title": "Golgari Lands - Untapped",
        "main": [
            (4, 'Icetill Explorer', "creature"),
            (2, 'Sowing Mycospawn', "creature"),
            (4, 'Wary Zone Guard', "creature"),
            (1, 'Demonic Tutor', "sorcery"),
            (4, 'Malevolent Rumble', "sorcery"),
            (2, 'Toxic Deluge', "sorcery"),
            (4, 'Crop Rotation', "instant"),
            (2, 'Once Upon a Time', "instant"),
            (4, 'Vexing Bauble', "artifact"),
            (4, 'Exploration', "enchantment"),
            (4, 'Ancient Tomb', "land"),
            (1, 'Ba Sing Se', "land"),
            (1, 'Blast Zone', "land"),
            (1, 'Bojuka Bog', "land"),
            (1, 'Boseiju, Who Endures', "land"),
            (1, 'Dark Depths', "land"),
            (1, 'Field of the Dead', "land"),
            (2, 'Forest', "land"),
            (2, 'Misty Rainforest', "land"),
            (1, 'Nurturing Peatland', "land"),
            (1, 'Overgrown Tomb', "land"),
            (1, 'Snow-Covered Forest', "land"),
            (4, 'Strip Mine', "land"),
            (1, "Thespian's Stage", "land"),
            (1, 'Underground Mortuary', "land"),
            (2, 'Verdant Catacombs', "land"),
            (1, 'Windswept Heath', "land"),
            (1, 'Wooded Foothills', "land"),
            (2, 'Yavimaya, Cradle of Growth', "land"),
        ],
        "side": [
            (4, 'Culling Ritual', "sorcery"),
            (2, 'Dismember', "instant"),
            (2, 'Disruptor Flute', "artifact"),
            (2, 'Faerie Macabre', "creature"),
            (1, 'Ghost Quarter', "land"),
            (1, 'Sowing Mycospawn', "creature"),
            (1, 'Toxic Deluge', "sorcery"),
            (2, 'Veil of Summer', "instant"),
        ],
    },
    {
        "name": "Izzet Affinity", "tier": "D",
        "page": "https://metaconfluence.com/timeless-deck-list/izzet-affinity/",
        "list": "https://moxfield.com/decks/bvdZFKlx1Ua3FBnXvTIrnA", "list_title": "Izzet Affinity",
        "main": [
            (4, 'Arcbound Ravager', "creature"),
            (3, 'Kappa Cannoneer', "creature"),
            (1, 'Krang, Master Mind', "creature"),
            (4, 'Landlore Navigator', "creature"),
            (4, 'Ornithopter', "creature"),
            (4, 'Pinnacle Emissary', "creature"),
            (4, 'Galvanic Blast', "instant"),
            (2, 'Sink into Stupor', "instant"),
            (4, 'Chrome Mox', "artifact"),
            (4, 'Drix Interlacer', "artifact"),
            (4, "Mishra's Bauble", "artifact"),
            (4, 'Mox Opal', "artifact"),
            (4, 'Weapons Manufacturing', "enchantment"),
            (4, 'Fiery Islet', "land"),
            (4, 'Great Furnace', "land"),
            (4, 'Seat of the Synod', "land"),
            (2, 'Spirebluff Canal', "land"),
        ],
        "side": [
            (4, 'Force of Negation', "instant"),
            (4, 'Pyroclasm', "sorcery"),
            (2, 'Roiling Vortex', "enchantment"),
            (2, 'Shattering Spree', "sorcery"),
            (3, "Tormod's Crypt", "artifact"),
        ],
    },
    {
        "name": "Dimir Doomsday", "tier": "D",
        "page": "https://metaconfluence.com/timeless-deck-list/dimir-doomsday/",
        # The author's own current list (Liam, Dec 28, 2026). The one on the Metaconfluence page still has a Narcomoeba and one Chrome Mox
        "list": "https://moxfield.com/decks/EEC2ujtZhU-UTp2kmPdfJQ", "list_title": "Timeless Dimir Doomsday w Primer - afailedturingtest",
        "main": [
            (4, 'Deathrite Shaman', "creature"),
            (2, "Thassa's Oracle", "creature"),
            (1, 'Demonic Tutor', "sorcery"),
            (4, 'Doomsday', "sorcery"),
            (3, 'Ponder', "sorcery"),
            (1, 'Treasure Cruise', "sorcery"),
            (1, 'Unearth', "sorcery"),
            (4, 'Brainstorm', "instant"),
            (1, 'Consider', "instant"),
            (4, 'Dark Ritual', "instant"),
            (4, 'Daze', "instant"),
            (4, 'Force of Will', "instant"),
            (4, 'Mystical Tutor', "instant"),
            (1, 'Thought Scour', "instant"),
            (2, 'Chrome Mox', "artifact"),
            (1, 'Breeding Pool', "land"),
            (1, 'Cavern of Souls', "land"),
            (4, 'Darkslick Shores', "land"),
            (2, 'Flooded Strand', "land"),
            (4, 'Polluted Delta', "land"),
            (2, 'Scalding Tarn', "land"),
            (1, 'Swamp', "land"),
            (1, 'Undercity Sewers', "land"),
            (4, 'Watery Grave', "land"),
        ],
        "side": [
            (1, "Cauldron's Gift", "sorcery"),
            (2, 'Consign to Memory', "instant"),
            (2, 'Carpet of Flowers', "enchantment"),
            (2, 'Fatal Push', "instant"),
            (1, 'Lurrus of the Dream-Den', "creature"),
            (1, 'Manamorphose', "instant"),
            (3, 'Thoughtseize', "sorcery"),
            (3, 'Veil of Summer', "instant"),
        ],
    },
    {
        "name": "Izzet Tempo", "tier": "D",
        "page": "https://metaconfluence.com/timeless-deck-list/izzet-tempo/",
        "list": "https://moxfield.com/decks/JPxdKCfWnUCkWuSuQlTI0w", "list_title": "Izzet Tempo",
        "main": [
            (4, "Dragon's Rage Channeler", "creature"),
            (4, 'Hydroponics Architect', "creature"),
            (1, 'Lithomantic Barrage', "sorcery"),
            (4, 'Ponder', "sorcery"),
            (4, 'Treasure Cruise', "sorcery"),
            (4, 'Brainstorm', "instant"),
            (4, 'Daze', "instant"),
            (4, 'Force of Will', "instant"),
            (4, 'Lightning Bolt', "instant"),
            (3, 'Cori-Steel Cutter', "artifact"),
            (4, "Mishra's Bauble", "artifact"),
            (4, 'Flooded Strand', "land"),
            (1, 'Island', "land"),
            (1, 'Mountain', "land"),
            (1, 'Polluted Delta', "land"),
            (4, 'Scalding Tarn', "land"),
            (4, 'Steam Vents', "land"),
            (4, 'Strip Mine', "land"),
            (1, 'Thundering Falls', "land"),
        ],
        "side": [
            (3, 'Abrade', "instant"),
            (3, 'Fire Magic', "instant"),
            (1, 'Flusterstorm', "instant"),
            (3, 'Harbinger of the Seas', "creature"),
            (2, 'Lithomantic Barrage', "sorcery"),
            (1, 'Spell Pierce', "instant"),
            (2, 'Unable to Scream', "enchantment"),
        ],
    },
    {
        "name": "Jund Midrange", "tier": "D",
        "page": "https://metaconfluence.com/timeless-deck-list/jund-midrange-2/",
        "list": "https://moxfield.com/decks/8gLw5oZMIEyjpd0dnrc-dA", "list_title": "Jund Midrange",
        "main": [
            (4, 'Wrenn and Six', "planeswalker"),
            (4, 'Amped Raptor', "creature"),
            (4, 'Deathrite Shaman', "creature"),
            (4, 'Orcish Bowmasters', "creature"),
            (3, 'Ragavan, Nimble Pilferer', "creature"),
            (4, 'Inquisition of Kozilek', "sorcery"),
            (1, 'Molten Collapse', "sorcery"),
            (3, 'Thoughtseize', "sorcery"),
            (4, 'Fatal Push', "instant"),
            (1, 'Once Upon a Time', "instant"),
            (1, 'Surgical Extraction', "instant"),
            (4, 'Lightning Bolt', "instant"),
            (2, "Mishra's Bauble", "artifact"),
            (1, 'Soul-Guide Lantern', "artifact"),
            (1, 'Blood Crypt', "land"),
            (3, 'Bloodstained Mire', "land"),
            (1, 'Commercial District', "land"),
            (1, 'Mountain', "land"),
            (1, 'Overgrown Tomb', "land"),
            (1, 'Raucous Theater', "land"),
            (1, 'Stomping Ground', "land"),
            (4, 'Strip Mine', "land"),
            (1, 'Swamp', "land"),
            (1, 'Underground Mortuary', "land"),
            (1, 'Verdant Catacombs', "land"),
            (4, 'Wooded Foothills', "land"),
        ],
        "side": [
            (2, 'Boseiju, Who Endures', "land"),
            (2, 'Culling Ritual', "sorcery"),
            (1, 'Force of Vigor', "instant"),
            (2, 'Lithomantic Barrage', "sorcery"),
            (1, 'Lurrus of the Dream-Den', "creature"),
            (2, 'Surgical Extraction', "instant"),
            (2, 'The Meathook Massacre', "enchantment"),
            (3, 'Veil of Summer', "instant"),
        ],
    },
    {
        "name": "Mono-Black Aggro", "tier": "D",
        "page": "https://metaconfluence.com/timeless-deck-list/mono-black-aggro/",
        "list": "https://moxfield.com/decks/nmovYeRf30KtFD9K4bIYlQ", "list_title": "Mono-Black Aggro - Bpro",
        "main": [
            (4, 'Dauthi Voidwalker', "creature"),
            (4, 'Deathrite Shaman', "creature"),
            (4, 'Moonshadow', "creature"),
            (4, 'Nethergoyf', "creature"),
            (2, 'Orcish Bowmasters', "creature"),
            (4, 'Super Shredder', "creature"),
            (4, 'Thoughtseize', "sorcery"),
            (4, 'Dark Ritual', "instant"),
            (4, 'Fatal Push', "instant"),
            (4, "Mishra's Bauble", "artifact"),
            (4, "Urza's Bauble", "artifact"),
            (3, 'Bloodstained Mire', "land"),
            (2, 'Marsh Flats', "land"),
            (1, 'Overgrown Tomb', "land"),
            (3, 'Polluted Delta', "land"),
            (4, 'Strip Mine', "land"),
            (3, 'Swamp', "land"),
            (1, 'Underground Mortuary', "land"),
            (1, 'Verdant Catacombs', "land"),
        ],
        "side": [
            (1, 'Abrupt Decay', "instant"),
            (2, "Assassin's Trophy", "instant"),
            (2, "Bloodchief's Thirst", "sorcery"),
            (2, 'Duress', "sorcery"),
            (2, 'Faerie Macabre', "creature"),
            (1, 'Lurrus of the Dream-Den', "creature"),
            (1, 'Orcish Bowmasters', "creature"),
            (1, 'Snuff Out', "instant"),
            (3, 'Zero Point Ballad', "sorcery"),
        ],
    },
    {
        "name": "Daze Shredder", "tier": "D",
        "page": "https://metaconfluence.com/timeless-deck-list/daze-shredder/",
        "list": "https://moxfield.com/decks/xYpJYX_ynECzSu3_cPI5IQ", "list_title": "Daze Shredder",
        "main": [
            (3, 'Dauthi Voidwalker', "creature"),
            (4, 'Moonshadow', "creature"),
            (4, 'Nethergoyf', "creature"),
            (4, 'Orcish Bowmasters', "creature"),
            (3, 'Super Shredder', "creature"),
            (4, 'Thoughtseize', "sorcery"),
            (3, 'Treasure Cruise', "sorcery"),
            (4, 'Dark Ritual', "instant"),
            (4, 'Daze', "instant"),
            (4, 'Fatal Push', "instant"),
            (4, "Mishra's Bauble", "artifact"),
            (4, 'Bloodstained Mire', "land"),
            (4, 'Polluted Delta', "land"),
            (4, 'Strip Mine', "land"),
            (2, 'Swamp', "land"),
            (1, 'Undercity Sewers', "land"),
            (2, 'Verdant Catacombs', "land"),
            (2, 'Watery Grave', "land"),
        ],
        "side": [
            (2, "Bloodchief's Thirst", "sorcery"),
            (2, 'Inquisition of Kozilek', "sorcery"),
            (1, 'Lurrus of the Dream-Den', "creature"),
            (3, 'Mai, Scornful Striker', "creature"),
            (2, 'Path of Peril', "sorcery"),
            (1, "Sheoldred's Edict", "instant"),
            (2, 'Snuff Out', "instant"),
            (2, 'Surgical Extraction', "instant"),
        ],
        "companion": "Lurrus of the Dream-Den",
    },
    {
        "name": "Golgari Fleshraker", "tier": "New Brew",
        "page": "https://metaconfluence.com/timeless-deck-list/golgari-fleshraker/",
        "list": "https://moxfield.com/decks/bVLxvXN1pkeHL4Ydb7j39g", "list_title": "Golgari Raker",
        "main": [
            (3, 'Tezzeret, Cruel Captain', "planeswalker"),
            (4, 'Basking Broodscale', "creature"),
            (4, 'Faceless Agent', "creature"),
            (4, 'Glaring Fleshraker', "creature"),
            (1, 'Demonic Tutor', "sorcery"),
            (4, "Kozilek's Command", "instant"),
            (1, 'Once Upon a Time', "instant"),
            (4, 'Firdoch Core', "artifact"),
            (3, 'Ghost Lantern', "artifact"),
            (1, "Giant's Boulder", "artifact"),
            (1, 'Mox Jasper', "artifact"),
            (1, 'Mox Opal', "artifact"),
            (1, 'Sphere of Annihilation', "artifact"),
            (4, 'The One Ring', "artifact"),
            (1, 'Vexing Bauble', "artifact"),
            (4, 'Ancient Tomb', "land"),
            (4, 'Eldrazi Temple', "land"),
            (4, 'Eye of Ugin', "land"),
            (2, 'Llanowar Wastes', "land"),
            (4, 'Petrified Hamlet', "land"),
            (1, 'Urborg, Tomb of Yawgmoth', "land"),
            (3, 'Vault of Whispers', "land"),
            (1, 'Yavimaya, Cradle of Growth', "land"),
        ],
        "side": [
            (1, 'Dismember', "instant"),
            (2, 'Faerie Macabre', "creature"),
            (1, 'Haywire Mite', "creature"),
            (4, "Karn's Sylex", "artifact"),
            (1, 'Pithing Needle', "artifact"),
            (1, "Tormod's Crypt", "artifact"),
            (2, 'Vexing Bauble', "artifact"),
            (3, 'Warping Wail', "instant"),
        ],
    },
    {
        "name": "Misson Breach", "tier": "New Brew",
        "page": "https://metaconfluence.com/timeless-deck-list/misson-breach-2/",
        "list": "https://moxfield.com/decks/kUaiAY5myHuI25wtV39AlA", "list_title": "Misson Storm - Dem",
        "main": [
            (1, "Thassa's Oracle", "creature"),
            (4, 'Boomerang Basics', "sorcery"),
            (3, 'Brain Freeze', "instant"),
            (4, 'Force of Will', "instant"),
            (4, 'Repeal', "instant"),
            (4, 'Chrome Mox', "artifact"),
            (4, 'Engineered Explosives', "artifact"),
            (4, 'Experimental Synthesizer', "artifact"),
            (4, 'Mox Opal', "artifact"),
            (4, 'The One Ring', "artifact"),
            (4, 'Anthropological Mission', "enchantment"),
            (4, 'Underworld Breach', "enchantment"),
            (4, 'Ancient Tomb', "land"),
            (4, 'Fiery Islet', "land"),
            (4, 'Seat of the Synod', "land"),
            (4, 'Spirebluff Canal', "land"),
        ],
        "side": [
            (3, 'Fire Magic', "instant"),
            (3, 'Harbinger of the Seas', "creature"),
            (4, 'Hexing Squelcher', "creature"),
            (3, "Tormod's Crypt", "artifact"),
            (2, 'Vexing Bauble', "artifact"),
        ],
    },
]

PERMANENT_TYPES = ("creature", "artifact", "enchantment", "planeswalker", "battle")
HELD_ROLES = ("counter", "graveyard")  # interaction that waits in hand


def author(deck: dict) -> str | None:
    """The player named in the Moxfield list's title, if any."""
    title = deck.get("list_title", "")
    return title.split(" - ", 1)[1].strip() if " - " in title else None


def credit(deck: dict) -> str:
    """Plain-text credit for a deck: who made the list, and where the snapshot came from."""
    who = author(deck)
    by = f"list by {who}" if who else "list from Metaconfluence (no player named)"
    by += f", with {deck['changed']}" if deck.get("changed") else ""
    return f"{deck['name']}: {by}, {deck['list']} · tier from {SOURCE_NAME}, {deck['page']}"


def deck_named(name: str) -> dict | None:
    return next((d for d in DECKS if d["name"] == name), None)


def credit_info(name: str | None) -> dict | None:
    """Credit and links for a deck by name, for the bot's post and the sandbox page."""
    deck = deck_named(name) if name else None
    if deck is None:
        return None
    return {
        "deck": deck["name"],
        "tier": deck["tier"],
        "author": author(deck),
        "changed": deck.get("changed"),  # what's different here from their list, if anything
        "list": deck["list"],
        "page": deck["page"],
        "source": SOURCE,
        "source_name": SOURCE_NAME,
        "snapshot_date": SNAPSHOT_DATE,
    }


def check() -> list[str]:
    """Problems with the snapshot (used by the tests): sizes and tiers."""
    problems = []
    for d in DECKS:
        main = sum(c for c, _, _ in d["main"])
        side = sum(c for c, _, _ in d["side"])
        if main != 60:
            problems.append(f"{d['name']}: main deck has {main} cards")
        if side not in (0, 15):
            problems.append(f"{d['name']}: sideboard has {side} cards")
        if d["tier"] not in TIER_WEIGHTS:
            problems.append(f"{d['name']}: unknown tier {d['tier']}")
    return problems
