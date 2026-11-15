import random
from simwars.combat.battle_narration import add_event
import simwars.model.crea_asbly as ca
from simwars.model.real_creatures import cre_dict
from simwars.model.monster import Monster
import simwars.data.ability_info as ai
from simwars.sounds.sound_manager import current_file
from simwars.paths import SOUND_DIR
from pathlib import Path

if not current_file:
    current_file = Path(SOUND_DIR / "Gimli'sRevenge.mp3")

def add_ability_event(ctx, text):
    if " 0 " in text:
        return None
    add_event(ctx.round_logs, ctx.round, text+"!!")

def swicth_abilities(creature, level, add_abilities, remove_abilities, resist_t=None, old_kw=None, new_kw=None):
        if old_kw:
            for k in list(creature.temp_abilities.keys()):
                creature.add_ability(k, -1*level, True, True)
        if new_kw:
            for x in ai.ALL_ABILITIES:
                if new_kw in x:
                    creature.add_ability(x, level, True, True)
        for x in add_abilities:
            creature.add_ability(x, level, True, True)
        for x in remove_abilities:
            creature.add_ability(x, -1*level, True, True)
        if resist_t:
            if resist_t[0] in creature.resist:
                creature.resist.remove(resist_t[0])
            creature.resist.append(resist_t[1])

def prioritized_targets(front, team):
    yield from front.copy()
    yield from (u for u in team.copy() if u not in front.copy())

def damage_num(attacker, defender, damage) -> int:
    # randomizes damage
    if damage <= 0:
        return 0
    damage = round(damage)
    dam = random.randint(min(round(damage * 0.75), damage-1), max(round(damage * 1.25), damage+1))
    # resistance and vurablility
    if attacker.damage_type in defender.resist:
        dam = round(dam * 0.6)
    if attacker.damage_type in defender.weak_to:
        dam = round(dam * 1.5)
    if defender.stunned:
        dam *= 1.2
    return dam

def damage_unit(attacker, target, damage, ctx, trigger_kill_abilities=True, on_hit_abilities=False, targeting_attackers=False):
    damage = damage if damage <= 2 else damage_num(attacker, target, damage)
    if on_hit_abilities:
        damage, ctx.friendly_dead, ctx.enemy_dead = apply_on_hit(
                    attacker,
                    target,
                    damage,
                    ctx.atk_team,
                    ctx.tar_team,
                    ctx.battle,
                    in_ability=True,
                    is_cleave=ctx.is_cleave
                )
    attacker.battle_damage += max(min(target.health, damage), 0)
    target.health -= damage
    if target.health <= 0:
        attacker.kills += 1
        if target.level_value > 2500:
            attacker.his_stats["imp_kil"].append(target.display_name)
        if targeting_attackers:
            team_stuff = (ctx.friendly_dead, ctx.friendly_front, ctx.friendly_team)
        else:
            team_stuff = (ctx.enemy_dead, ctx.enemy_front, ctx.enemy_team)
        team_stuff[0].add(target)
        team_stuff[1].discard(target)
        team_stuff[2].discard(target)

        if trigger_kill_abilities:
            if targeting_attackers:
                ctx.enemy_dead, ctx.friendly_dead = apply_on_kill(
                    attacker,
                    target,
                    ctx.tar_team,
                    ctx.atk_team,
                    ctx.battle
                )
            else:
                ctx.friendly_dead, ctx.enemy_dead = apply_on_kill(
                    attacker,
                    target,
                    ctx.atk_team,
                    ctx.tar_team,
                    ctx.battle
                )


def setup_ability(ctx, ability, unit=False, defender=False):
    attacker = ctx.attacker
    target = ctx.target
    if unit:
        level = unit.abilities.get(ability, 0)
        return unit, level
    level = attacker.abilities.get(ability, 0)
    if defender:
        level = target.abilities.get(ability, 0)
    return attacker, target, level


def ability_runner(attacker, ctx, dict, defender=False, unit=False):
    for ability in attacker.abilities:
        func = dict.get(ability) if not defender else dict.get(f"defender:{ability}")
        attacker.his_stats["abi_trg_rnd"].append(ability)
        if func:
            func(ctx)


ON_ATTACK = {}
ON_HIT = {}
ON_KILL = {}
ON_TURN_START = {}
ON_ROUND_START = {}


def register_ability(name, trigger):
    name = name.replace("defender:", "")
    triggers = ai.ALL_ABILITIES.setdefault(name, [])

    if trigger not in triggers:
        triggers.append(trigger)


