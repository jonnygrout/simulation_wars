import random
from simwars.model.crea_asbly import teamadd, battlesetup, test_team, crename
from simwars.rewards import reward_xp
import simwars.model.nations as ns
from simwars.paths import DATA_DIR
import json
import simwars.model.real_creatures as rs
import simwars.model.levels as ls


def healC(team):
    for x in team:
        x.reset_stats(0.4)


def run_stage(stage_func, fight_dict, team, gold, reward_fn, difficulty, formation=1, split_army=False, forbidden=None):
    if forbidden is None:
        forbidden = []

    # build enemy
    enemy_team = teamadd(set(), fight_dict)

    if split_army and len(team) >= 3:
        input("You were taken by surprise while resting, and your army was disorganized, some charging, others hanging back.")

        first_wave = set(random.sample(list(team), round(len(team)/3)))
        second_wave = {x for x in team if x not in first_wave}
        first_wave, remaining_enemy, extra_gold, _trash = stage_func(first_wave)
        if remaining_enemy:
            input("The rest of your warriors then charge, eager to avenge their fellows.")
            second_wave, remaining_enemy, extra_gold, _trash = battlesetup(
                    second_wave,
                    0,
                    teamadd(set(), fight_dict),
                    0,
                    forbidden=[],
                    xp=1,
                    narration=True,
                    nation=ns.nation,
                    want_gold=True,
                    extended_stats=True,
                    team1_formation_bonus=formation,
                    army_bonuses=True)
            
        team = first_wave | second_wave

    else:
        # run battle
        team, remaining_enemy, extra_gold, _trash = stage_func(team)

    while remaining_enemy:
        input("You have failed, try again.")
        result = stage_func(team)
        team, remaining_enemy, _trash, _trash = result

    # reward
    reward = roundval(enemy_team, 0.15-((difficulty-1)/30))
    gold += extra_gold

    if reward_fn:
        team, gold = reward_fn(team, gold, reward, ns.nation, list(set(rs.tier2)-set(forbidden)))

    # NEW: XP reward
    reward_xp(team, enemy_team, 1-((difficulty-1)/8))

    return team, gold


def roundval(team, mult):
    val = round(mult * test_team(team))

    if val < 100:
        return round(val)

    if val < 1000:
        return round(val, -1)

    if val < 10000:
        return round(val, -2)

    return round(val, -3)


def text_assemble(country: str, fights: list, text: list):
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


def make_region(name, fights, multipliers=None, forbidden=None):

    def make_stage(i):
        def stage(team, gold, reward_fn, difficulty, stopped, formation_bonus=1):
            surprised = False if not stopped else random.random() > 0.5
            return run_stage(
                lambda t: battlesetup(
                    t,
                    roundval(teamadd(set(), fights[i]), (0.63-((difficulty-1)/10) - i * 0.06)),
                    teamadd(set(), fights[i]),
                    0,
                    forbidden=(list(forbidden) + ns.anti_alignment),
                    xp=1,
                    narration=True,
                    nation=ns.nation,
                    want_gold=True,
                    extended_stats=True,
                    team1_formation_bonus=formation_bonus,
                    army_bonuses= i!=0,
                    total_team_army_bonus= i==0
                ),
                fights[i],
                team,
                gold,
                reward_fn,
                difficulty,
                split_army=surprised,
                formation=formation_bonus,
                forbidden=list(forbidden) + ns.anti_alignment
            )

        return stage
    stages = [make_stage(i) for i in range(len(fights))]

    text = []
    text_assemble(name, fights, text)

    return [(stages[i], text[i]) for i in range(len(stages))] + [(None, text[-1])]


with open(DATA_DIR / "gamestages.json") as f:
    gamestages = json.load(f)

# tier 3 regions


def Mordor():
    return make_region(
        "Mordor",
        gamestages["Mordor"]["stages"],
        forbidden=gamestages["Mordor"]["forbidden"],
    )


def Gondolin():
    return make_region(
        "Gondolin",
        gamestages["Gondolin"]["stages"],
        forbidden=gamestages["Gondolin"]["forbidden"],
    )


def Numenor():
    return make_region(
        "Numenor",
        gamestages["Numenor"]["stages"],
        forbidden=gamestages["Numenor"]["forbidden"],
    )


