# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

from simwars.combat.battleplotting import init_plot_state, update_plots, final_plots
import time
import random
import statistics
import math
import simwars.model.jsonclasses as jsonclasses
from collections import defaultdict
from simwars.combat.battle_narration import add_event, summarize_round, build_narrative
from simwars.abilities.abilities import apply_on_hit, apply_on_turn_start, apply_on_attack, apply_on_kill

def grant_xp(team, enemy_team):
    """
    Gives XP after a battle based on kills and enemy strength
    """

    for unit in team:
        # base XP from kills
        xp_gain = unit.kills * 20

        # bonus for surviving
        if unit.health > 0:
            xp_gain += 10

        # scale slightly by enemy value
        xp_gain += int(sum(e.value for e in enemy_team) / max(1, len(team)) * 0.05)

        unit.gain_xp(xp_gain, len([x for x in team if x.display_name == unit.display_name]))

def team_num_to_round_print(team_num):
    x = 4.5*team_num**0.4198
    return round(1.992*x**0.522)

damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1:set, team2:set, Narration:bool=False, Surprise:int=0, Sup_team:int=None, Champion=None, stats:bool=True, Sleep:bool=True, xp:bool=False, Chokepoint:int=None):

    def frontnumbers(team):
        melee_num = 0
        ranged_num = 0

        for x in team:
            if x.ranged:
                ranged_num += 1
            else:
                melee_num += 1

        if melee_num > 12:
            num = round((melee_num * 3) ** 0.6)

            if  melee_num < num:
                num = melee_num

        elif melee_num == 0:
            num = max(round(ranged_num/2.5), 15)

        else:
            num = max(round(melee_num + ranged_num)/4, 10)
        if Chokepoint and num > Chokepoint:
            num = Chokepoint
        return num

    def frontline(team, maxi, teamf=None):
        if teamf is None:
            teamf = set()

        if maxi < 1:
            maxi = 1

        cp = Chokepoint
        if cp and maxi > cp:
            maxi = cp

        # Fast cleanup without rebuilding if possible
        remove = []

        for u in teamf:
            if u.health <= 0 or u not in team:
                remove.append(u)

        for u in remove:
            teamf.remove(u)

        size = len(teamf)

        # Trim oversized frontline
        if size > maxi:
            teamf = set(random.sample(tuple(teamf), maxi))
            size = maxi

        needed = maxi - size

        if needed <= 0:
            return teamf

        melee_pool = []
        ranged_pool = []

        append_melee = melee_pool.append
        append_ranged = ranged_pool.append

        for u in team:
            if not u.health or u in teamf:
                continue

            if u.ranged:
                append_ranged(u)
            else:
                append_melee(u)

        if melee_pool:
            if len(melee_pool) <= needed:
                teamf.update(melee_pool)
            else:
                teamf.update(random.sample(melee_pool, needed))

        elif ranged_pool:
            if len(ranged_pool) <= needed:
                teamf.update(ranged_pool)
            else:
                teamf.update(random.sample(ranged_pool, needed))

        return teamf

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
        
    def compute_frontlines(team1_front, team2_front, team1, team2, maxi):
        t1n = len(team1)
        t2n = len(team2)

        # --- base scaling ---
        t1_maxi = frontnumbers(team1)*0.25+maxi*0.75
        t2_maxi = min(frontnumbers(team2)*0.25+maxi*0.75, t1_maxi*1.6)
        t1_maxi = min(t1_maxi, t2_maxi*1.6)

        # --- override rules (small teams break formations) ---

        if t2n <= 4:
            t1_maxi = int(t2n * 7)  # mid of 6–8x
        elif t2n < 15:
            t1_maxi = round(t2n * 2.5)

        if t1n <= 4:
            t2_maxi = int(t1n * 7)
        elif t1n < 15:
            t2_maxi = round(t1n * 2.5)

        # --- final application ---
        team1_front = frontline(team1, round(t1_maxi), teamf=team1_front)
        team2_front = frontline(team2, round(t2_maxi), teamf=team2_front)

        return team1_front, team2_front

    
    def assemble_fronts(team1, team2, team1_front=None, team2_front=None):
        team1_n = frontnumbers(team1)
        team2_n = frontnumbers(team2)
        ad1 = ad2 = 0
        tot = max(team1_n, team2_n)
        if team1_n > 1.3*team2_n and team2_n != 0:
            ad1 = round(team1_n*0.2)
            if team1_n > 5*team2_n:
                ad1 = round(team1_n*2)
                if team2_n < 13:
                    ad1 = team2_n * 3
        if team2_n > 1.3*team1_n and team1_n != 0:
            ad2 = round(team2_n*0.2)
            if team2_n > 5*team1_n:
                ad2 = round(team2_n*2)
                if team1_n < 13:
                    ad2 = team1_n * 3
        if random.random() > 0.03:
            team1_front = frontline(team1, round(tot+ad1), teamf=team1_front)
            team2_front = frontline(team2, round(tot+ad2), teamf=team2_front)
        else:
            team1_front = frontline(team1, round(tot+ad1))
            team2_front = frontline(team2, round(tot+ad2))
        return team1_front, team2_front
    
    def fix_fronts(team, team_front, maxi):
        return frontline(team, maxi, teamf=team_front)
    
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
            for _ in range(attacker.attacks):
                if not alive:
                    return atdead, tdead
                target = random.choice(alive)
                result = attack(attacker, target, dteam, ateam, atdead, tdead, True, round_logs, rond, damage_events, ranged_size=len(arange))
                tdamage.append(result[0])
                tdead = result[2]
                atdead = result[1]
                # if tdead is None or atdead is None:
                #     print("Error: atdead or tdead is None")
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
        if t1a.attack_counter == 0 and t1a.attacked == False:
            t1a.attack_counter = t1a.attacks
        if t2a.attack_counter == 0 and t2a.attacked == False:
            t2a.attack_counter = t2a.attacks
        for x in range(max(max(t1a.attack_counter, t2a.attack_counter), 1)):
            if t1a.health <= 0 or t2a.health <= 0:
                break
            if t1a.first == True:
                if t1a.ranged == False and t1a.attack_counter != 0:
                    #t1a attacks
                    result = attack(t1a, t2a, t2_f, t1_f, t1dead, t2dead, False, round_logs, rond, damage_events)
                    t1d.append(result[0])
                    t1dead, t2dead = result[1], result[2]
                if t2a.ranged == False and t2a.health > 0 and t2a.attack_counter != 0:
                    result = attack(t2a, t1a, t1_f, t2_f, t2dead, t1dead, False, round_logs, rond, damage_events)
                    t2d.append(result[0])
                    t2dead, t1dead = result[1], result[2]
            elif t2a.ranged == False and t2a.attack_counter != 0:
                #t2a attacks
                result = attack(t2a, t1a, t1_f, t2_f, t2dead, t1dead, False, round_logs, rond, damage_events)
                t2d.append(result[0])
                t2dead, t1dead = result[1], result[2]
            if t1a.ranged == False and t1a.health > 0 and t1a.attack_counter != 0 and t1a.first == False:
                result = attack(t1a, t2a, t2_f, t1_f, t1dead, t2dead, False, round_logs, rond, damage_events)
                t1d.append(result[0])
                t1dead, t2dead = result[1], result[2]
        return t1d, t2d, t1dead, t2dead, False

    def attack(attacker, defender, enemy_front, friendly_front, adset:set, ddset:set, ranged: bool, round_logs, rond, damage_events, ranged_size=None):
        randint = random.randint
        stunned = False
        if attacker.attacked == False:
            stunned, adset, ddset = apply_on_turn_start(attacker, adset, ddset, enemy_front, friendly_front, round_logs, rond)
        attacker.attacked = True
        attacker.attack_counter = max(0, attacker.attack_counter - 1)
        tdamage = 0
        if stunned is True:
            return 0, adset, ddset
        if defender.health <= 0:
            return 0, adset, ddset
        if ranged == False:
            #24 is the max armor
            hit_chance = randint(-7, 17) + attacker.accuracy
        else:
            #ranged chances, accuracy increases hit chance dramaticly, the more archers you have the slightly less accurate they are.
            bottom_chance = min(round(-30+(5*attacker.accuracy)-(12.5*(ranged_size**0.35-1))), 9)
            hit_chance = randint(bottom_chance, 19)
        if attacker.abilities or defender.abilities:
            hit_chance, defender, adset, ddset = apply_on_attack(attacker, defender, hit_chance, adset, ddset, enemy_front, friendly_front, round_logs, rond)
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
                        jsonclasses.level_up(attacker, 1)
                    if defender.value + defender.level*20 > 2500:
                        add_event(round_logs, rond, f"{defender.display_name} was slain by {attacker.display_name}.")
            if Narration:
                damage_events.append({
                    "attacker": attacker,
                    "defender": defender,
                    "damage": tdamage,
                    "kill": defender.health <= 0,
                    "ability": "cleave"
                })

        return tdamage, adset, ddset

    # the actual battle
    team1_full = frozenset(x for x in team1)
    team2_full = frozenset(x for x in team2)
    team1_fullhealth = sum(x.health for x in team1)
    team2_fullhealth = sum(x.health for x in team2)
    team1_front, team2_front = assemble_fronts(team1, team2)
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
    if [1 for x in team1 if x.ranged == True]:
        team1_ranged = True
    if [1 for x in team2 if x.ranged == True]:
        team2_ranged = True
    if [1 for x in team1 if x.ranged == False]:
        team1_melee = True
    if [1 for x in team2 if x.ranged == False]:
        team2_melee = True

    if Surprise != 0:
        if Sup_team == 1:
            for x in range(Surprise):
                if len(team1_front) == 0 or len(team2_front) == 0:
                    team1_front, team2_front = assemble_fronts(team1, team2, team1_front, team2_front)
                t1dead, t2dead = ranged_team_attack(team1, team2_front, t1d, t1dead, t2dead, round_logs, rond, damage_events)
                team2, team2_front = check_dead(team2, team2_front, t2dead)
        else:
            for x in range(Surprise):
                if len(team1_front) == 0 or len(team2_front) == 0:
                    team1_front, team2_front = assemble_fronts(team1, team2, team1_front, team2_front)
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
        team1_front, team2_front = compute_frontlines(team1_front, team2_front, team1, team2, minfront)
        t1fl = len(team1_front)
        t2fl = len(team2_front)
        if rond % 3 == 1 and (team1_ranged or team2_ranged):
            t1dead, t2dead = ranged_team_attack(team1, team2_front, t1d, t1dead, t2dead, round_logs, rond, damage_events)
            t2dead, t1dead = ranged_team_attack(team2, team1_front, t2d, t2dead, t1dead, round_logs, rond, damage_events)
            team1, team1_front = check_dead(team1, team1_front, t1dead)
            team2, team2_front = check_dead(team2, team2_front, t2dead)
            if len(team1_front) < t1fl or len(team2_front) < t2fl:
                team1_front = fix_fronts(team1, team1_front, minfront)
                team2_front = fix_fronts(team2, team2_front, minfront)
        if team1_melee or team2_melee:
            while True:
                t1d, t2d, t1dead, t2dead, exit = melee_attack(team1_front, team2_front, t1d, t2d, t1dead, t2dead, round_logs, rond, damage_events)
                if exit:
                    break
            if not t1dead and not t2dead:
                no_kills.append(rond)
            if len(no_kills) > 5:
                print("\nThe battle has reached a stalemate and will end in a draw.")
            team1, team1_front = check_dead(team1, team1_front, t1dead)
            team2, team2_front = check_dead(team2, team2_front, t2dead)
            if not (team1_front and team2_front):
                team1_front, team2_front = assemble_fronts(team1, team2, team1_front=team1_front, team2_front=team2_front)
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

    if xp:
        grant_xp(team1, team2_full)
        grant_xp(team2, team1_full)

    if Narration:
        narrative = build_narrative(round_logs, rond)
        print("\n=== BATTLE NARRATIVE ===\n")
        for line in narrative:
            print(line)

    return team1, team2, team1_full, rond, team1_fullhealth, team2_fullhealth, team2_full