def on_attack(name):
    def decorator(func):
        ON_ATTACK[name] = func
        register_ability(name, "attack")
        return func
    return decorator


def on_hit(name):
    def decorator(func):
        ON_HIT[name] = func
        register_ability(name, "hit")
        return func
    return decorator


def on_kill(name):
    def decorator(func):
        ON_KILL[name] = func
        register_ability(name, "kill")
        return func
    return decorator


def on_turn_start(name):
    def decorator(func):
        ON_TURN_START[name] = func
        register_ability(name, "turn_start")
        return func
    return decorator

def on_round_start(name):
    def decorator(func):
        ON_ROUND_START[name] = func
        register_ability(name, "round_start")
        return func
    return decorator

def get_all_abilities():
    abilities = set()

    abilities.update(ON_ATTACK.keys())
    abilities.update(ON_HIT.keys())
    abilities.update(ON_KILL.keys())
    abilities.update(ON_TURN_START.keys())
    abilities.update(ON_ROUND_START.keys())

    abilities = {
        x.replace("defender:", "")
        for x in abilities
    }

    return sorted(abilities)

class CombatContext:
    def __init__(
        self,
        attacker:Monster,
        target:Monster,
        value,
        atk_team,
        tar_team,
        battle,
        is_cleave=False,
        in_ability=False,
        unit=False,
    ):

        self.attacker = attacker
        self.target = target
        self.value = value
        # value is damage or hit chance, depending on when it is called
        self.friendly_dead = atk_team.dead
        self.enemy_dead = tar_team.dead
        self.friendly_team = atk_team.units
        self.enemy_team = tar_team.units
        self.friendly_front = atk_team.frontline
        self.enemy_front = tar_team.frontline
        self.round_logs = battle.round_logs
        self.round = battle.round_num
        self.battle = battle
        self.atk_team = atk_team
        self.tar_team = tar_team
        self.is_cleave = is_cleave
        self.in_ability = in_ability
        self.unit = unit


def apply_on_hit(
    attacker,
    target,
    adamage,
    atk_team,
    tar_team,
    battle,
    is_cleave=False,
    in_ability=False
):

    ctx = CombatContext(
        attacker,
        target,
        adamage,
        atk_team,
        tar_team,
        battle,
        is_cleave,
        in_ability
    )

    ability_runner(attacker, ctx, ON_HIT)
    ability_runner(target, ctx, ON_HIT, defender=True)
    return ctx.value, ctx.friendly_dead, ctx.enemy_dead


def apply_on_attack(
    attacker,
    target,
    hit_chance,
    atk_team,
    tar_team,
    battle,
    is_cleave=False,
):

    ctx = CombatContext(
        attacker,
        target,
        hit_chance,
        atk_team,
        tar_team,
        battle,
        is_cleave,
    )

    ability_runner(attacker, ctx, ON_ATTACK)
    ability_runner(target, ctx, ON_ATTACK, defender=True)
    return ctx.value, ctx.friendly_dead, ctx.enemy_dead


def apply_on_turn_start(unit, atk_team, tar_team, battle):

    ctx = CombatContext(
        None,
        None,
        None,
        atk_team,
        tar_team,
        battle,
        None,
        unit=unit,
    )

    ability_runner(unit, ctx, ON_TURN_START, unit=True)
    unit.has_attacked = 0

    return ctx.friendly_dead, ctx.enemy_dead


def apply_on_round_start(unit, atk_team, tar_team, battle):

    ctx = CombatContext(
        None,
        None,
        None,
        atk_team,
        tar_team,
        battle,
        None,
        unit=unit,
    )

    ability_runner(unit, ctx, ON_ROUND_START, unit=True)
    return None

def apply_on_kill(
    attacker, target, atk_team, tar_team, battle
):

    ctx = CombatContext(
        attacker,
        target,
        None,
        atk_team,
        tar_team,
        battle,
    )

    ability_runner(attacker, ctx, ON_KILL)
    ability_runner(target, ctx, ON_KILL, defender=True)
    return ctx.friendly_dead, ctx.enemy_dead


@on_attack("pierce")
def pierce(ctx:CombatContext):
    attacker, target, pierce_level = setup_ability(ctx, "pierce")
    ctx.value += target.armor / (max(7 - pierce_level*1.5, 0.6)) + attacker.synergies["armor_ignore_bonus"]


@on_attack("hunter")
def hunter_target(ctx:CombatContext):
    _attacker, target, hunter_level = setup_ability(ctx, "hunter")
    if target.health < target.max_health:
        ctx.value += round(hunter_level*1.9)


