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
    ranged: bool = field(init=False)
    melee: bool = field(init=False)

    def __init__(self):
        self.dead = set()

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
) -> bool:
    stunned, adset, ddset = apply_on_turn_start(
        attacker, ateam.dead, dteam.dead, dteam, ateam, battle.round_logs, battle.round_num
    )
    if stunned:
        attacker.attacked = True
        attacker.attack_counter = 0
        return True, adset, ddset
    return False, adset, ddset

def sleep_time(am: int):
    time.sleep(0.85 * (35 / (am + 20)))


def damage(attacker, defender) -> int:
    # randomizes damage
    dam = random.randint(int(attacker.power * 0.75), int(attacker.power * 1.25))
    # resistance and vurablility
    if attacker.damage_type in defender.resist:
        dam = int(dam * 0.6)
    if attacker.damage_type in defender.weak_to:
        dam = int(dam * 1.5)
    if defender.stunned:
        dam *= 1.2
    return dam


def check_dead(team: set, team_f: set, teamd=None, guy=None) -> tuple[set, set]:
    if teamd is None:
        teamd = set()
    if guy:
        team.discard(guy)
        team_f.discard(guy)
    else:
        team -= teamd
        team_f -= teamd
    if any(x.health <= 0 for x in team_f):
        print("Error: Dead unit in frontline")
    return team, team_f


def attack(
    attacker,
    defender,
    enemy_front: set,
    friendly_front: set,
    adset: set,
    ddset: set,
    ranged: bool,
    round_logs,
    rond: int,
    damage_events: list,
    ranged_size = None,
    narrate: bool = False,
) -> tuple[int, set, set]:
    randint = random.randint
    attacker.attacked = True
    attacker.attack_counter = max(0, attacker.attack_counter - 1)
    tdamage = 0
    if defender.health <= 0:
        return 0, adset, ddset
    if ranged is False:
        # 24 is the max armor
        needed_to_hit = defender.armor-attacker.accuracy+2
        extra_needed = max(needed_to_hit-19, 0)
        hit_chance = randint(-10-round(extra_needed*1.1), 19+extra_needed) + attacker.accuracy
    else:
        # ranged chances, accuracy increases hit chance dramaticly, the more archers you have the slightly less accurate they are.
        bottom_chance = min(
            round(-28 + (4.5 * attacker.accuracy) - (8 * (ranged_size**0.4))), 10
        )
        #1 accuracy v 9 armor with 25 ranged: 0.192 chance of hit
        #3 accuracy v 9 armor with 25 ranged: 0.217
        #6 accuracy v 9 armor with 25 ranged: 0.313
        hit_chance = randint(bottom_chance, 19)
    if attacker.abilities or defender.abilities:
        hit_chance, adset, ddset = apply_on_attack(
            attacker,
            defender,
            hit_chance,
            adset,
            ddset,
            enemy_front,
            friendly_front,
            round_logs,
            rond,
        )
    if hit_chance >= defender.armor:
        tdamage = damage(attacker, defender)
        if attacker.abilities or defender.abilities:
            tdamage, adset, ddset = apply_on_hit(
                attacker,
                defender,
                attacker.power,
                adset,
                ddset,
                enemy_front,
                friendly_front,
                round_logs,
                rond,
            )
        attacker.battle_damage += max(min(defender.health, tdamage), 0)
        defender.health -= tdamage
        if defender.health <= 0 and defender not in ddset:
            attacker.kills += 1
            ddset.add(defender)
            adset, ddset = apply_on_kill(
                attacker,
                defender,
                adset,
                ddset,
                enemy_front,
                friendly_front,
                round_logs,
                rond,
            )
            if narrate:
                if defender.value > attacker.value * 20 + attacker.level * 200:
                    levels.level_up(attacker, 1)
                if defender.value + defender.level * 20 > 2500:
                    add_event(
                        round_logs,
                        rond,
                        f"{defender.display_name} was slain by {attacker.display_name}.",
                    )
        if narrate:
            damage_events.append(
                {
                    "attacker": attacker,
                    "defender": defender,
                    "damage": tdamage,
                    "kill": defender.health <= 0,
                    # fix?
                    "ability": "cleave",
                }
            )

    return tdamage, adset, ddset


