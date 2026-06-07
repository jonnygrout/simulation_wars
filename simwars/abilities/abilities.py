import random
from simwars.combat.battle_narration import add_event
import simwars.model.crea_asbly as ca
from simwars.model.real_creatures import cre_dict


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

        if func:
            func(ctx)


ON_ATTACK = {}
ON_HIT = {}
ON_KILL = {}
ON_TURN_START = {}


def on_attack(name):
    def decorator(func):
        ON_ATTACK[name] = func
        return func

    return decorator


def on_hit(name):
    def decorator(func):
        ON_HIT[name] = func
        return func

    return decorator


def on_kill(name):
    def decorator(func):
        ON_KILL[name] = func
        return func

    return decorator


def on_turn_start(name):
    def decorator(func):
        ON_TURN_START[name] = func
        return func

    return decorator


class CombatContext:
    def __init__(
        self,
        attacker,
        target,
        value,
        atk_dead,
        tar_dead,
        enemy_team,
        friendly_team,
        round_logs,
        rond,
        is_cleave=False,
        unit=False,
    ):

        self.attacker = attacker
        self.target = target
        self.value = value
        # value is damage or hit chance, depending on when it is called
        self.atk_dead = atk_dead
        self.tar_dead = tar_dead
        self.enemy_team = enemy_team
        self.friendly_team = friendly_team
        self.round_logs = round_logs
        self.round = rond
        self.is_cleave = is_cleave
        self.unit = unit


def apply_on_hit(
    attacker,
    target,
    adamage,
    atk_dead,
    tar_dead,
    enemy_team,
    friendly_team,
    round_logs,
    rond,
    is_cleave=False,
):

    ctx = CombatContext(
        attacker,
        target,
        adamage,
        atk_dead,
        tar_dead,
        enemy_team,
        friendly_team,
        round_logs,
        rond,
        is_cleave,
    )

    ability_runner(attacker, ctx, ON_HIT)
    ability_runner(target, ctx, ON_HIT, defender=True)
    return ctx.value, ctx.atk_dead, ctx.tar_dead


def apply_on_attack(
    attacker,
    target,
    hit_chance,
    atk_dead,
    tar_dead,
    enemy_team,
    friendly_team,
    round_logs,
    rond,
    is_cleave=False,
):

    ctx = CombatContext(
        attacker,
        target,
        hit_chance,
        atk_dead,
        tar_dead,
        enemy_team,
        friendly_team,
        round_logs,
        rond,
        is_cleave,
    )

    ability_runner(attacker, ctx, ON_ATTACK)
    ability_runner(target, ctx, ON_ATTACK, defender=True)
    return ctx.value, ctx.atk_dead, ctx.tar_dead


def apply_on_turn_start(unit, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond):

    ctx = CombatContext(
        None,
        None,
        None,
        atk_dead,
        tar_dead,
        enemy_team,
        friendly_team,
        round_logs,
        rond,
        None,
        unit=unit,
    )

    stun = False
    ability_runner(unit, ctx, ON_TURN_START, unit=True)
    unit.chained = False
    if unit.stunned_duration > 0 and "focus" not in unit.abilities:
        unit.stunned_duration -= 1
        unit.stunned = True
        stun = True
    else:
        unit.stunned = False
    return stun, ctx.atk_dead, ctx.tar_dead


def apply_on_kill(
    attacker, target, atk_dead, tar_dead, enemy_team, friendly_team, round_logs, rond
):

    ctx = CombatContext(
        attacker,
        target,
        None,
        atk_dead,
        tar_dead,
        enemy_team,
        friendly_team,
        round_logs,
        rond,
    )

    ability_runner(attacker, ctx, ON_KILL)
    ability_runner(target, ctx, ON_KILL, defender=True)
    return ctx.atk_dead, ctx.tar_dead


@on_attack("pierce")
def pierce(ctx):
    attacker, target, pierce_level = setup_ability(ctx, "pierce")
    ctx.value += target.armor / (8 - pierce_level) + attacker.synergies["armor_ignore_bonus"]


