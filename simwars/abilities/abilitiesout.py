import random
from simwars.combat.battle_narration import add_event
import simwars.model.crea_asbly as ca
from simwars.model.real_creatures import cre_dict
from itertools import combinations

def apply_on_attack(attacker, target, hit_chance, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond, is_cleave=False):
    a_abilities = attacker.abilities
    t_abilities = target.abilities

    if a_abilities.get("pierce", 0):
        pierce_level = a_abilities.get("pierce")
        hit_chance += target.armor/(8-pierce_level) + attacker.synergies["armor_ignore_bonus"]

    if a_abilities.get("hunter", 0):
        hunter_level = a_abilities.get("hunter")
        if target.health < target.max_health:
            hit_chance += hunter_level+1

    if a_abilities.get("assasinate", 0) and is_cleave == False:
        assasinate_level = a_abilities.get("assasinate")
        if random.random() < 0.2 + assasinate_level/7:
            targets = [x for x in enemy_team if x.health > 0]
            if targets:
                target = max(targets, key=lambda u: u.value / (u.health * u.armor*0.8))

    if a_abilities.get("duelist", 0):
        duelist_level = a_abilities.get("duelist")
        if len(enemy_team) < 3+duelist_level*3:
            hit_chance += 1+duelist_level+attacker.synergies["duelist_accuracy_bonus"]

    if t_abilities.get("deflect", 0):
        deflect_level = t_abilities.get("duelist")
        if attacker.ranged is True:
            hit_chance -= deflect_level

    return hit_chance, target, atk_dead, tar_dead

def apply_on_kill(attacker, target, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond):
    a_abilities = attacker.abilities
    t_abilities = target.abilities

    if a_abilities.get("soul_harvest", 0):
        soul_harvest_level = a_abilities.get("soul_harvest")
        attacker.health = min(attacker.health+soul_harvest_level+attacker.synergies["kill_heal_bonus"], attacker.max_health)

    if t_abilities.get("reincarnate", 0) and target.reincarnated == False:
        reincarnate_level = t_abilities.get("reincarnate")
        tar_dead.remove(target)
        target.health = target.max_health/(6-reincarnate_level)
        target.reincarnated = True
        add_event(round_logs, rond, f"{target.display_name} reincarnated and came back to life at {target.health} health!!")

    if t_abilities.get("terror", 0):
        terror_level = t_abilities.get("terror")
        stun_count = 0
        for x in friendly_team:
            stun_count += 1
            if stun_count == 2+terror_level*3+target.synergies["mass_control_bonus"]:
                break
            x.stunned_duration = 1 + round(terror_level/2.5)
            add_event(round_logs, rond, f"{target.display_name} terrified the enemies as he died!!")

    if a_abilities.get("chain_attack", 0) and attacker.chained == False:
        chain_attack_level = a_abilities.get("chain_attack")
        attacker.attack_counter += 1 + attacker.synergies["chain_target_bonus"]
        if random.random() > 0.1+chain_attack_level/7.5:
            attacker.chained = True

    if t_abilities.get("explode", 0):
        explode_level = t_abilities.get("explode")
        hit_count = 0
        dam_count = 0
        for x in friendly_team:
            hit_count += 1
            if hit_count == 3+explode_level+target.synergies["explosion_radius_bonus"]:
                break
            damage = 2 + round(explode_level*1.75, 1)
            x.health -= damage
            dam_count += damage
            if x.health <= 0:
                atk_dead.add(x)
                target.kills += 1
        if damage > 5:
            add_event(round_logs, rond, f"{target.display_name} exploded violently, dealing {damage} damage!!")

    if a_abilities.get("dread", 0):
        dread_level = a_abilities.get("dread")
        stun_count = 0
        for x in enemy_team:
            stun_count += 1
            if stun_count == 3+dread_level*2+attacker.synergies["mass_control_bonus"]:
                break
            x.stunned_duration = 1 + round(dread_level/3)
        if stun_count >= 8:
            add_event(round_logs, rond, f"{attacker.display_name} struck dread into {stun_count} enemies hearts!!")

    return atk_dead, tar_dead