@on_attack("assassinate")
def assassinate_target(ctx:CombatContext):
    _attacker, _target, assassinate_level = setup_ability(ctx, "assassinate")
    if random.random() < 0.2 + assassinate_level / 7 + ctx.attacker.synergies["assassination_mastery_bonus"]:
        targets = [x for x in ctx.enemy_team if x.health > 0] if assassinate_level >= 3 else [x for x in ctx.enemy_front if x.health > 0]
        if targets:
            ctx.target = max(targets, key=lambda u: (u.value * 1.2) / (u.health * max(u.armor, 1) * 0.8))


@on_attack("duelist")
def duelist_target(ctx:CombatContext):
    attacker, _target, duelist_level = setup_ability(ctx, "duelist")
    if len(ctx.enemy_team) < 3 + duelist_level * 3 + attacker.synergies["master_duelist_bonus"]*3:
        ctx.value += 1 + duelist_level + attacker.synergies["duelist_accuracy_bonus"] + attacker.synergies["master_duelist_bonus"]*4


@on_attack("defender:deflect")
def deflect(ctx:CombatContext):
    attacker, _target, deflect_level = setup_ability(ctx, "deflect", defender=True)
    if attacker.ranged is True and random.random() < deflect_level/3:
        ctx.value -= round(ctx.value*(1-(deflect_level/5)*attacker.synergies["anti_ranged_bonus"]))


@on_kill("soul_harvest")
def soul_harvest(ctx:CombatContext):
    attacker, _target, soul_harvest_level = setup_ability(ctx, "soul_harvest")
    attacker.health = min(
        attacker.health + soul_harvest_level + attacker.synergies["kill_heal_bonus"],
        attacker.max_health,
    )


@on_kill("defender:reincarnate")
def reincarnate(ctx:CombatContext):
    _attacker, target, reincarnate_level = setup_ability(ctx, "reincarnate", defender=True)
    if target.reincarnated is True:
        return
    if target not in ctx.enemy_dead:
        print(f"Reincarnate is broken {target}")
        input(ctx.enemy_front, ctx.friendly_front)
    else:
        ctx.enemy_dead.remove(target)
        target.health = target.max_health / (6 - reincarnate_level) + target.synergies["rebirth_health_bonus"]
    if random.random() > reincarnate_level/8+target.synergies["undying_bonus"]:
        target.reincarnated = True
    add_ability_event(ctx,f"{target.display_name} reincarnated and came back to life at {target.health} health.")

@on_kill("defender:terror")
def terror(ctx:CombatContext):
    _attacker, target, terror_level = setup_ability(ctx, "terror", defender=True)
    max_targets = 2 + terror_level * 3 + target.synergies["mass_control_bonus"] + target.synergies["death_terror_bonus"]
    for i, unit in enumerate(ctx.friendly_team):
        if i >= max_targets:
            break
        unit.stunned_duration = 1 + round(terror_level / 2.5)+ target.synergies["terror_duration_bonus"] + target.synergies["ultra_fear"]*2
        add_ability_event(ctx, f"{target.display_name} terrified the enemies as he died.")


@on_kill("chain_attack")
def chain_attack(ctx:CombatContext):
    attacker, _target, chain_attack_level = setup_ability(ctx, "chain_attack")
    if attacker.chained is False and random.random() < 0.5 + chain_attack_level / 10:
        attacker.attack_counter += 1 + attacker.synergies["chain_target_bonus"]
        if random.random() > 0.1 + chain_attack_level / 8 + attacker.synergies["cascade_bonus"]:
            attacker.chained = True


@on_kill("defender:explode")
def explode(ctx:CombatContext):
    _attacker, target, explode_level = setup_ability(ctx, "explode", defender=True)
    dam_count = 0
    damage = 2 + round(explode_level * 2, 1)
    hit_total = explode_level*2 + target.synergies["explosion_radius_bonus"] + target.synergies["death_terror_bonus"]

    for i, unit in enumerate(prioritized_targets(ctx.friendly_front, ctx.friendly_team)):

        if i >= hit_total:
            break
        dam_count += 1
        damage_unit(target, unit, damage, ctx, targeting_attackers=True)

    if dam_count > 10:
        add_ability_event(ctx, f"{target.display_name} exploded violently, dealing {damage} damage.")