def melee_attack(
    t1_f: set,
    t2_f: set,
    t1d: list,
    t2d: list,
    t1dead: set,
    t2dead: set,
    round_logs,
    rond: int,
    damage_events: list,
    t1aa=False,
    t2aa=False,
    narration: bool = False,
) -> tuple[list, list, set, set, False]:
    ext = 0
    valid1 = [
        x
        for x in t1_f
        if x.health > 0 and (x.attack_counter or not x.attacked) and x.ranged is False
    ]
    if not valid1:
        valid1 = [x for x in t1_f if x.health > 0]
        ext += 1
    valid2 = [
        x
        for x in t2_f
        if x.health > 0 and (x.attack_counter or not x.attacked) and x.ranged is False
    ]
    if not valid2:
        valid2 = [x for x in t2_f if x.health > 0]
        ext += 1

    if not valid1 or not valid2 or ext == 2:
        return t1d, t2d, t1dead, t2dead, True

    t1a = random.choice(valid1)
    t2a = random.choice(valid2)
    if t1a.attacked is False:
        _dum, t1dead, t2dead = start_turn(t1a, t1dead, t2dead, t2_f, t1_f, round_logs, rond)
    if t2a.attacked is False:
        _dum, t2dead, t1dead = start_turn(t2a, t2dead, t1dead, t1_f, t2_f, round_logs, rond)
    if t1aa:
        t1a = t1aa
    if t2aa:
        t2a = t2aa
    ator = random.randint(1, 100)
    if ator > 50:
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
                    t2_f,
                    t1_f,
                    t1dead,
                    t2dead,
                    False,
                    round_logs,
                    rond,
                    damage_events,
                    narrate=narration,
                )
                t1d.append(result[0])
                t1dead, t2dead = result[1], result[2]
            if t2a.ranged is False and t2a.health > 0 and t2a.attack_counter:
                result = attack(
                    t2a,
                    t1a,
                    t1_f,
                    t2_f,
                    t2dead,
                    t1dead,
                    False,
                    round_logs,
                    rond,
                    damage_events,
                    narrate=narration,
                )
                t2d.append(result[0])
                t2dead, t1dead = result[1], result[2]
        elif t2a.ranged is False and t2a.attack_counter != 0:
            # t2a attacks
            result = attack(
                t2a,
                t1a,
                t1_f,
                t2_f,
                t2dead,
                t1dead,
                False,
                round_logs,
                rond,
                damage_events,
                narrate=narration,
            )
            t2d.append(result[0])
            t2dead, t1dead = result[1], result[2]
        if (
            t1a.ranged is False
            and t1a.health > 0
            and t1a.attack_counter != 0
            and t1a.first is False
        ):
            result = attack(
                t1a,
                t2a,
                t2_f,
                t1_f,
                t1dead,
                t2dead,
                False,
                round_logs,
                rond,
                damage_events,
                narrate=narration,
            )
            t1d.append(result[0])
            t1dead, t2dead = result[1], result[2]
    return t1d, t2d, t1dead, t2dead, False


