import random
from simwars.model.crea_asbly import teamadd, battlesetup, test_team, crename
from simwars.rewards import reward_xp
import simwars.model.nations as ns
from simwars.paths import DATA_DIR
import json
import simwars.model.real_creatures as rs
import simwars.model.levels as ls
from simwars.campaign.locations import helms_deep, minas_tirith, orthanc, barad_dur, kazad_dum, gondolin

def team_regain(team, regain=0.4):
    for x in team:
        lost = lost = x.max_health - x.health
        x.health += round(lost * regain)


def run_stage(stage_func, fight_dict, team, forbidden=None):
    if forbidden is None:
        forbidden = []

    # build enemy
    enemy_team = teamadd(set(), fight_dict)
    reward = roundval(enemy_team, 0.2-((team.difficulty-1)/30))
    amount = reward_xp(team.units, enemy_team, 1-((team.difficulty-1)/10), return_number=True)

    if team.surprised and len(team.units) >= 3:
        input("You were taken by surprise while resting, and your army was disorganized, some charging, others hanging back.")

        first_wave = set(random.sample(list(team.units), round(len(team.units)/3.5)))
        second_wave = {x for x in team.units if x not in first_wave}
        first_wave, remaining_enemy, team.gold, _trash = stage_func(first_wave)
        if remaining_enemy:
            input("The rest of your warriors then charge, eager to avenge their fellows.")
            second_wave, remaining_enemy, team.gold, _trash = battlesetup(
                second_wave,
                round(team.gold),
                remaining_enemy,
                0,
                forbidden=forbidden,
                xp=1.5,
                narration=True,
                nation=team.nation,
                want_gold=True,
                extended_stats=True,
                team1_formation_bonus=team.formation,
                total_team_army_bonus=True)


        team.units = first_wave | second_wave

    else:
        # run battle
        team.units, remaining_enemy, team.gold, _trash = stage_func(team.units)

    while remaining_enemy:
        input("You have failed, try again.")
        result = stage_func(team.units)
        team.units, remaining_enemy, team.gold, _trash = result

    # reward

    for unit in team.units:
        if unit.health > 0:
            unit.gain_xp(amount, len([x for x in team.units if x.name == unit.base_name]))

    team.reward(reward, forbidden)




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


def make_region(name, fights, multipliers=None):
    location_dict = {"Isengard": orthanc, "Gondor": minas_tirith, "Khazad-dum": kazad_dum, "Gondolin": gondolin, "Mordor": barad_dur}
    stronghold_dict = {"Isengard": "Orthanc", "Gondor": "Minas Tirith", "Khazad-dum": "Kazad-Dum", "Gondolin": "Gondolin", "Mordor": "Barad-Dur"}
    def make_stage(i):
        def stage(team):
            enemy_team = teamadd(set(), fights[i])
            ambushed, chokepoint = 0, False
            if i == len(fights)-1 and name in location_dict:
                enemy_team, chokepoint = location_dict[name](enemy_team, False)
                ambushed = 1
                input(f"You are fighting {name} at their stronghold of {stronghold_dict[name]!s}")
            hero_overide = next((unit.inherits for unit in team.units if unit.is_hero), None)
            cant_buy = [x for x in (set(team.forbidden)|set(team.anti_aligned)) if x != hero_overide]
            enemy_multiplier = (10000 / sum(x.value for x in enemy_team)) ** 0.2
            enemy_multiplier = min(1.0, enemy_multiplier)
            # tm is defined in run_stage
            return run_stage(
                lambda tm: battlesetup(
                    tm,
                    round(team.gold + roundval(teamadd(set(), fights[i]), (0.65-((team.difficulty-1)/10) - (i * 0.065))*enemy_multiplier)),
                    enemy_team,
                    0,
                    forbidden=cant_buy,
                    xp=1,
                    narration=True,
                    nation=team.nation,
                    want_gold=True,
                    extended_stats=True,
                    team1_formation_bonus=team.formation,
                    total_team_army_bonus = True,
                    chokepoint=chokepoint,
                    team1_ambushed=ambushed
                ),
                fights[i],
                team,
                forbidden=cant_buy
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
    )


