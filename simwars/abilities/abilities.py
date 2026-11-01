import random
from simwars.combat.battle_narration import add_event
import simwars.model.crea_asbly as ca
from simwars.model.real_creatures import cre_dict
from simwars.model.monster import Monster
import simwars.data.ability_info as ai
from simwars.sounds.sound_manager import play_file, current_file
from simwars.paths import SOUND_DIR
from pathlib import Path

if not current_file:
    current_file = Path(SOUND_DIR / "Gimli'sRevenge.mp3")


def swicth_abilities(creature, level, add_abilities, remove_abilities, resist_t=None, old_kw=None, new_kw=None):
        if old_kw:
            for k in list(creature.temp_abilities.keys()):
                creature.add_ability(k, -1*level, True)
        if new_kw:
            for x in ai.ALL_ABILITIES:
                if new_kw in x:
                    creature.add_ability(x, level, True)
        for x in add_abilities:
            creature.add_ability(x, level, True)
        for x in remove_abilities:
            creature.add_ability(x, -1*level, True)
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

def damage_unit(attacker, target, damage, ctx, trigger_kill_abilities=True, targeting_attackers=False):
    damage = damage_num(attacker, target, damage)
    attacker.battle_damage += max(min(target.health, damage), 0)
    target.health -= damage
    if target.health <= 0:
        attacker.kills += 1
        if targeting_attackers:
            ctx.friendly_dead.add(target)
        else:
            ctx.enemy_dead.add(target)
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
        level = unit._abilities.get(ability, 0)
        return unit, level
    level = attacker._abilities.get(ability, 0)
    if defender:
        level = target._abilities.get(ability, 0)
    return attacker, target, level


def ability_runner(attacker, ctx, dict, defender=False, unit=False):
    for ability in attacker._abilities:
        func = dict.get(ability) if not defender else dict.get(f"defender:{ability}")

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
        self.unit = unit


def apply_on_hit(
    attacker,
    target,
    adamage,
    atk_team,
    tar_team,
    battle,
    is_cleave=False,
):

    ctx = CombatContext(
        attacker,
        target,
        adamage,
        atk_team,
        tar_team,
        battle,
        is_cleave,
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
    add_event(
        ctx.round_logs,
        ctx.round,
        f"{target.display_name} reincarnated and came back to life at {target.health} health!!",
    )

@on_kill("defender:terror")
def terror(ctx:CombatContext):
    _attacker, target, terror_level = setup_ability(ctx, "terror", defender=True)
    max_targets = 2 + terror_level * 3 + target.synergies["mass_control_bonus"] + target.synergies["death_terror_bonus"]
    for i, unit in enumerate(ctx.friendly_team):
        if i >= max_targets:
            break
        unit.stunned_duration = 1 + round(terror_level / 2.5)+ target.synergies["terror_duration_bonus"] + target.synergies["ultra_fear"]*2
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} terrified the enemies as he died!!",
        )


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

    for i, unit in enumerate(ctx.friendly_front):

        if i >= hit_total:
            break
        dam_count += 1
        damage_unit(target, unit, damage, ctx, False, True)

    if dam_count > 15:
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} exploded violently, dealing {damage} damage!!",
        )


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
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{attacker.display_name} struck dread into {tot_hit} enemies hearts!!",
        )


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
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} healed for {heal}!!",
            )


@on_hit("duelist")
def duelist_attack(ctx:CombatContext):
    attacker, _target, duelist_level = setup_ability(ctx, "duelist")
    if len(ctx.enemy_team) < 4 + duelist_level * 2 + attacker.synergies["master_duelist_bonus"]*3:
        ctx.value *= 1.3 + duelist_level / 5 + attacker.synergies["elite_damage_bonus"] + attacker.synergies["master_duelist_bonus"]
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{attacker.display_name}'s skill at dueling comes to bear!!",
        )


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


@on_hit("splash")
def splash(ctx:CombatContext):
    attacker, target, splash_level = setup_ability(ctx, "splash")
    if random.random() < 0.2 + splash_level / 10:
        max_targets = round(splash_level*2)
        for i, enemy in enumerate(prioritized_targets(ctx.enemy_front, ctx.enemy_team)):
            if i == max_targets:
                break
            if enemy != target and enemy not in ctx.enemy_dead and enemy.health > 0:
                damage = max(round(ctx.value * splash_level / 12), 1)
                damage_unit(attacker, enemy, damage, ctx)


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
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} was killed by {target.display_name}'s thorns!!",
            )


