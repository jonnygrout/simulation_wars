import json
import simwars.campaign.gamestages as gs
import simwars.model.nations as ns
from simwars.model.real_creatures import tier2
import simwars.model.crea_asbly as ca
from simwars.model.team_functions import flanking, testudo, wedge, square
from simwars.campaign.player_team import PlayerTeam
from simwars.paths import DATA_DIR, SOUND_DIR
from simwars.sounds.sound_manager import background, play_file
from simwars.campaign.items import region_items
import simwars.abilities.unit_abilities as ua
import random

with open(DATA_DIR / "factions/generic_faction_perc.json") as cre_file:
    perc_dict = json.load(cre_file)

with open(DATA_DIR / "end_region_data.json") as rou_data:
    region_end_data = json.load(rou_data)

def save_data(region_id, team):
    if region_id != 1:
        region_end_data[region_order[region_id-2][1]].append(sum([x.level_value for x in team.units]))
        with open(DATA_DIR / "end_region_data.json", "w", encoding="utf-8") as file:
            json.dump(region_end_data, file, indent=4)

def region_special_effects(region_name, team):
    if region_name == "Mirkwood" and all(("goblin" in x.base_name.lower() or x.is_hero) for x in team.units):
        ns.goblin_buffs()
    if region_name == "Mordor":
        play_file(SOUND_DIR / "Mordor.wav")

def encounter_scouts(region_name, region_id, stage, team):
    if random.random() < 0.6:
        pl_scouts = False
    elif random.random() < team.scouting_score*0.75:
        pl_scouts = True
    else:
        return
    place = region_name
    ambushed = 0
    if random.random() < 0.5:
        index = region_id - 1
        index += random.randint(-2, 2)
        index = max(min(index, len(scouting_order)-1), 0)
        place = scouting_order[index]
    if random.random() < 0.15:
        ambushed = random.randint(1, 3)
        print(f"You are being ambushed by a scouting party from {place}!")
    else:
        if not pl_scouts:
            fight = input(f"You are being attacked by a large scouting party from {place}!\nDo you want to fight them? (y/n) ")
        else:
            fight = input(f"One of your scouting parties encountered a large scouting party from {place}!\nDo you want to fight them? (y/n) ")
        if fight.lower() in ["n", ""]:
            print("You chose to avoid the fight.")
            return None
    team.scouts_beaten += 1
    if place != region_name and team.audio_level > 0:
        background(place)
    value = region_costs[place][0]*0.4 if stage < 3 else region_costs[place][1]*0.4
    evil_team = ca.build_perc_team(value, perc_dict[place], region_units[place], True)
    gs.player_battle(team, evil_team, ambushed=ambushed, em_team_value=value, scouts_fighting=pl_scouts)
    if stage < 3:
        team.random_event()
    elif stage == 3:
        team.random_event(better_ones=True)
    else:
        team.random_event(2, True)
    if place != region_name and team.audio_level > 0:
        background(region_name)

def campaign():
    team = PlayerTeam("campaign")

    for region_id, region_name in region_order:
        print(f"\n=== Entering {region_name} ===")
        try:
            if team.audio_level > 0:
                background(region_name)
            team.start_region(region_name, gs.gamestages[region_name]["forbidden"])
            #record how much value each region on-average starts at.
            save_data(region_id, team)
            region_special_effects(region_name, team)

            stage_number = 1

            while True:

                stage_func, text = regiondict[region_id](stage_number, team)

                # Check if the region is finished
                if stage_func is None:
                    input(text)
                    break

                team.start_stage(region_id)
                input(text)

                # Run the battle
                battle_result = stage_func(stage_number, team)

                encounter_scouts(region_name, region_id, stage_number, team)

                team.end_stage()

                stage_number += 1

            team.end_region(region_id, region_items[region_name], gs.gamestages[region_name]["forbidden"])

        except Exception as e:
            print("An error occurred during the campaign. Ending campaign.")
            team.store_team()
            raise e
        team.store_team()

    print("\n=== CAMPAIGN COMPLETE ===")
    test = input("Would you like to test your army against pregressively harder battles? (y/n): ")
    if test.lower() == "y":
        try:
            gs.final_battle(team)
            team.store_team()
        except Exception as e:
            print("An error occurred during the campaign. Ending campaign.")
            team.store_team()
            raise e