@on_kill("dread")
def dread(ctx:CombatContext):
    attacker, _target, dread_level = setup_ability(ctx, "dread")
    if random.random() > dread_level/5:
        return None
    max_targets = 3 + dread_level * 2 + attacker.synergies["mass_control_bonus"] + attacker.synergies["ultra_fear"]*3
    tot_hit = 0
    for i, x in enumerate(prioritized_targets(ctx.enemy_front, ctx.enemy_team)):
        if i == max_targets:
            break
        x.stunned_duration = 1 + round(dread_level / 6) + attacker.synergies["terror_duration_bonus"]
        tot_hit = i + 1
    if tot_hit >= 8:
        add_ability_event(ctx, f"{attacker.display_name} struck dread into {tot_hit} enemies hearts.")


@on_hit("charge")
def charge(ctx:CombatContext):
    attacker, _target, charge_level = setup_ability(ctx, "charge")
    if ctx.round % 6 == 0 or random.random() < charge_level / 8 + attacker.synergies["rage_momentum_bonus"]:
        ctx.value *= charge_level / 1.8 + attacker.synergies["opening_burst_bonus"] + attacker.synergies["momentum_bonus"] + attacker.synergies["rage_momentum_bonus"]

@on_hit("self_destruct")
def self_destruct(ctx:CombatContext):
    attacker, target, self_destruct_level = setup_ability(ctx, "self_destruct")
    attacker.health = 0
    ctx.friendly_team.remove(attacker)
    ctx.friendly_front.remove(attacker)
    ctx.friendly_dead.add(attacker)
    ctx.enemy_dead, ctx.friendly_dead = apply_on_kill(
        target,
        attacker,
        ctx.tar_team,
        ctx.atk_team,
        ctx.battle
    )
    ctx.value += ctx.value * self_destruct_level * 0.5

@on_hit("hunter")
def hunter_attack(ctx:CombatContext):
    attacker, target, hunter_level = setup_ability(ctx, "hunter")
    if target.health < target.max_health:
        ctx.value *= hunter_level / 4 + attacker.synergies["wounded_target_bonus"]

@on_hit("lifesteal")
def lifesteal(ctx:CombatContext):
    attacker, target, lifesteal_level = setup_ability(ctx, "lifesteal")
    if random.random() < lifesteal_level / 6.5:
        mul = lifesteal_level / 8 + attacker.synergies["lifesteal_multiplier_bonus"]
        heal = int(min(ctx.value, target.health) * mul)
        heal += attacker.synergies["berserk_heal_bonus"]
        attacker.health = min(attacker.max_health, attacker.health + heal)
        ctx.value -= min(min(round(max(heal / (lifesteal_level / 4), 1)), heal*2), ctx.value)
        if heal >= 10 or attacker.health - heal < 5:
            add_ability_event(ctx, f"{attacker.display_name} healed for {heal}.")


@on_hit("duelist")
def duelist_attack(ctx:CombatContext):
    attacker, _target, duelist_level = setup_ability(ctx, "duelist")
    if len(ctx.enemy_team) < 4 + duelist_level * 2 + attacker.synergies["master_duelist_bonus"]*3:
        ctx.value *= 1.3 + duelist_level / 5 + attacker.synergies["elite_damage_bonus"] + attacker.synergies["master_duelist_bonus"]
        add_ability_event(ctx, f"{attacker.display_name}'s skill at dueling comes to bear.")


@on_hit("headhunter")
def headhunter(ctx:CombatContext):
    attacker, target, headhunter_level = setup_ability(ctx, "headhunter")
    sorted_units = sorted(ctx.enemy_team, key=lambda u: u.level * 25 + u.value, reverse=True)
    # top level% are elites
    cutoff = max(1, round(int(len(sorted_units) * headhunter_level / 10)))
    head = set(sorted_units[:cutoff])
    if target in head:
        ctx.value *= headhunter_level / 1.6 + attacker.synergies["priority_damage_bonus"] + attacker.synergies["master_duelist_bonus"]

@on_hit("hunter")
def hunter_hit(ctx:CombatContext):
    _attacker, target, hunter_level = setup_ability(ctx, "hunter")
    if target.health < target.max_health:
        ctx.value += round(hunter_level*1.6)

@on_hit("stun")
def stun(ctx:CombatContext):
    attacker, target, stun_level = setup_ability(ctx, "stun")
    if random.random() < stun_level / 5.5 + attacker.synergies["control_chance_bonus"]:
        target.stunned_duration = max(round(stun_level / 1.75), 1)