@on_hit("defender:unyielding")
def unyielding(ctx:CombatContext):
    _attacker, target, unyielding_level = setup_ability(ctx, "unyielding", defender=True)
    if ctx.value >= target.health and random.random() < unyielding_level / 6 + target.synergies["undying_bonus"]:
        ctx.value = target.health - unyielding_level * 2 + target.synergies["last_stand_bonus"]
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} barly survived because he was unyielding!!",
        )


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
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} got hit by {attacker.display_name}, and will seek revenge!!",
        )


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
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} assassinated {target.display_name}, doing {ctx.value} damage!!",
            )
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
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{unit.display_name} was wounded, but retreated to the back lines!!",
            )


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
        if total_units != 0:
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{unit.display_name} let out an inspiring battle cry to {i} of his allies!!",
            )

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
                    x.max_armor + round(shieldwall_level*1.1)
                )
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{unit.display_name} reinforced {round(min(total_units, len(ctx.friendly_front)))} of his allies!!",
        )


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
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{unit.display_name} frightened his enemies, and {taken} enemies broke and fled!!",
            )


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
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} cleaved through the front lines, killing {killed} enemies!!",
            )
        return remaining_damage



@on_hit("dragon-slayer")
def dragon_slayer_attack(ctx:CombatContext):
    attacker, target, dragon_slayer_level = setup_ability(ctx, "dragon-slayer")
    if "dragon" in target.name.lower():
        ctx.value *= 1+dragon_slayer_level/5

@on_hit("defender:dragon-slayer")
def dragon_slayer_defense(ctx:CombatContext):
    attacker, target, dragon_slayer_level = setup_ability(ctx, "dragon-slayer", defender=True)
    if "dragon" in attacker.name.lower():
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

@on_hit("blank")
def blank(ctx:CombatContext):
    attacker, target, blank_level = setup_ability(ctx, "blank")

@on_hit("defender:blank")
def blank(ctx:CombatContext):
    attacker, target, blank_level = setup_ability(ctx, "blank", defender=True)

@on_turn_start("blank")
def blank(ctx:CombatContext):
    unit, blank_level = setup_ability(ctx, "blank", unit=ctx.unit)

@on_hit("Aragorn_anduril")
def Aragorn_anduril(ctx:CombatContext):
    aragorn, target, anduril_level = setup_ability(ctx, "Aragorn_anduril")
    if target.top_inherits in ["Ringwraith", "Orc", "BlackNumenorean"]:
        ctx.value += anduril_level

@on_turn_start("Aragorn_stand_westron_men")
def Aragorn_stand_westron_men(ctx:CombatContext):
    aragorn, Aragorn_stand_westron_men_level = setup_ability(ctx, "Aragorn_stand_westron_men", unit=ctx.unit)
    called = 0
    for y in range(round(Aragorn_stand_westron_men_level*1.6)):
        if len([x for x in ctx.friendly_team if not x.ranged]) > len(ctx.friendly_front):
            ctx.friendly_front.add(max([x for x in ctx.friendly_team if not x.ranged], key=lambda x: x.value))
            called += 1
    if called:
        if random.random() < 0.6 and "westron_men" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Stand_westron_men.wav", no_overlap=True)
        add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{aragorn.display_name} called {called} men to battle!!",
                )

@on_kill("Aragorn_battle_inspire")
def Aragorn_battle_inspire(ctx:CombatContext):
    aragorn, target, Aragorn_battle_inspire_level = setup_ability(ctx, "Aragorn_battle_inspire")
    inspir = [x for x in ctx.friendly_team if x.stunned]
    for x in range(round(Aragorn_battle_inspire_level*2)):
        if inspir:
            unit = inspir[0]
            unit.stunned_duration -= 1
            if unit.stunned_duration == 0:
                inspir.pop(0)

