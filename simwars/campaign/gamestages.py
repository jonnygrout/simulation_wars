import random
from simwars.model.crea_asbly import teamadd, battlesetup, test_team, crename
from simwars.campaign.rewards import reward_xp
import simwars.model.nations as ns
from simwars.paths import DATA_DIR
import json
import simwars.model.real_creatures as rs
import simwars.model.levels as ls
from simwars.campaign.locations import helms_deep, minas_tirith, orthanc, barad_dur, kazad_dum, gondolin, terrain_applier

def team_regain(team, regain=0.4):
    for x in team:
        lost = lost = x.max_health - x.health
        x.health += round(lost * regain)


def run_stage(stage_func, fight_dict, team):

    # build enemy
    enemy_team = teamadd(set(), fight_dict)
    reward = roundval(enemy_team, 0.43-((team.difficulty-2)/30))
    amount = reward_xp(team.units, enemy_team, 1.1-((team.difficulty-1)/10), return_number=True)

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
                xp=1.5,
                campaign_team=team,
                sleep = team.time)


        team.units = first_wave | second_wave

    else:
        # run battle
        team.units, remaining_enemy, team.gold, _trash = stage_func(team.units)

    if remaining_enemy:
        input("You have failed, try again.")
        team.gold = round(team.team_value/2)
        result = stage_func(team.units)
        team.units, remaining_enemy, team.gold, _trash = result

    if remaining_enemy:
        input("You lost.")
        team.store_team()
        exit()

    # reward

    for unit in team.units:
        if unit.health > 0:
            unit.gain_xp(amount, len([x for x in team.units if x.name == unit.base_name]))

    team.reward(reward)


def player_battle(pl_team, enemy_team, ambushed=0, chokepoint=False, give_money=True, em_team_value=0, rewards=True, scouts_fighting=False):
    pl_fighting = pl_team.units if not scouts_fighting else random.choice(pl_team.scout_groups)
    if give_money:
        enemy_multiplier = (10000 / sum(x.value for x in enemy_team)) ** 0.3
        enemy_multiplier = min(1.0, enemy_multiplier)
        pl_team.gold += round(em_team_value * (0.77-((pl_team.difficulty-2)/14) - (0.2))*enemy_multiplier)
    reward = roundval(enemy_team, 0.35-((pl_team.difficulty-2)/30))
    amount = reward_xp(pl_fighting, enemy_team, 1.4-((pl_team.difficulty-1)/8), return_number=True)
    battlesetup(pl_fighting, pl_team.gold, enemy_team, 0, chokepoint=chokepoint, team1_ambushed=ambushed, campaign_team=pl_team, sleep = pl_team.time)

    if rewards:
        for unit in pl_fighting:
            if unit.health > 0:
                unit.gain_xp(amount, len([x for x in pl_team.units if x.name == unit.base_name]))

        pl_team.reward(reward)

def roundval(team, mult):
    val = round(mult * test_team(team))

    if val < 100:
        return round(val)

    if val < 1000:
        return round(val, -1)

    if val < 10000:
        return round(val, -2)

    return round(val, -3)

def text_assemble(country: str, fight: dict):
    erase = random.randint(1, 15)
    if erase != 1:
        erase = 0

    hide = random.sample(list(fight), erase)
    tad = ""

    for creature in fight:
        if creature in hide:
            tad += f"{fight[creature]} mysterious others, "
        else:
            tad += f"{fight[creature]} {crename(creature)}, "

    tad = tad[:-2] + "."

    return f"Great job, now fight {tad}"

def ambush_logic(ambushed, ambushing):
    if ambushing > 0:
        if ambushed > 0:
            input("Your scouts have spotted the enemy seeking to ambush you and thwarted the attempt.")
        else:
            input("Your scouts have spotted the enemy and you have the advantage of ambushing them.")
        return 0, ambushing - 1
    return ambushed, ambushing

def terrainer(terrains, p_team, e_team):
    terrain = random.choices(
        list(terrains.keys()),
        weights=list(terrains.values()),
        k=1
    )[0]
    input(f"You are fighting in a {terrain} terrain.")
    terrain_applier(p_team, terrain)
    terrain_applier(e_team, terrain)

