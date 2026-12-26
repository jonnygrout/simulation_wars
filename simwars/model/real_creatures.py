import json
import sys


if __name__ != "__main__":
    from simwars.paths import DATA_DIR
    with open(DATA_DIR / "creatures.json") as cre_file:
        cre_dict = json.load(cre_file)

    with open(DATA_DIR / "titles.json") as cre_file:
        titles = json.load(cre_file)
    title_values = {}
    title_short = {}
    for title, data in titles.items():
        if data.get("family", False):
            for type, short in data.get("types_short", {}).items():
                title_short[type] = " "+short
                title_values[type] = data.get("value", 50) * data.get("types", {}).get(type)
        else:
            title_short[title] = " "+data.get("short", "(__)")
            title_values[title] = data.get("value", 50)

else:
    with open("simwars/data/creatures.json") as cre_file:
            cre_dict = json.load(cre_file)



def get_lowest_descendants(faction):
    children = [
        x for x in cre_dict
        if cre_dict[x]["aainherits"] == faction
    ]

    if not children:
        return []

    lowest = []

    for child in children:
        grandchildren = get_lowest_descendants(child)

        if grandchildren:
            lowest.extend(grandchildren)
        else:
            lowest.append(child)

    return lowest

def plural(name:str, number:int=2):
    if number != 1:
        name = name.replace("man", "men") if "man" in name and "Saruman" not in name else name + "s"
    return name

def ab_name(name:str, type:int=0, number:int=1):
    titles_have = []
    for title in title_short:
        if title in name:
            titles_have.append(title.lstrip())
    for title in titles_have:
        if (type == 0 or (number > 30 and len(titles_have) < 2)) and title_values[title] < 190:
            name = name.replace(title, "")
        if type == 1:
            name = name.replace(title, title_short[title])
    return name

def inherit(creature: str, data: dict[str, dict]) -> dict:
    inher = []
    try:
        if creature not in data:
            print(creature)
        cre = data[creature]
    except KeyError as e:
        print(f"You misspelled {e} (it is on one of your teams (real_creatures))")
        sys.exit()
    inher.append(cre)
    while True:
        if cre["aainherits"]:
            cre = data[cre["aainherits"]]
            inher.append(cre)
        else:
            break
    inher.reverse()
    cre = {}
    for x in inher:
        cre |= x

    return cre


def tier2_maker(cre_dict: dict[str, dict]) -> list:
    tier2 = set()
    for x in cre_dict:
        inherits_from = cre_dict[x].get("aainherits", None)
        if x == "Kelsier":
            print("")
        if cre_dict[x]["final"] is True and inherits_from and cre_dict.get(inherits_from).get("aainherits", None)!="Secret":
            tier2.add(inherits_from)
    return sorted(tier2)


def build_full_cre_dict(raw_dict: dict[str, dict]) -> dict[str, dict]:
    full = {}

    for key in raw_dict:
        merged = inherit(key, raw_dict)

        # 🔥 ensure required defaults exist
        merged.setdefault("health", 0)
        merged.setdefault("armor", 0)
        merged.setdefault("accuracy", 0)
        merged.setdefault("power", 0)
        merged.setdefault("attacks", 1)
        merged.setdefault("value", 0)
        merged.setdefault("ability", None)
        merged.setdefault("name", key)
        for stat in ["health", "armor", "accuracy", "power", "attacks", "value"]:
            merged.setdefault(stat, 0 if stat != "attacks" else 1)
            if merged[stat] > stat_maxes.get(stat, 0):
                stat_maxes[stat] = merged[stat]
        full[key] = merged

    return full

def build_inheritance_tree(cre_dict):
    tree = {}

    for unit in cre_dict:
        hierarchy = []
        current_name = unit
        visited = set()

        # Follow inheritance up to the root
        while current_name in cre_dict:
            if current_name in visited:
                raise ValueError(f"Inheritance cycle detected: {unit}")

            visited.add(current_name)

            parent = cre_dict[current_name].get("aainherits")

            if not parent:
                break

            hierarchy.append(parent)
            current_name = parent

        # Build the tree from the root downward
        current = tree

        for ancestor in reversed(hierarchy):
            current = current.setdefault(ancestor, {})

        # Don't overwrite children that already exist!
        current.setdefault(unit, {})

    return tree



stat_maxes = {}
cre_dict = build_full_cre_dict(cre_dict)
final_creatures_list = [x for x in cre_dict if cre_dict[x]["final"] is True]
final_creatures_list.remove("Monster")
tier2 = tier2_maker(cre_dict)
units_by_faction = {tier: [x for x in cre_dict if cre_dict[x]["aainherits"] == tier] for tier in tier2}
complete_tier_dict = build_inheritance_tree(cre_dict)

tier1 = ["Orc", "Elf", "Dwarf", "Westron Man", "Cosmere", "Star Wars"]

