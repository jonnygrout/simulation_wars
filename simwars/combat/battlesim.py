# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

from dataclasses import dataclass, field

from simwars.combat.battleplotting import init_plot_state, update_plots, final_plots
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
)
from simwars.combat.frontlines import compute_frontlines, assemble_fronts, fix_fronts
from simwars.rewards import grant_battle_xp


@dataclass
class CombatStatus:
    round_num: int
    round_logs: dict
    damage_events: list
    narration: bool

@dataclass
class TeamState:
    units: set
    frontline: set
    dead: set
    formation_bonus: int = 1
    ambushed: int = 0
    damages: list = field(default_factory=list)

    def __init__(self, units: set, frontline: set, dead: set, formation_bonus: int = 1, ambushed: int = 0):
        self.units = units
        self.frontline = frontline
        self.dead = dead
        self.formation_bonus = formation_bonus
        self.ambushed = ambushed
        self.damages = []

    @property
    def ranged(self):
        return any(unit.ranged for unit in self.units)

    @property
    def teamfn(self):
        return len(self.frontline)

    @property
    def melee(self):
        return any(not unit.ranged for unit in self.units)

def team_num_to_round_print(team_num: int) -> int:
    x = 4.5 * team_num**0.4198
    return round(1.992 * x**0.522)


def start_turn(
    attacker, ateam: TeamState, dteam: TeamState, battle: CombatStatus
) -> None:
    stunned, ateam.dead, dteam.dead = apply_on_turn_start(
        attacker, ateam, dteam, battle
    )
    if stunned:
        attacker.attacked = True
        attacker.attack_counter = 0

def sleep_time(am: int, multiplier: int = 1) -> None:
    time.sleep((55 / (am + 15)) * multiplier)

def unit_antis(at, de, dam):

    def check(unit, *tags):
        return any(True for x in tags if x in unit.tags)

    if check(at, "spearman", "pikeman") and check(de, "heavy cavalry", "light cavalry"):
        dam *= 1.3
    if check(at, "archer", "crossbowman") and check(de, "spearman", "pikeman"):
        dam *= 1.2
    if check(at, "heavy cavalry") and check(de, "archer", "crossbowman"):
        dam *= 1.2
    if check(at, "axeman") and check(de, "spearman", "swordsman"):
        dam *= 1.1
    return round(dam, 1)



def damage(attacker, defender) -> int:
    # randomizes damage
    dam = random.uniform(min(round(attacker.power * 0.75, 1), round(attacker.power, 1)-1), max(round(attacker.power * 1.25, 1), round(attacker.power, 1)+1))
    # resistance and vurablility
    if attacker.damage_type in defender.resist:
        dam = dam * 0.7
    if attacker.damage_type in defender.weak_to:
        dam = dam * 1.5
    if defender.stunned:
        dam *= 1.2
    dam = unit_antis(attacker, defender, dam)
    return dam


def check_dead(team: TeamState, guy=None) -> None:
    if guy:
        team.units.discard(guy)
        team.frontline.discard(guy)
    else:
        team.units -= team.dead
        team.frontline -= team.dead
    for x in team.frontline:
        if x.health <= 0:
            input(
                f"Dead on frontline: {x.display_name}, Health: {x.health}, Marked dead: {x in team.dead}, In units: {x in team.units}"
            )
    return None


def attack(
    attacker,
    defender,
    a_team: TeamState,
    d_team: TeamState,
    ranged: bool,
    battle: CombatStatus,
    ranged_size: int = 0,
) -> int:

    def rounded_random(a, b):
        return round(random.uniform(a, b), 1)
    attacker.attacked = True
    attacker.attack_counter = max(0, attacker.attack_counter - 1)
    tdamage = 0
    if defender.health <= 0:
        return 0
    if ranged is False:
        # 24 is the max armor
        needed_to_hit = defender.armor-attacker.accuracy+rounded_random(1, 3)
        extra_needed = round(max(needed_to_hit-19, 0))
        hit_chance = rounded_random(-10-round(extra_needed*1.25), 19+extra_needed) + attacker.accuracy
    else:
        # ranged chances, accuracy increases hit chance dramaticly, the more archers you have the slightly less accurate they are.
        bottom_chance = min(
            round(-20 + (4.8 * attacker.accuracy) - (8.5 * (ranged_size**0.375)), 1), 11
        )
        #1 accuracy v 9 armor with 25 ranged: 0.192 chance of hit
        #3 accuracy v 9 armor with 25 ranged: 0.217
        #6 accuracy v 9 armor with 25 ranged: 0.313
        hit_chance = rounded_random(bottom_chance, 19)
    if attacker.abilities or defender.abilities:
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
        if attacker.abilities or defender.abilities:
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
                    # fix?
                    "ability": "cleave",
                }
            )

    return tdamage