@on_attack("hunter")
def hunter_target(ctx):
    _attacker, target, hunter_level = setup_ability(ctx, "hunter")
    if target.health < target.max_health:
        ctx.value += hunter_level + 1


@on_attack("assassinate")
def assassinate_target(ctx):
    _attacker, _target, assassinate_level = setup_ability(ctx, "assassinate")
    if random.random() < 0.2 + assassinate_level / 7:
        targets = [x for x in ctx.enemy_team if x.health > 0]
        if targets:
            ctx.target = max(targets, key=lambda u: (u.value * 1.2) / (u.health * u.armor * 0.8))


@on_attack("duelist")
def duelist_target(ctx):
    attacker, _target, duelist_level = setup_ability(ctx, "duelist")
    if len(ctx.enemy_team) < 3 + duelist_level * 3:
        ctx.value += 1 + duelist_level + attacker.synergies["duelist_accuracy_bonus"]


@on_attack("defender:deflect")
def deflect(ctx):
    attacker, _target, deflect_level = setup_ability(ctx, "deflect", defender=True)
    if attacker.ranged is True:
        ctx.value -= round(deflect_level*attacker.synergies["anti_ranged_bonus"])


@on_kill("soul_harvest")
def soul_harvest(ctx):
    attacker, _target, soul_harvest_level = setup_ability(ctx, "soul_harvest")
    attacker.health = min(
        attacker.health + soul_harvest_level + attacker.synergies["kill_heal_bonus"],
        attacker.max_health,
    )


@on_kill("defender:reincarnate")
def reincarnate(ctx):
    _attacker, target, reincarnate_level = setup_ability(ctx, "reincarnate", defender=True)
    if target.reincarnated is True:
        return
    ctx.tar_dead.remove(target)
    target.health = target.max_health / (max(6 - reincarnate_level, 1)) + target.synergies["rebirth_health_bonus"]
    if random.random() > 0.15+reincarnate_level/10:
        target.reincarnated = True
    add_event(
        ctx.round_logs,
        ctx.round,
        f"{target.display_name} reincarnated and came back to life at {target.health} health!!",
    )

@on_kill("defender:terror")
def terror(ctx):
    _attacker, target, terror_level = setup_ability(ctx, "terror", defender=True)
    for i, unit in enumerate(ctx.friendly_team):
        if i >= 2 + terror_level * 3 + target.synergies["mass_control_bonus"] + target.synergies["death_terror_bonus"]:
            break
        unit.stunned_duration = 1 + round(terror_level / 2.5)+ target.synergies["terror_duration_bonus"]
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} terrified the enemies as he died!!",
        )


@on_kill("chain_attack")
def chain_attack(ctx):
    attacker, _target, chain_attack_level = setup_ability(ctx, "chain_attack")
    if attacker.chained is False and random.random() < 0.5 + chain_attack_level / 10:
        attacker.attack_counter += 1 + attacker.synergies["chain_target_bonus"]
        if random.random() > 0.1 + chain_attack_level / 8 + attacker.synergies["cascade_bonus"]:
            attacker.chained = True


@on_kill("defender:explode")
def explode(ctx):
    _attacker, target, explode_level = setup_ability(ctx, "explode", defender=True)
    dam_count = 0
    damage = 2 + round(explode_level * 1.75, 1)
    hit_total = random.randint(1, 5) + explode_level + target.synergies["explosion_radius_bonus"] + target.synergies["death_terror_bonus"]

    for i, unit in enumerate(ctx.friendly_team):

        if i >= hit_total:
            break

        unit.health -= damage
        dam_count += damage

        if unit.health <= 0:
            ctx.atk_dead.add(unit)
            target.kills += 1
    if dam_count > 15:
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} exploded violently, dealing {damage} damage!!",
        )