def stats(winteam, winteamf, rond, table_level, perc_level, winteamh, loseteam):

    from collections import Counter

    def tracker(team):
        return Counter(x.name for x in team)

    maxname = max(max(len(x.name) for x in winteamf | loseteam), 8)

    # --- BASIC INFO ---
    if perc_level >= 1:
        print(f"The winning team still has {len(winteam)} alive out of {len(winteamf)}")

    if perc_level == 2 and winteam:
        ahm = round(statistics.fmean(x.health for x in winteam))
        dhm = round(winteamh / len(winteamf))
        ahs = sum(x.health for x in winteam)
        ahp = round((1 - (ahs / winteamh)) * 100, 1)

        print(f"Average remaining life: {ahm}")
        print(f"Starting average life: {dhm}")
        print(f"Total health lost: {ahp}%")

        print("\nAlive units:")
        counts = tracker(winteam)
        for name, count in counts.items():
            print(f"{name:<{maxname}} : {count}")

        # FIXED: damage dealt calculation
        total_enemy_health = sum(x.health for x in loseteam)
        avg_damage = abs(round(total_enemy_health / rond, 1)) if rond > 0 else 0
        print(f"\nBattle lasted {rond} rounds")
        print(f"Average damage per round: {avg_damage}")

    # --- SIMPLE TABLE ---
    if table_level == 1:
        header = f"{'Creature':<{maxname}} | LvL | Life | Kills"
        print(header)
        print("-" * len(header))

        for x in sorted(winteam, key=lambda w: w.name):
            print(f"{x.name:<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills}")
        print("")
        for x in sorted(loseteam, key=lambda w: w.name):
            print(f"{x.name:<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills}")

    # --- ADVANCED TABLE ---
    if table_level == 2:

        def high_tables(team_alive, team_full, dead=False):
            counts = tracker(team_full)

            if len(team_full) < 15:
                header = f"{'Creature':<{maxname}} | LvL | Life | Kills"
                print(header)
                print("-" * len(header))

                for x in sorted(team_alive, key=lambda w: (w.name, w.kills), reverse=True):
                    print(f"{x.name:<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills}")

                if not dead:
                    dead_units = [x for x in team_full if x.health <= 0]
                    for x in sorted(dead_units, key=lambda w: (w.name, w.kills), reverse=True):
                        print(f"{x.name:<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills}")

            else:
                header = f"{'Creature':<{maxname}} | Number | Avg Life | Total Kills | Avg Kills | Avg Level"
                print(header)
                print("-" * len(header))

                for name in counts:
                    units = [u for u in team_full if u.name == name]
                    avg_life = round(statistics.fmean(u.health for u in units), 1)
                    total_kills = sum(u.kills for u in units)
                    avg_kills = round(statistics.fmean(u.kills for u in units), 2)
                    avg_level = round(statistics.fmean(u.level for u in units))

                    print(f"{name:<{maxname}} | {len(units):^6} | {avg_life:^8} | {total_kills:^11} | {avg_kills:^10} | {avg_level}")

        high_tables(winteam, winteamf)
        print("")
        high_tables(loseteam, loseteam, dead=True)