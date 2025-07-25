# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import time
import random
import statistics
import math

def frontline(team, maxi):
        #takes longest time
        teamm = [x for x in team if x.ranged is False]
        if teamm:
            if len(teamm) >= maxi:
                teamf = set(random.sample(list(teamm), maxi))
            else:
                teamf = set(teamm)
        else:
            teamf = team
        return teamf

def frontnumbers(team):
    melee_num = 0
    for x in team:
        if x.ranged is False:
            melee_num += 1
    if melee_num > 15:
        num = round(4*(math.sqrt(melee_num/4)))
        if not melee_num >= num:
            num = melee_num
    else:
        if melee_num == 0:
            num = 0
            for x in team:
                if x.ranged is True:
                    num += 1
        else:
            num = melee_num
    return num

damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1, team2, Narration=False, Suprise=0, Sup_team=None, Champion=None, stats=True):
    def sleep(am):
        sl = (2/(am+20))*50
        time.sleep(sl)

    def damage(attacker, defender):
        # randomizes damage
        dam = 0
        if attacker.power == 1:
            dam =  1
        if attacker.power == 2:
            dam = random.randint(1, 3)
        if 3 <= attacker.power <= 10:
            dam = random.randint(attacker.power - 2, attacker.power + 2)
        if 11 <= attacker.power <= 20:
            dam = random.randint(attacker.power - 4, attacker.power + 4)
        if 21 <= attacker.power <= 30:
            dam = random.randint(attacker.power - 8, attacker.power + 8)
        if 31 <= attacker.power <= 50:
            dam = random.randint(attacker.power - 12, attacker.power + 12)
        if 51 <= attacker.power <= 100:
            dam = random.randint(attacker.power - 20, attacker.power + 20)
        if 101 <= attacker.power <= 1000:
            dam = random.randint(attacker.power - 50, attacker.power + 50)
        if attacker.power > 1000:
            dam = random.randint(attacker.power - 500, attacker.power + 500)
        # resistance and vurablility
        if attacker.damage_type in defender.resist:
            dam = 1*(dam/3)
        if attacker.damage_type in defender.weak_to:
            dam = 5*(dam/3)
        return dam
        
    
    
    def assemble_fronts():
        team1_n = frontnumbers(team1)
        team2_n = frontnumbers(team2)
        tot = max(team1_n, team2_n)
        team1_front = frontline(team1, tot)
        team2_front = frontline(team2, tot)
        return team1_front, team2_front
    
    def check_dead(team:set, team_f:set, teamd = set, guy=False):
        if guy:
            team.remove(guy)
            team_f.remove(guy)
        else:
            team -= teamd
            team_f -= teamd

    def ranged_team_attack(ateam, dteam, tdamage:list, tdead):
        arange = [x for x in ateam if x.ranged is True]
        for x in arange:
            for y in range(x.attacks):
                if [x for x in dteam if x.health > 0]:
                    target = random.choice([x for x in dteam if x.health > 0])
                    tdamage.append(attack(x, target, tdead, True))
                else:
                    break
            if not [x for x in dteam if x.health > 0]:
                break
        return None


    def melee_attack(t1_f, t2_f, t1d:list, t2d:list, t1dead, t2dead, t1aa=False, t2aa=False):
        t1a = random.choice([x for x in t1_f if x.health > 0 and (x.attack_counter > 0 and x.attacked is True) or x.attacked is False])
        t2a = random.choice([x for x in t2_f if x.health > 0 and (x.attack_counter > 0 and x.attacked is True) or x.attacked is False])
        if t1aa:
            t1a = t1aa
        if t2aa:
            t2a = t2aa
        ator = random.randint(1, 100)
        if ator > 50:
            first = t1a
            second = t2a
        else:
            first = t2a
            second = t1a
        if first.attack_counter == 0:
            first.attack_counter = first.attacks
        if second.attack_counter == 0:
            second.attack_counter = second.attacks
        for x in range(min(first.attacks, second.attacks)):
            if first.ranged is False or second.ranged is False:
                if first.ranged is False:
                    if ator > 50:
                        t1d.append(attack(first, second, t2dead, first.ranged))
                    else:
                        t2d.append(attack(first, second, t1dead, first.ranged))
                if second.ranged is False:
                    if ator > 50:
                        t2d.append(attack(second, first, t1dead, second.ranged))
                    else:
                        t1d.append(attack(second, first, t2dead, second.ranged))
        return t1d, t2d, t1dead, t2dead

    def attack(attacker, defender, dset:set, ranged: bool):
        attacker.attacked = True
        attacker.attack_counter -= 1
        tdamage = 0
        if ranged == False:
            ran_hit = random.randint(1, 20)
        else:
            ran_hit = random.randint(-40, 20)
        if ran_hit + attacker.accuracy >= defender.armor:
            tdamage = damage(attacker, defender)
            defender.health -= tdamage
            if defender.health <= 0:
                attacker.kills += 1
                dset.add(defender)
        return tdamage

    # the actual battle
    team1_full = frozenset(x for x in team1)
    team2_full = frozenset(x for x in team2)
    team1_fullhealth = sum(x.health for x in team1)
    team2_fullhealth = sum(x.health for x in team2)
    team1_front, team2_front = assemble_fronts()
    war = True
    rond = 1
    roundp = []
    if stats:
        t1names = {x.name for x in team1}
        t2names = {x.name for x in team2}
        bar_labels = []
        bar_h = []
        bar_d = []
        bar_n = []
        bar_v = []
        bar_h2 = []
        bar_d2 = []
        bar_n2 = []
        bar_v2 = []
        b1hc = []
        b1dc = []
        b1nc = []
        b1adc = []
        b2hc = []
        b2dc = []
        b2nc = []
        b2adc = []
        b1fl = []
        b2fl = []
        for y in t1names:
            bar_labels.append(f"1: {y}")
            bar_h.append(sum(x.health for x in team1 if x.name == y))
            bar_d.append(sum(x.power for x in team1 if x.name == y))
            bar_n.append(len([x for x in team1 if x.name == y]))
            bar_v.append(round((sum(x.value for x in team1 if x.name == y)/sum(x.value for x in team1))*100))
        for y in t2names:
            bar_labels.append(f"2: {y}")
            bar_h2.append(sum(x.health for x in team2 if x.name == y))
            bar_d2.append(sum(x.power for x in team2 if x.name == y))
            bar_n2.append(len([x for x in team2 if x.name == y]))
            bar_v2.append(round((sum(x.value for x in team2 if x.name == y)/sum(x.value for x in team2))*100))
        t1h = []
        t2h = []
        t1d = []
        t2d = []
        timsuspis = {}
        t1dt = [0]
        t2dt = [0]
        t1h.append(sum(x.health for x in team1))
        t2h.append(sum(x.health for x in team2))
        ht = max(max(bar_h), max(bar_h2))
        dt = max(max(bar_d), max(bar_d2))
        nt = max(max(bar_n), max(bar_n2))
        #plt.clear_terminal()
        plt.subplots(2, 2)
        plt.subplot(1, 1)
        plt.title("Health")
        plt.subplot(1, 2)
        plt.title("Damage")
        plt.subplot(2, 1)
        plt.title("Number")
        plt.subplot(2, 2)
        plt.title("Value")
        
    if Suprise != 0:
        if Sup_team == team1:
            for x in range(Suprise):
                if not (team1_front and team2_front):
                    team1_front, team2_front = assemble_fronts()
                ranged_team_attack(team1, team2_front, t1d)
                team2, team2_front = check_dead(team2, team2_front)
        else:
            for x in range(Suprise):
                if not (team1_front and team2_front):
                    team1_front, team2_front = assemble_fronts()
                ranged_team_attack(team2, team1_front, t2d)
                team1, team1_front = check_dead(team1, team1_front)
    
    while war is True:
        for x in range(30):
            if len(team2) == x:
                timsuspis[str(len(team2))] = rond
        t1dead = set()
        t2dead = set()
        if stats:
            b1hc.append(sum(bar_h))
            b1dc.append(sum(bar_d))
            b1nc.append(sum(bar_n))
            b1adc.append(sum(t1d))
            b2hc.append(sum(bar_h2))
            b2dc.append(sum(bar_d2))
            b2nc.append(sum(bar_n2))
            b2adc.append(sum(t2d))
            bar_h = []
            bar_h2 = []
            bar_d = []
            bar_d2 = []
            bar_n = []
            bar_n2 = []
            roundp.append(rond)
            for y in t1names:
                bar_h.append(sum(x.health for x in team1 if x.name == y))
                bar_d.append(sum(x.power for x in team1 if x.name == y))
                bar_n.append(len([x for x in team1 if x.name == y]))
            for y in t2names:
                bar_h2.append(sum(x.health for x in team2 if x.name == y))
                bar_d2.append(sum(x.power for x in team2 if x.name == y))
                bar_n2.append(len([x for x in team2 if x.name == y]))
            plt.clear_data()
            plt.subplot(1, 1)
            plt.bar(bar_labels, bar_h + bar_h2, color="Blue", orientation="h", width=0.6)
            plt.xlim(0, ht)
            plt.subplot(1, 2)
            plt.bar(bar_labels, bar_d + bar_d2, color="Blue", orientation="h", width=0.6)
            plt.xlim(0, dt)
            plt.subplot(2, 1)
            plt.bar(bar_labels, bar_n + bar_n2, color="Blue", orientation="h", width=0.6)
            plt.xlim(0, nt)
            plt.subplot(2, 2)
            plt.bar(bar_labels, bar_v + bar_v2, color="Blue", orientation="h", width=0.6)
            plt.xlim(0, 100)
            plt.clear_terminal()
            plt.show()
        rond += 1
        team1fa = len(team1_front)
        team2fa = len(team2_front)
        t1d = []
        t2d = []
        if team1fa < team2fa:
            minfront = team1fa
        else:
            minfront = team2fa
        ranged_team_attack(team1, team2_front, t1d, t2dead)
        ranged_team_attack(team2, team1_front, t2d, t1dead)
        check_dead(team1, team1_front, t1dead)
        check_dead(team2, team2_front, t2dead)
        for x in range(minfront):
            if len(team1_front) < minfront or len(team2_front) < minfront:
                team1_front, team2_front = assemble_fronts()
            if len(team1_front) < minfront or len(team2_front) < minfront:
                break
            t1d, t2d, t1dead, t2dead = melee_attack(team1_front, team2_front, t1d, t2d, t1dead, t2dead)
            check_dead(team1, team1_front, t1dead)
            check_dead(team2, team2_front, t2dead)
        if not (team1_front and team2_front):
            team1_front, team2_front = assemble_fronts()
        # ranged_team_attack(team1, team2_front, t1d, t2dead)
        # ranged_team_attack(team2, team1_front, t2d, t1dead)
        # check_dead(team1, team1_front, t1dead)
        # check_dead(team2, team2_front, t2dead)
        b1fl.append(len(team1_front))
        b2fl.append(len(team2_front))
        for x in team1_front|team2_front:
            x.attacked = False
        if len(team2) == 1:
            print("yes")

        # checks for winners (team1 or team2 being empty)
        if not team1:
            war = False

        if not team2:
            war = False
        
        if stats:
            sleep(max(len(team1_full), len(team2_full)))

    if stats:
        plt.clear_data()
        b1hc.append(sum(bar_h))
        b1dc.append(sum(bar_d))
        b1nc.append(sum(bar_n))
        b1adc.append(sum(t1d))
        b2hc.append(sum(bar_h2))
        b2dc.append(sum(bar_d2))
        b2nc.append(sum(bar_n2))
        b2adc.append(sum(t2d))
        b1fl.append(len(team1_front))
        b2fl.append(len(team2_front))
        bar_h = []
        bar_d = []
        bar_n = []
        bar_h2 = []
        bar_d2 = []
        bar_n2 = []
        roundp.append(rond)
        for y in t1names:
            bar_h.append(sum(x.health for x in team1 if x.name == y))
            bar_d.append(sum(x.power for x in team1 if x.name == y))
            bar_n.append(len([x for x in team1 if x.name == y]))
        for y in t2names:
            bar_h2.append(sum(x.health for x in team2 if x.name == y))
            bar_d2.append(sum(x.power for x in team2 if x.name == y))
            bar_n2.append(len([x for x in team2 if x.name == y]))
        plt.clear_data()
        plt.subplots(3, 3)
        plt.subplot(1, 1)
        plt.bar(bar_labels, bar_h + bar_h2, color="Green", orientation="h", width=0.5)
        plt.xlim(0, ht)
        plt.subplot(1, 2)
        plt.bar(bar_labels, bar_d + bar_d2, color="Green", orientation="h", width=0.5)
        plt.xlim(0, dt)
        plt.subplot(1, 3)
        plt.bar(bar_labels, bar_n + bar_n2, color="Green", orientation="h", width=0.5)
        plt.xlim(0, nt)
        plt.subplot(2, 1)
        plt.bar(bar_labels, bar_v + bar_v2, color="Green", orientation="h", width=0.5)
        plt.xlim(0, 100)
        plt.subplot(2, 2)
        plt.plot(roundp, b1hc, label="Team 1", color="Blue")
        plt.plot(roundp, b2hc, label="Team 2", color="Red")
        plt.ylim(0, max(max(b1hc), max(b2hc)))
        plt.title("Health Graph")
        plt.subplot(2, 3)
        plt.plot(roundp, b1dc, label="Team 1", color="Blue")
        plt.plot(roundp, b2dc, label="Team 2", color="Red")
        plt.ylim(0, max(max(b1dc), max(b2dc)))
        plt.title("Power Graph")
        plt.subplot(3, 1)
        plt.plot(roundp, b1nc, label="Team 1", color="Blue")
        plt.plot(roundp, b2nc, label="Team 2", color="Red")
        plt.ylim(0, max(max(b1nc), max(b2nc)))
        plt.title("Numbers Graph")
        plt.subplot(3, 2)
        plt.plot(roundp, b1adc, label="Team 1", color="Blue")
        plt.plot(roundp, b2adc, label="Team 2", color="Red")
        plt.ylim(0, max(max(b1adc), max(b2adc)))
        plt.title("Damage Graph")
        plt.subplot(3, 3)
        plt.plot(roundp, b1fl, color="Blue")
        plt.plot(roundp, b2fl, color="Red")
        plt.clear_terminal()
        plt.show()
        print(timsuspis)
        
        

    return team1, team2, team1_full, rond, team1_fullhealth, team2_fullhealth, team2_full