@on_round_start("Aragorn_westron_king")
def Aragorn_westron_king(ctx:CombatContext):
    aragorn, Aragorn_westron_king_level = setup_ability(ctx, "Aragorn_westron_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Aragorn_westron_king_level*2.5:
            break
        if unit.top_inherits == "Westron Man" and unit != aragorn:
            if unit.health != unit.max_health:
                unit.health = min(unit.max_health, unit.health + 1)
            else:
                unit.accuracy += 1
            if random.random() < Aragorn_westron_king_level/10:
                unit.add_ability("shieldwall", 0.5, temporary=True)
            count += 1

@on_turn_start("Isildur_westron_king")
def Isildur_westron_king(ctx:CombatContext):
    Isildur, Isildur_westron_king_level = setup_ability(ctx, "Isildur_westron_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Isildur_westron_king_level*2.5:
            break
        if unit.inherits == "Gondorian":
            if unit.health < unit.max_health:
                unit.health += random.randint(1, 2) + Isildur_westron_king_level
            else:
                unit.power += Isildur_westron_king_level
            unit.accuracy += 1
            if random.random() < Isildur_westron_king_level/8:
                unit.add_ability("block", 0.8, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{Isildur.display_name} fortified {round(Isildur_westron_king_level*3.5)} Gondorians!!",
            )

@on_turn_start("Eorl_rohan_king")
def Eorl_rohan_king(ctx:CombatContext):
    eorl, Eorl_rohan_king_level = setup_ability(ctx, "Eorl_rohan_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Eorl_rohan_king_level*3.5:
            break
        if unit.top_inherits == "Eorlingas":
            unit.attack_counter += random.randint(1, max(round(Eorl_rohan_king_level), 2))
            if random.random() < Eorl_rohan_king_level/5:
                unit.add_ability("charge", 1, temporary=True)
            count += 1
    if random.random() < 0.7 and "Eorlingas" not in current_file.name:
        play_file(SOUND_DIR / "abilities/Forth_Eorlingas.wav", no_overlap=True)
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{eorl.display_name} charged with {round(Eorl_rohan_king_level*3.5)} men!!",
            )

@on_turn_start("Boromir_last_stand")
def Boromir_last_stand(ctx:CombatContext):
    boromir, Boromir_last_stand_level = setup_ability(ctx, "Boromir_last_stand", unit=ctx.unit)
    if boromir.health < round(boromir.max_health/10):
        boromir.power += Boromir_last_stand_level
        boromir.accuracy += 1
        if Boromir_last_stand_level > 2:
            boromir.attacks += 1
        if random.random() < 0.7 and "Horn_of_Gondor" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Horn_of_Gondor.wav", no_overlap=True)
        add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{boromir.display_name} takes a last stand!!",
                )

@on_turn_start("Boromir_gondor_horn")
def Boromir_gondor_horn(ctx:CombatContext):
    boromir, Boromir_gondor_horn_level = setup_ability(ctx, "Boromir_gondor_horn", unit=ctx.unit)
    if ctx.round % 4 == 0:
        for x in range(round(Boromir_gondor_horn_level*1)):
            if len([x for x in ctx.friendly_team if not x.ranged]) > len(ctx.friendly_front):
                ctx.friendly_front.add(max([x for x in ctx.friendly_team if not x.ranged], key=lambda x: x.value))
        taken = round(
                    min(
                        len(ctx.enemy_team) - (10 - Boromir_gondor_horn_level),
                        round(Boromir_gondor_horn_level * 1.5),
                    )
                )
        if taken > 0:
            scared = random.sample(list(ctx.enemy_front), min(taken, len(ctx.enemy_front)))
            for x in scared:
                ctx.enemy_front.remove(x)
                x.front_first -= 1
        add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{boromir.display_name} blows the Horn of Gondor!!",
                )
        
@on_hit("Gandalf_glamdring")
def Gandalf_glamdring(ctx:CombatContext):
    gandalf, target, Gandalf_glamdring_level = setup_ability(ctx, "Gandalf_glamdring")
    if target.top_inherits in ["Ringwraith", "Orc", "BlackNumenorean"]:
        ctx.value += Gandalf_glamdring_level

@on_turn_start("TomBombadil_Bombadil_is_Master")
def TomBombadil_Bombadil_is_Master(ctx:CombatContext):
    tom, level = setup_ability(ctx, "TomBombadil_Bombadil_is_Master", unit=ctx.unit)
    stoped = 0
    for wraith in [x for x in ctx.enemy_front if x.inherits == "Ringwraith"]:
        if stoped >= level:
            break
        if wraith.level_value > 2000+1000*level:
            wraith.resist = []
            damage_unit(tom, wraith, round(wraith.health/2), ctx)
            stoped += 1
        else:
            stoped += 0.3

@on_hit("defender:TomBombadil_Eldest")
def TomBombadil_Eldest(ctx:CombatContext):
    attacker, tom, eldest_level = setup_ability(ctx, "TomBombadil_Eldest", defender=True)
    if attacker.level_value < 3000+1000*eldest_level:
        ctx.value *= 0.5

@on_turn_start("Gandalf_white_rider")
def Gandalf_white_rider(ctx:CombatContext):
    gandalf, level = setup_ability(ctx, "Gandalf_white_rider", unit=ctx.unit)

    count = 0

    for unit in ctx.friendly_team:
        if count >= level * 3:
            break

        unit.stunned_duration = max(0, unit.stunned_duration - 1)
        unit.health = min(unit.max_health, unit.health + 1)
        unit.attack_counter += 1

        count += 1

    if random.random() < 0.8 and "White_Rider" not in current_file.name:
        play_file(SOUND_DIR / "abilities/White_Rider.wav", no_overlap=True)

    add_event(
        ctx.round_logs,
        ctx.round,
        f"{gandalf.display_name} renewed the courage of his allies!!",
    )