@on_kill("dread")
def dread(ctx):
    attacker, _target, dread_level = setup_ability(ctx, "dread")
    stun_count = 0
    for x in ctx.enemy_team:
        stun_count += 1
        if stun_count == 3 + dread_level * 2 + attacker.synergies["mass_control_bonus"]:
            break
        x.stunned_duration = 1 + round(dread_level / 3) + attacker.synergies["terror_duration_bonus"]
    if stun_count >= 8:
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{attacker.display_name} struck dread into {stun_count} enemies hearts!!",
        )


@on_hit("charge")
def charge(ctx):
    attacker, _target, charge_level = setup_ability(ctx, "charge")
    if ctx.round % 5 == 0 or random.random() < 0.08 + charge_level / 7.5:
        ctx.value *= 1 + charge_level / 5 + attacker.synergies["opening_burst_bonus"] + attacker.synergies["momentum_bonus"]

@on_hit("self_destruct")
def self_destruct(ctx):
    attacker, _target, self_destruct_level = setup_ability(ctx, "self_destruct")
    attacker.health = 0
    ctx.atk_dead.add(attacker)
    ctx.value *= 0.2+self_destruct_level/10

@on_hit("hunter")
def hunter_attack(ctx):
    attacker, target, hunter_level = setup_ability(ctx, "hunter")
    if target.health < target.max_health:
        ctx.value *= 0.9 + hunter_level / 5 + attacker.synergies["wounded_target_bonus"]


@on_hit("lifesteal")
def lifesteal(ctx):
    attacker, target, lifesteal_level = setup_ability(ctx, "lifesteal")
    if random.random() < 0.35 + lifesteal_level / 10:
        mul = 0.1 + lifesteal_level / 7 + attacker.synergies["lifesteal_multiplier_bonus"]
        heal = int(min(ctx.value, target.health) * mul)
        heal += attacker.synergies["berserk_heal_bonus"]
        attacker.health = min(attacker.max_health, attacker.health + heal)
        ctx.value -= round(max(heal / (3 + lifesteal_level / 2.5), 1))
        if heal >= 10 or attacker.health - heal < 5:
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} healed for {heal}!!",
            )


@on_hit("duelist")
def duelist_attack(ctx):
    attacker, _target, duelist_level = setup_ability(ctx, "duelist")
    if len(ctx.enemy_team) < 4 + duelist_level * 2:
        ctx.value *= 1.3 + duelist_level / 5 + attacker.synergies["elite_damage_bonus"]
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{attacker.display_name}'s skill at dueling comes to bear!!",
        )


@on_hit("headhunter")
def headhunter(ctx):
    attacker, target, headhunter_level = setup_ability(ctx, "headhunter")
    sorted_units = sorted(ctx.enemy_team, key=lambda u: u.level * 5 + u.value, reverse=True)
    # top level% are elites
    cutoff = max(1, round(int(len(sorted_units) * headhunter_level / 10)))
    head = set(sorted_units[:cutoff])
    if target in head:
        ctx.value *= 1.2 + headhunter_level / 5 + attacker.synergies["priority_damage_bonus"]


@on_hit("stun")
def stun(ctx):
    attacker, target, stun_level = setup_ability(ctx, "stun")
    if random.random() < 0.13 + stun_level / 7 + attacker.synergies["control_chance_bonus"]:
        target.stunned_duration = max(round(stun_level / 2), 1)


@on_hit("defender:fear")
def fear(ctx):
    attacker, target, fear_level = setup_ability(ctx, "fear", defender=True)
    if random.random() < 0.1 + fear_level / 10 + target.synergies["control_chance_bonus"]:
        attacker.stunned_duration = 1
        ctx.value = round(ctx.value * (0.9 - fear_level / 7.5))


@on_hit("crit")
def crit(ctx):
    attacker, _target, crit_level = setup_ability(ctx, "crit")
    crit_damage = 1.35 + crit_level / 5 + attacker.synergies["crit_multiplier_bonus"]
    if random.random() < 0.1 + crit_level / 10:
        ctx.value = int(ctx.value * crit_damage)