@on_hit("defender:fear")
def fear(ctx:CombatContext):
    attacker, target, fear_level = setup_ability(ctx, "fear", defender=True)
    if random.random() < fear_level / 7.5 + target.synergies["control_chance_bonus"] + target.synergies["ultra_fear"]:
        attacker.stunned_duration = 1
        ctx.value *= 0.95 - fear_level / 8


@on_hit("crit")
def crit(ctx:CombatContext):
    attacker, _target, crit_level = setup_ability(ctx, "crit")
    crit_multiplier = 1 + crit_level / 2 + attacker.synergies["crit_multiplier_bonus"]
    if random.random() < 0.1 + crit_level / 10:
        ctx.value = int(ctx.value * crit_multiplier)


@on_hit("execute")
def execute(ctx:CombatContext):
    attacker, target, execute_level = setup_ability(ctx, "execute")
    execute_damage = ctx.value * (
        1.0 + execute_level / 8 + attacker.synergies["execute_threshold_bonus"] + attacker.synergies["execution_bonus"]
    )
    if ctx.value < target.health < execute_damage and random.random() < execute_level / 4:
        ctx.value = min(int(execute_damage), target.health)


@on_hit("armor_break")
def armor_break(ctx:CombatContext):
    attacker, target, armor_break_level = setup_ability(ctx, "armor_break")
    target.armor = max(
        0,
        target.armor
        - (
            armor_break_level
            + attacker.synergies["debuff_stack_bonus"]
            + attacker.synergies["armor_shred_bonus"]
            + attacker.synergies["master_debuff"]
        ),
    )


@on_hit("slow")
def slow(ctx:CombatContext):
    attacker, target, slow_level = setup_ability(ctx, "slow")
    target.accuracy = max(0, target.accuracy - slow_level - attacker.synergies["master_debuff"])

@on_hit("poison")
def poison(ctx:CombatContext):
    _attacker, target, poison_level = setup_ability(ctx, "poison")
    target.poison_duration += round(poison_level*2.5)
    target.poison_damage += poison_level*0.75

@on_hit("burn")
def burn(ctx:CombatContext):
    _attacker, target, burn_level = setup_ability(ctx, "burn")
    target.burn_duration = round(burn_level*2)
    target.burn_damage = burn_level*1.25

@on_hit("cripple")
def cripple(ctx:CombatContext):
    attacker, target, cripple_level = setup_ability(ctx, "cripple")
    target.power = max(1, target.power - (cripple_level + attacker.synergies["debuff_stack_bonus"] + attacker.synergies["master_debuff"]))

@on_hit("spread")
def spread(ctx:CombatContext):
    if ctx.in_ability:
        return None
    attacker, target, spread_level = setup_ability(ctx, "spread")
    if random.random() < 0.4 + spread_level / 10:
        max_targets = round(spread_level*2)
        for i, enemy in enumerate(prioritized_targets(ctx.enemy_front, ctx.enemy_team)):
            if i == max_targets:
                break
            if enemy != target and enemy not in ctx.enemy_dead and enemy.health > 0:
                damage = max(1.5 * spread_level, 1)
                damage_unit(attacker, enemy, damage, ctx, on_hit_abilities=True)

@on_hit("splash")
def splash(ctx:CombatContext):
    if ctx.in_ability:
        return None
    attacker, target, splash_level = setup_ability(ctx, "splash")
    if random.random() < 0.2 + splash_level / 10:
        max_targets = round(splash_level*2)
        for i, enemy in enumerate(prioritized_targets(ctx.enemy_front, ctx.enemy_team)):
            if i == max_targets:
                break
            if enemy != target and enemy not in ctx.enemy_dead and enemy.health > 0:
                damage = max(round(ctx.value * splash_level / 12), 1)
                damage_unit(attacker, enemy, damage, ctx)

@on_hit("shock-charge")
def shock_charge(ctx:CombatContext):
    attacker, target, shock_charge_level = setup_ability(ctx, "shock-charge")
    if attacker.rounds_on_front <= round(shock_charge_level*1.5):
        shock_power = round(shock_charge_level*1.25, 1) - (attacker.rounds_on_front-1) + attacker.synergies["charging_bonus"]
        ctx.value *= 1+shock_power*0.1
        if attacker.rounds_on_front < round(shock_charge_level*0.8):
            attacker.attack_counter += 1