@on_round_start("Fingolfin_eldar_king")
def Fingolfin_eldar_king(ctx:CombatContext):
    fingolfin, Fingolfin_eldar_king_level = setup_ability(ctx, "Fingolfin_eldar_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Fingolfin_eldar_king_level*3.5:
            break
        if unit.inherits == "Eldar":
            unit.attack_counter += random.randint(1, max(round(Fingolfin_eldar_king_level), 2))
            unit.power += random.randint(1, 2)
            if random.random() < Fingolfin_eldar_king_level/5:
                unit.add_ability("double_strike", 0.5, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{fingolfin.display_name} commanded {round(Fingolfin_eldar_king_level*3.5)} eldar!!",
            )

@on_turn_start("Fingolfin_challenge")
def Fingolfin_challenge(ctx:CombatContext):
    fingolfin, Fingolfin_challenge_level = setup_ability(ctx, "Fingolfin_challenge", unit=ctx.unit)
    
@on_round_start("Gil-galad_high_elf_king")
def Gil_galad_high_elf_king(ctx:CombatContext):
    gil_galad, Gil_galad_high_elf_king_level = setup_ability(ctx, "Gil-galad_high_elf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Gil_galad_high_elf_king_level*3.5:
            break
        if unit.inherits == "HighElf":
            unit.attack_counter += random.randint(1, max(round(Gil_galad_high_elf_king_level), 2))
            unit.power += random.randint(1, 2)
            if random.random() < Gil_galad_high_elf_king_level/20:
                unit.add_ability("reincarnate", 1, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{gil_galad.display_name} inspired {round(Gil_galad_high_elf_king_level*3.5)} High Elves!!",
            )
    
@on_round_start("Elendil_westron_men_king")
def Elendil_westron_men_king(ctx:CombatContext):
    elendil, Elendil_westron_men_king_level = setup_ability(ctx, "Elendil_westron_men_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Elendil_westron_men_king_level*3.5:
            break
        if unit.top_inherits == "Westron Man":
            unit.accuracy += random.randint(1, max(round(Elendil_westron_men_king_level), 2))
            unit.armor += random.randint(1, 2)
            if random.random() < Elendil_westron_men_king_level/10:
                unit.add_ability("block", 1, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{elendil.display_name} inspired {round(Elendil_westron_men_king_level*3.5)} Westron Men!!",
            )
    
@on_round_start("Elendil_last_alliance")
def Elendil_last_alliance(ctx:CombatContext):
    elendil, Elendil_last_alliance_level = setup_ability(ctx, "Elendil_last_alliance", unit=ctx.unit)
    count = 0
    needed = len(ctx.friendly_team) / (3+Elendil_last_alliance_level)
    if len([x for x in ctx.friendly_team if x.top_inherits == "Elf"]) >= needed and len([x for x in ctx.friendly_team if x.top_inherits == "Westron Man"]) >= needed:
        for unit in ctx.friendly_team:
            if count >= 8:
                break
            if unit.top_inherits in ["Westron Man", "Elf"]:
                if unit.power + 1 <= unit.max_power:
                    unit.power += 1
                    count += 1

        if "Last_Alliance" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Last_Alliance.wav", no_overlap=True)

@on_round_start("Ar-Pharazon_golden_king")
def Ar_Pharazon_golden_king(ctx:CombatContext):
    ar_pharazon, Ar_Pharazon_golden_king_level = setup_ability(ctx, "Ar-Pharazon_golden_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Ar_Pharazon_golden_king_level*3:
            break
        if unit.inherits == "BlackNumenorean":
            unit.power += random.randint(1, max(round(Ar_Pharazon_golden_king_level), 2))

            if random.random() < Ar_Pharazon_golden_king_level/10:
                unit.add_ability("assassinate", 1, temporary=True)

            if random.random() < Ar_Pharazon_golden_king_level/10:
                unit.add_ability("headhunter", 1, temporary=True)

            if random.random() < Ar_Pharazon_golden_king_level/10:
                unit.add_ability("hunter", 1, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{ar_pharazon.display_name} encuraged {round(Ar_Pharazon_golden_king_level*3.5)} Black Numenoreans!!",
            )
    
@on_kill("Turin_Blacksword")
def Turin_Blacksword(ctx:CombatContext):
    turin, target, Turin_Blacksword_level = setup_ability(ctx, "Turin_Blacksword")
    if target.value > 500 and random.random() < Turin_Blacksword_level/10:
        turin.attacks += 1
    turin.power += Turin_Blacksword_level/10
    turin.accuracy += Turin_Blacksword_level/15
    if random.random() < Turin_Blacksword_level/10:
        turin.add_ability("execute", 1, True)
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{turin.display_name} gained power from the Blacksword!!",
            )
    
@on_round_start("Turin_captain_of_the_Gaurwaith")
def Turin_captain_of_the_Gaurwaith(ctx:CombatContext):
    turin, Turin_captain_of_the_Gaurwaith_level = setup_ability(ctx, "Turin_captain_of_the_Gaurwaith", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Turin_captain_of_the_Gaurwaith_level*3.5:
            break
        if unit.top_inherits == "Westron Man":
            unit.accuracy += random.randint(1, max(round(Turin_captain_of_the_Gaurwaith_level), 2))
            unit.armor += random.randint(1, 2)
            if random.random() < Turin_captain_of_the_Gaurwaith_level/10:
                unit.add_ability("block", 1, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{turin.display_name} inspired {round(Turin_captain_of_the_Gaurwaith_level*3.5)} Westron Men!!",
            )
    
@on_hit("Trebuchet_bulder")
def Trebuchet_bulder(ctx:CombatContext):
    attacker, target, Trebuchet_bulder_level = setup_ability(ctx, "Trebuchet_bulder")
    count = 0
    if ctx.battle.chokepoint:
        ctx.battle.chokepoint = round(ctx.battle.chokepoint*1.2)
    for unit in ctx.enemy_front:
        if count >= Trebuchet_bulder_level*3:
            break
        if unit.armor > unit.max_armor:
            unit.armor -= 1
            count += 1
    if count or ctx.battle.chokepoint:
        add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{attacker.display_name} {"broke the walls open and " if ctx.battle.chokepoint else ""} {f"destroyed {count} enemies shieldwalls"}!!",
                )
    
@on_kill("Bandobras_charge")
def Bandobras_charge(ctx:CombatContext):
    bandobras, target, Bandobras_charge_level = setup_ability(ctx, "Bandobras_charge")
    if target.top_inherits == "Orc" and target.value < 90 + Bandobras_charge_level*10:
        taken = round(
            min(
                len(ctx.enemy_team) - (10 - Bandobras_charge_level),
                bandobras.synergies["formation_panic_bonus"] + Bandobras_charge_level * 3 + bandobras.synergies["rout_bonus"],
            )
        )
        if taken > 0:
            can_scare = [x for x in ctx.enemy_front if x.top_inherits == "Orc" and x.value < 90 + Bandobras_charge_level*10]
            scared = random.sample(can_scare, min(taken, len(ctx.enemy_front), len(can_scare)))
            for x in scared:
                ctx.enemy_front.remove(x)
                x.front_first -= 1.5
        add_event(
                ctx.round_logs,
                ctx.round,
                f"{bandobras.display_name} broke the enemy orcs formation!!",
            )
        
@on_turn_start("Bandobras_took_king")
def Bandobras_took_king(ctx:CombatContext):
    bandobras, Bandobras_took_king_level = setup_ability(ctx, "Bandobras_took_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Bandobras_took_king_level*3.5:
            break
        if unit.inherits == "Hobbits":
            if unit.health < unit.max_health:
                unit.health += random.uniform(1, Bandobras_took_king_level)
            unit.accuracy += 1
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{bandobras.display_name} inspired {round(Bandobras_took_king_level*3.5)} Tooks!!",
            )
    
@on_hit("Grond_hammer_of_the_underworld")
def Grond_hammer_of_the_underworld(ctx:CombatContext):
    grond, target, Grond_hammer_of_the_underworld_level = setup_ability(ctx, "Grond_hammer_of_the_underworld")
    count = 0
    if ctx.battle.chokepoint:
        ctx.battle.chokepoint = round(ctx.battle.chokepoint*1.4)
    for unit in ctx.enemy_front:
        if count >= Grond_hammer_of_the_underworld_level*3:
            break
        if unit.armor > unit.max_armor:
            unit.armor -= 2
            count += 1
    if count or ctx.battle.chokepoint:
        add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{grond.display_name} {"broke the walls open and " if ctx.battle.chokepoint else ""} {f"destroyed {count} enemies shieldwalls"}!!",
                )
        
@on_round_start("Durin_dwarf_king")
def Durin_dwarf_king(ctx:CombatContext):
    durin, Durin_dwarf_king_level = setup_ability(ctx, "Durin_dwarf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Durin_dwarf_king_level*3.5:
            break
        if unit.top_inherits == "Dwarf":
            unit.armor += random.uniform(1, max(Durin_dwarf_king_level, 2))
            if unit.health < unit.max_health:
                unit.health += random.randint(1, 2)
            if random.random() < Durin_dwarf_king_level/5:
                unit.add_ability("shieldwall", 0.5, temporary=True)
            if random.random() < Durin_dwarf_king_level/3:
                unit.add_ability("deflect", 1.5, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{durin.display_name} fortified {round(Durin_dwarf_king_level*3.5)} dwarves!!",
            )
    
@on_turn_start("Thorin_dwarf_king")
def Thorin_dwarf_king(ctx:CombatContext):
    Thorin, Thorin_dwarf_king_level = setup_ability(ctx, "Thorin_dwarf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Thorin_dwarf_king_level*2:
            break
        if unit.inherits == "MountainDwarf":
            unit.power += random.randint(1, 2)
            unit.armor += 1
            if random.random() < Thorin_dwarf_king_level/8:
                unit.add_ability("revenge", 0.5, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{Thorin.display_name} fortified {round(Thorin_dwarf_king_level*3.5)} dwarves!!",
            )
    
@on_turn_start("Dain_formation_head")
def Dain_formation_head(ctx:CombatContext):
    dain, Dain_formation_head_level = setup_ability(ctx, "Dain_formation_head", unit=ctx.unit)
    count = 0
    if not dain.formation_id[1]:
        return None
    for unit in ctx.friendly_team:
        if unit.formation_id[1] == dain.formation_id[1]:
            unit.armor += Dain_formation_head_level*0.7
            unit.power += Dain_formation_head_level*0.7
            if random.random() < Dain_formation_head_level/10:
                unit.add_ability("shieldwall", 1, temporary=True)
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{dain.display_name} fortified his {dain.formation_id[0].replace("_", " ")}!!",
            )
    
@on_turn_start("Hurin_last_stand")
def Hurin_last_stand(ctx:CombatContext):
    Hurin, Hurin_last_stand_level = setup_ability(ctx, "Hurin_last_stand", unit=ctx.unit)
    if Hurin.health < round(Hurin.max_health/10):
        Hurin.power += Hurin_last_stand_level
        Hurin.accuracy += 1
        if random.random() < Hurin_last_stand_level/10:
            Hurin.attacks += 1
        Hurin.armor += Hurin_last_stand_level/2
        Hurin.add_ability("deflect", Hurin_last_stand_level/10, True)
        Hurin.add_ability("thorns", Hurin_last_stand_level/10, True)
        add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{Hurin.display_name} takes a last stand!!",
                )
    if len(ctx.friendly_team) * 5 < len(ctx.enemy_team):
        count = 0
        for unit in ctx.friendly_team:
            if count >= Hurin_last_stand_level*3:
                break
            unit.armor += Hurin_last_stand_level/2
            unit.health += 1
            count += 1
        add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{Hurin.display_name} fortified {round(Hurin_last_stand_level*3.5)} outnumbered men!!",
                )

@on_attack("Bard_black_arrow")
def Bard_black_arrow(ctx:CombatContext):
    bard, target, Bard_black_arrow_level = setup_ability(ctx, "Bard_black_arrow")
    if bard.has_attacked == 0:
        ctx.value += target.armor/(5-Bard_black_arrow_level)

@on_hit("Bard_black_arrow")
def Bard_black_arrow(ctx:CombatContext):
    bard, target, Bard_black_arrow_level = setup_ability(ctx, "Bard_black_arrow")
    if bard.has_attacked == 0 and target.value > 1000:
        ctx.value *= 1.4+Bard_black_arrow_level/10
    add_event(
                    ctx.round_logs,
                    ctx.round,
                    f"{bard.display_name} shot {target} with the Black Arrow!!",)

@on_turn_start("Witch-King_morgul_lord")
def Witch_King_morgul_lord(ctx:CombatContext):
    witch_king, Witch_King_morgul_lord_level = setup_ability(ctx, "Witch-King_morgul_lord", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Witch_King_morgul_lord_level*2:
            break
        if unit.top_inherits in ["BlackBeast", "Orc", "Ringwraith"]:
            unit.power += random.randint(1, 2)
            if random.random() < Witch_King_morgul_lord_level/15:
                unit.add_ability("dread", 0.8, temporary=True)
            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{witch_king.display_name} empowered {round(Witch_King_morgul_lord_level*3.5)} evil creatures!!",
            )
    
@on_turn_start("Witch_King_lord_of_the_nazgul")
def Witch_King_lord_of_the_nazgul(ctx:CombatContext):
    witch_king, level = setup_ability(ctx, "Witch_King_lord_of_the_nazgul", unit=ctx.unit)

    affected = 0
    for unit in ctx.enemy_team:
        if affected >= level * 2:
            break

        resist = unit.value * 0.0005
        if random.random() < (level / 8) - resist:
            unit.power = max(1, unit.power - 1)
            unit.accuracy = max(1, unit.accuracy - 1)
            affected += 1

    if affected:
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{witch_king.display_name} spread terror across the battlefield!!",
        )
    
