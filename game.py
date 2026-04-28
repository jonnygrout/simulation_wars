import gamestages as gs

def calculate_gold(enemy_team, rounds, player_team):
    import TestValue as tv

    base = tv.test_team(enemy_team)

    # reward faster wins
    speed_bonus = max(0.5, min(1.5, 30 / (rounds + 1)))

    # reward surviving strength
    if player_team:
        remaining = sum(x.health for x in player_team)
        max_hp = remaining + sum(abs(x.health) for x in player_team if x.health < 0)
        survival_bonus = 1 + (remaining / max_hp if max_hp else 0)
    else:
        survival_bonus = 1

    gold = int(base * 0.25 * speed_bonus * survival_bonus)

    return max(gold, 100)  # minimum reward

def campain():
    print("=== CAMPAIGN MODE ===")

    import crea_asbly as ca

    player_team = set()
    gold = 500  # starting gold

    region_order = [
        (1, "Misty Mountains"),
        (2, "Harad"),
        (3, "Mirkwood"),
        (4, "Isengaurd"),
        (5, "Rohan"),
        (6, "Gondor"),
        (7, "Khazad-dum"),
        (8, "Numenor"),
        (9, "Gondolin"),
        (10, "Mordor"),
    ]

    # initial army
    print("\nBuild your starting army:")
    def spend_gold(player_team, gold):
        import crea_asbly as ca

        print(f"\nYou have {gold} gold to spend.")

        new_units = ca.team_ui(gold, [])
        
        # IMPORTANT: add to army instead of replacing
        player_team |= new_units

        return player_team

    for region_id, region_name in region_order:
        print(f"\n=== Entering {region_name} ===")

        region_func = regiondict[region_id]

        result = region_func(player_team)

        # detect loss (if you later change regions to return None on loss)
        if not result:
            retry = input("You lost. Retry campaign? (y/n): ")
            if retry.lower() == "y":
                return campain()
            else:
                print("Campaign ended.")
                return

        player_team = result

        # reward gold
        # (you may need to tweak region functions to return rounds + enemy team later)
        reward = 500  # TEMP fallback until you wire full data
        print(f"You earned {reward} gold!")

        gold += reward

        print(f"Total gold: {gold}")

        # spend gold
        spend = input("Spend gold now? (y/n): ")
        if spend.lower() == "y":
            player_team = spend_gold(player_team, gold)
            gold = 0  # spent all

    print("\n=== CAMPAIGN COMPLETE ===")

regiondict = {1:gs.Goblin_Town, 2:gs.Harad, 3:gs.Mirkwood, 4:gs.Isengaurd, 5:gs.Rohan, 6:gs.Gondor, 7:gs.Khazad_dum, 8:gs.Numenor, 9:gs.Gondolin, 10:gs.Mordor}
battledict = {1:gs.Dagarlad, 2:gs.Dagarlad, 3:gs.Helms_Deep, 4:gs.Helms_Deep, 5:gs.Pelenor_Fields, 6:gs.Pelenor_Fields}
# ordor easyest to hardest: Misty Mountains, Harad, Mirkwood, Isengaurd, Rohan, Gondor, Khazad-dum, Numenor, Gondolin, Mordor

play_type = int(input("would you like to 1: play a single round, or 2: a campain? respond with a number "))
if play_type == 1:
    re = int(input("Would you like to play a 1: country, or 2: in a battle "))
    if re == 1:
        region = int(input("Would you like to play 1: Misty Mountains, 2: Harad, 3: Mirkwood, 4: Isengaurd, 5: Rohan, 6: Gondor, 7: Khazad-dum, 8: Numenor, 9: Gondolin or 10: Mordor? "))
        regiondict[region]()
    if re == 2:
        battle = int(input("What battle and side would you like to fight in, even numbers are good side, odd is bad. Dagarlad: 1, 2. Helm's Deep: 3, 4. Pelenor Fields: 5, 6. "))
        battledict[battle](battle%2, set())
if play_type == 2:
    campain()