# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

from dataclasses import dataclass, field
from simwars.combat.battle_plotting import init_plot_state, update_plots, final_plots
import time
import random
from simwars.model import levels
from collections import defaultdict
from simwars.combat.battle_narration import add_event, summarize_round, build_narrative
from simwars.abilities.abilities import (
    apply_on_hit,
    apply_on_turn_start,
    apply_on_attack,
    apply_on_kill,
    apply_on_round_start,
)
from simwars.abilities.register import ON_ROUND_START, ON_TURN_START, ON_ATTACK, ON_HIT, ON_KILL
from simwars.combat.frontlines import compute_frontlines, assemble_fronts, fix_fronts
from simwars.campaign.rewards import grant_battle_xp
from random import uniform
from simwars.combat.battle_titles import on_kill_titles, on_round_end_titles, on_battle_end_titles
from simwars.sounds.sound_manager import creature_battle_sounds, finish_audio


@dataclass
class CombatStatus:
    round_num: int
    round_logs: dict
    damage_events: list
    narration: bool
    chokepoint: int|None
    random_stuff: bool
    titles: bool


@dataclass
class TeamState:
    units: set
    frontline: set
    dead: set
    only_ranged: bool
    formation_bonus: int = 1
    ambushed: int = 0
    damages: list = field(default_factory=list)
    chasing: bool = False
    dead_cashe:int = 0
    heal_pri:list = None

    def __init__(self, units: set, frontline: set, dead: set, formation_bonus: int = 1, ambushed: int = 0):
        self.units = units
        self.frontline = frontline
        self.dead = dead
        self.formation_bonus = formation_bonus
        self.ambushed = ambushed
        self.damages = []
        self.heal_pri = []
        self.only_ranged = bool(not self.melee and self.ranged)
        self.power_sorted = sorted(self.units,key=lambda u: u.level_value, reverse=True)

    @property
    def ranged(self):
        return any(unit.ranged for unit in self.units)

    @property
    def healing_priority(self):
        if len(self.dead) != self.dead_cashe:
            self.dead_cashe = len(self.dead)
            self.heal_pri = sorted(self.units, key=lambda u: (u.value / 100) * (1-(u.health/max(1, u.max_health))), reverse=True)
        return self.heal_pri

    @property
    def teamfn(self):
        return len(self.frontline)

    @property
    def melee(self):
        try:
            return any(not unit.ranged for unit in self.units)
        except AttributeError:
            input(x for x in self.units if isinstance(x, set))

def team_num_to_round_print(team_num: int) -> int:
    x = 4.5 * team_num**0.4198
    return round(1.992 * x**0.522)


def start_turn(
    attacker, ateam: TeamState, dteam: TeamState, battle: CombatStatus
) -> None:
    attacker.chained = False
    attacker.started_turn = True
    if attacker in ateam.frontline:
        attacker.rounds_on_front += 1

    if attacker.stunned_duration > 0:
        attacker.stunned_duration -= max(1+attacker.abilities.get("focus", 0)-attacker.abilities.get("confusion", 0), 0.5)
        attacker.stunned = True
        attacker.attacked = True
        attacker.attack_counter = 0
    else:
        attacker.stunned = False

    for effect, damage_type in (
    ("burn", "fire"),
    ("poison", "poison"),):
        duration_attr = f"{effect}_duration"
        damage_attr = f"{effect}_damage"

        duration = getattr(attacker, duration_attr)
        base_damage = getattr(attacker, damage_attr)

        if duration > 0:
            resistance = attacker.abilities.get(f"resist_{damage_type}", 0)
            actual_damage = base_damage * max(0, 1 - resistance)

            attacker.health -= damage(None, attacker, actual_damage, damage_type)

            setattr(attacker, duration_attr, max(duration - 1, 0))

            if attacker.health <= 0:
                ateam.dead.add(attacker)
                ateam.units.discard(attacker)
                ateam.frontline.discard(attacker)
                return

        if getattr(attacker, duration_attr) == 0:
            setattr(attacker, damage_attr, 0)

    if attacker.flying_duration:
        attacker.flying_duration -= 1
        if attacker.flying_duration <= 0:
            attacker.health -= damage(None, attacker, attacker.flying_damage, "smash")
            attacker.flying_duration = 0
            if attacker.health <= 0:
                ateam.dead.add(attacker)
                ateam.units.discard(attacker)
                ateam.frontline.discard(attacker)
                return
        else:
            attacker.attacked = True
            attacker.attack_counter = 0
            


    if any(ability for ability in attacker._abilities if ability in ON_TURN_START):
        ateam.dead, dteam.dead = apply_on_turn_start(
            attacker, ateam, dteam, battle
        )
    return None

