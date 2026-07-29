import simwars.campaign.gamestages as gs
import simwars.model.nations as ns
from simwars.model.real_creatures import tier2
import simwars.model.crea_asbly as ca
from simwars.model.team_functions import flanking, testudo, wedge, square
from simwars.campaign.player_team import PlayerTeam
from simwars.sounds.sound_manager import region_backgrounds


def campaign():
    team = PlayerTeam("campaign")

    for region_id, region_name in region_order:
        print(f"\n=== Entering {region_name} ===")
        try:
            if region_name.replace(" ", "_").lower() in region_backgrounds:
                region_backgrounds[region_name.replace(" ", "_").lower()]()
            team.start_region(region_name, gs.gamestages[region_name]["forbidden"])

            if region_name == "Mirkwood" and all(("goblin" in x.base_name.lower() or x.is_hero) for x in team.units):
                ns.goblin_buffs()

            region_data = regiondict[region_id]()  # list of (stage_func, text)
            # running each stage in the region
            for stage_func, text in region_data:
                team.start_stage(region_id)
                # print what creatures you are fighting
                input(text)

                # final "you won region" message
                if stage_func is None:
                    break

                # THIS is the only line that matters
                stage_func(team)
                team.end_stage()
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

region_items = {
    "Goblin town": [
        "Glamdring",
        "The One Ring",
    ],

    "Harad": [
        "Black Serpent Standard"
    ],

    "Mirkwood": [
        "Nenya",
        "The One Ring",
    ],

    "Isengard": [
        "Horn of the Mark",  # captured from Rohan
        "The Morgul Blade",   # servants of Sauron frequently allied with Saruman
    ],

    "Rohan": [
        "Horn of the Mark",
        "The Dragon-helm of Dor-lomin",
    ],

    "Gondor": [
        "Anduril",
        "The Banner of Elendil",
        "White Tree Sapling",
        "The Morgul Blade",
    ],

    "Khazad-dum": [
        "The Axe of Durin",
        "Glamdring",
    ],

    "Numenor": [
        "Anduril",
        "The Banner of Elendil",
        "White Tree Sapling",
        "Nenya",
    ],

    "Gondolin": [
        "Glamdring",
        "The Dragon-helm of Dor-lomin",
        "Nenya",
    ],

    "Mordor": [
        "The One Ring",
        "The Morgul Blade",
    ],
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
        if region_name in region_backgrounds:
            region_backgrounds[region_name]()
        team.start_region(gs.gamestages[next(x[1] for x in region_order if x[0] == region)]["forbidden"])
        region_data = regiondict[region]()
        # starting money is not balenced
        team.units, gold = ca.team_ui(80000 * region, tier2, team.units, team.nation)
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
