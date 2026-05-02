import random
import crea_asbly as ca
import TestValue as tv
from rewards import reward_xp

def healC(team):
    for x in team:
        x.health = x.max_health
        x.armor = x.armor_total
        x.accuracy = x.accuracy_total
        x.power = x.power_total

def carryover_elite(team, keep_elite_ratio=0.9, keep_chaff_ratio=0.3):
    """
    Keep strong units, lose weak ones.
    """
    import random

    if not team:
        return team

    # sort by strength (level + value)
    sorted_units = sorted(
        team,
        key=lambda u: (u.level * 100 + u.value),
        reverse=True
    )

    # top 30% are elites
    cutoff = max(1, int(len(sorted_units) * 0.3))
    elites = set(sorted_units[:cutoff])
    chaff = set(sorted_units[cutoff:])

    new_team = set()

    # elites mostly survive
    for u in elites:
        if u.is_hero:
            new_team.add(u)
            continue
        if u.health > 0 and random.random() < keep_elite_ratio:
            new_team.add(u)

    # weak units mostly die
    for u in chaff:
        if u.health > 0 and random.random() < keep_chaff_ratio:
            new_team.add(u)
    healC(new_team)
    return new_team

def run_stage(stage_func, fight_dict, team, gold, reward_fn):
    import crea_asbly as ca

    # build enemy
    enemy_team = ca.teamadd(set(), fight_dict)

    # run battle
    team, remaining_enemy = stage_func(team)

    while remaining_enemy:
        input("You have failed, try again.")
        result = stage_func(team)
        team, remaining_enemy = result

    # 🔥 APPLY ATTRITION SYSTEM
    team = carryover_elite(team)

    # reward
    reward = roundval(enemy_team, 0.25)

    if reward_fn:
        team, gold = reward_fn(team, gold, reward)

    # NEW: XP reward
    reward_xp(team, enemy_team)

    return team, gold

def roundval(team, adg):
    val = round(adg*tv.test_team(team))
    return round(val, min(-1*(len(str(val))-3), -1))

def text_assemble(country:str, fights:list, text:list):
    for x in fights:
        erase = random.randint(1, 15)
        if erase != 1:
            erase = 0
        hide = random.sample(list(x), erase)
        tad = ""
        for y in x:
            if y in hide:
                tad += f"{x[y]} mysterious others, "
            else:
                tad += f"{x[y]} {ca.crename(y)}, "
        tad = tad[:-2]
        tad += "."
        text.append(f"Great job, now fight {tad}")
    text.append(f"Wonderful, you have conquered {country}.")

def make_region(name, fights, multipliers, forbiden=None):
    import crea_asbly as ca

    def make_stage(i):
        def stage(team, gold, reward_fn):
            return run_stage(
                lambda t: (
                    ca.battlesetup(t, roundval(ca.teamadd(set(), fights[i]), multipliers[i]), ca.teamadd(set(), fights[i]), 0, forbiden=forbiden, xp=True)
                ),
                fights[i],
                team,
                gold,
                reward_fn
            )
        return stage

    stages = [make_stage(i) for i in range(len(fights))]

    text = []
    text_assemble(name, fights, text)

    return [(stages[i], text[i]) for i in range(len(stages))] + [(None, text[-1])]
#not updated
def Khazad_dum():
    return make_region(
        "Khazad-dum",
        [
            {"MountainDwarfAxe":3, "MountainDwarfShield":5},
            {"MountainDwarfAxe":15, "MountainDwarfCrossbow":5, "VolcanoDwarfBroadsword":20},
            {"MountainDwarfChariot":5, "MountainDwarfAxe":40, "MountainDwarfCrossbow":10},
            {"MountainDwarfChariot":15, "MountainDwarfAxe":100, "MountainDwarfCaptain":4, "MountainDwarfCrossbow":10, "VolcanoDwarfCaptain":3}
        ],
        [1.00, 0.9, 0.8, 0.7],
        ["MountainDwarf", "VolcanoDwarf"]
    )

#not updated
def Numenor():
    return make_region(
        "Numenor",
        [
            {"NumenoreanBow": 4, "NumenoreanSpear": 7, "NumenoreanSword": 10}, 
            {"NumenoreanBow": 15, "NumenoreanCavalry": 15, "NumenoreanSword": 30}, 
            {"NumenoreanCaptain": 2, "NumenoreanBow": 20, "NumenoreanCavalry": 20, "NumenoreanSpear": 100}, 
            {"NumenoreanCaptain": 5, "NumenoreanBow": 30, "NumenoreanCavalry": 35, "NumenoreanSpear": 300}
        ],
        [1.66, 1.33, 1, 0.88],
        ["Numenorean"]
    )