@on_turn_start("WactcherOfTheWaters_tentacle_ambush")
def WactcherOfTheWaters_tentacle_ambush(ctx:CombatContext):
    WactcherOfTheWaters, level = setup_ability(ctx, "WactcherOfTheWaters_tentacle_ambush", unit=ctx.unit)

    if ctx.round % max(5 - round(level / 2), 2):
        return

    if not ctx.enemy_team:
        return

    victim = random.choice(list(ctx.enemy_team))

    victim.stunned_duration += round(level)

    if victim not in ctx.enemy_front:
        ctx.enemy_front.add(victim)

    victim.front_first += 3
    damage_unit(WactcherOfTheWaters, victim, level, ctx)

    add_event(
        ctx.round_logs,
        ctx.round,
        f"{WactcherOfTheWaters.display_name} dragged {victim.display_name} into its grasp!!",
    )

@on_turn_start("Beorn_bear_mode")
def Beorn_bear_mode(ctx:CombatContext):
    beorn, level = setup_ability(ctx, "Beorn_bear_mode", unit=ctx.unit)

    if beorn.health > beorn.max_health / 3:
        return

    if beorn.form == "bear":
        return
    
    beorn.form = "bear"

    beorn.max_health += level * 5
    beorn.health += level * 5
    beorn.power += level * 2
    beorn.attacks += 1
    beorn.add_ability("splash", level, True)
    beorn.add_ability("fear", level, True)

    add_event(
        ctx.round_logs,
        ctx.round,
        f"{beorn.display_name} transformed into a mighty bear!!",
    )

