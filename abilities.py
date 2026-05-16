import random
from battle_narration import add_event
import crea_asbly as ca
import jsonclasses as jc

def ability_level(unit, ability):
    return unit.abilities.get(ability, 0)

ABILITY_SYNERGIES = {

    # -----------------------------
    # BURST DAMAGE
    # -----------------------------

    ("crit", "execute"): {
        "crit_multiplier_bonus": 0.15,
        "execute_threshold_bonus": 0.05
    },

    ("double_strike", "crit"): {
        "extra_attack_chance_bonus": 0.1
    },

    ("headhunter", "assasinate"): {
        "priority_damage_bonus": 0.15
    },

    ("hunter", "execute"): {
        "execute_threshold_bonus": 0.1
    },

    ("pierce", "crit"): {
        "armor_ignore_bonus": 1.5
    },

    # -----------------------------
    # CROWD CONTROL
    # -----------------------------

    ("stun", "fear"): {
        "control_chance_bonus": 0.08
    },

    ("terror", "dread"): {
        "mass_control_bonus": 0.8
    },

    ("slow", "cripple"): {
        "debuff_stack_bonus": 1
    },

    # -----------------------------
    # TANK / FRONTLINE
    # -----------------------------

    ("block", "shieldwall"): {
        "block_bonus": 0.1
    },

    ("unyielding", "regenerate"): {
        "survival_heal_bonus": 1.5
    },

    ("thorns", "revenge"): {
        "revenge_power_bonus": 1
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
        "lifesteal_multiplier_bonus": 0.1
    },

    ("lifesteal", "berserk"): {
        "berserk_heal_bonus": 1
    },

    ("soul_harvest", "regenerate"): {
        "kill_heal_bonus": 1
    },

    ("revenge", "berserk"): {
        "rage_scaling_bonus": 0.5
    },

    # -----------------------------
    # ELITE / DUELIST
    # -----------------------------

    ("duelist", "headhunter"): {
        "elite_damage_bonus": 0.2
    },

    ("duelist", "focus"): {
        "duelist_accuracy_bonus": 2
    },

    ("hunter", "headhunter"): {
        "wounded_target_bonus": 0.15
    },

    # -----------------------------
    # DISRUPTION
    # -----------------------------

    ("formation_break", "chain_attack"): {
        "chain_target_bonus": 1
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

def apply_on_attack(attacker, defender, hit_chance, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond, is_cleave=False):
    abonuses = get_synergy_bonus(attacker)
    dbonuses = get_synergy_bonus(defender)

    if ability_level(attacker, "pierce"):
        pierce_level = ability_level(attacker, "pierce")
        hit_chance += defender.armor/(8-pierce_level) + abonuses["armor_ignore_bonus"]

    if ability_level(attacker, "hunter"):
        hunter_level = ability_level(attacker, "hunter")
        if defender.health < defender.max_health:
            hit_chance += hunter_level+1

    if ability_level(attacker, "assasinate") and is_cleave == False:
        assasinate_level = ability_level(attacker, "assasinate")
        if random.random() < 0.2 + assasinate_level/7:
            targets = [x for x in enemy_team if x.health > 0]
            if targets:
                defender = max(targets, key=lambda u: u.value / ((u.health) * (u.armor)))

    if ability_level(attacker, "duelist"):
        duelist_level = ability_level(attacker, "duelist")
        if len(enemy_team) < 3+duelist_level*3:
            hit_chance += 1+duelist_level+abonuses["duelist_accuracy_bonus"]

    return hit_chance, defender, atk_dead, tar_dead

def apply_on_kill(attacker, target, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond):
    abonuses = get_synergy_bonus(attacker)
    dbonuses = get_synergy_bonus(target)

    if ability_level(attacker, "soul_harvest"):
        soul_harvest_level = ability_level(attacker, "soul_harvest")
        attacker.health = min(attacker.health+soul_harvest_level*2+abonuses["kill_heal_bonus"], attacker.max_health)

    if ability_level(target, "reincarnate") and target.reincarnated == False:
        reincarnate_level = ability_level(target, "reincarnate")
        tar_dead.remove(target)
        target.health = target.max_health/(6-reincarnate_level)
        target.reincarnated = True
        add_event(round_logs, rond, f"{target.display_name} reincarnated and came back to life at {target.health} health!!")

    if ability_level(target, "terror"):
        terror_level = ability_level(target, "terror")
        stun_count = 0
        for x in friendly_team:
            stun_count += 1
            if stun_count == 2+terror_level*3+dbonuses["mass_control_bonus"]:
                break
            x.stunned_duration = 1 + round(terror_level/2.5)
            add_event(round_logs, rond, f"{target.display_name} terrified the enemies as he died!!")

    if ability_level(attacker, "chain_attack") and attacker.chained == False:
        chain_attack_level = ability_level(attacker, "chain_attack")
        attacker.attack_counter += 1 + abonuses["chain_target_bonus"]
        if random.random() > 0.1+chain_attack_level/7.5:
            attacker.chained = True

    if ability_level(target, "explode"):
        explode_level = ability_level(target, "explode")
        hit_count = 0
        dam_count = 0
        for x in friendly_team:
            hit_count += 1
            if hit_count == 3+explode_level+dbonuses["explosion_radius_bonus"]:
                break
            damage = 2 + round(explode_level*1.75, 1)
            x.health -= damage
            dam_count += damage
            if x.health <= 0:
                atk_dead.add(x)
                target.kills += 1
        if damage > 5:
            add_event(round_logs, rond, f"{target.display_name} exploded violently, dealing {damage} damage!!")

    if ability_level(attacker, "dread"):
        dread_level = ability_level(attacker, "dread")
        stun_count = 0
        for x in enemy_team:
            stun_count += 1
            if stun_count == 3+dread_level*2+abonuses["mass_control_bonus"]:
                break
            x.stunned_duration = 1 + round(dread_level/3)
        if stun_count >= 8:
            add_event(round_logs, rond, f"{attacker.display_name} struck dread into {stun_count} enemies hearts!!")

    return atk_dead, tar_dead

def apply_on_hit(attacker, target, adamage, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond, is_cleave=False):
    abonuses = get_synergy_bonus(attacker)
    dbonuses = get_synergy_bonus(target)

    if ability_level(attacker, "charge"):
        charge_level = ability_level(attacker, "charge")
        if rond % 5 == 0 or random.random() < 0.08+charge_level/7.5:
            adamage *= 1+charge_level/5

    if ability_level(attacker, "hunter"):
        hunter_level = ability_level(attacker, "hunter")
        if target.health < target.max_health:
            adamage *= 0.9+hunter_level/5+abonuses["wounded_target_bonus"]

    if ability_level(attacker, "lifesteal"):
        lifesteal_level = ability_level(attacker, "lifesteal")
        if random.random() < 0.4 + lifesteal_level/10:
            mul = 0.15+lifesteal_level/1+abonuses["lifesteal_multiplier_bonus"]
            heal = int(min(adamage, target.health) * mul)
            heal += abonuses["berserk_heal_bonus"]
            attacker.health = min(attacker.max_health, attacker.health + heal)
            adamage -= min(heal/6-lifesteal_level, 1)
            if heal >= 10 or attacker.health-heal < 5:
                add_event(round_logs, rond, f"{attacker.display_name} healed for {heal}!!")

    if ability_level(attacker, "duelist"):
        duelist_level = ability_level(attacker, "duelist")
        if len(enemy_team) < 4+duelist_level*2:
            adamage *= 1.3+duelist_level/5+abonuses["elite_damage_bonus"]
            add_event(round_logs, rond, f"{attacker.display_name}'s skill at dueling comes to bear!!")

    if ability_level(attacker, "headhunter"):
        headhunter_level = ability_level(attacker, "headhunter")
        sorted_units = sorted(enemy_team, key=lambda u: (u.level*5+u.value), reverse=True)
        # top level% are elites
        cutoff = max(1, round(int(len(sorted_units) * headhunter_level/10)))
        head = set(sorted_units[:cutoff])
        if target in head:
            adamage *= 1.2+headhunter_level/5+abonuses["priority_damage_bonus"]

    if ability_level(attacker, "cleave") and not is_cleave:
        cleave_level = ability_level(attacker, "cleave")
        if len(enemy_team) > 1:
            adamage, atk_dead, tar_dead = cleave_attack(attacker, target, enemy_team, atk_dead, tar_dead, enemy_team, friendly_team, cleave_level, round_logs, rond)

    if ability_level(attacker, "stun"):
        stun_level = ability_level(attacker, "stun")
        if random.random() < 0.13+stun_level/7+abonuses["control_chance_bonus"]:
            target.stunned_duration = max(round(stun_level/2), 1)

    if ability_level(target, "fear"):
        fear_level = ability_level(target, "fear")
        if random.random() < 0.1+fear_level/10+abonuses["control_chance_bonus"]:
            attacker.stunned_duration = 1
            adamage = round(adamage*(0.9-fear_level/7.5))

    if ability_level(attacker, "crit"):
        crit_level = ability_level(attacker, "crit")
        crit_adamage = 1.35+crit_level/5+abonuses["crit_multiplier_bonus"]
        if random.random() < 0.1+crit_level/10:
            adamage = int(adamage * crit_adamage)

    if ability_level(attacker, "execute"):
        execute_level = ability_level(attacker, "execute")
        execute_adamage = adamage * (1.1+execute_level/8+abonuses["execute_threshold_bonus"])
        if adamage < target.health < execute_adamage and random.random() < 0.45+execute_level/10:
            adamage = min(int(execute_adamage), target.health)

    if ability_level(attacker, "armor_break"):
        armor_break_level = ability_level(attacker, "armor_break")
        target.armor = max(0, target.armor - (armor_break_level + abonuses["debuff_stack_bonus"] + abonuses["armor_shred_bonus"]))

    if ability_level(attacker, "slow"):
        slow_level = ability_level(attacker, "slow")
        target.accuracy = max(0, target.accuracy - slow_level)

    if ability_level(attacker, "cripple"):
        cripple_level = ability_level(attacker, "cripple")
        target.power = max(1, target.power - (cripple_level + abonuses["debuff_stack_bonus"]))

    if ability_level(attacker, "splash"):
        splash_level = ability_level(attacker, "splash")
        if random.random() < 0.1+splash_level/7:
            hit_count = 0
            for enemy in enemy_team:
                if hit_count == 3+splash_level:
                    break
                if enemy != target and enemy not in atk_dead and enemy.health >= 0:
                    enemy.health -= round(adamage * splash_level/10)
                    if enemy.health <= 0:
                        attacker.kills += 1
                        tar_dead.add(enemy)
                        atk_dead, tar_dead = apply_on_kill(attacker, target, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond)
                    hit_count += 1

    if ability_level(attacker, "double_strike"):
        double_strike_level = ability_level(attacker, "double_strike")
        if random.random() < 0.15+double_strike_level/10+abonuses["extra_attack_chance_bonus"]+abonuses["combo_attack_bonus"]:
            attacker.attack_counter += 1 + round(double_strike_level/4)

    if ability_level(target, "berserk"):
        berserk_level = ability_level(target, "berserk")
        if random.random() < 0.35+berserk_level/7:
            target.attack_counter += 1+round(berserk_level/4)+dbonuses["berserk_attack_bonus"]

    if ability_level(target, "block"):
        block_level = ability_level(target, "block")
        if random.random() < 0.15+block_level/7+dbonuses["block_bonus"]:
            adamage = int(adamage * (0.63-block_level/10))

    if ability_level(target, "thorns"):
        thorns_level = ability_level(target, "thorns")
        if attacker.ranged == False:
            attacker.health -= round(adamage * thorns_level/5)
            if attacker.health <= 0:
                atk_dead.add(attacker)
                atk_dead, tar_dead = apply_on_kill(attacker, target, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond)
                add_event(round_logs, rond, f"{attacker.display_name} was killed by {target.display_name}'s thorns!!")

    if ability_level(target, "unyielding"):
        unyielding_level = ability_level(target, "unyielding")
        if adamage >= target.health and random.random() < 0.3+unyielding_level/7:
            adamage = target.health+1-unyielding_level*2
            add_event(round_logs, rond, f"{target.display_name} barly survived because he was unyielding!!")

    if ability_level(target, "revenge"):
        revenge_level = ability_level(target, "revenge")
        if random.random() < 0.65+revenge_level/6:
            target.power += 1 + round(revenge_level/2.5) + dbonuses["revenge_power_bonus"] + dbonuses["rage_scaling_bonus"]
            add_event(round_logs, rond, f"{target.display_name} got hit by {target.display_name}, and will seek revenge!!")

    if ability_level(attacker, "assasinate"):
        assasinate_level = ability_level(attacker, "assasinate")
        if target.value == max([x.value for x in enemy_team]):
            adamage = round(adamage * (1+assasinate_level/12+abonuses["priority_damage_bonus"]), 1)
            if adamage > target.health:
                add_event(round_logs, rond, f"{attacker.display_name} assasinated {target.display_name}, doing {adamage} damage!!")


    return adamage, atk_dead, tar_dead


def apply_on_turn_start(unit, tem_dead, emy_dead, emy_front:set, tem_front:set, round_logs, rond):
    bonuses = get_synergy_bonus(unit)

    if ability_level(unit, "necromancy"):
        regenerate_level = ability_level(unit, "necromancy")
        if random.random() < 0.1+regenerate_level/7:
            tem_front.add(ca.teamadd(tem_front, {"UndeadSlave": 1}, jc.cre_dict))

    if ability_level(unit, "regenerate"):
        regenerate_level = ability_level(unit, "regenerate")
        unit.health = min(unit.max_health, round(unit.health+0.9+regenerate_level/1.25+bonuses["survival_heal_bonus"], 1))
    
    if ability_level(unit, "disengage"):
        disengage_level = ability_level(unit, "disengage")
        if unit.health/unit.max_health < 0.3 and len(tem_front) > 11-disengage_level and unit in tem_front:
            tem_front.remove(unit)
            add_event(round_logs, rond, f"{unit.display_name} was wounded, but retreated to the back lines!!")

    if ability_level(unit, "warcry") and rond%4 == 1:
        warcry_level = ability_level(unit, "warcry")
        units_affected = 0
        total_units = 3+warcry_level
        for x in tem_front:
            units_affected += 1
            if units_affected == total_units or x == unit:
                break
            x.attack_counter += 1 + bonuses["frontline_buff_bonus"]
            if warcry_level >= 2:
                x.stunned_duration = max(x.stunned_duration-1, 0)
        add_event(round_logs, rond, f"{unit.display_name} let out an inspiring battle cry to {units_affected} of his allies!!")

    if ability_level(unit, "shieldwall") and rond%3 == 2:
        shieldwall_level = ability_level(unit, "shieldwall")
        units_affected = 0
        total_units = 3+shieldwall_level*2
        for x in tem_front:
            units_affected += 1
            if units_affected == total_units or x == unit:
                break
            x.armor += 1
            x.armor = min(x.armor, x.armor_total+round(shieldwall_level/2)+1, 19+shieldwall_level)
        add_event(round_logs, rond, f"{unit.display_name} reinforced {units_affected} of his allies!!")

    if ability_level(unit, "formation_break") and rond%3 == 1:
        formation_break_level = ability_level(unit, "formation_break")
        taken = round(min(len(emy_front)-(11-formation_break_level), 2+bonuses["formation_panic_bonus"]+formation_break_level*2))
        if taken > 0:
            scared = random.sample(list(emy_front), taken)
            for x in scared:
                emy_front.remove(x)
            add_event(round_logs, rond, f"{unit.display_name} frightened his enemies, and {taken} enemies broke and fled!!")

    if unit.stunned_duration > 0 and "focus" not in unit.abilities:
        unit.stunned_duration -= 1
        return True, tem_dead, emy_dead   # skip turn

    return False, tem_dead, emy_dead

def cleave_attack(attacker, OG_target, targets, adead, tdead, enemy_front, friendly_front, cleave_level, round_logs, rond):
    hit_count_limit = round(1.5+cleave_level*1.5+get_synergy_bonus(attacker)["cleave_targets_bonus"])
    remaining_damage = attacker.power
    hit_count = 0
    old_killed_count = attacker.kills
    for target in targets:
        if target in tdead or target.health <= 0 or target == OG_target:
            continue
        if remaining_damage <= 0:
            break
        if hit_count == hit_count_limit:
            break
        hit_chance = random.randint(round(3+cleave_level*1.5), 16) + attacker.accuracy
        hit_chance, target, adead, tdead = apply_on_attack(attacker, target, hit_chance, adead, tdead, enemy_front, friendly_front, round_logs, rond, is_cleave=True)
        if hit_chance >= target.armor:
            dealt = min(target.health, remaining_damage)
            dealt, adead, tdead = apply_on_hit(attacker, target, dealt, adead, tdead, targets, friendly_front, round_logs, rond, is_cleave=True)

            target.health -= dealt
            remaining_damage -= dealt

            if target.health <= 0:
                attacker.kills += 1
                tdead.add(target)
                adead, tdead = apply_on_kill(attacker, target, adead, tdead, enemy_front, friendly_front, round_logs, rond)
            hit_count += 1
        else:
            remaining_damage -= round(remaining_damage/4+cleave_level)
    killed = attacker.kills - old_killed_count
    if cleave_level > 2 and killed > 5:
        add_event(round_logs, rond, f"{attacker.display_name} cleaved through the front lines, killing {killed} enemies!!")
    return remaining_damage, adead, tdead