def Gondolin():
    return make_region(
        "Gondolin",
        gamestages["Gondolin"]["stages"],
    )


def Numenor():
    return make_region(
        "Numenor",
        gamestages["Numenor"]["stages"],
    )


def Khazad_dum():
    return make_region(
        "Khazad-dum",
        gamestages["Khazad-dum"]["stages"],
    )


# tier 2 regions


def Gondor():
    return make_region(
        "Gondor",
        gamestages["Gondor"]["stages"],
    )


def Rohan():
    return make_region(
        "Rohan",
        gamestages["Rohan"]["stages"],
    )


def Isengard():
    return make_region(
        "Isengard",
        gamestages["Isengard"]["stages"],
    )


# tier 1 regions


def Mirkwood():
    rs.cre_dict["GoblinFanatic"]["value"] = 20
    return make_region(
        "Mirkwood",
        gamestages["Mirkwood"]["stages"],
    )


def Harad():
    return make_region(
        "Harad",
        gamestages["Harad"]["stages"],
    )


def Goblin_Town():
    return make_region(
        "Goblin town",
        gamestages["Goblin town"]["stages"],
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
            # Battle of Dagorlad (Sauron's army)
{
    "MorannonOrc": 20000,
    "MordorOrcSword": 15000,
    "MordorOrcSpear": 12000,
    "MordorOrcBow": 6000,

    "BlackGuard": 1500,
    "BlackNumenoreanSword": 1000,
    "BlackNumenoreanBow": 600,
    "BlackNumenoreanCaptain": 50,
    "BlackNumenoreanChampion": 20,
    "BlackNumenoreanDreadKnight": 150,

    "MountainTroll": 500,
    "HillTroll": 300,
    "CaveTroll": 200,
    "TrollCaptain": 20,

    "FellBeast": 12,
    "Nazgul": 9,
    "Witch-King": 1,

    "MordorOrcCaptain": 300,
    "MordorOrcChampion": 150,
    "MordorOrcDrummer": 200,

    "StoneGiant": 25,
}
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.22),
            t2,
            0,
            allowed=ns.GOOD,
            team1_army_bonus=True,
            team1_formation_bonus=True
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
    "Gil-galad": 1,
    "Elrond": 1,
    "Glorfindel": 1,

    "HighElfChampion": 30,
    "HighElfCaptain": 120,
    "HighElfSentinel": 1200,
    "HighElfBladeDancer": 600,
    "HighElfBow": 5000,
    "HighElfSpear": 9000,
    "HighElfSwords": 14000,
    "HighElfCavalry": 800,

    "NumenoreanChampion": 25,
    "NumenoreanCaptain": 100,
    "NumenoreanBow": 3500,
    "NumenoreanSpear": 10000,
    "NumenoreanSword": 12000,
    "NumenoreanCavalry": 1500,
    "GreatEagle": 2
}
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 0.9),
            t2,
            0,
            allowed=ns.EVIL,
            team1_army_bonus=True,
            team1_formation_bonus=True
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
            # Battle of Helm's Deep (Isengard)
{
    "UrukHaiSword": 4200,
    "UrukHaiSpear": 3000,
    "UrukHaiCrossbow": 1500,
    "UrukHaiVanguard": 700,
    "UrukHaiBerserker": 300,
    "UrukHaiChampion": 120,
    "UrukHaiCaptain": 40,

    "UrukHaiWarg": 250,

    "GoblinSword": 1200,
    "GoblinBow": 500,
    "GoblinFanatic": 250,
    "GoblinCaptain": 20,

    "IsengardBallista": 12,

    "HillTroll": 60,
    "MountainTroll": 40,
    "TrollCaptain": 4,
    "Saruman": 1
}
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.0),
            t2,
            0,
            allowed=ns.GOOD,
            team1_army_bonus=True,
            team1_formation_bonus=True,
            team1_fortress=lambda team: helms_deep(team, False)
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
            "Aragorn": 1,
            "Legolas": 1,
            "Helm": 1,

            "RohirrimChampion": 30,
            "RohirrimCaptain": 20,
            "RoyalGuard": 250,

            "Rohirrim": 1800,
            "RoyalHorseArcher": 250,

            "WestfoldMilitia": 1200,
            "Gandalf": 1,

            "DunedainCaptain": 4,
            "DunedainChampion": 2,
            "DunedainSword": 120,
            "DunedainBow": 80,
            "Huorn": 300}
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.0),
            t2,
            0,
            allowed=ns.EVIL,
            team1_army_bonus=True,
            team1_formation_bonus=True,
            team2_fortress=lambda team: helms_deep(team, False)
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
            # Battle of the Pelennor Fields (Mordor coalition)
{
    "MorannonOrc": 14000,
    "MordorOrcSword": 12000,
    "MordorOrcSpear": 9000,
    "MordorOrcBow": 5000,

    "MordorOrcCaptain": 220,
    "MordorOrcChampion": 120,
    "MordorOrcDrummer": 150,

    "BlackGuard": 1200,
    "BlackNumenoreanSword": 800,
    "BlackNumenoreanBow": 400,
    "BlackNumenoreanCaptain": 40,
    "BlackNumenoreanChampion": 15,
    "BlackNumenoreanDreadKnight": 120,

    "MorgulKnight": 600,
    "MorgulStalker": 400,
    "AngmarHexer": 80,

    "HaradrimSword": 5000,
    "HaradrimSpear": 4500,
    "HaradrimBow": 2500,
    "HaradrimSerpentGuard": 1200,
    "HaradrimChampion": 120,
    "HaradrimCaptain": 60,
    "HaradrimMumakil": 18,

    "EasterlingKataphrakt": 1800,

    "CorsairReaver": 3500,

    "MountainTroll": 250,
    "CaveTroll": 150,
    "OlogHai": 80,
    "TrollCaptain": 12,
    "TrollSoulCrusher": 20,

    "NazgulMounted": 8,
    "Nazgul": 1,
    "Witch-King": 1,

    "Gothmog": 1,
    "MouthOfSauron": 1,
    "Grond": 1,
}
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.2),
            t2,
            0,
            allowed=["Westron Man", "Wizard", "MountainDwarf"],
            team1_army_bonus=True,
            team1_formation_bonus=True,
            team1_fortress = lambda t: minas_tirith(t, False)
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
    "Aragorn": 1,
    "Boromir": 1,
    "Imrahil": 1,
    "Legolas": 1,
    "Gandalf": 1,


    "GondorianCaptain": 60,
    "GondorianCitadelGuard": 500,
    "GondorianBow": 1800,
    "GondorianSpear": 4500,
    "GondorianSword": 5000,
    "Trebuchet": 25,

    "SwanKnight": 600,

    "RohirrimCaptain": 50,
    "RohirrimChampion": 40,
    "RoyalGuard": 300,
    "RoyalHorseArcher": 300,
    "Rohirrim": 5500,

    "DunedainCaptain": 12,
    "DunedainChampion": 6,
    "DunedainBow": 350,
    "DunedainSword": 300,
    "GreatEagle": 20,
    "MountainDwarfChampion": 2,
"MountainDwarfCaptain": 6,
"MountainDwarfIronbreaker": 150,
"MountainDwarfShield": 300,
"MountainDwarfAxe": 300,
"MountainDwarfCrossbow": 150,
"IronHillsPikeman": 150,
"MountainDwarfWarHorner": 6,
}
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 0.8),
            t2,
            0,
            allowed=ns.EVIL,
            team1_army_bonus=True,
            team1_formation_bonus=True,
            team2_fortress= lambda team: minas_tirith(team, False)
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
                "Witch-King": round(x / 2),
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
        team_regain(team)
        if t2:
            input(f"you reached stage {x + 1} with a score of {score}.")
            break
        else:
            score += val
    input(f"You have completed the final battle with a score of {score}.")