def apply_on_hit(attacker, target, adamage, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond, is_cleave=False):
    a_abilities = attacker.abilities
    t_abilities = target.abilities


    if a_abilities.get("charge", 0):
        charge_level = a_abilities.get("charge")
        if rond % 5 == 0 or random.random() < 0.08+charge_level/7.5:
            adamage *= 1+charge_level/5

    if a_abilities.get("hunter", 0):
        hunter_level = a_abilities.get("hunter")
        if target.health < target.max_health:
            adamage *= 0.9+hunter_level/5+attacker.synergies["wounded_target_bonus"]

    if a_abilities.get("lifesteal", 0):
        lifesteal_level = a_abilities.get("lifesteal")
        if random.random() < 0.4 + lifesteal_level/10:
            mul = 0.1+lifesteal_level/5+attacker.synergies["lifesteal_multiplier_bonus"]
            heal = int(min(adamage, target.health) * mul)
            heal += attacker.synergies["berserk_heal_bonus"]
            attacker.health = min(attacker.max_health, attacker.health + heal)
            adamage -= round(max(heal/(4+lifesteal_level/2), 1))
            if heal >= 10 or attacker.health-heal < 5:
                add_event(round_logs, rond, f"{attacker.display_name} healed for {heal}!!")

    if a_abilities.get("duelist", 0):
        duelist_level = a_abilities.get("duelist")
        if len(enemy_team) < 4+duelist_level*2:
            adamage *= 1.3+duelist_level/5+attacker.synergies["elite_damage_bonus"]
            add_event(round_logs, rond, f"{attacker.display_name}'s skill at dueling comes to bear!!")

    if a_abilities.get("headhunter", 0):
        headhunter_level = a_abilities.get("headhunter")
        sorted_units = sorted(enemy_team, key=lambda u: (u.level*5+u.value), reverse=True)
        # top level% are elites
        cutoff = max(1, round(int(len(sorted_units) * headhunter_level/10)))
        head = set(sorted_units[:cutoff])
        if target in head:
            adamage *= 1.2+headhunter_level/5+attacker.synergies["priority_damage_bonus"]

    if a_abilities.get("cleave", 0) and not is_cleave:
        cleave_level = a_abilities.get("cleave")
        if len(enemy_team) > 1:
            adamage, atk_dead, tar_dead = cleave_attack(attacker, target, enemy_team, atk_dead, tar_dead, enemy_team, friendly_team, cleave_level, round_logs, rond)

    if a_abilities.get("stun", 0):
        stun_level = a_abilities.get("stun")
        if random.random() < 0.13+stun_level/7+attacker.synergies["control_chance_bonus"]:
            target.stunned_duration = max(round(stun_level/2), 1)

    if t_abilities.get("fear", 0):
        fear_level = t_abilities.get("fear")
        if random.random() < 0.1+fear_level/10+target.synergies["control_chance_bonus"]:
            attacker.stunned_duration = 1
            adamage = round(adamage*(0.9-fear_level/7.5))

    if a_abilities.get("crit", 0):
        crit_level = a_abilities.get("crit")
        crit_adamage = 1.35+crit_level/5+attacker.synergies["crit_multiplier_bonus"]
        if random.random() < 0.1+crit_level/10:
            adamage = int(adamage * crit_adamage)

    if a_abilities.get("execute", 0):
        execute_level = a_abilities.get("execute")
        execute_adamage = adamage * (1.1+execute_level/8+attacker.synergies["execute_threshold_bonus"])
        if adamage < target.health < execute_adamage and random.random() < 0.45+execute_level/10:
            adamage = min(int(execute_adamage), target.health)

    if a_abilities.get("armor_break", 0):
        armor_break_level = a_abilities.get("armor_break")
        target.armor = max(0, target.armor - (armor_break_level + attacker.synergies["debuff_stack_bonus"] + attacker.synergies["armor_shred_bonus"]))

    if a_abilities.get("slow", 0):
        slow_level = a_abilities.get("slow")
        target.accuracy = max(0, target.accuracy - slow_level)

    if a_abilities.get("cripple", 0):
        cripple_level = a_abilities.get("cripple")
        target.power = max(1, target.power - (cripple_level + attacker.synergies["debuff_stack_bonus"]))

    if a_abilities.get("splash", 0):
        splash_level = a_abilities.get("splash")
        if random.random() < 0.1+splash_level/7:
            hit_count = 0
            for enemy in enemy_team:
                if hit_count == 3+splash_level:
                    break
                if enemy != target and enemy not in atk_dead and enemy.health > 0:
                    enemy.health -= round(adamage * splash_level/10)
                    if enemy.health <= 0:
                        attacker.kills += 1
                        tar_dead.add(enemy)
                        atk_dead, tar_dead = apply_on_kill(attacker, target, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond)
                    hit_count += 1

    if a_abilities.get("double_strike", 0):
        double_strike_level = a_abilities.get("double_strike")
        if random.random() < 0.15+double_strike_level/10+attacker.synergies["extra_attack_chance_bonus"]+attacker.synergies["combo_attack_bonus"]:
            attacker.attack_counter += 1 + round(double_strike_level/4)

    if t_abilities.get("berserk", 0):
        berserk_level = t_abilities.get("berserk")
        if random.random() < 0.35+berserk_level/7:
            target.attack_counter += 1+round(berserk_level/4)+target.synergies["berserk_attack_bonus"]

    if t_abilities.get("block", 0):
        block_level = t_abilities.get("block")
        if random.random() < 0.15+block_level/7+target.synergies["block_bonus"]:
            adamage = int(adamage * (0.63-block_level/10))

    if t_abilities.get("thorns", 0):
        thorns_level = t_abilities.get("thorns")
        if attacker.ranged == False:
            attacker.health -= round(adamage * thorns_level/5)
            if attacker.health <= 0:
                target.kills += 1
                atk_dead.add(attacker)
                atk_dead, tar_dead = apply_on_kill(attacker, target, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond)
                add_event(round_logs, rond, f"{attacker.display_name} was killed by {target.display_name}'s thorns!!")

    if t_abilities.get("unyielding", 0):
        unyielding_level = t_abilities.get("unyielding")
        if adamage >= target.health and random.random() < 0.3+unyielding_level/7:
            adamage = target.health+1-unyielding_level*2
            add_event(round_logs, rond, f"{target.display_name} barly survived because he was unyielding!!")

    if t_abilities.get("revenge", 0):
        revenge_level = t_abilities.get("revenge")
        if random.random() < 0.65+revenge_level/6:
            target.power += 1 + round(revenge_level/2.5) + target.synergies["revenge_power_bonus"] + target.synergies["rage_scaling_bonus"]
            target.power = min(target.power, target.max_power+5+revenge_level)
            add_event(round_logs, rond, f"{target.display_name} got hit by {attacker.display_name}, and will seek revenge!!")

    if a_abilities.get("assasinate", 0):
        assasinate_level = a_abilities.get("assasinate")
        if target.value == max([x.value for x in enemy_team]):
            adamage = round(adamage * (1+assasinate_level/12+attacker.synergies["priority_damage_bonus"]), 1)
            if adamage > target.health:
                add_event(round_logs, rond, f"{attacker.display_name} assasinated {target.display_name}, doing {adamage} damage!!")


    return adamage, atk_dead, tar_dead


