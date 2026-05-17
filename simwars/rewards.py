import simwars.model.crea_asbly as ca

def reward_xp(player_team, enemy_team):
    base_xp = int(round(float(ca.test_team(enemy_team))**0.45))
    base_xp = max(base_xp, 5)

    print(f"Each unit gains {base_xp} XP")

    for unit in player_team:
        if unit.health > 0:
            xp_gain = base_xp

            if getattr(unit, "is_hero", False):
                xp_gain = int(xp_gain * 1.5)

            unit.gain_xp(xp_gain, len([x for x in player_team if x.display_name == unit.display_name]))