def sleep_time(am: int, multiplier: int = 1) -> None:
    time.sleep((50 / (am + 15)) * multiplier)

def unit_antis(at, de, dam):

    def check(unit, *tags):
        return any(True for x in tags if x in unit.tags)

    if check(at, "spearman", "pikeman") and check(de, "charge cavalry", "ranged cavalry"):
        dam *= 1.3
    if check(at, "archer", "crossbowman") and check(de, "spearman", "pikeman"):
        dam *= 1.2
    if check(at, "charge cavalry") and check(de, "archer", "crossbowman"):
        dam *= 1.2
    if check(at, "axeman") and check(de, "spearman", "swordsman"):
        dam *= 1.1
    return round(dam, 1)



def damage(attacker, defender, damage=False, damage_type=False) -> int:
    # randomizes damage
    if not damage:
        damage = attacker.power
    if not damage_type:
        damage_type = attacker.damage_type
    dam = random.uniform(min(round(damage * 0.75, 1), round(damage, 1)-1), max(round(damage * 1.25, 1), round(damage, 1)+1))
    # resistance and vurablility
    if damage_type and defender:
        if damage_type in defender.resist:
            dam = dam * 0.7
        if damage_type in defender.weak_to:
            dam = dam * 1.5
        if defender.stunned:
            dam *= 1.2
    if attacker and defender:
        dam = unit_antis(attacker, defender, dam)
    return dam


def check_dead(team: TeamState, guy=None) -> None:
    if guy:
        team.units.discard(guy)
        team.frontline.discard(guy)
    else:
        team.units -= team.dead
        team.frontline -= team.dead
    # if sum(x.kills for x in team.units) > 100:
    #     input("BROKEN!")
    for x in team.frontline:
        if x.health <= 0:
            print(
               f"Dead on frontline: {x.display_name}, Health: {x.health}, Marked dead: {x in team.dead}, In units: {x in team.units}"
            )
            team.units.discard(x)
    return None

def choose_combatants(team1:set, team2:set, specific1, specific2):
    # Choosing units to fight

    exceptions = {1: False, 2: False}

    def select(frontline, determiner, start):
        valid = False
        n = len(frontline)
        for i in range(len(frontline)):
            unit = frontline[(start + i) % n]
            if determiner(unit):
                valid = unit
                break
        return valid

    def choose_unit(team_units:set, def_frontline:list | None=None, threshold:int=0):
        frontline = list(team_units)
        if def_frontline:
            frontline = def_frontline
            start = 0
        else:
            start = random.randrange(len(frontline))
        valid = select(frontline, lambda unit: unit.health > 0 and (unit.attack_counter or not unit.attacked) and not unit.ranged and unit.towards_ranged >= threshold, start)
        problems = False
        if not valid:
            valid = select(frontline, lambda unit: unit.health > 0 and not unit.ranged, start)
            problems = "attacked"
        if not valid:
            valid = select(frontline, lambda unit: unit.health > 0, start)
            problems = "ranged"
        if not valid:
            problems = True
        return valid, problems

    if team1:
        unit_1, exceptions[1] = choose_unit(team1)

    if team2:
        unit_2, exceptions[2] = choose_unit(team2)


    if all(x.health <= 0 for x in team1) or all(x.health <= 0 for x in team2):
        return None, None, True

    # If one unit is ranged

    if sum(1 for item in exceptions.values() if item == "ranged") == 1:
        # If it is on team 1
        if exceptions[1] == "ranged":
            # If anyone on team 2 can reach anyone on team 1
            if max(x.towards_ranged for x in team2 if x.health > 0) >= min(x.range for x in team1 if x.health > 0):
                exceptions = {1: False, 2: False}
                unit_2, exceptions[2] = choose_unit(team2, sorted(team2, key= lambda x: x.towards_ranged, reverse=True), threshold=min(x.range for x in team1 if x.health > 0))
                unit_1, exceptions[1] = choose_unit(team1, sorted(team1, key= lambda x: x.range))
            else:
                exceptions[2] = "Can't Reach"
        # If it is on team 2
        else:
            # If anyone on team 1 can reach anyone on team 2
            if max(x.towards_ranged for x in team1) > min(x.range for x in team2):
                exceptions = {1: False, 2: False}
                unit_1, exceptions[1] = choose_unit(team1, sorted(team1, key= lambda x: x.towards_ranged, reverse=True), threshold=min(x.range for x in team2 if x.health > 0))
                unit_2, exceptions[2] = choose_unit(team2, sorted(team2, key= lambda x: x.range))
            else:
                exceptions[1] = "Can't Reach"

    if not unit_1 or not unit_2 or sum(1 for item in exceptions.values() if item) >= 2:
        return None, None, True

    # Specific units
    if specific1:
        unit_1 = specific1
    if specific2:
        unit_2 = specific2

    # setting attack ratios
    unit_1.attack_ratio = round(unit_1.attacks / max(unit_1.attacks, unit_2.attacks), 2)
    unit_2.attack_ratio = round(unit_2.attacks / max(unit_1.attacks, unit_2.attacks), 2)

    return unit_1, unit_2, False