region_order = [
    (1, "Goblin town"),
    (2, "Harad"),
    (3, "Mirkwood"),
    (4, "Isengard"),
    (5, "Rohan"),
    (6, "Gondor"),
    (7, "Khazad-dum"),
    (8, "Numenor"),
    (9, "Gondolin"),
    (10, "Mordor"),
]

scouting_order = [
    "Goblin town",
    "Harad",
    "the Wild-lands",
    "Mirkwood",
    "Isengard",
    "Rohan",
    "the Wild North"
    "Gondor",
    "Khazad-dum",
    "the Dark-lands",
    "Numenor",
    "Gondolin",
    "Mordor"
]

# needs to be updated with scouting regions.
region_costs = {"Khazad-dum": (71700, 1183000),
"Numenor": (295000, 3314000),
"Gondor": (134900, 1835000),
"Rohan": (68870, 614000),
"Isengard": (45170, 394000),
"Mordor": (132330, 2036000),
"Gondolin": (214670, 2679000),
"Mirkwood": (97670, 97670),
"Harad": (25530, 145000),
"Goblin town": (3600, 3600),
"the Wild-lands": (40000, 80000),
"the Wild North": (50000, 250000),
"the Dark-lands": (100000, 1200000)}

region_units = {
    "Goblin town": "GoblinSword",
    "Harad": "HaradrimSword",
    "the Wild-lands": "Druadan",
    "the Dark-lands": "WolfoftheNorth",
    "the Wild North": "DunedainSword",
    "Mirkwood": "WoodElfBow",
    "Isengard": "UrukHaiSword",
    "Rohan": "Rohirrim",
    "Gondor": "GondorianSpear",
    "Khazad-dum": "MountainDwarfAxe",
    "Numenor": "NumenoreanSword",
    "Gondolin": "HighElfSword",
    "Mordor": "MordorOrcSword"
}

regiondict = {
    1: gs.Goblin_Town,
    2: gs.Harad,
    3: gs.Mirkwood,
    4: gs.Isengard,
    5: gs.Rohan,
    6: gs.Gondor,
    7: gs.Khazad_dum,
    8: gs.Numenor,
    9: gs.Gondolin,
    10: gs.Mordor,
}
battledict = {
    1: gs.Dagarlad,
    2: gs.Dagarlad,
    3: gs.Helms_Deep,
    4: gs.Helms_Deep,
    5: gs.Pelenor_Fields,
    6: gs.Pelenor_Fields,
}
formation_dict = {
    "flanking": flanking,
    "testudo": testudo,
    "wedge": wedge,
    "square": square
}

# ordor easyest to hardest: Misty Mountains, Harad, Mirkwood, Isengard, Rohan, Gondor, Khazad-dum, Numenor, Gondolin, Mordor

play_type = input("What would you like to play? 1: single round, 2: campaign ")
play_type = 2 if not play_type else int(play_type)
if play_type == 1:
    re = int(input("What would you like to fight? 1: country, 2: battle "))
    if re == 1:
        region = int(
            input(
                "Would you like to play? 1: Goblin Town, 2: Harad, 3: Mirkwood, 4: Isengard, 5: Rohan, 6: Gondor, 7: Khazad-dum, 8: Numenor, 9: Gondolin, 10: Mordor "
            )
        )
        team = PlayerTeam("campaign", set_army=False, give_ring=False)
        region_name = next(name for number, name in region_order if number == region)
        background(region_name)
        team.start_region(region_name, gs.gamestages[next(x[1] for x in region_order if x[0] == region)]["forbidden"])
        region_data = regiondict[region]()
        # starting money is not balenced
        if region_end_data[region-1]:
            gold = len(region_end_data[region-1])/sum(region_end_data[region-1])
        else:
            gold = 8500 * region
        team.units, gold = ca.team_ui(gold, tier2, team.units, team.nation)
        for stage_func, text in region_data:
            if stage_func is None:
                break
            team.start_stage(region)
            input(text)
            stage_func(team)
            team.end_stage()
    if re == 2:
        battle = int(
            input(
                "What battle and side would you like to fight in, even numbers are good side, odd is bad. Dagarlad: 1, 2. Helm's Deep: 3, 4. Pelenor Fields: 5, 6. "
            )
        )
        battledict[battle](battle % 2, set())
if play_type == 2:
    campaign()