@on_hit("defender:berserk")
def berserk(ctx:CombatContext):
    _attacker, target, berserk_level = setup_ability(ctx, "berserk", defender=True)
    if random.random() < berserk_level / 7:
        target.attack_counter += (
            1 + round(berserk_level / 6) + target.synergies["berserk_attack_bonus"] + target.synergies["rage_momentum_bonus"]
        )


@on_hit("defender:block")
def block(ctx:CombatContext):
    _attacker, target, block_level = setup_ability(ctx, "block", defender=True)
    if random.random() < block_level / 6 + target.synergies["block_bonus"]+ target.synergies["fortified_block_bonus"]+target.synergies["immovable_bonus"]:
        ctx.value = int(ctx.value * (1 - block_level / 5.5))



@on_hit("defender:thorns")
def thorns(ctx:CombatContext):
    attacker, target, thorns_level = setup_ability(ctx, "thorns", defender=True)
    if attacker.ranged is False:
        damage = round(ctx.value * thorns_level / 10)
        damage_unit(target, attacker, damage, ctx, targeting_attackers=True)

        if attacker.health <= 0:
            add_ability_event(ctx, f"{attacker.display_name} was killed by {target.display_name}'s thorns.")


@on_hit("defender:unyielding")
def unyielding(ctx:CombatContext):
    _attacker, target, unyielding_level = setup_ability(ctx, "unyielding", defender=True)
    if ctx.value >= target.health and random.random() < unyielding_level / 6 + target.synergies["undying_bonus"]:
        ctx.value = target.health - unyielding_level * 2 + target.synergies["last_stand_bonus"]
        add_ability_event(ctx, f"{target.display_name} barly survived because he was unyielding.")


@on_hit("defender:revenge")
def revenge(ctx:CombatContext):
    attacker, target, revenge_level = setup_ability(ctx, "revenge", defender=True)
    if random.random() < revenge_level / 5:
        target.power += (
            1
            + round(revenge_level / 2.5)
            + target.synergies["revenge_power_bonus"]
            + target.synergies["rage_scaling_bonus"]
        )
        target.power = min(target.power, target.max_power + revenge_level*3)
        add_ability_event(ctx, f"{target.display_name} got hit by {attacker.display_name}, and will seek revenge.")


@on_hit("assassinate")
def assassinate_attack(ctx:CombatContext):
    attacker, target, assassinate_level = setup_ability(ctx, "assassinate")
    if ctx.enemy_front:
        front_max = max(ctx.enemy_front, key=lambda u: (u.value * 1.2) / (max(u.health, 0.1) * max(u.armor, 1) * 0.8))
    else:
        front_max = None
    team_max = max(ctx.enemy_team, key=lambda u: (u.value * 1.2) / (max(u.health, 0.1) * max(u.armor, 1) * 0.8))

    if target.value == front_max or target.value == team_max:
        ctx.value = round(
            ctx.value * (1 + assassinate_level / 8 + attacker.synergies["assassination_mastery_bonus"] + attacker.synergies["priority_damage_bonus"]) + attacker.synergies["assassin_crit_bonus"],
            1,
        )
        if ctx.value > target.health:
            add_ability_event(ctx, f"{attacker.display_name} assassinated {target.display_name}, doing {ctx.value} damage.")
            attacker.assassinated += 1


@on_turn_start("necromancy")
def necromancy(ctx:CombatContext):
    _unit, necromancy_level = setup_ability(ctx, "necromancy", unit=ctx.unit)
    if random.random() < 0.1 + necromancy_level / 7:
        new_units = ca.teamadd(set(), {"UndeadSlave": 1}, cre_dict)
        ctx.friendly_team.update(new_units)


@on_turn_start("double_strike")
def double_strike(ctx:CombatContext):
    unit, double_strike_level = setup_ability(ctx, "double_strike", unit=ctx.unit)
    if random.random() < double_strike_level / 8 + unit.synergies["extra_attack_chance_bonus"] + unit.synergies["combo_attack_bonus"]:
        unit.attack_counter += 1 + round(double_strike_level / 7)

@on_round_start("heal_army")
def heal_army(ctx:CombatContext):
    unit, heal_army_level = setup_ability(ctx, "heal_army", unit=ctx.unit)
    total_units = round(heal_army_level*2 + unit.synergies["inspire_bonus"] + unit.synergies["master_warlord"]*4)
    for i, x in enumerate(sorted(ctx.friendly_team, key=lambda u: (u.value / 500) * (1-(u.health/u.max_health)), reverse=True)):
        if i >= total_units:
            break
        if x == unit:
            break
        x.health = min(x.max_health, round(x.health+max(heal_army_level*0.8+unit.synergies["healing_power_bonus"], 1)))