def Khazad_dum():
    return make_region(
        "Khazad-dum",
        gamestages["Khazad-dum"]["stages"],
        forbidden=gamestages["Khazad-dum"]["forbidden"],
    )


# tier 2 regions


def Gondor():
    return make_region(
        "Gondor",
        gamestages["Gondor"]["stages"],
        forbidden=gamestages["Gondor"]["forbidden"],
    )


def Rohan():
    return make_region(
        "Rohan",
        gamestages["Rohan"]["stages"],
        forbidden=gamestages["Rohan"]["forbidden"],
    )


def IsenGuard():
    return make_region(
        "IsenGuard",
        gamestages["IsenGuard"]["stages"],
        forbidden=gamestages["IsenGuard"]["forbidden"],
    )


# tier 1 regions


def Mirkwood():
    rs.cre_dict["GoblinFanatic"]["value"] = 20
    return make_region(
        "Mirkwood",
        gamestages["Mirkwood"]["stages"],
        forbidden=gamestages["Mirkwood"]["forbidden"],
    )


def Harad():
    return make_region(
        "Harad",
        gamestages["Harad"]["stages"],
        forbidden=gamestages["Harad"]["forbidden"],
    )


def Goblin_Town():
    return make_region(
        "Goblin town",
        gamestages["Goblin town"]["stages"],
        forbidden=gamestages["Goblin town"]["forbidden"],
    )


# Battles
def Dagarlad(side, team=None):
    input(
        "You will be fighting at the battle of Dagarlad, where elendil and gilgalad defeated Sauron forces and Isildur took the ring of power."
    )
    if side == 0:
        input("You will fight against the forces of Sauron.")
        t2 = teamadd(
            set(),
            {
                "UrukHaiSpear": 500,
                "RingwraithCaptain": 1,
                "MordorOrcCaptain": 100,
                "MordorOrcBow": 500,
                "NazgulMounted": 9,
                "MountainTroll": 200,
                "MordorOrcSword": 10000,
                "MordorOrcWarg": 400,
            },
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.22),
            t2,
            0,
            allowed=ns.GOOD,
        )
        if t2:
            input("You have failed, and been defeated by Sauron.")
        if team:
            input(
                "You have sucseded and though Isildur took the ring, we know it plays out well in the end."
            )
    else:
        input(
            "You will be fighting against the great allience of elves and men, along with gil-galed and elendil."
        )
        t2 = teamadd(
            set(),
            {
                "NumenoreanCavalry": 40,
                "HighElfBow": 100,
                "HighElfCaptain": 10,
                "HighElfSwords": 1000,
                "WoodElfBow": 200,
                "NumenoreanSpear": 500,
                "NumenoreanCaptain": 10,
                "GondorianSpear": 5000,
                "GondorianCaptain": 50,
            },
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 0.9),
            t2,
            0,
            allowed=ns.EVIL,
        )
        if t2:
            input("You have failed and the good guys won!")
        if team:
            input("You have defeated the good guys and now may rule middle earth in bloody peace.")


def Helms_Deep(side, team=None):
    input(
        "You will fight in the battle of Helms Deep which determind the fate of the wizard Saruman and the Riders of Rohan."
    )
    if side == 0:
        input(
            "You will make an army for the Rohirrim, and because you might need it you will be able to call on elves to help you, like in the movie, you will also have mountain dwarves (for gimli), and numenorean (for Aragorn)."
        )
        t2 = teamadd(
            set(),
            {
                "UrukHaiSpear": 2000,
                "UrukHaiCaptain": 100,
                "UrukHaiCrossbow": 150,
                "UrukHaiSword": 2000,
                "UrukHaiWarg": 200,
                "HillTroll": 100,
            },
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.0),
            t2,
            0,
            allowed=ns.GOOD,
        )
        if t2:
            input(
                "You have failed. the rohirrim were crushed, and then later on in the battle of the pelenor fields, gondor even with aragorn was defeated by the lack of rohan flank attacks."
            )
        if team:
            input(
                "You have succeded and beaten soruman, and rohan will now be able to gather their forces and march to the aid of gondor."
            )
    else:
        input(
            "You will fight against the rohirrim. You will have the Uruk Hai on your side, along with Trolls, Goblins, and Harad (for the dunlanders)"
        )
        t2 = teamadd(
            set(),
            {
                "Rohirrim": 4500,
                "NumenoreanCaptain": 6,
                "MountainDwarfCaptain": 6,
                "HighElfSwords": 100,
                "HighElfBow": 20,
                "WoodElfCaptain": 6,
                "Ent": 50,
            },
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.0),
            t2,
            0,
            allowed=ns.EVIL,
        )
        if t2:
            input("You have failed, Rohan will be able to fight at the aid of gondor.")
        if team:
            input(
                "You have succeded, and have stoped rohan from progressing in the war of the ring."
            )