@on_attack("GreatEagle_flyover")
def GreatEagle_flyover(ctx:CombatContext):
    eagle, target, GreatEagle_flyover_level = setup_ability(ctx, "GreatEagle_flyover")
    if random.random() < GreatEagle_flyover_level/10:
        ctx.target = sorted(ctx.enemy_team, key= lambda unit: unit.value * (1 if unit.ranged else 0))[0]

@on_turn_start("GreatEagle_lord_of_the_skies")
def Great_Eagle_lord_of_the_skies(ctx:CombatContext):
    eagle, level = setup_ability(ctx, "Great_Eagle_lord_of_the_skies", unit=ctx.unit)

    if ctx.round % 4:
        return

    archers = [u for u in ctx.enemy_team if u.ranged]

    if archers:
        victim = max(archers, key=lambda x: x.value)
        victim.front_first += 4
        victim.stunned_duration += 1
        ctx.enemy_front.add(victim)

    add_event(
        ctx.round_logs,
        ctx.round,
        f"{eagle.display_name} swept across the battlefield!!",
    )

@on_turn_start("Thranduil_wood_elf_king")
def Thranduil_wood_elf_king(ctx:CombatContext):
    Thranduil, Thranduil_wood_elf_king_level = setup_ability(ctx, "Thranduil_wood_elf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Thranduil_wood_elf_king_level*2.5:
            break
        if unit.inherits == "WoodElf":
            unit.accuracy += random.randint(1, max(round(Thranduil_wood_elf_king_level), 2))
            if unit.ranged:
                unit.range += 0.5

            if random.random() < Thranduil_wood_elf_king_level/7:
                unit.add_ability("pierce", 1, temporary=True)
            if random.random() < Thranduil_wood_elf_king_level/10:
                unit.add_ability("disengage", 1, temporary=True)

            count += 1
    add_event(
                ctx.round_logs,
                ctx.round,
                f"{Thranduil.display_name} inspired {round(Thranduil_wood_elf_king_level*3.5)} wood elves!!",
            )
    
@on_hit("blank")
def blank(ctx:CombatContext):
    attacker, target, blank_level = setup_ability(ctx, "blank")

@on_hit("defender:blank")
def blank(ctx:CombatContext):
    attacker, target, blank_level = setup_ability(ctx, "blank", defender=True)

@on_turn_start("blank")
def blank(ctx:CombatContext):
    unit, blank_level = setup_ability(ctx, "blank", unit=ctx.unit)

@on_attack("defender:Thranduil_elven_grace")
def Thranduil_elven_grace(ctx:CombatContext):
    attacker, thranduil, Thranduil_elven_grace_level = setup_ability(ctx, "Thranduil_elven_grace", defender=True)
    ctx.value -= Thranduil_elven_grace_level

@on_attack("defender:Legolas_elven_grace")
def Thranduil_elven_grace(ctx:CombatContext):
    attacker, legolas, Legolas_elven_grace_level = setup_ability(ctx, "Legolas_elven_grace", defender=True)
    ctx.value -= Legolas_elven_grace_level

@on_turn_start("Saruman_voice_of_saruman")
def Saruman_voice_of_saruman(ctx:CombatContext):
    saruman, level = setup_ability(ctx, "Saruman_voice_of_saruman", unit=ctx.unit)


    candidates = [u for u in ctx.enemy_front if u.level_value < 700 and u.health > 0 and u not in ctx.enemy_dead]

    if candidates:
        victim = random.choice(candidates)

        if random.random() < level / 5:
            ctx.enemy_front.discard(victim)
            ctx.enemy_team.discard(victim)
            ctx.friendly_front.add(victim)
            ctx.friendly_team.add(victim)

            if "Saruman" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Saruman.wav", no_overlap=True)

            add_event(
                ctx.round_logs,
                ctx.round,
                f"{victim.display_name} was seduced by the Voice of Saruman!!",
            )

@on_round_start("Volcano_erupt")
def Volcano_erupt(ctx:CombatContext):
    volcano, Volcano_erupt_level = setup_ability(ctx, "Volcano_erupt", unit=ctx.unit)
    create_num = random.randint(0, round(Volcano_erupt_level+1))
    new_units = ca.teamadd(set(), {"Meteor": create_num}, cre_dict)
    for meteor in new_units:
        meteor.front_first = 200
    ctx.friendly_team.update(new_units)

@on_turn_start("Balrog_Flame_and_Shadow")
def Balrog_Flame_and_Shadow(ctx:CombatContext):
    balrog, level = setup_ability(ctx, "Balrog_Flame_and_Shadow", unit=ctx.unit)
    shadow_abilities = ["assassinate", "fear", "deflect"]
    flame_abilities = ["splash", "burn"]
    
    # Initialize
    if not balrog.form:
        balrog.form = "flame"
        swicth_abilities(balrog, level, flame_abilities, shadow_abilities, (None, "flame"), False, "flame_form")
        balrog.next_shift = 3

    hp = balrog.health / balrog.max_health

    # Escalation
    if hp > 0.70:
        interval = 3
    elif hp > 0.30:
        interval = 2
    else:
        interval = 1

    

    # Time to switch?
    if ctx.round >= balrog.next_shift:

        if balrog.form == "flame":
            balrog.form = "shadow"
            swicth_abilities(balrog, level, shadow_abilities, flame_abilities, ("fire", "necrotic"), "flame_form", "shadow_form")
            balrog.armor += 1.5
            if "Balrog_shadow" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Balrog_shadow.wav", no_overlap=True)
            add_event(
                ctx.round_logs,
                ctx.round,
                f"Darkness engulfed {balrog.display_name}!!",
            )
        else:
            balrog.form = "flame"
            swicth_abilities(balrog, level, flame_abilities, shadow_abilities, ("necrotic", "fire"), "shadow_form", "flame_form")
            balrog.power += 2
            if "Balrog_flame" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Balrog_flame.wav", no_overlap=True)
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{balrog.display_name} erupted into living flame!!",
            )

        balrog.next_shift = ctx.round + interval