@on_hit("execute")
def execute(ctx):
    attacker, target, execute_level = setup_ability(ctx, "execute")
    execute_damage = ctx.value * (
        1.1 + execute_level / 8 + attacker.synergies["execute_threshold_bonus"] + attacker.synergies["execution_bonus"]
    )
    if ctx.value < target.health < execute_damage and random.random() < 0.45 + execute_level / 10:
        ctx.value = min(int(execute_damage), target.health)


@on_hit("armor_break")
def armor_break(ctx):
    attacker, target, armor_break_level = setup_ability(ctx, "armor_break")
    target.armor = max(
        0,
        target.armor
        - (
            armor_break_level
            + attacker.synergies["debuff_stack_bonus"]
            + attacker.synergies["armor_shred_bonus"]
        ),
    )


@on_hit("slow")
def slow(ctx):
    _attacker, target, slow_level = setup_ability(ctx, "slow")
    target.accuracy = max(0, target.accuracy - slow_level)


@on_hit("cripple")
def cripple(ctx):
    attacker, target, cripple_level = setup_ability(ctx, "cripple")
    target.power = max(1, target.power - (cripple_level + attacker.synergies["debuff_stack_bonus"]))


@on_hit("splash")
def splash(ctx):
    attacker, target, splash_level = setup_ability(ctx, "splash")
    if random.random() < 0.2 + splash_level / 10:
        hit_count = 0
        for enemy in ctx.enemy_team:
            if hit_count == 1 + splash_level:
                break
            if enemy != target and enemy not in ctx.tar_dead and enemy.health > 0:
                enemy.health -= round(ctx.value * splash_level / 11)
                if enemy.health <= 0:
                    attacker.kills += 1
                    ctx.tar_dead.add(enemy)
                    ctx.atk_dead, ctx.tar_dead = apply_on_kill(
                        attacker,
                        target,
                        ctx.atk_dead,
                        ctx.tar_dead,
                        ctx.enemy_team,
                        ctx.friendly_team,
                        ctx.round_logs,
                        ctx.round,
                    )
                hit_count += 1


@on_hit("defender:berserk")
def berserk(ctx):
    _attacker, target, berserk_level = setup_ability(ctx, "berserk", defender=True)
    if random.random() < 0.35 + berserk_level / 7:
        target.attack_counter += (
            1 + round(berserk_level / 4) + target.synergies["berserk_attack_bonus"]
        )


@on_hit("defender:block")
def block(ctx):
    _attacker, target, block_level = setup_ability(ctx, "block", defender=True)
    if random.random() < 0.15 + block_level / 7 + target.synergies["block_bonus"]+ target.synergies["fortified_block_bonus"]:
        ctx.value = int(ctx.value * (0.63 - block_level / 10))


@on_hit("defender:thorns")
def thorns(ctx):
    attacker, target, thorns_level = setup_ability(ctx, "thorns", defender=True)
    if attacker.ranged is False:
        attacker.health -= round(ctx.value * thorns_level / 5)
        if attacker.health <= 0:
            target.kills += 1
            ctx.atk_dead.add(attacker)
            ctx.atk_dead, ctx.tar_dead = apply_on_kill(
                attacker,
                target,
                ctx.atk_dead,
                ctx.tar_dead,
                ctx.enemy_team,
                ctx.friendly_team,
                ctx.round_logs,
                ctx.round,
            )
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} was killed by {target.display_name}'s thorns!!",
            )


@on_hit("defender:unyielding")
def unyielding(ctx):
    _attacker, target, unyielding_level = setup_ability(ctx, "unyielding", defender=True)
    if ctx.value >= target.health and random.random() < 0.3 + unyielding_level / 7:
        ctx.value = target.health + 1 - unyielding_level * 2 + target.synergies["last_stand_bonus"]
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} barly survived because he was unyielding!!",
        )