for tier in tier1:
    if tier not in units_by_faction:
        units_by_faction[tier] = get_lowest_descendants(tier)
if __name__ == "__main__":
    print(complete_tier_dict)

# Places you need to add a teir 2 creature: access_dict.json, names.json, below, team_ui line 120

# Places where exceptions are made for secret units (tom bombadil, mumukail baby, ...)
# player_team line 20
# team_ui line 586, 997
# monster.py line 424
# levels.py line 78, 172

nation_troops = {
    "Goblin town": [
        "Goblin",
        "Troll",
        "WildBeasts",
    ],

    "Harad": [
        "Southrons",
        "BlackBeast",
        "WildBeasts",
        "Troll",
    ],

    "the Wild-lands": [
        "Goblin",
        "Hobbits",
        "Dunedain",
        "Edain",
        "WildBeasts",
        "Troll",
    ],

    "Mirkwood": [
        "WoodElf",
        "Goblin",
        "WildBeasts",
        "Ents",
    ],

    "Isengard": [
        "UrukHai",
        "Orc",
        "Troll",
        "WildBeasts",
        "Wizard",
    ],

    "Rohan": [
        "Eorlingas",
        "Dunedain",
        "Ents",
        "WildBeasts",
    ],

    "the Wild North": [
        "Dunedain",
        "Edain",
        "MountainDwarf",
        "BelegostDwarf",
        "Goblin",
        "Troll",
        "WildBeasts",
    ],

    "Gondor": [
        "Gondorian",
        "Dunedain",
        "BlackNumenorean",
        "Ringwraith",
        "WildBeasts",
    ],

    "Khazad-dum": [
        "MountainDwarf",
        "BelegostDwarf",
        "Goblin",
        "Troll",
    ],

    "the Dark-lands": [
        "MordorOrc",
        "Ringwraith",
        "BlackNumenorean",
        "Troll",
        "BlackBeast",
        "WildBeasts",
        "Wizard",
    ],

    "Numenor": [
        "Numenorean",
        "Edain",
        "Dunedain",
        "HighElf",
        "Eldar",
    ],

    "Gondolin": [
        "Eldar",
        "HighElf",
        "Ents",
    ],

    "Mordor": [
        "MordorOrc",
        "UrukHai",
        "Troll",
        "Ringwraith",
        "BlackNumenorean",
        "BlackBeast",
        "WildBeasts",
    ],
}

tier2_descriptions =  {
    "StarWars": ("Creatures from star wars."),
    "Random": ("An assorted group of random guys off the street."),
    "Cosmere": ("Creatures from the Cosmere."),
    "BlackBeast": (
        "Dark and monstrous creatures bred or corrupted by evil. Black Beasts are "
        "powerful shock units with immense strength, high health, and terrifying presence."
    ),

    "BlackNumenorean": (
        "The fallen descendants of Númenor who serve the Dark Lord. Black Númenóreans "
        "are heavily damaging elite warriors that excel in assassination."
    ),

    "Dunedain": (
        "The Rangers descended from the faithful Númenóreans. Dúnedain are highly "
        "skilled fighters with exceptional accuracy, versatility, and heroic champions "
        "such as Aragorn. They focus on crippling monsters and ranged warfare."
    ),

    "Bombadil": (
        "Bright blue his jacket is, and his boots are yellow."
    ),

    "Edain": (
        "The noble race of Men who first allied with the Elves during the First Age. "
        "The Edain field courageous heroes and balanced warriors with strong offensive power."
    ),

    "Eldar": (
        "The greatest of the Elves who journeyed to Valinor. The Eldar possess legendary "
        "skill, speed, and wisdom, relying on elite warriors and devastating heroes."
    ),

    "Ents": (
        "Ancient tree shepherds that protect the forests. Ents are slow-moving giants "
        "with enormous durability, crushing attacks, and incredible staying power."
    ),

    "Eorlingas": (
        "The horse-lords of Rohan. The Eorlingas specialize in elite cavalry charges, "
        "mobility, and coordinated assaults led by fearless riders."
    ),

    "Goblin": (
        "Small but numerous creatures dwelling beneath the mountains. Goblins rely on "
        "overwhelming numbers, cheap troops, and relentless attacks."
    ),

    "Gondorian": (
        "The soldiers of Gondor, the greatest kingdom of Men in the Third Age. "
        "Gondorians field disciplined infantry, skilled archers, and dependable troops."
    ),

    "HighElf": (
        "The noble High Elves of Middle-earth, including the Elves of "
        "Rivendell. They are graceful yet deadly, emphasizing speed, and "
        "high damage through elite warriors."
    ),

    "Hobbits": (
        "Peaceful folk of the Shire who rarely seek battle. Hobbits are generally weak "
        "fighters but can surprise enemies with bravery, stealth, and remarkable heroes."
    ),

    "Meteors": (
        "Meteors wield explosive magical power and devastating area"
        " damage while remaining rare and expensive units."
    ),

    "MordorOrc": (
        "The countless Orcs of Mordor. Individually weak but dangerous in great numbers, "
        "they overwhelm enemies through quantity, brutal aggression, and fear"
    ),

    "MountainDwarf": (
        "The sturdy Dwarves of the great mountain halls. They boast exceptional armor, "
        "endurance, and powerful melee combat backed by disciplined formations."
    ),

    "Numenorean": (
        "The faithful descendants of Númenor. Númenóreans are among the finest warriors "
        "of Men, combining excellent training, resilience, and strong all-around combat ability."
    ),

    "Ringwraith": (
        "The Nazgûl, enslaved servants of the One Ring. Ringwraiths spread fear across "
        "the battlefield while combining deadly lifesteal with dark supernatural powers."
    ),

    "Southrons": (
        "The warriors of Harad and the southern kingdoms. Southrons field diverse armies "
        "including spearmen, archers, cavalry, and mighty war beasts."
    ),

    "Troll": (
        "Massive creatures of overwhelming strength. Trolls excel at smashing enemy "
        "formations with immense health, armor, and devastating melee attacks."
    ),

    "UrukHai": (
        "The elite Orcs bred by Saruman and Mordor. Uruk-hai are stronger, tougher, "
        "and better disciplined than ordinary Orcs, making them formidable assault troops."
    ),

    "BelegostDwarf": (
        "Dwarves who forge their weapons in the heat of volcanic mountains. Volcano "
        "Dwarves combine heavy armor with fiery weapons and exceptional craftsmanship."
    ),

    "WildBeasts": (
        "Savage animals and untamed monsters from the wilderness. Wild Beasts rely on "
        "speed, ferocity, and powerful natural attacks rather than discipline."
    ),

    "Wizard": (
        "The Istari, powerful beings sent to aid the peoples of Middle-earth. Wizards "
        "support allies with potent magic while wielding formidable offensive abilities."
    ),

    "WoodElf": (
        "The woodland Elves of forests such as Mirkwood and Lórien. Wood Elves excel at "
        "archery, agility, accuracy, and assassination."
    ),
}

