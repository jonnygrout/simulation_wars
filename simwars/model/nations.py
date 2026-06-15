import simwars.model.real_creatures as rc

GOOD = [
    "Dunedain",
    "Gondorian",
    "Rohirrim",
    "Eorlingas",
    "HighElf",
    "WoodElf",
    "Eldar",
    "Numenorean",
    "Hobbits"
]
EVIL = [
    "BlackNumenorean",
    "Goblin",
    "Southrons",
    "MordorOrc",
    "Ringwraith",
    "Troll",
    "UrukHai",
    "BlackBeasts"
]
nation = "None"
alignment = "None"
anti_alignment = []


def nation_buffs(nation_new):
    global nation
    nation = nation_new
    for x in rc.cre_dict:
        y = rc.cre_dict[x]
        if (
            y["aainherits"] == nation
            or rc.cre_dict.get(y["aainherits"], {}).get("aainherits") == nation
        ):
            y["value"] = round(y["value"] * 0.9)


def alignment_buffs(alignment_new):
    global alignment, anti_alignment
    alignment = alignment_new
    if alignment == "Good":
        fred = [0.92, 1.3]
        anti_alignment = EVIL
    else:
        fred = [1.3, 0.92]
        anti_alignment = GOOD
    for x in rc.cre_dict:
        y = rc.cre_dict[x]
        if (
            y["aainherits"] in GOOD
            or rc.cre_dict.get(y["aainherits"], {}).get("aainherits") in GOOD
        ):
            y["value"] = round(y["value"] * fred[0])
        elif (
            y["aainherits"] in EVIL
            or rc.cre_dict.get(y["aainherits"], {}).get("aainherits") in EVIL
        ):
            y["value"] = round(y["value"] * fred[1])

def goblin_buffs():
    rc.cre_dict["GoblinFanatic"]["value"] *= 0.5
    return None