def attack(
    attacker,
    defender,
    a_team: TeamState,
    d_team: TeamState,
    ranged: bool,
    battle: CombatStatus,
    ranged_size: int = 0,
) -> None:

    attacker.attacked = True
    attacker.attack_counter = max(0, attacker.attack_counter - 1)
    attacker.has_attacked += 1
    tdamage = 0
    if defender.health <= 0:
        return None
    if ranged is False:
        # 24 is the max armor
        needed_to_hit = defender.armor-attacker.accuracy+uniform(1, 3)
        extra_needed = round(max(needed_to_hit-19, 0))
        hit_chance = uniform(-10-round(extra_needed*1.25), 19+extra_needed) + attacker.accuracy
    else:
        # ranged chances, accuracy increases hit chance dramaticly, the more archers you have the slightly less accurate they are.
        bottom_chance = min(
            round(-20 + (3 * attacker.accuracy) - (6 * (ranged_size**0.4)), 1), 12
        )

        hit_chance = uniform(bottom_chance, 19)
    if attacker._abilities or defender._abilities:
        hit_chance, a_team.dead, d_team.dead = apply_on_attack(
            attacker,
            defender,
            hit_chance,
            a_team,
            d_team,
            battle
        )
    if hit_chance >= defender.armor:
        tdamage = damage(attacker, defender)
        if attacker._abilities or defender._abilities:
            tdamage, a_team.dead, d_team.dead = apply_on_hit(
                attacker,
                defender,
                tdamage,
                a_team,
                d_team,
                battle
            )

        attacker.battle_damage += max(min(defender.health, tdamage), 0)
        defender.health -= tdamage
        a_team.damages.append(tdamage)

        if defender.health <= 0 and defender not in d_team.dead:
            attacker.kills += 1
            d_team.dead.add(defender)
            a_team.dead, d_team.dead = apply_on_kill(
                attacker,
                defender,
                a_team,
                d_team,
                battle
            )
            on_kill_titles(attacker, defender, a_team, d_team, battle)
            if battle.narration:
                if defender.value > attacker.value * 20 + attacker.level * 200:
                    levels.level_up(attacker, 1)
                if defender.value + defender.level * 20 > 2500:
                    add_event(
                        battle.round_logs,
                        battle.round_num,
                        f"{defender.display_name} was slain by {attacker.display_name}.",
                    )
        if battle.narration:
            battle.damage_events.append(
                {
                    "attacker": attacker,
                    "defender": defender,
                    "damage": tdamage,
                    "kill": defender.health <= 0,
                    "abilities_triggered": attacker.his_stats["abi_trg_rnd"],
                }
            )

    return None


def melee_attack(
    team1: TeamState,
    team2: TeamState,
    battle: CombatStatus,
    specific_unit_1=False,
    specific_unit_2=False,
) -> None:

    unit_1, unit_2, finished = choose_combatants(team1.frontline, team2.frontline, specific_unit_1, specific_unit_2)
    if finished:
        return True

    # Starting units' turns

    if not unit_1.started_turn:
        start_turn(unit_1, team1, team2, battle)
    if not unit_2.started_turn:
        start_turn(unit_2, team2, team1, battle)

    # Engaged units should not have moved forward
    if not (unit_1.ranged or unit_2.ranged) and (unit_1.towards_ranged):
        unit_1.towards_ranged -= unit_1.speed
    if not (unit_2.ranged or unit_1.ranged) and (unit_2.towards_ranged):
        unit_2.towards_ranged -= unit_2.speed

    # Checking if they are in range (melee vs. ranged)
    if (unit_1.ranged and not unit_2.ranged and unit_2.towards_ranged < unit_1.range) or (unit_2.ranged and not unit_1.ranged and unit_1.towards_ranged < unit_2.range):
        return
    
    attack_order = [
            (unit_1, unit_2, team1, team2),
            (unit_2, unit_1, team2, team1)
        ]
    first = random.choice([1,2])
    if first == 2 and unit_2.initiative >= unit_1.initiative:
        attack_order.reverse()

    while True:
        # Checking if they are both still alive
        if unit_1.health <= 0 or unit_2.health <= 0:
            break
        # Checking if either has attacks left
        if not ((not unit_1.ranged and unit_1.attack_counter) or (not unit_2.ranged and unit_2.attack_counter)):
            break
        # Checking if they are on their own team
        if unit_1 not in team1.frontline or unit_2 not in team2.frontline:
            return False
        # Loading next attacks
        unit_1.attack_readiness += unit_1.attack_ratio + unit_1.initiative if unit_1.attacked == 0 else unit_1.attack_ratio
        unit_2.attack_readiness += unit_2.attack_ratio + unit_2.initiative if unit_2.attacked == 0 else unit_2.attack_ratio

        for attacker, defender, ateam, dteam in attack_order:
            if attacker.attack_readiness - attacker.has_attacked >= 0.5:
                if attacker.health > 0 and attacker.attack_counter and not attacker.ranged:
                    attack(attacker, defender, ateam, dteam, False, battle)

    return False