HEROES_LONG = [
    "Szeth Truthless of Shinovar",
    "Santa Clause",
    "Yoda",
    "Kelsier Survivor of Hathsin",
    "Azaghâl King of Belegost",
    "Saruman",
    "Gandalf",
    "Bard the Bowman",
    "Elladan",
    "Elrohir",
    "Captain Lurtz of Isengard",
    "Húrin Thalion Lord of Dor-lómin",
    "Túrin Turambar Lord of Dor-Cúarthol",
    "Tuor Lord of the House of the Wing",
    "Beleg Strongbow",
    "King Fingolfin of the Noldor",
    "Glorfindel Golden-Flower",
    "Gil-galad",
    "Durin the Deathless",
    "Eorl the Young",
    "Helm Hammerhand",
    "Thorin Oakenshield",
    "Tom Bombadil",
    "Witch-King of Angmar",
    "Aragorn Telcontar",
    "Legolas Greenleaf",
    "King Thranduil of Mirkwood",
    "Fangorn",
    "Grond",
    "Rog Lord of the House of the Hammer",
    "Ecthelion Lord of the House of the Fountain",
    "Duilin Lord of the House of the Swallow",
    "Dáin Ironfoot",
    "Ar-Pharazôn the Golden",
    "Elendil the Tall",
    "Gothmog Lieutenant of Morgul",
    "Shelob Ungoliant-spawn",
    "Beorn Skinchanger",
    "Azog the Defiler",
    "Isildur",
    "Mouth of Sauron",
    "Elrond Half-elven"
]

HEROES_SHORT = [
    "Szeth",
    "Santa",
    "Yoda",
    "Kelsier",
    "Azaghal",
    "Elrond",
    "Saruman",
    "Gandalf",
    "Bard",
    "Elladan",
    "Elrohir",
    "Lurtz",
    "Húrin",
    "Túrin",
    "Tuor",
    "Beleg",
    "Fingolfin",
    "Glorfindel",
    "Gil-galad",
    "Durin",
    "Eorl",
    "Helm",
    "Thorin",
    "Witch-King",
    "Aragorn",
    "Legolas",
    "Thranduil",
    "TomBombadil",
    "Fangorn",
    "Grond",
    "Glaurung",
    "Boromir",
    "Imrahil",
    "Rog",
    "Ecthelion",
    "Duilin",
    "Dáin",
    "Ar-Pharazon",
    "Elendil",
    "Gothmog",
    "Shelob",
    "Oliphaunt",
    "Beorn",
    "Azog",
    "Isildur",
    "MouthOfSauron",
]