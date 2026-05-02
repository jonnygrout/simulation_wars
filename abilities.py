import random

ABILITY_SYNERGIES = {
    ("crit", "execute"): {
        "crit_multiplier_bonus": 0.25,   # crit hits harder
        "execute_threshold_bonus": 0.1    # execute triggers earlier
    },

    ("cleave", "splash"): {
        "cleave_targets_bonus": 2
    },

    ("lifesteal", "crit"): {
        "lifesteal_multiplier_bonus": 0.15
    },

    ("stun", "fear"): {
        "control_chance_bonus": 0.1
    },

    ("armor_break", "cripple"): {
        "debuff_stack": 1
    },

    ("double_strike", "crit"): {
        "extra_attack_chance_bonus": 0.1
    }
}

def get_synergy_bonus(unit):
    bonuses = {
        "crit_multiplier_bonus": 0,
        "execute_threshold_bonus": 0,
        "cleave_targets_bonus": 0,
        "lifesteal_multiplier_bonus": 0,
        "control_chance_bonus": 0,
        "debuff_stack": 0,
        "extra_attack_chance_bonus": 0,
    }

    abilities = unit.abilities

    for (a, b), effect in ABILITY_SYNERGIES.items():
        if a in abilities and b in abilities:
            for k, v in effect.items():
                bonuses[k] += v

    return bonuses

def apply_on_hit(attacker, target, damage, enemy_team, dead, is_cleave=False):
    bonuses = get_synergy_bonus(attacker)

    if "lifesteal" in attacker.abilities:
        if random.random() < 0.7:
            mul = 0.20 + bonuses["lifesteal_multiplier_bonus"]

            if attacker.inherits == "Ringwraith":
                mul = 0.25 + bonuses["lifesteal_multiplier_bonus"]

            heal = int(min(damage, target.health) * mul)
            attacker.health = min(attacker.max_health, attacker.health + heal)
            damage -= heal/2

    # ⚔️ CLEAVE (hits another enemy)
    if "cleave" in attacker.abilities and not is_cleave:
        dead = cleave_attack(attacker, enemy_team, dead)
        damage = 0

    control_bonus = bonuses["control_chance_bonus"]

    if "stun" in attacker.abilities:
        if random.random() < 0.2 + control_bonus:
            target.stunned = True

    if "fear" in target.abilities:
        if random.random() < 0.25 + control_bonus:
            attacker.stunned = True
            damage = round(damage*0.8)

    #Crit
    if "crit" in attacker.abilities:
        crit_chance = 0.25

        # synergy boost
        crit_damage = 1.75 + bonuses["crit_multiplier_bonus"]

        if random.random() < crit_chance:
            damage = int(damage * crit_damage)

    if "execute" in attacker.abilities:
        threshold = 0.3 + bonuses["execute_threshold_bonus"]

        if target.health / target.max_health < threshold:
            damage = int(damage * 1.4)

    if "armor_break" in attacker.abilities:
        target.armor = max(0, target.armor - (1 + bonuses["debuff_stack"]))

    if "slow" in attacker.abilities:
        target.accuracy = max(0, target.accuracy - 1)

    if "cripple" in attacker.abilities:
        target.power = max(1, target.power - (1 + bonuses["debuff_stack"]))

    if "splash" in attacker.abilities:
        hit_count = 0
        for enemy in enemy_team:
            if hit_count == 5:
                break
            if enemy != target and enemy not in dead and enemy.health >= 0:
                enemy.health -= round(damage * 0.1)
                if enemy.health <= 0:
                    attacker.kills += 1
                    dead.add(enemy)
                hit_count += 1

    if "double_strike" in attacker.abilities:
        if random.random() < 0.2:
            attacker.attack_counter += 1

    if "berserk" in target.abilities:
        if random.random() < 0.6:
            target.attack_counter += 1

    if "block" in target.abilities:
        if random.random() < 0.30:
            damage = int(damage * 0.5)

    if "thorns" in target.abilities:
        attacker.health -= int(damage * 0.3)

    return damage, dead


def apply_on_turn_start(unit):

    if "regenerate" in unit.abilities:
        unit.health = min(unit.max_health, unit.health + 2)

    if hasattr(unit, "stunned") and unit.stunned:
        unit.stunned = False
        return True   # skip turn
    return False

def cleave_attack(attacker, targets, dead):
    hit_count_limit = 4 + get_synergy_bonus(attacker)["cleave_targets_bonus"]
    remaining_damage = attacker.power
    hit_count = 0
    for target in targets:
        if target in dead or target.health <= 0:
            continue
        if remaining_damage <= 0:
            break
        if hit_count == hit_count_limit:
            break
        hit_chance = random.randint(1, 20) + attacker.accuracy
        if hit_chance >= target.armor:
            dealt = min(target.health, remaining_damage)
            dealt, dead = apply_on_hit(attacker, target, dealt, targets, dead, is_cleave=True)

            target.health -= dealt
            remaining_damage -= dealt

            if target.health <= 0:
                attacker.kills += 1
                dead.add(target)
            hit_count += 1
        else:
            remaining_damage -= round(remaining_damage/5)
    return dead