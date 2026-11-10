import simwars.model.crea_asbly as ca


def reward_xp(player_team, enemy_team, mul, return_number=False):
    base_xp = round(float(ca.test_team(enemy_team)) ** 0.32)
    base_xp *= mul
    base_xp = max(base_xp, 5)

    for unit in player_team:
        if unit.health > 0:
            if return_number:
                return base_xp
            xp_gain = base_xp

            unit.gain_xp(xp_gain, len([x for x in player_team if x.name == unit.base_name]))


def grant_battle_xp(team, enemy_team, multiplier):
    """
    Gives XP after a battle based on kills and enemy strength
    """

    for unit in team:
        # base XP from kills
        xp_gain = (unit.kills - unit.total_kills) * 4

        # bonus for surviving
        if unit.health > 0:
            xp_gain += 10
            if unit.kills != unit.total_kills:
                health_ratio = max(0.1, unit.max_health / unit.health)
                xp_gain += health_ratio * 35

        if unit.in_block:
            xp_gain += 10

        # scale slightly by enemy value
        xp_gain += int(sum(e.value for e in enemy_team) / max(1, len(team)) * 0.065 * multiplier)

        unit.gain_xp(xp_gain, len([x for x in team if x.name == unit.base_name]))
