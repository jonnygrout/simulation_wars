import random

ABILITY_SYNERGIES = {

    # -----------------------------
    # BURST DAMAGE
    # -----------------------------

    ("crit", "execute"): {
        "crit_multiplier_bonus": 0.25,
        "execute_threshold_bonus": 0.1
    },

    ("double_strike", "crit"): {
        "extra_attack_chance_bonus": 0.15
    },

    ("headhunter", "assasinate"): {
        "priority_damage_bonus": 0.35
    },

    ("hunter", "execute"): {
        "execute_threshold_bonus": 0.15
    },

    ("pierce", "crit"): {
        "armor_ignore_bonus": 3
    },

    # -----------------------------
    # CROWD CONTROL
    # -----------------------------

    ("stun", "fear"): {
        "control_chance_bonus": 0.1
    },

    ("terror", "dread"): {
        "mass_control_bonus": 0.2
    },

    ("slow", "cripple"): {
        "debuff_stack": 1
    },

    ("warcry", "focus"): {
        "stun_immunity_aura": True
    },

    # -----------------------------
    # TANK / FRONTLINE
    # -----------------------------

    ("block", "shieldwall"): {
        "block_bonus": 0.15
    },

    ("unyielding", "regenerate"): {
        "survival_heal_bonus": 3
    },

    ("thorns", "revenge"): {
        "revenge_power_bonus": 2
    },

    ("shieldwall", "warcry"): {
        "frontline_buff_bonus": 1
    },

    # -----------------------------
    # CLEAVE / AOE
    # -----------------------------

    ("cleave", "splash"): {
        "cleave_targets_bonus": 2
    },

    ("cleave", "berserk"): {
        "berserk_attack_bonus": 1
    },

    ("explode", "splash"): {
        "explosion_radius_bonus": 3
    },

    ("formation_break", "fear"): {
        "formation_panic_bonus": 2
    },

    # -----------------------------
    # SUSTAIN / SNOWBALL
    # -----------------------------

    ("lifesteal", "crit"): {
        "lifesteal_multiplier_bonus": 0.15
    },

    ("lifesteal", "berserk"): {
        "berserk_heal_bonus": 2
    },

    ("soul_harvest", "regenerate"): {
        "kill_heal_bonus": 3
    },

    ("revenge", "berserk"): {
        "rage_scaling_bonus": 1
    },

    # -----------------------------
    # ELITE / DUELIST
    # -----------------------------

    ("duelist", "headhunter"): {
        "elite_damage_bonus": 0.4
    },

    ("duelist", "focus"): {
        "duelist_accuracy_bonus": 3
    },

    ("hunter", "headhunter"): {
        "wounded_target_bonus": 0.25
    },

    # -----------------------------
    # DISRUPTION
    # -----------------------------

    ("formation_break", "chain_attack"): {
        "chain_target_bonus": 2
    },

    ("chain_attack", "double_strike"): {
        "combo_attack_bonus": 1
    },

    ("armor_break", "pierce"): {
        "armor_shred_bonus": 2
    },
}

def get_synergy_bonus(unit):
    bonuses = {
        "crit_multiplier_bonus": 0,
        "execute_threshold_bonus": 0,
        "cleave_targets_bonus": 0,
        "lifesteal_multiplier_bonus": 0,
        "control_chance_bonus": 0,
        "debuff_stack_bonus": 0,
        "extra_attack_chance_bonus": 0,

        "priority_damage_bonus": 0,
        "armor_ignore_bonus": 0,
        "mass_control_bonus": 0,
        "block_bonus": 0,
        "survival_heal_bonus": 0,
        "revenge_power_bonus": 0,
        "frontline_buff_bonus": 0,
        "berserk_attack_bonus": 0,
        "explosion_radius_bonus": 0,
        "formation_panic_bonus": 0,
        "berserk_heal_bonus": 0,
        "kill_heal_bonus": 0,
        "rage_scaling_bonus": 0,
        "elite_damage_bonus": 0,
        "duelist_accuracy_bonus": 0,
        "wounded_target_bonus": 0,
        "chain_target_bonus": 0,
        "combo_attack_bonus": 0,
        "armor_shred_bonus": 0,
    }

    abilities = unit.abilities

    for (a, b), effect in ABILITY_SYNERGIES.items():
        if a in abilities and b in abilities:
            for k, v in effect.items():
                bonuses[k] += v
    return bonuses