def ranged_team_attack(
    ateam: TeamState,
    dteam: TeamState,
    battle: CombatStatus,
) -> tuple[set, set]:
    returning = False
    arange = [x for x in ateam.units if x.ranged and x not in ateam.dead]
    if battle.round_num % 3 == 1:
        alive = [t for t in dteam.units if t.health > 0]
        if not alive:
            returning = True
    
              
    for attacker in arange:
        if battle.round_num % 3 != 1:
            continue
        start_turn(attacker, ateam, dteam, battle)
        attacker.reset_battle_round()

    if battle.round_num % 3 == 1 and len(arange) > 100:
        from collections import Counter
        arange_groups = Counter(x.name for x in arange)
        use_abilities = [*ON_ATTACK, *ON_HIT, *ON_KILL]
        for name, number in arange_groups.items():
            example = next(x for x in arange if x.name == name)
            name_units = [x for x in arange if x.name == name]
            if any(ability in use_abilities for ability in name_units[0].abilities):
                continue
            nm_attks = sum(x.attacks for x in name_units)

    for attacker in arange:
        if battle.round_num % 3 != 1:
            continue
        if returning:
            continue
        for _ in range(round(attacker.attacks)):
            if not alive:
                returning = True
                break
            target = random.choice(alive)
            while target not in dteam.units or target.health <= 0:
                alive.remove(target)
                if alive:
                    target = random.choice(alive)
                else:
                    returning = True
                    break

            if returning:
                break

            result = attack(attacker,target,ateam,dteam,True,battle,ranged_size=len(arange))
            if target.health <= 0:
                if target not in alive:
                    print("HelP!!")
                alive.remove(target)
    return None

damages = [
    "slash",
    "smash",
    "stab",
    "fire",
    "cold",
    "acid",
    "poison",
    "radiant",
    "necrotic",
    "thunder",
    "force",
]