def apply_on_turn_start(unit, tem_dead, emy_dead, emy_front:set, tem_front:set, round_logs, rond):
    abilities = unit.abilities

    if abilities.get("necromancy", 0):
        regenerate_level = abilities.get("necromancy")
        if random.random() < 0.1+regenerate_level/7:
            new_units = ca.teamadd(set(), {"UndeadSlave": 1}, cre_dict)
            tem_front.update(new_units)

    if abilities.get("regenerate", 0):
        regenerate_level = abilities.get("regenerate")
        unit.health = min(unit.max_health, round(unit.health+0.9+regenerate_level/1.25+unit.synergies["survival_heal_bonus"], 1))
    
    if abilities.get("disengage", 0):
        disengage_level = abilities.get("disengage")
        if unit.health/unit.max_health < 0.3 and len(tem_front) > 11-disengage_level and unit in tem_front:
            tem_front.remove(unit)
            add_event(round_logs, rond, f"{unit.display_name} was wounded, but retreated to the back lines!!")

    if abilities.get("warcry", 0) and rond%4 == 1:
        warcry_level = abilities.get("warcry")
        units_affected = 0
        total_units = 3+warcry_level
        for x in tem_front:
            units_affected += 1
            if units_affected == total_units or x == unit:
                break
            x.attack_counter += 1 + unit.synergies["frontline_buff_bonus"]
            if warcry_level >= 2:
                x.stunned_duration = max(x.stunned_duration-1, 0)
        add_event(round_logs, rond, f"{unit.display_name} let out an inspiring battle cry to {units_affected} of his allies!!")

    if abilities.get("shieldwall", 0) and rond%3 == 2:
        shieldwall_level = abilities.get("shieldwall")
        units_affected = 0
        total_units = 3+shieldwall_level*2
        for x in tem_front:
            units_affected += 1
            if units_affected == total_units or x == unit:
                break
            x.armor += 1
            x.armor = min(x.armor, x.max_armor+round(shieldwall_level/2)+1, 19+shieldwall_level)
        add_event(round_logs, rond, f"{unit.display_name} reinforced {units_affected} of his allies!!")

    if abilities.get("formation_break", 0) and rond%3 == 1:
        formation_break_level = abilities.get("formation_break")
        taken = round(min(len(emy_front)-(11-formation_break_level), 2+unit.synergies["formation_panic_bonus"]+formation_break_level*2))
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
    hit_count_limit = round(1.5+cleave_level*1.5+attacker.synergies["cleave_targets_bonus"])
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