def ranged_team_attack(
    ateam: TeamState,
    dteam: TeamState,
    battle: CombatStatus,
    tdamage: list,
) -> tuple[set, set]:
    arange = [x for x in ateam.units if x.ranged is True and x not in ateam.dead]
    alive = [t for t in dteam.units if t.health > 0]
    if not alive:
        return ateam.dead, dteam.dead
    for attacker in arange:
        stun, ateam.dead, dteam.dead = start_turn(attacker, ateam, dteam, battle)
        if stun:
            continue
        if battle.round_num % 4 != 1:
            continue
        for _ in range(attacker.attacks):
            if not alive:
                return ateam.dead, dteam.dead
            target = random.choice(alive)
            result = attack(
                attacker,
                target,
                dteam,
                ateam.units,
                ateam.dead,
                dteam.dead,
                True,
                round_logs,
                rond,
                damage_events,
                ranged_size=len(arange),
                narrate=narration,
            )
            tdamage.append(result[0])
            dteam.dead = result[2]
            ateam.dead = result[1]
            if target.health <= 0:
                alive.remove(target)
    return ateam.dead, dteam.dead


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
    Champion = None,
    stats: bool = True,
    sleep: bool = True,
    xp: int = 0,
    Chokepoint= None,
    formation_1_bonus=1,
    formatioin_2_bonus=1
) -> tuple[set, set, frozenset, int, int, int, frozenset]:
    
    battle = CombatStatus(
        round_logs=defaultdict(list),
        damage_events=[],
        narration=narration,
    )

    team1 = TeamState(
        units=team_1,
        frontline= team1.frontline,
        dead=set(),
    )

    team2 = TeamState(
        units=team_2,
        frontline= team2.frontline,
        dead=set(),
    )

    # the actual battle
    team1_full = frozenset(x for x in team1.units)
    team2_full = frozenset(x for x in team2.units)
    team1_fullhealth = sum(x.health for x in team1.units)
    team2_fullhealth = sum(x.health for x in team2.units)
    team1.frontline, team2.frontline = assemble_fronts(team1.units, team2.units, Chokepoint=Chokepoint)
    war = True
    rond = 0
    if stats:
        plot_state = init_plot_state(team1.units, team2.units)
    t1d = []
    t2d = []

    battle.round_logs = defaultdict(list)
    no_kills = []

    while war is True:
        if battle.narration:
            battle.damage_events = []
        team1.dead = set()
        team2.dead = set()
        if stats:
            update_plots(plot_state, team1.units, team2.units, t1d, t2d)
        battle.round_num += 1
        t1d = []
        t2d = []
        minfront = max(1, min(team1.teamfn(), team2.teamfn()))
        team1.frontline,  team2.frontline = compute_frontlines(
             team1, team2, minfront, Chokepoint, formation_1_bonus, formatioin_2_bonus
        )
        t1fl = team1.teamfn
        t2fl = team1.teamfn
        if rond % 4 == 1 and (team1.ranged or team2.ranged):
            t1dead, t2dead = ranged_team_attack(
                team1,
                team2,
                battle,
                t1d,
            )
            t2dead, t1dead = ranged_team_attack(
                team2,
                 team1.frontline,
                t2d,
                t2dead,
                t1dead,
                round_logs,
                rond,
                damage_events,
                narration=narration,
            )
            team1,  team1.frontline = check_dead(team1,  team1.frontline, t1dead)
            team2,  team2.frontline = check_dead(team2,  team2.frontline, t2dead)
            if len( team1.frontline) < t1fl or len( team2.frontline) < t2fl:
                 team1.frontline = fix_fronts(team1, minfront, Chokepoint, formation_1_bonus)
                 team2.frontline = fix_fronts(team2, minfront, Chokepoint, formatioin_2_bonus)

        for unit in  team1.frontline |  team2.frontline:
            unit.attack_counter = unit.attacks
            unit.attacked = False

        if team1_melee or team2_melee:
            for x in  team1.frontline |  team2.frontline:
                if x.attack_counter == 0 and x.attacked is False:
                    input("WHAT!!!")
            while True:
                t1d, t2d, t1dead, t2dead, exit = melee_attack(
                     team1.frontline,
                     team2.frontline,
                    t1d,
                    t2d,
                    t1dead,
                    t2dead,
                    round_logs,
                    rond,
                    damage_events,
                    narration=narration,
                )
                if exit:
                    break

            if not t1dead and not t2dead:
                no_kills.append(rond)
            # if len(no_kills) > 5 and all(
            #     no_kills[i] == no_kills[i - 1] + 1 for i in range(len(no_kills) - 4, len(no_kills))
            # ):
            #     print("\nThe battle has reached a stalemate.")

            team1,  team1.frontline = check_dead(team1,  team1.frontline, t1dead)
            team2,  team2.frontline = check_dead(team2,  team2.frontline, t2dead)
            if not ( team1.frontline and  team2.frontline):
                 team1.frontline,  team2.frontline = assemble_fronts(
                    team1,
                    team2,
                    Chokepoint=Chokepoint,
                    for_bonus1=formation_1_bonus,
                    for_bonus2=formatioin_2_bonus
                )

        # checks for winners (team1 or team2 being empty)
        if not team1:
            war = False

        if not team2:
            war = False

        if sleep:
            sleep_time(max(len(team1_full), len(team2_full)))

        summarize_round(rond, team1, team2, t1dead, t2dead, damage_events, round_logs)

    if stats:
        final_plots(plot_state)

    if xp > 0:
        grant_battle_xp(team1, team2_full, xp)
        grant_battle_xp(team2, team1_full, xp)

    if narration:
        narrative = build_narrative(round_logs, rond)
        print("\n=== BATTLE NARRATIVE ===\n")
        for line in narrative:
            print(line)

    return (
        team1,
        team2,
        team1_full,
        rond,
        team1_fullhealth,
        team2_fullhealth,
        team2_full,
    )
