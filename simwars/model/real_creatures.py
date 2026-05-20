import json

from simwars.paths import DATA_DIR

with open(DATA_DIR / "creatures.json", "r") as cre_file:
    cre_dict = json.load(cre_file)

def inherit(creature, data):
    inher = []
    cre = data[creature]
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

def tier2_maker(cre_dict):
    tier2 = set()
    for x in cre_dict:
        if cre_dict[x]["final"] == True:
            if cre_dict[x]["aainherits"] != False:
                tier2.add(cre_dict[x]["aainherits"])
    tier2.remove("HaradrimMumakil")
    return sorted(tier2)

def build_full_cre_dict(raw_dict):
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

        full[key] = merged

    return full

GOOD = ["Dunedain", "Gondorian", "Rohirrim", "Eorlingas", "HighElf", "WoodElf", "Eldar", "Numenorean"]
EVIL = ["BlackNumenorean", "Goblin", "Haradrim", "MordorOrc", "Ringwraith", "Troll", "UrukHai"]
nation = "None"
alignment = "None"
anti_alignment = "None"

def nation_buffs(nation_new):
    global cre_dict
    global nation
    nation = nation_new
    for x in cre_dict:
        y = cre_dict[x]
        if y["aainherits"] == nation or cre_dict.get(y["aainherits"], {}).get("aainherits") == nation:
            y["value"] = round(y["value"] * 0.85)

def alignment_buffs(alignment_new):
    global cre_dict, GOOD, EVIL, anti_alignment, alignment
    alignment = alignment_new
    if alignment == "Good":
        fred = [0.9, 1.3]
        anti_alignment = EVIL
    else:
        fred = [1.3, 0.9]
        anti_alignment = GOOD
    for x in cre_dict:
        y = cre_dict[x]
        if y["aainherits"] in GOOD or cre_dict.get(y["aainherits"], {}).get("aainherits") in GOOD:
            y["value"] = round(y["value"] * fred[0])
        elif y["aainherits"] in EVIL or cre_dict.get(y["aainherits"], {}).get("aainherits") in EVIL:
            y["value"] = round(y["value"] * fred[1])

cre_dict = build_full_cre_dict(cre_dict)
all_creatures = [x for x in cre_dict if cre_dict[x]["final"] == True]
tier2 = tier2_maker(cre_dict)