def make_region(name, fights, terrains, stage_number, team, multipliers=None):
    '''
    Generates and returns one stage.

    stage_number: The stage number to generate (starts at 1).
    team: The player's team, allowing fights to depend on previous results.
    '''

    i = stage_number - 1  # Convert to zero-based index

    # Check whether the region has been completed
    if i >= len(fights):
        return None, f"Wonderful, you have conquered {name}."

    stronghold_index = len(fights) - (1 if team.scouts_beaten < 2 else 2)
    last_fight = i == len(fights) - 1

    location_dict = {
        "Isengard": orthanc,
        "Gondor": minas_tirith,
        "Khazad-dum": kazad_dum,
        "Gondolin": gondolin,
        "Mordor": barad_dur
    }

    stronghold_dict = {
        "Isengard": "Orthanc",
        "Gondor": "Minas Tirith",
        "Khazad-dum": "Kazad-Dum",
        "Gondolin": "Gondolin",
        "Mordor": "Barad-Dur"
    }

    # Select this stage's fight
    fight = fights[i]

    # You can modify fight here based on previous battle results
    # For example:
    # if team.destroyed_isengard_supplies and stage_number == 2:
    #     fight = fight.copy()
    #     fight.pop("Siege_Engine", None)

    text = text_assemble(name, fight)

    def stage(stage_number, team):
        enemy_team = teamadd(set(), fight)
        ambushed, chokepoint = 0, False

        terrainer(terrains, team.units, enemy_team)


        # Strongholds
        if i == stronghold_index and name in location_dict:
            enemy_team, chokepoint = location_dict[name](enemy_team, False)
            ambushed = random.randint(1, 2)

            input(f"You are fighting {name} at their stronghold of {stronghold_dict[name]}")
            if team.scouts_beaten >= 2:
                input(f"They had no warning of your comming, and many of their forces are not yet gathered to {stronghold_dict[name]}")
                team.in_stronghold = True
        if last_fight and team.in_stronghold:
            team.units, chokepoint = location_dict[name](team)
            team.ambushing += 1
            input(f"You have taken the fortress of {stronghold_dict[name]} and are now using it to your advantage while you finish conquoring {name}.")

        # Money
        enemy_multiplier = (10000 / sum(x.value for x in enemy_team)) ** 0.3
        enemy_multiplier = min(1.0, enemy_multiplier)
        team.gold += round(roundval(teamadd(set(), fight),
                (0.8 - ((team.difficulty - 2) / 14) - (i * 0.1))
                * enemy_multiplier))

        # Ambushing
        ambushed, team.ambushing = ambush_logic(ambushed, team.ambushing)

        # Returning
        return run_stage(
            lambda tm: battlesetup(
                tm,
                team.gold,
                enemy_team,
                0,
                chokepoint=chokepoint,
                team1_ambushed=ambushed,
                team2_ambushed=team.ambushing,
                campaign_team=team,
                sleep=team.time,
                pause=True
            ),
            fight,
            team
        )

    return stage, text



with open(DATA_DIR / "gamestages.json") as f:
    gamestages = json.load(f)

# tier 3 regions


def Mordor(stage_number, team):
    return make_region(
        "Mordor",
        gamestages["Mordor"]["stages"],
        gamestages["Mordor"]["terrains"],
        stage_number,
        team)


def Gondolin(stage_number, team):
    return make_region(
        "Gondolin",
        gamestages["Gondolin"]["stages"],
        gamestages["Gondolin"]["terrains"],
        stage_number,
        team)


def Numenor(stage_number, team):
    return make_region(
        "Numenor",
        gamestages["Numenor"]["stages"],
        gamestages["Numenor"]["terrains"],
        stage_number,
        team)


def Khazad_dum(stage_number, team):
    return make_region(
        "Khazad-dum",
        gamestages["Khazad-dum"]["stages"],
        gamestages["Khazad-dum"]["terrains"],
        stage_number,
        team)


# tier 2 regions


def Gondor(stage_number, team):
    return make_region(
        "Gondor",
        gamestages["Gondor"]["stages"],
        gamestages["Gondor"]["terrains"],
        stage_number,
        team)


def Rohan(stage_number, team):
    return make_region(
        "Rohan",
        gamestages["Rohan"]["stages"],
        gamestages["Rohan"]["terrains"],
        stage_number,
        team)


def Isengard(stage_number, team):
    return make_region(
        "Isengard",
        gamestages["Isengard"]["stages"],
        gamestages["Isengard"]["terrains"],
        stage_number,
        team)


# tier 1 regions


def Mirkwood(stage_number, team):
    rs.cre_dict["GoblinFanatic"]["value"] = 20
    return make_region(
        "Mirkwood",
        gamestages["Mirkwood"]["stages"],
        gamestages["Mirkwood"]["terrains"],
        stage_number,
        team)


def Harad(stage_number, team):
    return make_region(
        "Harad",
        gamestages["Harad"]["stages"],
        gamestages["Harad"]["terrains"],
        stage_number,
        team)


def Goblin_Town(stage_number, team):
    return make_region(
        "Goblin town",
        gamestages["Goblin town"]["stages"],
        gamestages["Goblin town"]["terrains"],
        stage_number,
        team)