@on_turn_start("Legolas_master_of_weapons")
def Legolas_master_of_weapons(ctx: CombatContext):
    legolas, level = setup_ability(ctx, "Legolas_master_of_weapons", unit=ctx.unit)
    bow_abilities = ["pierce", "hunter", "headhunter"]
    knives_abilities = ["double_strike", "block", "execute"]
    desired = "bow"

    # Enemy is in melee with Legolas
    if legolas in ctx.friendly_front:
        desired = "knives"

    # Plenty of room to shoot
    elif len(ctx.enemy_front) >= 2:
        desired = "bow"

    # swicth from knives to bow
    if desired == "bow" and legolas.form == "knives":
        if "Legolas_bow" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_bow.wav", no_overlap=True)
        legolas.accuracy += 1
        legolas.ranged = True
        legolas.power += 1
        swicth_abilities(legolas, level, bow_abilities, knives_abilities)

    # swicth from bow to knives
    if desired == "knives" and legolas.form == "bow":
        if "Legolas_knives" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_knives.wav", no_overlap=True)
        legolas.ranged = False
        legolas.attacks += 1
        swicth_abilities(legolas, level, knives_abilities, bow_abilities)

    if desired != legolas.form:
        legolas.form = desired

        add_event(
            ctx.round_logs,
            ctx.round,
            f"{legolas.display_name} switched to his {desired}!!",
        )