@on_round_start("heal_elite")
def heal_elite(ctx:CombatContext):
    unit, heal_elite_level = setup_ability(ctx, "heal_elite", unit=ctx.unit)
    total_units = max(round(heal_elite_level/9), 1)
    for i, x in enumerate(sorted(ctx.friendly_team, key=lambda u: (u.value / 100) * (1-(u.health/u.max_health)), reverse=True)):
        if i >= total_units:
            break
        if x == unit:
            break
        x.health = min(x.max_health, round(x.health+heal_elite_level*4+unit.synergies["healing_power_bonus"]))

@on_turn_start("regenerate")
def regenerate(ctx:CombatContext):
    unit, regenerate_level = setup_ability(ctx, "regenerate", unit=ctx.unit)
    unit.health = min(
        unit.max_health,
        round(
            unit.health + regenerate_level / 1.5 + unit.synergies["survival_heal_bonus"],
            1,
        ),
    )


@on_turn_start("disengage")
def disengage(ctx:CombatContext):
    unit, disengage_level = setup_ability(ctx, "disengage", unit=ctx.unit)
    if (
        unit.health / unit.max_health < 0.3
        and len(ctx.friendly_team) > 11 - disengage_level
        and unit in ctx.friendly_front
    ):
        if random.random() < 0.5+disengage_level/10:
            ctx.friendly_front.remove(unit)
            unit.front_first = 0
            add_ability_event(ctx, f"{unit.display_name} was wounded, but retreated to the back lines.")


@on_turn_start("warcry")
def warcry(ctx:CombatContext):
    unit, warcry_level = setup_ability(ctx, "warcry", unit=ctx.unit)
    if ctx.round % round(max(4-unit.synergies["command_bonus"]-unit.synergies["warlord"]-unit.synergies["master_warlord"], 1)) == 1:
        total_units = round(warcry_level*2.2)
        for i, x in enumerate(ctx.friendly_team):
            if i == total_units:
                break
            if x == unit:
                continue
            x.attack_counter += 1 + unit.synergies["frontline_buff_bonus"]
            if warcry_level >= 2:
                x.stunned_duration = max(x.stunned_duration - (1+unit.synergies["inspire_bonus"]), 0)
        add_ability_event(ctx, f"{unit.display_name} let out an inspiring battle cry to {i} of his allies.")

@on_turn_start("inspire")
def inspire(ctx:CombatContext):
    unit, inspire_level = setup_ability(ctx, "inspire", unit=ctx.unit)
    if ctx.round % max(4-unit.synergies["command_bonus"], 1) == 1:
        total_units = round(inspire_level*2.2)
        for i, x in enumerate(sorted(ctx.friendly_team, key=lambda u: u.stunned_duration>0, reverse=True)):
            if i == total_units:
                break
            if x == unit:
                continue
            x.stunned_duration = max(x.stunned_duration - (1+round(inspire_level/2)+unit.synergies["inspire_bonus"]), 0)


@on_turn_start("shieldwall")
def shieldwall(ctx:CombatContext):
    unit, shieldwall_level = setup_ability(ctx, "shieldwall", unit=ctx.unit)
    if ctx.round % round(max(3-unit.synergies["warlord"]-unit.synergies["master_warlord"], 1)) == 1:
        total_units = shieldwall_level * 3 + unit.synergies["formation_defense_bonus"]
        for i, x in enumerate(ctx.friendly_front):
            was = x.armor
            if i == total_units:
                break
            if x == unit:
                continue
            x.armor += 1 + unit.synergies["fortification_bonus"]
            x.armor = min(
                    was,
                    x.max_armor + round(shieldwall_level*1.1))
        add_ability_event(ctx, f"{unit.display_name} reinforced {round(min(total_units, len(ctx.friendly_front)))} of his allies.")


@on_turn_start("fortify")
def fortify(ctx:CombatContext):
    unit, fortify_level = setup_ability(ctx, "fortify", unit=ctx.unit)
    was = unit.armor
    if ctx.round % max(round(9 - fortify_level), 1) == 0:
        unit.armor += 1 + round(fortify_level / 9.5)+unit.synergies["immovable_bonus"]*2
    unit.armor = min(was, unit.max_armor+fortify_level*1.5)


