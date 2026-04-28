import gamestages as gs

def campain():
    import crea_asbly as ca

    def spend_gold(player_team, gold, allowed=[]):
        from jsonclasses import cre_dict

        print("\n=== SHOP ===")
        print(f"You have {gold} gold.")

        new_units = ca.team_ui(gold, allowed)

        spent = 0
        for unit in new_units:
            for key in cre_dict:
                if cre_dict[key]["name"] == unit.name:
                    spent += cre_dict[key].get("value", 100)
                    break

        spent = min(spent, gold)
        gold -= spent

        print(f"Spent {spent} gold. Remaining: {gold}")

        player_team |= new_units
        return player_team, gold

    def reward_player(player_team, gold, reward):
        print(f"\nYou earned {reward} gold!")
        gold += reward

        print(f"Total gold: {gold}")

        spend = input("Spend gold now? (y/n): ")
        if spend.lower() == "y":
            player_team, gold = spend_gold(player_team, gold)

        return player_team, gold

    player_team = set()
    gold = 500

    print("\nBuild your starting army:")
    player_team |= ca.team_ui(gold, ca.teir2)
    gold = 0

    for region_id, region_name in region_order:
        print(f"\n=== Entering {region_name} ===")

        region_data = regiondict[region_id]()  # list of (stage_func, text)

        for stage_func, text in region_data:
            input(text)

            # final "you won region" message
            if stage_func is None:
                break

            # THIS is the only line that matters
            player_team, gold = stage_func(player_team, gold, reward_player)

    print("\n=== CAMPAIGN COMPLETE ===")

region_order = [ (1, "Misty Mountains"), (2, "Harad"), (3, "Mirkwood"), (4, "Isengaurd"), (5, "Rohan"), (6, "Gondor"), (7, "Khazad-dum"), (8, "Numenor"), (9, "Gondolin"), (10, "Mordor"),]
regiondict = {1:gs.Goblin_Town, 2:gs.Harad, 3:gs.Mirkwood, 4:gs.Isengaurd, 5:gs.Rohan, 6:gs.Gondor, 7:gs.Khazad_dum, 8:gs.Numenor, 9:gs.Gondolin, 10:gs.Mordor}
battledict = {1:gs.Dagarlad, 2:gs.Dagarlad, 3:gs.Helms_Deep, 4:gs.Helms_Deep, 5:gs.Pelenor_Fields, 6:gs.Pelenor_Fields}
# ordor easyest to hardest: Misty Mountains, Harad, Mirkwood, Isengaurd, Rohan, Gondor, Khazad-dum, Numenor, Gondolin, Mordor

play_type = int(input("would you like to 1: play a single round, or 2: a campain? respond with a number "))
if play_type == 1:
    re = int(input("Would you like to play a 1: country, or 2: in a battle "))
    if re == 1:
        region = int(input("Would you like to play 1: Goblin Town, 2: Harad, 3: Mirkwood, 4: Isengaurd, 5: Rohan, 6: Gondor, 7: Khazad-dum, 8: Numenor, 9: Gondolin or 10: Mordor? "))
        regiondict[region]()
    if re == 2:
        battle = int(input("What battle and side would you like to fight in, even numbers are good side, odd is bad. Dagarlad: 1, 2. Helm's Deep: 3, 4. Pelenor Fields: 5, 6. "))
        battledict[battle](battle%2, set())
if play_type == 2:
    campain()