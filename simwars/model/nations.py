import simwars.model.real_creatures as rc

GOOD = [
    "Dunedain",
    "Gondorian",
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
    "MordorOrc",
    "Ringwraith",
    "Troll",
    "UrukHai",
    "BlackBeast"
]
NEUTRAL = [x for x in rc.tier2 if x not in EVIL+GOOD]



def nation_buffs(nation):
    for x in rc.cre_dict:
        y = rc.cre_dict[x]
        if (
            y["aainherits"] == nation
            or rc.cre_dict.get(y["aainherits"], {}).get("aainherits") == nation
        ):
            y["value"] = round(y["value"] * 0.9)

def ajust_nation_values(nation, multiplier):
    for x in rc.cre_dict:
        y = rc.cre_dict[x]
        if (
            y["aainherits"] == nation
            or rc.cre_dict.get(y["aainherits"], {}).get("aainherits") == nation
        ):
            y["value"] = round(y["value"] * multiplier)

def alignment_buffs(alignment, tier_access_dict):
    print(f"You have chosen the path of {alignment}.")
    if alignment == "Good":
        fred = [0.92, 1.3]
        anti_alignment = EVIL
        alignment = GOOD
    else:
        fred = [1.3, 0.90]
        anti_alignment = GOOD
        alignment = EVIL
    for x in rc.cre_dict:
        y = rc.cre_dict[x]
        if y["aainherits"] in GOOD:
            y["value"] = round(y["value"] * fred[0])

        elif y["aainherits"] in EVIL:
            y["value"] = round(y["value"] * fred[1])
    for tier in alignment:
        tier_access_dict[tier] += 0.6
    return alignment, anti_alignment

def goblin_buffs():
    rc.cre_dict["GoblinFanatic"]["value"] *= 0.5
    return None

def buff_past(parents):
    for x in rc.cre_dict:
        y = rc.cre_dict[x]
        if (
            y["aainherits"] in parents
            or rc.cre_dict.get(y["aainherits"], {}).get("aainherits") in parents
        ):
            y["value"] = round(y["value"] * 0.95)