def melee_attack(
    team1: TeamState,
    team2: TeamState,
    battle: CombatStatus,
    t1aa=False,
    t2aa=False,
) -> bool:
    ext = 0
    valid1 = [
        x
        for x in team1.frontline
        if x.health > 0 and (x.attack_counter or not x.attacked) and x.ranged is False
    ]
    if not valid1:
        valid1 = [x for x in team1.frontline if x.health > 0]
        ext += 1
    valid2 = [
        x
        for x in team2.frontline
        if x.health > 0 and (x.attack_counter or not x.attacked) and x.ranged is False
    ]
    if not valid2:
        valid2 = [x for x in team2.frontline if x.health > 0]
        ext += 1

    if not valid1 or not valid2 or ext == 2:
        return True

    t1a = random.choice(valid1)
    t2a = random.choice(valid2)
    if t1a.attacked is False:
        start_turn(t1a, team1, team2, battle)
    if t2a.attacked is False:
        start_turn(t2a, team2, team1, battle)
    if t1aa:
        t1a = t1aa
    if t2aa:
        t2a = t2aa
    if t1a.attacks == t2a.attacks:
        ator = random.randint(1, 100)
        if ator > 50:
            t1a.first = True
            t2a.first = False
        else:
            t2a.first = True
            t1a.first = False
    else:
        if t1a.attacks > t2a.attacks:
            t1a.first = True
            t2a.first = False
        else:
            t2a.first = True
            t1a.first = False

    for _x in range(max(max(t1a.attack_counter, t2a.attack_counter), 1)):
        if t1a.health <= 0 or t2a.health <= 0:
            break
        if t1a.first is True:
            if t1a.ranged is False and t1a.attack_counter:
                # t1a attacks
                result = attack(
                    t1a,
                    t2a,
                    team1,
                    team2,
                    False,
                    battle
                )
                team1.damages.append(result)
            if t2a.ranged is False and t2a.health > 0 and t2a.attack_counter:
                result = attack(
                    t2a,
                    t1a,
                    team2,
                    team1,
                    False,
                    battle
                )
                team2.damages.append(result)
        elif t2a.ranged is False and t2a.attack_counter != 0:
            # t2a attacks
            result = attack(
                t2a,
                t1a,
                team2,
                team1,
                False,
                battle
            )
            team2.damages.append(result)

        if (
            t1a.ranged is False
            and t1a.health > 0
            and t1a.attack_counter != 0
            and t1a.first is False
        ):
            result = attack(
                t1a,
                t2a,
                team1,
                team2,
                False,
                battle
            )
            team1.damages.append(result)
    return False


def ranged_team_attack(
    ateam: TeamState,
    dteam: TeamState,
    battle: CombatStatus,
) -> tuple[set, set]:
    arange = [x for x in ateam.units if x.ranged is True and x not in ateam.dead]
    alive = [t for t in dteam.units if t.health > 0]
    if not alive:
        return ateam.dead, dteam.dead
    for attacker in arange:
        start_turn(attacker, ateam, dteam, battle)
        if battle.round_num % 4 != 1:
            continue
        for _ in range(round(attacker.attacks)):
            if not alive:
                return ateam.dead, dteam.dead
            target = random.choice(alive)
            result = attack(
                attacker,
                target,
                ateam,
                dteam,
                True,
                battle,
                ranged_size=len(arange),
            )
            ateam.damages.append(result)
            if target.health <= 0:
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
) -> tuple[set, set, frozenset, int, int, int, frozenset]:

    battle = CombatStatus(
        round_logs=defaultdict(list),
        damage_events=[],
        narration=narration,
        round_num=0,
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
    team1.frontline, team2.frontline = assemble_fronts(team1, team2, Chokepoint=Chokepoint)
    war = True
    battle.round_num = 0
    if stats:
        plot_state = init_plot_state(team1.units, team2.units)

    battle.round_logs = defaultdict(list)
    no_kills = []

    while war is True:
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
             team1, team2, minfront, Chokepoint
        )
        t1fl = team1.teamfn
        t2fl = team2.teamfn
        if battle.round_num % 4 == 1 and (team1.ranged or team2.ranged):
            if battle.round_num > team1.ambushed:
                ranged_team_attack(
                    team1,
                    team2,
                    battle,
                )

            if battle.round_num > team2.ambushed:
                ranged_team_attack(
                    team2,
                    team1,
                    battle,
                )

            check_dead(team1)
            check_dead(team2)
            if len(team1.frontline) < t1fl or len(team2.frontline) < t2fl:
                 team1.frontline = fix_fronts(team1, minfront, Chokepoint)
                 team2.frontline = fix_fronts(team2, minfront, Chokepoint)

        for unit in  team1.frontline |  team2.frontline:
            unit.attack_counter = round(unit.attacks)
            unit.attacked = False

        if team1.melee or team2.melee:
            for x in  team1.frontline |  team2.frontline:
                if x.attack_counter == 0 and x.attacked is False:
                    input("WHAT!!!")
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

            check_dead(team1)
            check_dead(team2)
            if not ( team1.frontline and  team2.frontline):
                assemble_fronts(
                    team1,
                    team2,
                    Chokepoint=Chokepoint,
                )

        # checks for winners (team1 or team2 being empty)
        if not team1.units or not team2.units:
            war = False

        if sleep:
            sleep_time(max(len(team1_full), len(team2_full))**0.8, sleep)

        summarize_round(battle.round_num, team1.units, team2.units, team1.dead, team2.dead, battle.damage_events, battle.round_logs)

    if stats:
        final_plots(plot_state)

    if xp > 0:
        grant_battle_xp(team1.units, team2_full, xp)
        grant_battle_xp(team2.units, team1_full, xp)

    if narration:
        narrative = build_narrative(battle.round_logs, battle.round_num)
        print("\n=== BATTLE NARRATIVE ===\n")
        for line in narrative:
            print(line)

    return (
        team1.units,
        team2.units,
        team1_full,
        battle.round_num,
        team1_fullhealth,
        team2_fullhealth,
        team2_full,
    )