@on_turn_start("banner")
def banner(ctx:CombatContext):
    unit, banner_level = setup_ability(ctx, "banner", unit=ctx.unit)
    total_units = banner_level*3

    if ctx.round % max(round(8 - banner_level+unit.synergies["warlord"]+unit.synergies["master_warlord"]), 1) == 0:

        for i, ally in enumerate(ctx.friendly_team):
            if ally == unit:
                continue

            ally.accuracy += 1 + unit.synergies["discipline_bonus"]

            if i >= total_units:
                break


@on_turn_start("formation_break")
def formation_break(ctx:CombatContext):
    unit, formation_break_level = setup_ability(ctx, "formation_break", unit=ctx.unit)

    if ctx.round % round(max(3-unit.synergies["warlord"]-unit.synergies["master_warlord"], 1)) == 1:
        taken = round(
            min(
                len(ctx.enemy_team) - (10 - formation_break_level),
                unit.synergies["formation_panic_bonus"] + formation_break_level * 3 + unit.synergies["rout_bonus"],
            )
        )
        if taken > 0:
            scared = random.sample(list(ctx.enemy_front), min(taken, len(ctx.enemy_front)))
            for x in scared:
                ctx.enemy_front.remove(x)
                x.front_first -= 1.5
            add_ability_event(ctx, f"{unit.display_name} frightened his enemies, and {taken} enemies broke and fled.")

@on_hit("cleave")
def cleave(ctx:CombatContext):
    if not ctx.is_cleave and len(ctx.enemy_front) > 1:
        attacker, target, cleave_level = setup_ability(ctx, "cleave")

        hit_count_limit = round(cleave_level * 1.85 + attacker.synergies["cleave_targets_bonus"])

        remaining_damage = attacker.power
        old_killed_count = attacker.kills

        for i, target in enumerate(ctx.enemy_front.copy()):
            if target in ctx.enemy_dead or target.health <= 0 or target == ctx.target:
                continue
            if remaining_damage <= 0 or i == hit_count_limit:
                break
            needed_to_hit = target.armor-attacker.accuracy+1
            extra_needed = max(needed_to_hit-19, 0)
            ctx.value = round(random.uniform(-10-round(extra_needed*1.3), 17+extra_needed), 1) + attacker.accuracy
            ctx.value, ctx.friendly_dead, ctx.enemy_dead = apply_on_attack(
                attacker,
                target,
                ctx.value,
                ctx.atk_team,
                ctx.tar_team,
                ctx.battle,
                is_cleave=True,
            )
            if ctx.value >= target.armor:
                dealt = min(target.health, remaining_damage)
                dealt, ctx.friendly_dead, ctx.enemy_dead = apply_on_hit(
                    attacker,
                    target,
                    dealt,
                    ctx.atk_team,
                    ctx.tar_team,
                    ctx.battle,
                    is_cleave=True,
                )

                damage_unit(attacker, target, dealt, ctx)
                remaining_damage -= dealt


            else:
                remaining_damage -= round(remaining_damage / cleave_level*3)

        killed = attacker.kills - old_killed_count
        if killed > 5:
            add_ability_event(ctx, f"{attacker.display_name} cleaved through the front lines, killing {killed} enemies.")
        return remaining_damage



@on_hit("dragon-slayer")
def dragon_slayer_attack(ctx:CombatContext):
    attacker, target, dragon_slayer_level = setup_ability(ctx, "dragon-slayer")
    if any(word in target.name.lower() for word in ["Dragon", "Glaurung"]):
        ctx.value *= 1+dragon_slayer_level/5

@on_hit("defender:dragon-slayer")
def dragon_slayer_defense(ctx:CombatContext):
    attacker, target, dragon_slayer_level = setup_ability(ctx, "dragon-slayer", defender=True)
    if any(word in target.name.lower() for word in ["Dragon", "Glaurung"]):
        ctx.value *= 1-dragon_slayer_level/5

@on_attack("orc_hunter")
def orc_hunter(ctx:CombatContext):
    attacker, target, orc_hunter_level = setup_ability(ctx, "orc_hunter")
    if target.top_inherits == "Orc":
        ctx.value += orc_hunter_level
        if target.health < attacker.power/(5-orc_hunter_level) and random.random() < orc_hunter_level/4:
            attacker.attack_counter += 1

@on_attack("defender:dodge")
def dodge(ctx:CombatContext):
    attacker, target, dodge_level = setup_ability(ctx, "dodge", defender=True)
    if random.random() < dodge_level/5:
        ctx.value -= dodge_level*1.5
    if random.random() < 0.05*dodge_level:
        ctx.value = 0
        add_ability_event(ctx,f"{attacker.name} dodged.")