def stats(winteam, winteamf, rond, table_level, perc_level, winteamh, loseteam):
        
        def tracker(list, name):
            instances = 0
            for x in list:
                if x.name == name:
                    instances += 1
            return instances
        
        maxname = max(max(len(x.name) for x in winteamf|loseteam), 8)

        if perc_level >= 1:
            print(f"The winning team still has {len(winteam)} alive out of {len(winteamf)}")

        if perc_level == 2:
            ahm = round(statistics.fmean(x.health for x in winteam ))
            dhm = round(winteamh/len(winteamf))
            ahs = sum(x.health for x in winteam)
            ahp = round((1-(ahs/winteamh))*100, 1)
            print(f"The average life of your alive creatures is {ahm}, your starting army had average life of {dhm}, you have lost {abs(ahp)} of your army's health total.")
            print("These are your alive units:")
            alive_types = set(y.name for y in winteam)
            alu = set()
            for x in alive_types|alu:
                print(f"{x:<{maxname}} : {tracker(winteam, x)}")
                alu.add(x)
            dhse = sum(x.health for x in loseteam)
            print(f"You won in {rond} rounds, which means you dealt an average of {abs(round(dhse/rond, 1))} damage a round.")

        if table_level == 1:
            header = f"{'Creature':<{maxname}} | Life | Kills"
            print(header)
            print("-"*len(header))
            for x in sorted(winteam, key=lambda w: (w.name)):
                print(f"{x.name:<{maxname}} | {x.health:>3}  | {x.kills}")
            lose = input("would you like to see the other team's stats? (y/n) ")
            if lose == "y":
                for x in sorted(loseteam, key=lambda w: (w.name)):
                    print(f"{x.name:<{maxname}} | {x.health:>3}  | {x.kills}")

        if table_level == 2:

            def high_tables(team, teamf, dead=False):
                if len(teamf) < 15:
                    header = f"{'Creature':<{maxname}} | Life | Kills"
                    print(header)
                    print("-"*len(header))
                    for x in sorted(team, key=lambda w: (w.name, w.kills), reverse=True):
                        print(f"{x.name:<{maxname}} | {round(x.health):>3}  | {x.kills}")
                    if not dead:
                        for x in sorted((y for y in teamf if y.health < 1), key=lambda w: (w.name, w.kills), reverse=True):
                            print(f"{x.name:<{maxname}} | {round(x.health):>3}  | {x.kills}")
                else:
                    header = f"{'Creature':<{maxname}} | Number | Average Life | Total Kills | Average Kills"
                    print(header)
                    print("-"*len(header))
                    nlt = list(x.name for x in teamf)
                    nltr = []
                    for y in nlt:
                        if y not in nltr:
                            nltr.append(y)
                    for x in nltr:
                        print(f"{x:<{maxname}} | {tracker(teamf, x):^6} | {round(statistics.fmean(y.health for y in teamf if y.name == x)):^12} | {sum((y.kills for y in teamf if y.name == x), 0):^10} | {round(statistics.fmean(y.kills for y in teamf if y.name == x), 2):^13}")

            high_tables(winteam, winteamf)
            lose = input("Would you like to see the other team's stats? (y/n) ")
            if lose == "y":
                high_tables(loseteam, loseteam, dead=True)
        return None