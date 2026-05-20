import simwars.model.crea_asbly as ca

def reward_xp(player_team, enemy_team):
    base_xp = int(ca.test_team(enemy_team) * 0.25)
    base_xp = max(base_xp, 5)

    for unit in player_team:
        if unit.health > 0:
            xp_gain = base_xp

            # HERO BONUS
            if unit.is_hero:
                xp_gain = int(xp_gain * 1.5)

            unit.gain_xp(xp_gain, len([x for x in player_team if x.display_name == unit.display_name]))

def grant_battle_xp(team, enemy_team):
    """
    Gives XP after a battle based on kills and enemy strength
    """

    for unit in team:
        # base XP from kills
        xp_gain = unit.kills * 20

        # bonus for surviving
        if unit.health > 0:
            xp_gain += 10

        # scale slightly by enemy value
        xp_gain += int(sum(e.value for e in enemy_team) / max(1, len(team)) * 0.05)

        unit.gain_xp(xp_gain, len([x for x in team if x.display_name == unit.display_name]))