#not updated
def Gondor():
    return make_region(
        "Gondor",
        [
            {"GondorianBow":4, "GondorianSpear":7, "GondorianSword":10},
            {"GondorianBow":20, "GondorianSpear":50},
            {"GondorianBow":20, "GondorianCaptain":2, "GondorianSword":120},
            {"GondorianCaptain":5, "GondorianBow":40, "GondorianSpear":50, "GondorianSword":200}
        ],
        [1.66, 1.33, 1, 0.88],
        ["Gondorian"]
    )


def Rohan():
    return make_region(
        "Rohan",
        [
            {"Rohirrim":20},
            {"Rohirrim":30, "RohirrimCaptain":2},
            {"Rohirrim":100, "RohirrimCaptain":3, "Ent":1}
        ],
        [1.66, 1.22, 0.88],
        ["Eorlingas", "Ents"]
    )


def Isengaurd():
    return make_region(
        "Isengaurd",
        [
            {"UrukHaiSpear":10, "UrukHaiSword":8},
            {"UrukHaiSpear":25, "UrukHaiCrossbow":5, "UrukHaiWarg":5},
            {"UrukHaiSword":80, "UrukHaiCaptain":1, "UrukHaiCrossbow":20},
            {"UrukHaiCaptain":5, "UrukHaiWarg":30, "UrukHaiCrossbow":50, "UrukHaiSpear":200}
        ],
        [1.33, 1, 1, 0.88],
        ["UrukHai"]
    )


def Mordor():
    return make_region(
        "Mordor",
        [
            {"MordorOrcSword":35, "MordorOrcSpear":10, "MordorOrcCaptain": 2},
            {"MordorOrcCaptain":3, "MordorOrcSword":50, "MordorOrcBow":10, "HillTroll": 1},
            {"MordorOrcCaptain":5, "MordorOrcBow":15, "MordorOrcSword":150, "MordorOrcWarg":20, "MountainTroll":2},
            {"MordorOrcCaptain":8, "MordorOrcBow":30, "MordorOrcSword":300, "MountainTroll":5, "Nazgul":2},
            {"RingWraithCaptain":1, "MordorOrcCaptain":10, "MordorOrcBow":50, "NazgulMounted":3, "MountainTroll":15, "MordorOrcSword":800, "MordorOrcWarg":40, "TrollCaptian":2}
        ],
        [1.2, 0.8, 0.7, 0.6, 0.5],
        ["MordorOrc", "Troll", "Ringwraith"]
    )


def Gondolin():
    return make_region(
        "Gondolin",
        [
            {"HighElfSpear":12, "HighElfBow":7},
            {"HighElfSwords":20, "HighElfBow":13, "HighElfCavalry":7},
            {"HighElfBow":20, "HighElfCaptain":2, "HighElfSwords":50, "HighElfCavalry":10},
            {"HighElfBow":35, "HighElfCaptain":4, "HighElfSwords":100, "HighElfCavalry":20, "HighElfSpear":25}
        ],
        [1, 0.9, 0.8, 0.7],
        ["HighElf"]
    )


def Mirkwood():
    return make_region(
        "Mirkwood",
        [
            {"WoodElfBow":10, "WoodElfSwords":10},
            {"WoodElfSwords":20, "WoodElfBow":20, "WoodElfCaptain": 2, "Ent": 1},
            {"WoodElfBow":45, "WoodElfCaptain":3, "WoodElfSwords":50, "EntCaptain": 2}
        ],
        [1.3, 1, 0.8],
        ["WoodElf", "Ents"]
    )


def Harad():
    return make_region(
        "Harad",
        [
            {"HaradrimSword":10, "HaradrimSpear":10},
            {"HaradrimSpear":15, "HaradrimSword":10, "HaradrimBow":10},
            {"HaradrimSpear":50, "HaradrimBow":15, "HaradrimCaptain":2},
            {"HaradrimSpear":150, "HaradrimCaptain":3, "HaradrimBow":30, "HaradrimMumakil":2}
        ],
        [1.33, 1, 0.8, 0.7],
        ["Haradrim"]
    )


def Goblin_Town():
    return make_region(
        "Goblin town",
        [
            {"GoblinSword": 10},
            {"GoblinSword": 25, "GoblinBow": 5},
            {"GoblinCaptain": 2, "GoblinBow": 15, "GoblinSword": 80}
        ],
        [1.66, 1.33, 1],
        forbiden=["Goblin"]
    )