def Pelenor_Fields(side, team=None):
    input(
        "You will fight in the battle of Pelenor Fields which determind the fate of gondor and rohan."
    )
    if side == 0:
        input(
            "You will make an army for gondor, with access to gondorians, dunidian, rohan, numenoreans, ents, and numenoreans (for Aragorn)"
        )
        t2 = teamadd(
            set(),
            {
                "HaradrimCaptain": 50,
                "RingwraithCaptain": 1,
                "Nazgul": 9,
                "MordorOrcSword": 7000,
                "MordorOrcCaptain": 100,
                "MordorOrcBow": 100,
                "MountainTroll": 75,
                "HaradrimMumakil": 20,
                "HaradrimSword": 4000,
                "BlackNumenoreanSword": 100,
                "BlackNumenoreanCaptain": 5,
            },
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.2),
            t2,
            0,
            allowed=ns.EVIL,
        )
        if t2:
            input(
                "You have failed. the gondor was defeated along with rohan. Sauron has won and now rules middle earth."
            )
        if team:
            input("You have succeded and Sauron's forces have been defeated, like the book.")
    else:
        input(
            "You will fight against the gondor, rohan, the dunidain, and the fellowship of the ring."
        )
        t2 = teamadd(
            set(),
            {
                "WoodElfCaptain": 10,
                "DunedainCaptain": 10,
                "DunedainSword": 200,
                "MountainDwarfCaptain": 10,
                "NumenoreanCaptain": 20,
                "Rohirrim": 3500,
                "RohirrimCaptain": 35,
                "GondorianCaptain": 50,
                "GondorianBow": 100,
                "GondorianSword": 5000,
            },
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 0.8),
            t2,
            0,
            allowed=ns.EVIL,
        )
        if t2:
            input("You have failed, gondor has defeated barad-dur, and Sauron has lost.")
        if team:
            input(
                "You have succeded, beat Gondor and rohan at once, you now have almost free reign at most of the world."
            )


def final_battle(team):
    score = 0
    for x in range(20):
        #x = y+1
        input(f"You are on stage {x + 1} of 20 with a score of {score}, prepare for battle.")
        t2 = teamadd(
            set(),
            {
                "MordorOrcSword": round(300 * (x + 2)),
                "MordorOrcCaptain": round(4 * x),
                "MordorOrcBow": round(70 * x),
                "NazgulMounted": round(x * 4),
                "MorannonOrc": round(100 * x),
                "MountainTroll": round(25 * x),
                "MordorOrcWarg": round(30 * x),
                "TrollCaptain": round(x / 2),
                "Grond": round(x / 21.5),
                "MordorOrcDrummer": round(35 * x),
                "MorgulStalker": round(15 * x),
                "BlackNumenoreanCaptain": round(x),
                "BlackNumenoreanSword": round(100 * x),
                "BlackNumenoreanBow": round(x * 5),
                "RingwraithCaptain": round(x / 2),
                "HaradrimMumakil": round(x),
                "HillTroll": round(x * 10),
                "UrukHaiCaptain": round(20 * x),
                "UrukHaiSpear": round(250 * x),
                "UrukHaiCrossbow": round(75 * x),
                "UrukHaiSword": round(200 * x),
                "UrukHaiWarg": round(100 * x),
                "Balrog": round(x / 10)
            },
        )
        for _y in range(round(x/5)):
            for z in t2:
                ls.level_up(z, 2, False)
        val = round(test_team(t2) / 10000, -1)
        team, t2 = battlesetup(team, 10, t2, 0, xp=0.5, narration=True)
        healC(team)
        if t2:
            input(f"you reached stage {x + 1} with a score of {score}.")
            break
        else:
            score += val
    input(f"You have completed the final battle with a score of {score}.")
