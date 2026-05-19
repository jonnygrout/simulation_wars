import simwars.model.crea_asbly as ca

def reward_xp(player_team, enemy_team):
    base_xp = int(ca.test_team(enemy_team) * 0.3)
    base_xp = max(base_xp, 5)

    for unit in player_team:
        if unit.health > 0:
            xp_gain = base_xp

            # HERO BONUS
            if unit.is_hero:
                xp_gain = int(xp_gain * 1.5)

            unit.gain_xp(xp_gain, len([x for x in player_team if x.display_name == unit.display_name]))

nation = "None"