@on_hit("defender:revenge")
def revenge(ctx):
    attacker, target, revenge_level = setup_ability(ctx, "revenge", defender=True)
    if random.random() < 0.65 + revenge_level / 6:
        target.power += (
            1
            + round(revenge_level / 2.5)
            + target.synergies["revenge_power_bonus"]
            + target.synergies["rage_scaling_bonus"]
        )
        target.power = min(target.power, target.max_power + 5 + revenge_level)
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{target.display_name} got hit by {attacker.display_name}, and will seek revenge!!",
        )


@on_hit("assassinate")
def assassinate_attack(ctx):
    attacker, target, assassinate_level = setup_ability(ctx, "assassinate")
    if target.value == max([x.value for x in ctx.enemy_team]):
        ctx.value = round(
            ctx.value * (1 + assassinate_level / 12 + attacker.synergies["priority_damage_bonus"]) + attacker.synergies["assassin_crit_bonus"],
            1,
        )
        if ctx.value > target.health:
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} assassinated {target.display_name}, doing {ctx.value} damage!!",
            )


@on_turn_start("necromancy")
def necromancy(ctx):
    _unit, necromancy_level = setup_ability(ctx, "necromancy", unit=ctx.unit)
    if random.random() < 0.1 + necromancy_level / 7:
        new_units = ca.teamadd(set(), {"UndeadSlave": 1}, cre_dict)
        ctx.friendly_team.update(new_units)


@on_turn_start("double_strike")
def double_strike(ctx):
    unit, double_strike_level = setup_ability(ctx, "double_strike", unit=ctx.unit)
    if (
        random.random()
        < 0.1
        + double_strike_level / 10
        + unit.synergies["extra_attack_chance_bonus"]
        + unit.synergies["combo_attack_bonus"]
    ):
        unit.attack_counter += 1 + round(double_strike_level / 7)


@on_turn_start("regenerate")
def regenerate(ctx):
    unit, regenerate_level = setup_ability(ctx, "regenerate", unit=ctx.unit)
    unit.health = min(
        unit.max_health,
        round(
            unit.health + 0.9 + regenerate_level / 1.25 + unit.synergies["survival_heal_bonus"],
            1,
        ),
    )


@on_turn_start("disengage")
def disengage(ctx):
    unit, disengage_level = setup_ability(ctx, "disengage", unit=ctx.unit)
    if (
        unit.health / unit.max_health < 0.3
        and len(ctx.friendly_team) > 11 - disengage_level
        and unit in ctx.friendly_team
    ):
        ctx.friendly_team.remove(unit)
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{unit.display_name} was wounded, but retreated to the back lines!!",
        )


@on_turn_start("warcry")
def warcry(ctx):
    unit, warcry_level = setup_ability(ctx, "warcry", unit=ctx.unit)
    if ctx.round % (4-unit.synergies["command_bonus"]) == 1:
        units_affected = 0
        total_units = 2 + round(warcry_level*2)
        for x in ctx.friendly_team:
            units_affected += 1
            if units_affected == total_units:
                break
            if x == unit:
                continue
            x.attack_counter += 1 + unit.synergies["frontline_buff_bonus"]
            if warcry_level >= 2:
                x.stunned_duration = max(x.stunned_duration - 1, 0)
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{unit.display_name} let out an inspiring battle cry to {units_affected} of his allies!!",
        )


@on_turn_start("shieldwall")
def shieldwall(ctx):
    unit, shieldwall_level = setup_ability(ctx, "shieldwall", unit=ctx.unit)
    if ctx.round % 3 == 1:
        shieldwall_level = unit.abilities.get("shieldwall")
        units_affected = 0
        total_units = 3 + shieldwall_level * 2 + unit.synergies["formation_defense_bonus"]
        for x in ctx.friendly_team:
            units_affected += 1
            if units_affected == total_units:
                break
            if x == unit:
                continue
            x.armor += 1 + unit.synergies["fortification_bonus"]
            x.armor = min(
                    x.armor,
                    x.max_armor + round(shieldwall_level / 2) + 2
                )
        add_event(
            ctx.round_logs,
            ctx.round,
            f"{unit.display_name} reinforced {units_affected} of his allies!!",
        )


