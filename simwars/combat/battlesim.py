# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

from simwars.combat.battleplotting import init_plot_state, update_plots, final_plots
import time
import random
import statistics
import math
from simwars.model import levels
from collections import defaultdict
from simwars.combat.battle_narration import add_event, summarize_round, build_narrative
from simwars.abilities.abilities import apply_on_hit, apply_on_turn_start, apply_on_attack, apply_on_kill
from simwars.combat.frontlines import compute_frontlines, assemble_fronts, fix_fronts
from simwars.rewards import grant_battle_xp



def team_num_to_round_print(team_num):
    x = 4.5*team_num**0.4198
    return round(1.992*x**0.522)

damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1:set, team2:set, Narration:bool=False, Surprise:int=0, Sup_team:int=None, Champion=None, stats:bool=True, Sleep:bool=True, xp:int=0, Chokepoint:int=None):

    def start_turn(attacker, atdead, tdead, dteam, ateam, round_logs, rond):
        stunned, adset, ddset = apply_on_turn_start(attacker, atdead, tdead, dteam, ateam, round_logs, rond)
        if stunned:
            unit.attacked == True
            return True
        return False

    def update_kills(team):
        for x in team:
            x.total_kills = x.kills

    def sleep(am):
        sl = (35/(am+20))
        if Sleep:
            time.sleep(sl)

    def damage(attacker, defender):
        # randomizes damage
        dam = random.randint(int(attacker.power * 0.75), int(attacker.power * 1.25))
        # resistance and vurablility
        if attacker.damage_type in defender.resist:
            dam = int(dam*0.6)
        if attacker.damage_type in defender.weak_to:
            dam = int(dam*1.5)
        if defender.stunned_duration > 0:
            dam *= 1.2
        return dam
    
    def check_dead(team, team_f, teamd=None, guy=None):
        if teamd is None:
            teamd = set()
        if guy:
            team.discard(guy)
            team_f.discard(guy)
        else:
            team -= teamd
            team_f -= teamd
        if [1 for x in team_f if x.health <= 0]:
            print("Error: Dead unit in frontline")
        return team, team_f

    def ranged_team_attack(ateam, dteam, tdamage:list, atdead, tdead, round_logs, rond, damage_events):
        arange = [x for x in ateam if x.ranged is True and x not in atdead]
        alive = [t for t in dteam if t.health > 0]
        if not alive:
            return atdead, tdead
        for attacker in arange:
            if start_turn(attacker, atdead, tdead, dteam, ateam, round_logs, rond):
                continue
            for _ in range(attacker.attacks):
                if not alive:
                    return atdead, tdead
                target = random.choice(alive)
                result = attack(attacker, target, dteam, ateam, atdead, tdead, True, round_logs, rond, damage_events, ranged_size=len(arange))
                tdamage.append(result[0])
                tdead = result[2]
                atdead = result[1]
                if target.health <= 0:
                    alive.remove(target)
        return atdead, tdead


    def melee_attack(t1_f, t2_f, t1d:list, t2d:list, t1dead, t2dead, round_logs, rond, damage_events, t1aa=False, t2aa=False):
        ext = 0
        valid1 = [x for x in t1_f if x.health > 0 and (x.attack_counter or not x.attacked) and x.ranged is False]
        if not valid1:
            valid1 = [x for x in t1_f if x.health > 0]
            ext += 1
        valid2 = [x for x in t2_f if x.health > 0 and (x.attack_counter or not x.attacked) and x.ranged is False]
        if not valid2:
            valid2 = [x for x in t2_f if x.health > 0]
            ext += 1

        if not valid1 or not valid2 or ext == 2:
            return t1d, t2d, t1dead, t2dead, True

        t1a = random.choice(valid1)
        t2a = random.choice(valid2)
        if t1a.attacked is False:
            start_turn(t1a, t1dead, t2dead, t2_f, t1_f, round_logs, rond)
        if t2a.attacked is False:
            start_turn(t2a, t2dead, t1dead, t1_f, t2_f, round_logs, rond)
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
        if t1a.attack_counter and t1a.attacked is False:
            t1a.attack_counter = t1a.attacks
        if t2a.attack_counter and t2a.attacked is False:
            t2a.attack_counter = t2a.attacks
        for x in range(max(max(t1a.attack_counter, t2a.attack_counter), 1)):
            if t1a.health <= 0 or t2a.health <= 0:
                break
            if t1a.first is True:
                if t1a.ranged is False and t1a.attack_counter:
                    #t1a attacks
                    result = attack(t1a, t2a, t2_f, t1_f, t1dead, t2dead, False, round_logs, rond, damage_events)
                    t1d.append(result[0])
                    t1dead, t2dead = result[1], result[2]
                if t2a.ranged is False and t2a.health > 0 and t2a.attack_counter:
                    result = attack(t2a, t1a, t1_f, t2_f, t2dead, t1dead, False, round_logs, rond, damage_events)
                    t2d.append(result[0])
                    t2dead, t1dead = result[1], result[2]
            elif t2a.ranged is False and t2a.attack_counter != 0:
                #t2a attacks
                result = attack(t2a, t1a, t1_f, t2_f, t2dead, t1dead, False, round_logs, rond, damage_events)
                t2d.append(result[0])
                t2dead, t1dead = result[1], result[2]
            if t1a.ranged is False and t1a.health > 0 and t1a.attack_counter != 0 and t1a.first is False:
                result = attack(t1a, t2a, t2_f, t1_f, t1dead, t2dead, False, round_logs, rond, damage_events)
                t1d.append(result[0])
                t1dead, t2dead = result[1], result[2]
        return t1d, t2d, t1dead, t2dead, False

    def attack(attacker, defender, enemy_front, friendly_front, adset:set, ddset:set, ranged: bool, round_logs, rond, damage_events, ranged_size=None):
        randint = random.randint
        attacker.attacked = True
        attacker.attack_counter = max(0, attacker.attack_counter - 1)
        tdamage = 0
        if defender.health <= 0:
            return 0, adset, ddset
        if ranged is False:
            #24 is the max armor
            hit_chance = randint(-7, 17) + attacker.accuracy
        else:
            #ranged chances, accuracy increases hit chance dramaticly, the more archers you have the slightly less accurate they are.
            bottom_chance = min(round(-32+(4.5*attacker.accuracy)-(11*(ranged_size**0.35-1))), 10)
            hit_chance = randint(bottom_chance, 19)
        if attacker.abilities or defender.abilities:
            hit_chance, adset, ddset = apply_on_attack(attacker, defender, hit_chance, adset, ddset, enemy_front, friendly_front, round_logs, rond)
        if hit_chance >= defender.armor:
            tdamage = damage(attacker, defender)
            if attacker.abilities or defender.abilities:
                tdamage, adset, ddset = apply_on_hit(attacker, defender, tdamage, adset, ddset, enemy_front, friendly_front, round_logs, rond)
            defender.health -= tdamage
            if defender.health <= 0 and defender not in ddset:
                attacker.kills += 1
                ddset.add(defender)
                adset, ddset = apply_on_kill(attacker, defender, adset, ddset, enemy_front, friendly_front, round_logs, rond)
                if Narration:
                    if defender.value > attacker.value*20+attacker.level*200:
                        levels.level_up(attacker, 1)
                    if defender.value + defender.level*20 > 2500:
                        add_event(round_logs, rond, f"{defender.display_name} was slain by {attacker.display_name}.")
            if Narration:
                damage_events.append({
                    "attacker": attacker,
                    "defender": defender,
                    "damage": tdamage,
                    "kill": defender.health <= 0,
                    #fix?
                    "ability": "cleave"
                })

        return tdamage, adset, ddset

    # the actual battle
    team1_full = frozenset(x for x in team1)
    team2_full = frozenset(x for x in team2)
    team1_fullhealth = sum(x.health for x in team1)
    team2_fullhealth = sum(x.health for x in team2)
    team1_front, team2_front = assemble_fronts(team1, team2, Chokepoint=Chokepoint)
    war = True
    rond = 0
    if stats:
        plot_state = init_plot_state(team1, team2)
    t1d = []
    t2d = []
    t1dead = set()
    t2dead = set()
    team1_ranged = False
    team2_ranged = False
    team1_melee = False
    team2_melee = False
    round_logs = defaultdict(list)
    damage_events = []
    no_kills = []
    if [1 for x in team1 if x.ranged is True]:
        team1_ranged = True
    if [1 for x in team2 if x.ranged is True]:
        team2_ranged = True
    if [1 for x in team1 if x.ranged is False]:
        team1_melee = True
    if [1 for x in team2 if x.ranged is False]:
        team2_melee = True

    if Surprise != 0:
        if Sup_team == 1:
            for x in range(Surprise):
                if len(team1_front) == 0 or len(team2_front) == 0:
                    team1_front, team2_front = assemble_fronts(team1, team2, team1_front, team2_front, Chokepoint=Chokepoint)
                t1dead, t2dead = ranged_team_attack(team1, team2_front, t1d, t1dead, t2dead, round_logs, rond, damage_events)
                team2, team2_front = check_dead(team2, team2_front, t2dead)
        else:
            for x in range(Surprise):
                if len(team1_front) == 0 or len(team2_front) == 0:
                    team1_front, team2_front = assemble_fronts(team1, team2, team1_front, team2_front, Chokepoint=Chokepoint)
                t2dead, t1dead = ranged_team_attack(team2, team1_front, t2d, t2dead, t1dead, round_logs, rond, damage_events)
                team1, team1_front = check_dead(team1, team1_front, t1dead)
    
    while war is True:
        for unit in team1_front | team2_front:
            if unit.attack_counter <= 0:
                unit.attack_counter = unit.attacks
        t1dead = set()
        t2dead = set()
        if stats:
            update_plots(plot_state, team1, team2, t1d, t2d)
        rond += 1
        team1fa = len(team1_front)
        team2fa = len(team2_front)
        t1d = []
        t2d = []
        minfront = max(1, min(team1fa, team2fa))
        team1_front, team2_front = compute_frontlines(team1_front, team2_front, team1, team2, minfront, Chokepoint=Chokepoint)
        t1fl = len(team1_front)
        t2fl = len(team2_front)
        if rond % 4 == 1 and (team1_ranged or team2_ranged):
            t1dead, t2dead = ranged_team_attack(team1, team2_front, t1d, t1dead, t2dead, round_logs, rond, damage_events)
            t2dead, t1dead = ranged_team_attack(team2, team1_front, t2d, t2dead, t1dead, round_logs, rond, damage_events)
            team1, team1_front = check_dead(team1, team1_front, t1dead)
            team2, team2_front = check_dead(team2, team2_front, t2dead)
            if len(team1_front) < t1fl or len(team2_front) < t2fl:
                team1_front = fix_fronts(team1, team1_front, minfront, Chokepoint=Chokepoint)
                team2_front = fix_fronts(team2, team2_front, minfront, Chokepoint=Chokepoint)
        if team1_melee or team2_melee:
            while True:
                t1d, t2d, t1dead, t2dead, exit = melee_attack(team1_front, team2_front, t1d, t2d, t1dead, t2dead, round_logs, rond, damage_events)
                if exit:
                    break
            if not t1dead and not t2dead:
                no_kills.append(rond)
            if len(no_kills) > 5 and all(no_kills[i] == no_kills[i - 1] + 1 for i in range(len(no_kills) - 4, len(no_kills))):
                print("\nThe battle has reached a stalemate.")
            team1, team1_front = check_dead(team1, team1_front, t1dead)
            team2, team2_front = check_dead(team2, team2_front, t2dead)
            if not (team1_front and team2_front):
                team1_front, team2_front = assemble_fronts(team1, team2, team1_front=team1_front, team2_front=team2_front, Chokepoint=Chokepoint)
        for x in team1_front|team2_front:
            x.attacked = False

        # checks for winners (team1 or team2 being empty)
        if not team1:
            war = False

        if not team2:
            war = False
        
        if Sleep:
            sleep(max(len(team1_full), len(team2_full)))

        summarize_round(
            rond,
            team1,
            team2,
            t1dead,
            t2dead,
            damage_events,
            round_logs
        )

    if stats:
        final_plots(plot_state)

    if xp > 0:
        grant_battle_xp(team1, team2_full, xp)
        grant_battle_xp(team2, team1_full, xp)

    update_kills(team1_full)
    update_kills(team2_full)

    if Narration:
        narrative = build_narrative(round_logs, rond)
        print("\n=== BATTLE NARRATIVE ===\n")
        for line in narrative:
            print(line)

    return team1, team2, team1_full, rond, team1_fullhealth, team2_fullhealth, team2_full