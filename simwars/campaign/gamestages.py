import random
from simwars.model.crea_asbly import teamadd, battlesetup, test_team, crename
from simwars.campaign.rewards import reward_xp
from simwars.rewards import nation
from simwars.paths import DATA_DIR

def run_stage(stage_func, fight_dict, team, gold, reward_fn):

    # build enemy
    enemy_team = teamadd(set(), fight_dict)

    # run battle
    team, remaining_enemy = stage_func(team)

    while remaining_enemy:
        input("You have failed, try again.")
        result = stage_func(team)
        team, remaining_enemy = result


    # reward
    reward = roundval(enemy_team, 0.15)

    if reward_fn:
        team, gold = reward_fn(team, gold, reward)

    # NEW: XP reward
    reward_xp(team, enemy_team)

    return team, gold

def roundval(team, adg):
    val = round(adg*test_team(team))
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
                tad += f"{x[y]} {crename(y)}, "
        tad = tad[:-2]
        tad += "."
        text.append(f"Great job, now fight {tad}")
    text.append(f"Wonderful, you have conquered {country}.")

def make_region(name, fights, multipliers=None, forbiden=None):

    def make_stage(i):
        def stage(team, gold, reward_fn):
            return run_stage(
                lambda t: (
                    battlesetup(t, roundval(teamadd(set(), fights[i]), (0.6-i/10)), teamadd(set(), fights[i]), 0, forbiden=list(forbiden) if forbiden else None, xp=True, narration=True, nation=nation)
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

with open(DATA_DIR / "gamestages.json", "r") as f:
    gamestages = json.load(f)

def Khazad_dum():
    return make_region(
        "Khazad-dum",
        [
            {"MountainDwarfAxe":15, "MountainDwarfShield":10},
            {"MountainDwarfAxe":30, "MountainDwarfCrossbow":10, "VolcanoDwarfBroadsword":20},
            {"MountainDwarfWarHorner":10, "MountainDwarfCaptain":5, "MountainDwarfChariot":10, "MountainDwarfAxe":60, "MountainDwarfCrossbow":20, "VolcanoDwarfBroadsword":20},
            {"MountainDwarfDreadnought":20, "MountainDwarfIronbreaker":35, "MountainDwarfWarHorner":20, "ThorinOakenshield":2, "MountainDwarfChariot":25, "MountainDwarfAxe":200, "MountainDwarfCaptain":10, "MountainDwarfCrossbow":15, "VolcanoDwarfCaptain":8, "VolcanoDwarfBroadsword":30}
        ],
        ["MountainDwarf", "VolcanoDwarf"]
    )

def Numenor():
    return make_region(
        "Numenor",
        [
            {"NumenoreanBow": 5, "NumenoreanSpear": 15, "NumenoreanSword": 10}, 
            {"NumenoreanBow": 15, "NumenoreanCavalry": 15, "NumenoreanSword": 35}, 
            {"NumenoreanCaptain": 2, "NumenoreanBow": 20, "NumenoreanCavalry": 20, "NumenoreanSpear": 100}, 
            {"NumenoreanCaptain": 5, "NumenoreanBow": 30, "NumenoreanCavalry": 35, "NumenoreanSpear": 300}
        ],
        ["Numenorean"]
    )

def Gondor():
    return make_region(
        "Gondor",
        [
            {"GondorianBow":10, "GondorianSpear":25, "GondorianSword":10},
            {"GondorianBow":25, "GondorianSpear":100},
            {"GondorianBow":30, "GondorianCaptain":5, "GondorianSword":300, "Trebuchet": 2},
            {"GondorianCaptain":20, "GondorianBow":100, "GondorianSpear":120, "GondorianSword":600, "Trebuchet": 10}
        ],
        ["Gondorian"]
    )


def Rohan():
    return make_region(
        "Rohan",
        [
            {"Rohirrim":30},
            {"Rohirrim":100, "RohirrimCaptain":3, "RoyalHorseArcher":15},
            {"Rohirrim":300, "RohirrimCaptain":5, "Ent":2, "Eorl":1, "RoyalHorseArcher":20, "OathboundRider":20},
            {"Rohirrim":500, "RohirrimCaptain":10, "Ent":2, "Eorl":1, "HelmHammerhand":2, "RoyalHorseArcher":30, "OathboundRider":50}
        ],
        ["Eorlingas", "Ents"]
    )


def IsenGuard():
    return make_region(
        "IsenGuard",
        [
            {"UrukHaiSpear":20, "UrukHaiSword":10},
            {"UrukHaiSpear":35, "UrukHaiCrossbow":15, "UrukHaiWarg":15},
            {"UrukHaiSword":110, "UrukHaiCaptain":3, "UrukHaiCrossbow":25, "UrukHaiWarg":20},
            {"UrukHaiCaptain":10, "UrukHaiWarg":40, "UrukHaiCrossbow":50, "UrukHaiSpear":250}
        ],
        ["UrukHai"]
    )


def Mordor():
    return make_region(
        "Mordor",
        [
            {"MordorOrcSword":35, "MordorOrcSpear":15, "MordorOrcCaptain": 3, "MorgulStalker":1},
            {"MordorOrcCaptain":5, "MordorOrcSword":100, "MordorOrcBow":20, "HillTroll": 2, "MordorOrcDrummer":5},
            {"MordorOrcCaptain":10, "MordorOrcBow":30, "MordorOrcSpear":400, "MordorOrcWarg":20, "MountainTroll":5, "Grond":1, "MordorOrcDrummer":15, "MorgulStalker":3},
            {"MordorOrcCaptain":15, "MordorOrcBow":60, "MordorOrcSword":1200, "MountainTroll":10, "Nazgul":2, "MordorOrcDrummer":25, "FellBeast": 5, "TrollSoulCrusher":3, "BlackNumenoreanDreadKnight":5},
            {"RingwraithCaptain":1, "MordorOrcCaptain":20, "MordorOrcBow":80, "Nazgul":9, "NazgulMounted":10, "MountainTroll":20, "MordorOrcSword":3000, "MordorOrcWarg":100, "TrollCaptian":3, "Grond":3, "MordorOrcDrummer":40, "MorgulStalker":15, "TrollSoulCrusher":20, "BlackNumenoreanDreadKnight":10, "BlackNumenoreanCaptain":5, "BlackNumenoreanBow":15}
        ],
        ["MordorOrc", "Troll", "Ringwraith", "Goblin", "UrukHai", "BlackNumenorean"]
    )


def Gondolin():
    return make_region(
        "Gondolin",
        [
            {"HighElfSpear":20, "HighElfBow":10},
            {"HighElfCaptain":1, "HighElfSwords":50, "HighElfBow":15, "HighElfCavalry":12, "HighElfBladeDancer":10},
            {"HighElfSpear":50, "HighElfBow":25, "HighElfCaptain":2, "HighElfSwords":100, "HighElfCavalry":25, "HighElfSentinel":25},
            {"HighElfBow":40, "HighElfCaptain":6, "HighElfSwords":150, "HighElfCavalry":40, "HighElfSpear":250, "Gil-galad":1, "HighElfBladeDancer":25, "HighElfSentinel":30}
        ],
        ["HighElf"]
    )


def Mirkwood():
    return make_region(
        "Mirkwood",
        [
            {"WoodElfBow":12, "WoodElfSwords":15},
            {"WoodElfSwords":35, "WoodElfBow":20, "WoodElfCaptain": 2, "Ent": 2, "WoodElfShadowArcher":5},
            {"WoodElfBow":80, "WoodElfCaptain":4, "WoodElfSwords":50, "EntCaptain": 2, "Ent": 11, "LegolasGreenleaf":1}
        ],
        ["WoodElf", "Ents", "HighElf"]
    )


def Harad():
    return make_region(
        "Harad",
        [
            {"HaradrimSword":30, "HaradrimSpear":20},
            {"HaradrimSpear":40, "HaradrimSword":50, "HaradrimBow":20},
            {"HaradrimSpear":50, "HaradrimBow":25, "HaradrimCaptain":3, "HaradrimMumakil":2, "HaradrimSword":90},
            {"HaradrimSpear":150, "HaradrimCaptain":7, "HaradrimBow":40, "HaradrimMumakil":5, "HaradrimSword":200}
        ],
        ["Haradrim"]
    )


def Goblin_Town():
    return make_region(
        "Goblin town",
        [
            {"GoblinSword": 15},
            {"GoblinSword": 25, "GoblinBow": 5, "GoblinCaveBurrower":5},
            {"GoblinCaptain": 3, "GoblinBow": 20, "GoblinSword": 90, "GoblinCaveBurrower":20}
        ],
        ["Goblin"]
    )


#Battles
def Dagarlad(side, team=None):
    input("You will be fighting at the battle of Dagarlad, where elendil and gilgalad defeted Salron forces and Isildur took the ring of power.")
    if side == 0:
        input("You will fight against the forces of Salron.")
        t2 = teamadd(set(), {"UrukHaiSpear": 500, "RingWraithCaptain": 1, "MordorOrcCaptain": 100, "MordorOrcBow": 500, "NazgulMounted": 9, "MountainTroll": 200, "MordorOrcSword": 10000, "MordorOrcWarg": 400})
        team, t2 = battlesetup(team, roundval(t2, 1.22), t2, 0, allowed=["Dunedain", "Gondorian", "HighElf", "Numenorean", "MountainDwarf", "Ents", "Eorlingas", "WoodElf", "VolcanoDwarf"])
        if t2:
            input("You have failed, and been defeted by Salron.")
        if team:
            input("You have sucseded and though isildor took the ring, we know it plays out well in the end.")
    else:
        input("You will be fighting against the great allience of elves and men, along with gilgaled and elendil.")
        t2 = teamadd(set(), {"NumenoreanCavalry": 40, "HighElfBow": 100, "HighElfCaptain": 10, "HighElfSwords": 1000, "WoodElfBow": 200, "NumenoreanSpear": 500, "NumenoreanCaptain": 10, "GondorianSpear": 5000, "GondorianCaptain": 50})
        team, t2 = battlesetup(team, roundval(t2, 0.9), t2, 0, allowed=["MordorOrc", "UrukHai", "Goblin", "Troll", "BlackNumenorean", "Haradrim", "Ringwraith"])
        if t2:
            input("You have failed and the good guys won!")
        if team:
            input("You have defeted the good guys and now may rule middle earth in bloody peace.")

def Helms_Deep(side, team=None):
    input("You will fight in the battle of Helms Deep wicth determind the fate of the wizard soruman and the Riders of Rohan.")
    if side == 0:
        input("You will make an army for the Rohirrim, and because you might need it you will be able to call on elves to help you, like in the movie, you will also have mountain dwarves (for gimli), and numenorean (for Aragorn).")
        t2 = teamadd(set(), {"UrukHaiSpear": 2000, "UrukHaiCaptain": 100, "UrukHaiCrossbow": 150, "UrukHaiSword": 2000, "UrukHaiWarg": 200, "HillTroll": 100})
        team, t2 = battlesetup(team, roundval(t2, 1.0), t2, 0, allowed=["Eorlingas", "Numenorean", "MountainDwarf", "HighElf", "WoodElf", "Ents"])
        if t2:
            input("You have failed. the rohirrim were crushed, and then later on in the battle of the pelenor fields, gondor even with aragorn was defeted by the lack of rohan flank attacks.")
        if team:
            input("You have succeded and betten soruman, and rohan will now be able to gather their forces and march to the aid of gondor.")
    else:
        input("You will fight against the rohirrim. You will have the Uruk Hai on your side, along with Trolls, Goblins, and Harad (for the dunlanders)")
        t2 = teamadd(set(), {"Rohirrim":4500, "NumenoreanCaptain":6, "MountainDwarfCaptain":6, "HighElfSwords": 100, "HighElfBow": 20, "WoodElfCaptain": 6, "Ent": 50})
        team, t2 = battlesetup(team, roundval(t2, 1.0), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim"])
        if t2:
            input("You have failed, Rohan will be able to fight at the aid of gondor.")
        if team:
            input("You have succeded, and have stoped rohan from progressing in the war of the ring.")

def Pelenor_Fields(side, team=None):
    input("You will fight in the battle of Pelenor Fields wicth determind the fate of gondor and rohan.")
    if side == 0:
        "input(""You will make an army for gondor, with access to gondorians, dunidian, rohan, numenoreans, ents, and numenoreans (for Aragorn)"")"
        t2 = teamadd(set(), {"HaradrimCaptain": 50, "RingWraithCaptain": 1, "Nazgul": 9, "MordorOrcSword": 7000, "MordorOrcCaptain": 100, "MordorOrcBow": 100, "MountainTroll": 75, "HaradrimMumakil": 20, "HaradrimSword": 4000, "BlackNumenoreanSword":100, "BlackNumenoreanCaptain":5})
        team, t2 = battlesetup(team, roundval(t2, 1.2), t2, 0, allowed=["Eorlingas", "Numenorean", "Gondorian", "Dunedain", "Ents"])
        if t2:
            input("You have failed. the gondor was defeted along with rohan. Salron has won and now rules middle earth.")
        if team:
            input("You have succeded and Salron's forces have been defeted, like the book.")
    else:
        input("You will fight against the gondor, rohan, the dunidain, and the fellowship of the ring.")
        t2 = teamadd(set(), {"WoodElfCaptain": 10, "DunedainCaptain": 10, "DunedainSword": 200, "MountainDwarfCaptain": 10, "NumenoreanCaptain": 20, "Rohirrim": 3500, "RohirrimCaptain": 35, "GondorianCaptain": 50, "GondorianBow": 100, "GondorianSword": 5000})
        team, t2 = battlesetup(team, roundval(t2, 0.8), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim", "BlackNumenorean", "MordorOrc", "Ringwraith"])
        if t2:
            input("You have failed, gondor has defeted barad-dur, and Salron has lost.")
        if team:
            input("You have succeded, beat godor and rohan at once, you now have almost free reign at most of the world.")

def final_battle(team):
    score = 0
    for x in range(20):
        input(f"You are on stage {x+1} of 20 with a score of {score}, prepare for battle.")
        t2 = teamadd(set(), {"MordorOrcSword": round(100*x+2), "MordorOrcCaptain": round(2*x/3), "MordorOrcBow": round(20*x), "NazgulMounted": round(x/3), "MountainTroll": round(4*x), "MordorOrcWarg": round(8*x), "TrollCaptian": round(x/5), "Grond": round(x/10), "MordorOrcDrummer": round(10*x), "MorgulStalker": round(1*x)})
        val = test_team(t2)
        team, t2 = battlesetup(team, 0, t2, 0, xp=True, narration=True)
        if t2:
            input(f"you reached stage {x+1} with a score of {score}.")
            break
        else:
            score += val
    input(f"You have completed the final battle with a score of {score}.")