def apply_on_attack(attacker, defender, hit_chance, atk_dead, tar_dead, enemy_team, friendly_team, is_cleave=False):
    abonuses = get_synergy_bonus(attacker)
    dbonuses = get_synergy_bonus(defender)
    if "pierce" in attacker.abilities:
        hit_chance += defender.armor/4 + abonuses["armor_ignore_bonus"]
    if "hunter" in attacker.abilities:
        if defender.health < defender.max_health:
            attacker.accuracy += 2
    if "assasinate" in attacker.abilities and is_cleave == False:
        if random.random() < 0.6:
            defender = max(enemy_team, key=lambda u: u.value)
    if "duelist" in attacker.abilities:
        if len(enemy_team) < 5:
            hit_chance += abonuses["duelist_accuracy_bonus"]

    return hit_chance, defender, atk_dead, tar_dead

def apply_on_kill(attacker, target, atk_dead, tar_dead, enemy_team, friendly_team):
    abonuses = get_synergy_bonus(attacker)
    dbonuses = get_synergy_bonus(target)
    if "soul_harvest" in attacker.abilities:
        attacker.health = min(attacker.health + 2 + abonuses["kill_heal_bonus"], attacker.max_health)
    if "reincarnate" in target.abilities and target.reincarnated == False:
        tar_dead.remove(target)
        target.health = target.max_health/5
        target.reincarnated = True
    if "terror" in target.abilities:
        stun_count = 0
        for x in friendly_team:
            stun_count += 1
            if stun_count == 6 + dbonuses["mass_control_bonus"]:
                break
            x.stunned = True
    if "chain_attack" in attacker.abilities and attacker.chained == False:
        attacker.attack_counter += 1 + abonuses["chain_target_bonus"]
        attacker.chained = True
    if "explode" in target.abilities:
        dam_count = 0
        for x in friendly_team:
            dam_count += 1
            if dam_count == 5 + dbonuses["explosion_radius_bonus"]:
                break
            x.health -= 5
            if x.health <= 0:
                atk_dead.add(x)
                target.kills += 1
    if "dread" in attacker.abilities:
        stun_count = 0
        for x in enemy_team:
            stun_count += 1
            if stun_count == 5 + abonuses["mass_control_bonus"]:
                break
            x.stunned = True
    if "formation_break" in attacker.abilities:
        if len(enemy_team) > 14 + abonuses["formation_panic_bonus"]:
            scared = random.sample(list(enemy_team), 4 + abonuses["formation_panic_bonus"])
            for x in scared:
                enemy_team.remove(x)
    return atk_dead, tar_dead