#Battles
def Dagarlad(side, team=None):
    input("You will be fighting at the battle of Dagarlad, where elendil and gilgalad defeted Salron forces and Isildur took the ring of power.")
    if side == 0:
        input("You will fight against the forces of Salron.")
        t2 = ca.teamadd(set(), {"UrukHaiSpear": 500, "RingWraithCaptain": 1, "MordorOrcCaptain": 100, "MordorOrcBow": 500, "NazgulMounted": 9, "MountainTroll": 200, "MordorOrcSword": 10000, "MordorOrcWarg": 400})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.22), t2, 0, allowed=["Dunedain", "Gondorian", "HighElf", "Numenorean", "MountainDwarf", "Ents", "Eorlingas", "WoodElf", "VolcanoDwarf"])
        if t2:
            input("You have failed, and been defeted by Salron.")
        if team:
            input("You have sucseded and though isildor took the ring, we know it plays out well in the end.")
    else:
        input("You will be fighting against the great allience of elves and men, along with gilgaled and elendil.")
        t2 = ca.teamadd(set(), {"NumenoreanCavalry": 40, "HighElfBow": 100, "HighElfCaptain": 10, "HighElfSwords": 1000, "WoodElfBow": 200, "NumenoreanSpear": 500, "NumenoreanCaptain": 10, "GondorianSpear": 5000, "GondorianCaptain": 50})
        team, t2 = ca.battlesetup(team, roundval(t2, 0.9), t2, 0, allowed=["MordorOrc", "UrukHai", "Goblin", "Troll", "BlackNumenorean", "Haradrim", "Ringwraith"])
        if t2:
            input("You have failed and the good guys won!")
        if team:
            input("You have defeted the good guys and now may rule middle earth in bloody peace.")

def Helms_Deep(side, team=None):
    input("You will fight in the battle of Helms Deep wicth determind the fate of the wizard soruman and the Riders of Rohan.")
    if side == 0:
        input("You will make an army for the Rohirrim, and because you might need it you will be able to call on elves to help you, like in the movie, you will also have mountain dwarves (for gimli), and numenorean (for Aragorn).")
        t2 = ca.teamadd(set(), {"UrukHaiSpear": 2000, "UrukHaiCaptain": 100, "UrukHaiCrossbow": 150, "UrukHaiSword": 2000, "UrukHaiWarg": 200, "HillTroll": 100})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.0), t2, 0, allowed=["Eorlingas", "Numenorean", "MountainDwarf", "HighElf", "WoodElf", "Ents"])
        if t2:
            input("You have failed. the rohirrim were crushed, and then later on in the battle of the pelenor fields, gondor even with aragorn was defeted by the lack of rohan flank attacks.")
        if team:
            input("You have succeded and betten soruman, and rohan will now be able to gather their forces and march to the aid of gondor.")
    else:
        input("You will fight against the rohirrim. You will have the Uruk Hai on your side, along with Trolls, Goblins, and Harad (for the dunlanders)")
        t2 = ca.teamadd(set(), {"Rohirrim":4500, "NumenoreanCaptain":6, "MountainDwarfCaptain":6, "HighElfSwords": 100, "HighElfBow": 20, "WoodElfCaptain": 6, "Ent": 50})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.0), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim"])
        if t2:
            input("You have failed, Rohan will be able to fight at the aid of gondor.")
        if team:
            input("You have succeded, and have stoped rohan from progressing in the war of the ring.")

def Pelenor_Fields(side, team=None):
    input("You will fight in the battle of Pelenor Fields wicth determind the fate of gondor and rohan.")
    if side == 0:
        "input(""You will make an army for gondor, with access to gondorians, dunidian, rohan, numenoreans, ents, and numenoreans (for Aragorn)"")"
        t2 = ca.teamadd(set(), {"HaradrimCaptain": 50, "RingWraithCaptain": 1, "Nazgul": 9, "MordorOrcSword": 7000, "MordorOrcCaptain": 100, "MordorOrcBow": 100, "MountainTroll": 75, "HaradrimMumakil": 20, "HaradrimSword": 4000, "BlackNumenoreanSword":100, "BlackNumenoreanCaptain":5})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.2), t2, 0, allowed=["Eorlingas", "Numenorean", "Gondorian", "Dunedain", "Ents"])
        if t2:
            input("You have failed. the gondor was defeted along with rohan. Salron has won and now rules middle earth.")
        if team:
            input("You have succeded and Salron's forces have been defeted, like the book.")
    else:
        input("You will fight against the gondor, rohan, the dunidain, and the fellowship of the ring.")
        t2 = ca.teamadd(set(), {"WoodElfCaptain": 10, "DunedainCaptain": 10, "DunedainSword": 200, "MountainDwarfCaptain": 10, "NumenoreanCaptain": 20, "Rohirrim": 3500, "RohirrimCaptain": 35, "GondorianCaptain": 50, "GondorianBow": 100, "GondorianSword": 5000})
        team, t2 = ca.battlesetup(team, roundval(t2, 0.8), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim", "BlackNumenorean", "MordorOrc", "Ringwraith"])
        if t2:
            input("You have failed, gondor has defeted barad-dur, and Salron has lost.")
        if team:
            input("You have succeded, beat godor and rohan at once, you now have almost free reign at most of the world.")