# makes battle simulations for fantesy monsters
def simulate_battle(
    team_1: set,
    team_2: set,
    narration: bool = False,
    stats: bool = True,
    sleep: int = 1,
    xp: int = 0,
    Chokepoint= None,
    formation_1_bonus=1,
    formation_2_bonus=1,
    team_1_ambushed: int = 0,
    team_2_ambushed: int = 0,
    random_stuff: bool = False,
    unit_titles: bool = False
) -> tuple[set, set, frozenset, int, int, int, frozenset]:

    if not team_1 or not team_2:
        print("There was no contest\n")
        return (
        team_1,
        team_2,
        team_1,
        0,
        sum(x.health for x in team_1),
        sum(x.health for x in team_2),
        team_2,
    )
    battle = CombatStatus(
        round_logs=defaultdict(list),
        damage_events=[],
        narration=narration,
        round_num=0,
        chokepoint=Chokepoint,
        random_stuff=random_stuff,
        titles=unit_titles
    )

    team1 = TeamState(
        units=team_1,
        frontline= set(),
        dead=set(),
        formation_bonus=formation_1_bonus,
        ambushed=team_1_ambushed
    )

    team2 = TeamState(
        units=team_2,
        frontline= set(),
        dead=set(),
        formation_bonus=formation_2_bonus,
        ambushed=team_2_ambushed
    )

    # the actual battle
    team1_full = frozenset(x for x in team1.units)
    team2_full = frozenset(x for x in team2.units)
    team1_fullhealth = sum(x.health for x in team1.units)
    team2_fullhealth = sum(x.health for x in team2.units)
    team1.frontline, team2.frontline = assemble_fronts(team1, team2, Chokepoint=battle.chokepoint)
    war = True
    battle.round_num = 0
    if stats:
        plot_state = init_plot_state(team1.units, team2.units)

    battle.round_logs = defaultdict(list)
    no_kills = []
    broke = False

    while war is True:
        # for unit in team1.units:
        #     if (unit.power < 1 or unit.accuracy < 1) and not broke:
        #         #input(f"This May Be Broken\nRound {battle.round_num}")
        #         broke = True
        if unit_titles:
            creature_battle_sounds(team1.units)
            creature_battle_sounds(team2.units)
        if battle.narration:
            battle.damage_events = []
        team1.dead = set()
        team2.dead = set()
        if stats:
            update_plots(plot_state, team1.units, team2.units, team1.damages, team2.damages)
        battle.round_num += 1
        team1.damages = []
        team2.damages = []
        minfront = max(1, min(team1.teamfn, team2.teamfn))
        compute_frontlines(
             team1, team2, minfront, battle.chokepoint
        )
        t1fl = team1.teamfn
        t2fl = team2.teamfn

        round_start = set(ON_ROUND_START)

        for unit in list(team1.units):
            if unit._abilities.keys() & round_start:
                apply_on_round_start(unit, team1, team2, battle)

        for unit in list(team2.units):
            if unit._abilities.keys() & round_start:
                apply_on_round_start(unit, team2, team1, battle)

        if team1.ranged or team2.ranged:
            teams = (team2, team1) if battle.round_num % 2 == 0 else (team1, team2)
            if battle.round_num > team1.ambushed:
                ranged_team_attack(
                    teams[0],
                    teams[1],
                    battle,
                )

            if battle.round_num > team2.ambushed:
                ranged_team_attack(
                    teams[1],
                    teams[0],
                    battle,
                )

            check_dead(team1)
            check_dead(team2)
            if len(team1.frontline) < t1fl or len(team2.frontline) < t2fl:
                 team1.frontline = fix_fronts(team1, minfront, battle.chokepoint)
                 team2.frontline = fix_fronts(team2, minfront, battle.chokepoint)

        for unit in  team1.frontline |  team2.frontline:
            unit.reset_battle_round()

        if team1.melee or team2.melee:
            for x in  team1.frontline |  team2.frontline:
                if x.attack_counter == 0 and x.attacked is False:
                    input("WHAT!!!")

            if team1.teamfn > len([x for x in team1.units if not x.ranged]):
                team2.chasing = True
            if team2.teamfn > len([x for x in team2.units if not x.ranged]):
                team1.chasing = True

            while battle.round_num > max(team1.ambushed, team2.ambushed):
                exit = melee_attack(
                    team1,
                    team2,
                    battle
                )
                if exit:
                    break

            if not team1.dead and not team2.dead:
                no_kills.append(battle.round_num)

            # if len(no_kills) > 5:
                # print("something may be broken")

            check_dead(team1)
            check_dead(team2)

            if team1.chasing:
                for unit in [x for x in team1.units if not x.ranged]:
                    unit.towards_ranged += unit.speed
            elif team2.chasing:
                for unit in [x for x in team2.units if not x.ranged]:
                    unit.towards_ranged += unit.speed

            if not (team1.frontline and team2.frontline):
                assemble_fronts(
                    team1,
                    team2,
                    Chokepoint=battle.chokepoint,
                )

        # checks for winners (team1 or team2 being empty)
        if not team1.units or not team2.units:
            war = False

        if sleep:
            sleep_time(max(len(team1_full), len(team2_full))**0.8, sleep)

        if battle.narration:
            summarize_round(battle, team1, team2)
            for unit in team1.units:
                on_round_end_titles(unit, team1, team2, battle)
            for unit in team2.units:
                on_round_end_titles(unit, team2, team1, battle)

    if stats:
        final_plots(plot_state)

    if xp > 0:
        grant_battle_xp(team1.units, team2_full, xp)
        grant_battle_xp(team2.units, team1_full, xp)

    if battle.narration:
        for unit in team1.units:
            on_battle_end_titles(unit, team1, team2, battle)
        for unit in team2.units:
            on_battle_end_titles(unit, team2, team1, battle)
        narrative = build_narrative(battle.round_logs, battle.round_num)
        print("\n=== BATTLE NARRATIVE ===\n")
        for line in narrative:
            print(line)

    if unit_titles:
        finish_audio()
    tom = False
    for unit in team1.units:
        if (unit.power < 2 or unit.accuracy < 2) and not tom:
            #print(f"{unit.name} has exceedingly low stats")
            #input("End of Battle is Broken.")
            tom = True
    return (
        team1.units,
        team2.units,
        team1_full,
        battle.round_num,
        team1_fullhealth,
        team2_fullhealth,
        team2_full,
    )