def apply_on_hit(attacker, target, adamage, atk_dead, tar_dead, enemy_team, friendly_team, is_cleave=False):
    abonuses = get_synergy_bonus(attacker)
    dbonuses = get_synergy_bonus(target)

    if "hunter" in attacker.abilities:
        if target.health < target.max_health:
            adamage *= 1 + abonuses["wounded_target_bonus"]

    if "lifesteal" in attacker.abilities:
        if random.random() < 0.75:
            mul = 0.25 + abonuses["lifesteal_multiplier_bonus"]
            if attacker.inherits == "Ringwraith":
                mul = 0.3 + abonuses["lifesteal_multiplier_bonus"]

            heal = int(min(adamage, target.health) * mul)
            heal += abonuses["berserk_heal_bonus"]
            attacker.health = min(attacker.max_health, attacker.health + heal)
            adamage -= min(heal/4, 1)

    if "duelist" in attacker.abilities:
        if len(enemy_team) < 5:
            adamage *= 1.5 + abonuses["elite_damage_bonus"]

    if "headhunter" in attacker.abilities:
        if target.value == max(x.value for x in enemy_team):
            adamage *= 1.4 + abonuses["priority_damage_bonus"]

    # ⚔️ CLEAVE (hits another enemy)
    if "cleave" in attacker.abilities and not is_cleave:
        atk_dead, tar_dead = cleave_attack(attacker, enemy_team, atk_dead, tar_dead, enemy_team, friendly_team)
        adamage = 0

    if "stun" in attacker.abilities:
        if random.random() < 0.3 + abonuses["control_chance_bonus"]:
            target.stunned = True

    if "fear" in target.abilities:
        if random.random() < 0.25 + abonuses["control_chance_bonus"]:
            attacker.stunned = True
            adamage = round(adamage*0.8)

    #Crit
    if "crit" in attacker.abilities:
        crit_chance = 0.25

        # synergy boost
        crit_adamage = 1.65 + abonuses["crit_multiplier_bonus"]

        if random.random() < crit_chance:
            adamage = int(adamage * crit_adamage)

    if "execute" in attacker.abilities:
        execute_adamage = adamage * (1.3 + abonuses["execute_threshold_bonus"])
        if adamage < target.health < execute_adamage and random.random() < 0.85:
            adamage = min(int(execute_adamage), target.health)

    if "armor_break" in attacker.abilities:
        target.armor = max(0, target.armor - (1 + abonuses["debuff_stack_bonus"] + abonuses["armor_shred_bonus"]))

    if "slow" in attacker.abilities:
        target.accuracy = max(0, target.accuracy - 1)

    if "cripple" in attacker.abilities:
        target.power = max(1, target.power - (1 + abonuses["debuff_stack_bonus"]))

    if "splash" in attacker.abilities:
        hit_count = 0
        for enemy in enemy_team:
            if hit_count == 5:
                break
            if enemy != target and enemy not in atk_dead and enemy.health >= 0:
                enemy.health -= round(adamage * 0.1)
                if enemy.health <= 0:
                    attacker.kills += 1
                    tar_dead.add(enemy)
                hit_count += 1

    if "double_strike" in attacker.abilities:
        if random.random() < 0.3 + abonuses["extra_attack_chance_bonus"] + abonuses["combo_attack_bonus"]:
            attacker.attack_counter += 1

    if "berserk" in target.abilities:
        if random.random() < 0.6:
            target.attack_counter += 1 + dbonuses["berserk_attack_bonus"]

    if "block" in target.abilities:
        if random.random() < 0.30 + dbonuses["block_bonus"]:
            adamage = int(adamage * 0.5)

    if "thorns" in target.abilities:
        if attacker.ranged == False:
            attacker.health -= round(adamage * 0.2)
            if attacker.health <= 0:
                atk_dead.add(attacker)

    if "unyielding" in target.abilities:
        if adamage >= target.health and random.random() < 0.4:
            adamage = target.health-1

    if "revenge" in target.abilities:
        if random.random() < 0.8:
            target.power += 1 + dbonuses["revenge_power_bonus"] + dbonuses["rage_scaling_bonus"]


    return adamage, atk_dead, tar_dead


def apply_on_turn_start(unit, tem_dead, emy_dead, emy_front:set, tem_front:set):
    bonuses = get_synergy_bonus(unit)
    if "regenerate" in unit.abilities:
        unit.health = min(unit.max_health, unit.health + 2 + bonuses["survival_heal_bonus"])
    
    if "disengage" in unit.abilities:
        if unit.health/unit.max_health < 0.3 and len(tem_front) > 10 and unit in tem_front:
            tem_front.remove(unit)

    if "warcry" in unit.abilities:
        units_affected = 0
        for x in tem_front:
            units_affected += 1
            if units_affected == 6:
                break
            x.attack_counter += 1 + bonuses["frontline_buff_bonus"]
            x.stunned = False

    if "shieldwall" in unit.abilities:
        units_affected = 0
        for x in tem_front:
            units_affected += 1
            if units_affected == 5:
                break
            x.armor += 1
            x.armor = min(x.armor, 20)

    if hasattr(unit, "stunned") and unit.stunned and "focus" not in unit.abilities:
        unit.stunned = False
        return True, tem_dead, emy_dead   # skip turn

    return False, tem_dead, emy_dead

def cleave_attack(attacker, targets, adead, tdead, enemy_front, friendly_front):
    hit_count_limit = 4 + get_synergy_bonus(attacker)["cleave_targets_bonus"]
    remaining_damage = attacker.power
    hit_count = 0
    for target in targets:
        if target in tdead or target.health <= 0:
            continue
        if remaining_damage <= 0:
            break
        if hit_count == hit_count_limit:
            break
        hit_chance = random.randint(1, 15) + attacker.accuracy
        hit_chance, target, adead, tdead = apply_on_attack(attacker, target, hit_chance, adead, tdead, enemy_front, friendly_front, is_cleave=True)
        if hit_chance >= target.armor:
            dealt = min(target.health, remaining_damage)
            dealt, adead, tdead = apply_on_hit(attacker, target, dealt, adead, tdead, targets, friendly_front, is_cleave=True)

            target.health -= dealt
            remaining_damage -= dealt

            if target.health <= 0:
                attacker.kills += 1
                tdead.add(target)
            hit_count += 1
        else:
            remaining_damage -= round(remaining_damage/5)
    return adead, tdead