@on_turn_start("Elladan_Elrohir")
def Elladan_Elrohir(ctx: CombatContext):
    character, level = setup_ability(ctx, "Elladan_Elrohir", unit=ctx.unit)
    bow_abilities = ["pierce", "hunter", "headhunter", "heal_elite", "disengage", "assassinate"]
    sword_abilities = ["chain_attack", "block", "execute", "duelist", "crit", "armor_break"]

    try:
        elladan = next(iter(char for char in ctx.friendly_team if char.key == "Elladan"))
        elrohir = next(iter(char for char in ctx.friendly_team if char.key == "Elrohir"))
    except Exception:
        return None

    def bow_to_sword(elf):
        if "Legolas_knives" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_knives.wav", no_overlap=True)
        elf.ranged = False
        elf.attacks += 1
        elf.attack_counter += 1
        elf.armor += 1
        elf.power += 2
        elf.accuracy -= 3
        elf.form = "sword"
        swicth_abilities(elf, level, sword_abilities, bow_abilities)

    def sword_to_bow(elf):
        if "Legolas_bow" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_bow.wav", no_overlap=True)
        elf.accuracy += 3
        elf.ranged = True
        elf.health = min(elf.max_health, round(elf.health*1.15))
        elf.attacks -= 1
        elf.armor -= 1
        elf.power -= 2
        elf.form = "bow"
        swicth_abilities(elf, level, bow_abilities, sword_abilities)

    if random.random() < 0.3+level/10:
        if elladan.form == "sword":
            bow_to_sword(elrohir)
            sword_to_bow(elladan)
        else:
            sword_to_bow(elrohir)
            bow_to_sword(elladan)

        add_event(ctx.round_logs,ctx.round,
                    f"{elladan.display_name} and {elrohir.display_name} switched weapons!!")