@on_turn_start("fortify")
def fortify(ctx):
    unit, fortify_level = setup_ability(ctx, "fortify", unit=ctx.unit)

    if ctx.round % round(9 - fortify_level) == 0:
        unit.armor += 1 + round(fortify_level / 9)
    unit.armor = min(unit.armor, unit.max_armor+fortify_level+1)


@on_turn_start("banner")
def banner(ctx):
    unit, banner_level = setup_ability(ctx, "banner", unit=ctx.unit)

    if ctx.round % round(8 - banner_level) == 0:
        affected = 0

        for ally in ctx.friendly_team:
            if ally == unit:
                continue

            ally.accuracy += 1 + unit.synergies["discipline_bonus"]
            affected += 1

            if affected >= 2 + round(banner_level):
                break


@on_turn_start("formation_break")
def formation_break(ctx):
    unit, formation_break_level = setup_ability(ctx, "formation_break", unit=ctx.unit)
    if ctx.round % 3 == 1:
        formation_break_level = unit.abilities.get("formation_break")
        taken = round(
            min(
                len(ctx.enemy_team) - (10 - formation_break_level),
                2 + unit.synergies["formation_panic_bonus"] + formation_break_level * 2 + unit.synergies["rout_bonus"],
            )
        )
        if taken > 0:
            scared = random.sample(list(ctx.enemy_team), min(taken, len(ctx.enemy_team)))
            for x in scared:
                ctx.enemy_team.remove(x)
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{unit.display_name} frightened his enemies, and {taken} enemies broke and fled!!",
            )


@on_hit("cleave")
def cleave(ctx):
    if not ctx.is_cleave and len(ctx.enemy_team) > 1:
        attacker, target, cleave_level = setup_ability(ctx, "cleave")
        hit_count_limit = round(1 + cleave_level * 1.5 + attacker.synergies["cleave_targets_bonus"])
        remaining_damage = attacker.power
        hit_count = 0
        old_killed_count = attacker.kills
        for target in ctx.enemy_team:
            if target in ctx.tar_dead or target.health <= 0 or target == ctx.target:
                continue
            if remaining_damage <= 0 or hit_count == hit_count_limit:
                break
            ctx.value = random.randint(round(2 + cleave_level * 1.25), 16) + attacker.accuracy
            ctx.value, ctx.atk_dead, ctx.tar_dead = apply_on_attack(
                attacker,
                target,
                ctx.value,
                ctx.atk_dead,
                ctx.tar_dead,
                ctx.enemy_team,
                ctx.friendly_team,
                ctx.round_logs,
                ctx.round,
                is_cleave=True,
            )
            if ctx.value >= target.armor:
                dealt = min(target.health, remaining_damage)
                dealt, ctx.atk_dead, ctx.tar_dead = apply_on_hit(
                    attacker,
                    target,
                    dealt,
                    ctx.atk_dead,
                    ctx.tar_dead,
                    ctx.enemy_team,
                    ctx.friendly_team,
                    ctx.round_logs,
                    ctx.round,
                    is_cleave=True,
                )

                target.health -= dealt
                remaining_damage -= dealt

                if target.health <= 0:
                    attacker.kills += 1
                    ctx.tar_dead.add(target)
                    ctx.atk_dead, ctx.tar_dead = apply_on_kill(
                        attacker,
                        target,
                        ctx.atk_dead,
                        ctx.tar_dead,
                        ctx.enemy_team,
                        ctx.friendly_team,
                        ctx.round_logs,
                        ctx.round,
                    )
                hit_count += 1
            else:
                remaining_damage -= round(remaining_damage / 4 + cleave_level)
        killed = attacker.kills - old_killed_count
        if cleave_level > 2 and killed > 5:
            add_event(
                ctx.round_logs,
                ctx.round,
                f"{attacker.display_name} cleaved through the front lines, killing {killed} enemies!!",
            )
        return remaining_damage, ctx.atk_dead, ctx.tar_dead