# Battles
def Dagarlad(side, team=None):
    input(
    "You will fight in the Battle of Dagorlad, where Elendil and Gil-galad defeated Sauron's forces, and Isildur took the One Ring."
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
    "TrollKing": 20,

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
            team1_formation_bonus=True
        )
        if t2:
            input("You have failed and have been defeated by Sauron's forces.")
        if team:
            input(
    "You have succeeded. Although Isildur claimed the One Ring, history tells us that good ultimately prevailed."
)
    else:
        input(
    "You will fight against the great alliance of Elves and Men, led by Gil-galad and Elendil."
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
            team1_formation_bonus=True
        )
        if t2:
            input("You have failed. The Free Peoples have prevailed!")
        if team:
            input("You have defeated the Free Peoples. Sauron now rules Middle-earth in bloody triumph.")


def Helms_Deep(side, team=None):
    input(
    "You will fight in the Battle of Helm's Deep, which determined the fate of Saruman and the kingdom of Rohan."
)
    if side == 0:
        input(
    "You will build an army for the Rohirrim. You may also recruit Elves (as in the films), Mountain Dwarves (representing Gimli), and Númenóreans (representing Aragorn)."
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
    "TrollKing": 4,
    "Saruman": 1
}
        )
        team, t2 = battlesetup(
            team,
            roundval(t2, 1.0),
            t2,
            0,
            allowed=ns.GOOD,
            team1_formation_bonus=True,
            team1_fortress=lambda team: helms_deep(team, False)
        )
        if t2:
            input(
    "You have failed. The Rohirrim were crushed, and without their charge at the Battle of the Pelennor Fields, Gondor fell despite Aragorn's leadership."
)
        if team:
            input(
    "You have succeeded. Saruman has been defeated, and Rohan can now gather its forces and ride to Gondor's aid."
)
    else:
        input(
    "You will fight against the Rohirrim. You will command the Uruk-hai alongside Trolls, Goblins, and Haradrim standing in for the Dunlendings."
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
            team1_formation_bonus=True,
            team2_fortress=lambda team: helms_deep(team, False)
        )
        if t2:
            input("You have failed. Rohan will now ride to Gondor's aid.")
        if team:
            input(
    "You have succeeded. Rohan has been prevented from playing its crucial role in the War of the Ring."
)


def Pelenor_Fields(side, team=None):
    input(
    "You will fight in the Battle of the Pelennor Fields, which determined the fate of Gondor and Rohan."
)
    if side == 0:
        input(
    "You will build an army for Gondor, with access to Gondorians, Dúnedain, Rohirrim, Ents, Mountain Dwarves, and Númenóreans (representing Aragorn)."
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
    "HaradrimStandardBearer": 60,
    "HaradrimMumakil": 18,

    "EasterlingKataphrakt": 1800,

    "CorsairReaver": 3500,

    "MountainTroll": 250,
    "CaveTroll": 150,
    "OlogHai": 80,
    "TrollKing": 12,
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
            team1_formation_bonus=True,
            team1_fortress = lambda t: minas_tirith(t, False)
        )
        if t2:
            input(
    "You have failed. Gondor and Rohan have fallen. Sauron is victorious and now rules Middle-earth."
)
        if team:
            input(
    "You have succeeded. Sauron's forces have been defeated, just as in the books."
)
    else:
        input(
    "You will fight against Gondor, Rohan, the Dúnedain, and the Fellowship of the Ring."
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
            team1_formation_bonus=True,
            team2_fortress= lambda team: minas_tirith(team, False)
        )
        if t2:
            input("You have failed. Gondor has prevailed, and Sauron has been defeated.")
        if team:
            input(
    "You have succeeded. Gondor and Rohan have fallen, leaving Middle-earth almost entirely under your control."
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
                "TrollKing": round(x / 2),
                "Grond": round(x / 21.5),
                "MordorOrcDrummer": round(35 * x),
                "MorgulStalker": round(15 * x),
                "MorgulKingSlayer": round(10 * x),
                "BlackNumenoreanCaptain": round(x),
                "BlackNumenoreanSword": round(100 * x),
                "BlackNumenoreanBow": round(x * 8),
                "Witch-King": round(x / 2),
                "HaradrimMumakil": round(x*2),
                "HillTroll": round(x * 10),
                "UrukHaiCaptain": round(20 * x),
                "UrukHaiSpear": round(250 * x),
                "UrukHaiCrossbow": round(75 * x),
                "UrukHaiSword": round(200 * x),
                "UrukHaiWarg": round(100 * x),
                "Balrog": round(x / 6)
            },
        )
        for _y in range(round(x/4)):
            for z in t2:
                ls.level_up(z, 2, False)
        val = round(test_team(t2) / 10000, -1)
        team.units, t2 = battlesetup(team.units, 10, t2, 0, xp=0.5, narration=True, team1_army_bonus=True)
        if t2:
            input(f"you reached stage {x + 1} with a score of {score}.")
            break
        else:
            score += val
    input(f"You have completed the final battle with a score of {score}.")
