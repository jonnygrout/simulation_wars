# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import time
import random
import statistics
import math
from collections import defaultdict
from abilities import apply_on_hit, apply_on_turn_start, apply_on_attack, apply_on_kill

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

        unit.gain_xp(xp_gain)

def pad(x):
    return int(x * 1.1) + 1

def frontline(team, maxi, teamf=None):
    if teamf is None:
        teamf = set()
    maxi = max(1, maxi)
    # 1. Remove dead or missing units
    teamf = {u for u in teamf if u in team and u.health > 0}

    # 2. If too big, trim it
    if len(teamf) > maxi:
        teamf = set(random.sample(list(teamf), maxi))

    # 3. Fill missing slots
    needed = maxi - len(teamf)

    if needed > 0:
        melee_pool = [u for u in team if not u.ranged and u not in teamf and u.health > 0]

        if melee_pool:
            picks = random.sample(melee_pool, min(len(melee_pool), needed))
        else:
            # fallback: allow ranged if no melee
            pool = [u for u in team if u not in teamf and u.health > 0]
            picks = random.sample(pool, min(len(pool), needed))

        teamf |= set(picks)

    return teamf

def frontnumbers(team):
    melee_num = 0
    for x in team:
        if x.ranged is False:
            melee_num += 1
    if melee_num > 10:
        num = round((melee_num*3)**0.6)
        if  melee_num < num:
            num = melee_num
    else:
        if melee_num == 0:
            num = 0
            for x in team:
                if x.ranged is True:
                    num += 1
        else:
            num = len(team)
    return num

damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1, team2, Narration=False, Surprise=0, Sup_team=None, Champion=None, stats=True, Sleep=True, xp=False):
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
        if defender.stunned == True:
            dam *= 1.2
        return dam
        
    def morale_brake(team1, team2, team1_front, team2_front, maxi):
        if len(team1) < 10:
            team2_front = frontline(team2, int(maxi * 1.5), team2_front)
        if len(team2) < 10:
            team1_front = frontline(team1, int(maxi * 1.5), team1_front)
        return team1_front, team2_front

    
    def assemble_fronts(team1, team2, team1_front=None, team2_front=None):
        team1_n = frontnumbers(team1)
        team2_n = frontnumbers(team2)
        ad1 = ad2 = 0
        tot = max(team1_n, team2_n)
        if team1_n > 1.3*team2_n and team2_n != 0:
            ad1 = round(team1_n*0.2)
        if team2_n > 1.3*team1_n and team1_n != 0:
            ad2 = round(team2_n*0.2)
        if random.random() > 0.025:
            team1_front = frontline(team1, tot+ad1, teamf=team1_front)
            team2_front = frontline(team2, tot+ad2, teamf=team2_front)
        else:
            team1_front = frontline(team1, tot+ad1)
            team2_front = frontline(team2, tot+ad2)
        return team1_front, team2_front
    
    def fix_fronts(team, team_front, maxi):
        return frontline(team, maxi, team_front)
    
    def check_dead(team, team_f, teamd=None, guy=None):
        if teamd is None:
            teamd = set()
        if guy:
            team.discard(guy)
            team_f.discard(guy)
        else:
            team -= teamd
            team_f -= teamd

    def ranged_team_attack(ateam, dteam, tdamage:list, tdead):
        arange = [x for x in ateam if x.ranged is True]
        alive = [t for t in dteam if t.health > 0]
        if not alive:
            return
        for attacker in arange:
            for _ in range(attacker.attacks):
                if not alive:
                    return
                target = random.choice(alive)
                result = attack(attacker, target, dteam, ateam, set(), tdead, True, ranged_size=len(arange))
                tdamage.append(result[0])
                tdead = result[2]
                if target.health <= 0:
                    alive.remove(target)
        return None


    def melee_attack(t1_f, t2_f, t1d:list, t2d:list, t1dead, t2dead, t1aa=False, t2aa=False):
        ext = 0
        valid1 = [x for x in t1_f if x.health > 0 and (x.attack_counter > 0 or not x.attacked) and x.ranged == False]
        if not valid1:
            valid1 = [x for x in t1_f if x.health > 0]
            ext += 1
        valid2 = [x for x in t2_f if x.health > 0 and (x.attack_counter > 0 or not x.attacked) and x.ranged == False]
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
                    result = attack(t1a, t2a, t2_f, t1_f, t1dead, t2dead, False)
                    t1d.append(result[0])
                    t1dead, t2dead = result[1], result[2]
                if t2a.ranged == False and t2a.health > 0 and t2a.attack_counter != 0:
                    result = attack(t2a, t1a, t1_f, t2_f, t2dead, t1dead, False)
                    t2d.append(result[0])
                    t2dead, t1dead = result[1], result[2]
            elif t2a.ranged == False and t2a.attack_counter != 0:
                #t2a attacks
                result = attack(t2a, t1a, t1_f, t2_f, t2dead, t1dead, False)
                t2d.append(result[0])
                t2dead, t1dead = result[1], result[2]
            if t1a.ranged == False and t1a.health > 0 and t1a.attack_counter != 0 and t1a.first == False:
                result = attack(t1a, t2a, t2_f, t1_f, t1dead, t2dead, False)
                t1d.append(result[0])
                t1dead, t2dead = result[1], result[2]
        return t1d, t2d, t1dead, t2dead, False

    def attack(attacker, defender, enemy_front, friendly_front, adset:set, ddset:set, ranged: bool, ranged_size=None):
        stunned = False
        if attacker.attacked == False:
            stunned, adset, ddset = apply_on_turn_start(attacker, adset, ddset, enemy_front, friendly_front)
        attacker.attacked = True
        attacker.attack_counter = max(0, attacker.attack_counter - 1)
        tdamage = 0
        if stunned is True:
            return 0, adset, ddset
        if defender.health <= 0:
            return 0, adset, ddset
        if ranged == False:
            #24 is the max armor
            hit_chance = random.randint(-7, 17) + attacker.accuracy
        else:
            #ranged chances, accuracy increases hit chance dramaticly, the more archers you have the slightly less accurate they are.
            bottom_chance = min(round(-27+(5*attacker.accuracy)-(12.5*(ranged_size**0.35-1))), 9)
            hit_chance = random.randint(bottom_chance, 19)
        hit_chance, defender, adset, ddset = apply_on_attack(attacker, defender, hit_chance, adset, ddset, enemy_front, friendly_front)
        if hit_chance >= defender.armor:
            tdamage = damage(attacker, defender)
            tdamage, adset, ddset = apply_on_hit(attacker, defender, tdamage, adset, ddset, enemy_front, friendly_front)
            defender.health -= tdamage
            if defender.health <= 0 and defender not in ddset:
                attacker.kills += 1
                ddset.add(defender)
                adset, ddset = apply_on_kill(attacker, defender, adset, ddset, enemy_front, friendly_front)

        return tdamage, adset, ddset
    
    def group_by_name(team):
            groups = defaultdict(list)
            for unit in team:
                groups[unit.name].append(unit)
            return groups
    
    def init_plot_state(team1, team2):
        t1names = {x.name for x in team1}
        t2names = {x.name for x in team2}

        state = {
            "t1names": t1names,
            "t2names": t2names,
            "labels": [f"1: {n}" for n in t1names] + [f"2: {n}" for n in t2names],

            "rounds": [],
            "b1hc": [], "b2hc": [],
            "b1dc": [], "b2dc": [],
            "b1nc": [], "b2nc": [],
            "b1adc": [], "b2adc": [],
            "b1fl": [], "b2fl": [],

            "b1vc": [],
            "b2vc": [],

            "max_health": 1,
            "max_damage": 1,
            "max_units": 1,
            "max_value": 1
        }
        return state
    
    def update_plots(state, team1, team2, t1d, t2d):
        def group_by_name(team):
            groups = defaultdict(list)
            for unit in team:
                groups[unit.name].append(unit)
            return groups

        t1names = state["t1names"]
        t2names = state["t2names"]

        team1_groups = group_by_name(team1)
        team2_groups = group_by_name(team2)

        bar_h  = [sum(u.health for u in team1_groups[n]) for n in t1names]
        bar_d  = [sum(u.power  for u in team1_groups[n]) for n in t1names]
        bar_n  = [len(team1_groups[n]) for n in t1names]
        bar_v = [sum(u.value for u in team1_groups[n]) for n in t1names]

        bar_h2 = [sum(u.health for u in team2_groups[n]) for n in t2names]
        bar_d2 = [sum(u.power  for u in team2_groups[n]) for n in t2names]
        bar_n2 = [len(team2_groups[n]) for n in t2names]
        bar_v2 = [sum(u.value for u in team2_groups[n]) for n in t2names]

        # store history
        state["b1hc"].append(sum(bar_h))
        state["b2hc"].append(sum(bar_h2))
        state["b1dc"].append(sum(bar_d))
        state["b2dc"].append(sum(bar_d2))
        state["b1nc"].append(sum(bar_n))
        state["b2nc"].append(sum(bar_n2))
        state["b1adc"].append(sum(x for x in t1d if x is not None))
        state["b2adc"].append(sum(x for x in t2d if x is not None))
        state["b1vc"].append(sum(bar_v))
        state["b2vc"].append(sum(bar_v2))

        state["rounds"].append(len(state["rounds"]) + 1)

        state["max_health"] = max(state["max_health"], sum(bar_h), sum(bar_h2))
        state["max_damage"] = max(state["max_damage"], sum(bar_d), sum(bar_d2))
        state["max_units"]  = max(state["max_units"], sum(bar_n), sum(bar_n2))
        state["max_value"]  = max(state["max_value"], sum(bar_v), sum(bar_v2))

        # plotting
        plt.clear_data()
        plt.subplots(2, 2)

        labels = state["labels"]

        plt.subplot(1, 1)
        plt.bar(labels, bar_h + bar_h2, orientation="h")
        plt.xlim(0, pad(state["max_health"]))
        plt.title("Health")

        plt.subplot(1, 2)
        plt.bar(labels, bar_d + bar_d2, orientation="h")
        plt.xlim(0, pad(state["max_damage"]))
        plt.title("Damage")

        plt.subplot(2, 1)
        plt.bar(labels, bar_n + bar_n2, orientation="h")
        plt.xlim(0, pad(state["max_units"]))
        plt.title("Number")

        plt.subplot(2, 2)
        plt.bar(labels, bar_v + bar_v2, orientation="h")
        plt.xlim(0, pad(state["max_value"]))
        plt.title("Value")

        plt.clear_terminal()
        plt.show()
    
    def final_plots(state):
        plt.clear_data()
        plt.subplots(2, 2)

        r = state["rounds"]

        plt.subplot(1, 1)
        plt.plot(r, state["b1hc"])
        plt.plot(r, state["b2hc"])
        plt.title("Health")

        plt.subplot(1, 2)
        plt.plot(r, state["b1dc"])
        plt.plot(r, state["b2dc"])
        plt.title("Power")

        plt.subplot(2, 1)
        plt.plot(r, state["b1nc"])
        plt.plot(r, state["b2nc"])
        plt.title("Units")

        plt.subplot(2, 2)
        plt.plot(r, state["b1adc"])
        plt.plot(r, state["b2adc"])
        plt.title("Damage")

        plt.clear_terminal()
        plt.show()

    def ranged_check(team):
        ranged = list()
        for x in team:
            if x.ranged == True:
                ranged.append(x)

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

    if [1 for x in team1 if x.ranged == True]:
        team1_ranged = True
    if [1 for x in team2 if x.ranged == True]:
        team2_ranged = True
    if [1 for x in team1 if x.ranged == False]:
        team1_melee = True
    if [1 for x in team2 if x.ranged == False]:
        team2_melee = True

    if Surprise != 0:
        if Sup_team == team1:
            for x in range(Surprise):
                if len(team1_front) == 0 or len(team2_front) == 0:
                    team1_front, team2_front = assemble_fronts(team1, team2, team1_front, team2_front)
                ranged_team_attack(team1, team2_front, t1d, t2dead)
                check_dead(team2, team2_front, t2dead)
        else:
            for x in range(Surprise):
                if len(team1_front) == 0 or len(team2_front) == 0:
                    team1_front, team2_front = assemble_fronts(team1, team2, team1_front, team2_front)
                ranged_team_attack(team2, team1_front, t2d, t1dead)
                check_dead(team1, team1_front, t1dead)
    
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
        team1_front, team2_front = morale_brake(team1, team2, team1_front, team2_front, minfront)
        if rond % 3 == 1 and (team1_ranged or team2_ranged):
            ranged_team_attack(team1, team2_front, t1d, t2dead)
            ranged_team_attack(team2, team1_front, t2d, t1dead)
            check_dead(team1, team1_front, t1dead)
            check_dead(team2, team2_front, t2dead)
            if len(team1_front) < minfront or len(team2_front) < minfront:
                team1_front = fix_fronts(team1, team1_front, minfront)
                team2_front = fix_fronts(team2, team2_front, minfront)
        if team1_melee or team2_melee:
            while True:
                t1d, t2d, t1dead, t2dead, exit = melee_attack(team1_front, team2_front, t1d, t2d, t1dead, t2dead)
                if exit:
                    break
            # if not t1dead and not t2dead:
                #print("Nobody died!")
            check_dead(team1, team1_front, t1dead)
            check_dead(team2, team2_front, t2dead)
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

    if stats:
        final_plots(plot_state)

    if xp:
        grant_xp(team1, team2_full)
        grant_xp(team2, team1_full)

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