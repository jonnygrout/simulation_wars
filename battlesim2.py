# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import time
import random
import statistics
import math

damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1, team2, Narration=False, Suprise=0, Sup_team=None, Champion=None, stats=True):

    def sleep(am):
        sl = (2/(am+20))*300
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
        
    def frontline(team, tot=False):
        teamf = set()
        teamm = {x for x in team if x.ranged == False}
        if tot != False:
            if len(teamm) >= tot:
                while len(teamf) != tot:
                    teamf.add(random.choice(list(teamm-teamf)))
            else:
                teamf = team
            return teamf
        if len(teamm) > 15:
            num = round(4*(math.sqrt(len(teamm)/4)))
            if len(teamm) >= num:
                while len(teamf) != num:
                    teamf.add(random.choice(list(teamm-teamf)))
            else:
                teamf = teamm
        else:
            teamf = teamm
            if not teamf:
                teamf = team
        return teamf
    
    def assemble_fronts():
        team1_front = frontline(team1)
        team2_front = frontline(team2)
        tot = max(len(team1_front), len(team2_front))
        team1_front = frontline(team1, tot=tot)
        team2_front = frontline(team2, tot=tot)
        return team1_front, team2_front

    def horlin(num):
        if hh > num:
            plt.horizontal_line(num, color="Black")
            return True
        return False
    
    def check_dead(team:set, team_f:set, guy=False):
        if guy:
            team.remove(guy)
            team_f.remove(guy)
        else:
            team = {x for x in team if x.health > 0}
            team_f = {x for x in team_f if x.health > 0}
        return team, team_f

    def ranged_team_attack(ateam, dteam):
        arange = [x for x in ateam if x.ranged == True]
        for x in arange:
            for y in range(x.attacks):
                if [x for x in dteam if x.health > 0]:
                    target = random.choice([x for x in dteam if x.health > 0])
                    attack(x, target)
                else:
                    break
            if not [x for x in dteam if x.health > 0]:
                break


    def melee_attack(t1_f, t2_f, t1aa=False, t2aa=False):
        t1a = random.choice([x for x in t1_f if x.health > 0 and (x.attack_counter > 0 and x.attacked == True) or x.attacked == False])
        t2a = random.choice([x for x in t2_f if x.health > 0 and (x.attack_counter > 0 and x.attacked == True) or x.attacked == False])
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
            if first.ranged == False or second.ranged == False:
                if first.ranged == False:
                    attack(first, second)
                if second.ranged == False:
                    attack(second, first)

    def attack(attacker, defender):
        global team1_front, team2_front
        attacker.attacked = True
        attacker.attack_counter -= 1
        if random.randint(1, 20) + attacker.accuracy >= defender.armor:
            tdamage = damage(attacker, defender)
            defender.health -= tdamage
            if defender.health <= 0:
                attacker.kills += 1
                return False
        return True

    # the actual battle
    team1_full = team1
    team2_full = team2
    team1_fullhealth = sum(x.health for x in team1)
    team2_fullhealth = sum(x.health for x in team2)
    team1_front, team2_front = assemble_fronts()
    war = True
    rond = 1
    roundp = []
    fln = []
    asdf = 0
    if stats:
        t1h = []
        t2h = []
        t1h.append(sum(x.health for x in team1))
        t2h.append(sum(x.health for x in team2))
        fln.append(min(len(team1_front), len(team2_front)))
        hd = len(str(max(t1h[0], t2h[0])))
        hh = max(t1h[0], t2h[0])
        plt.clear_terminal()
        plt.subplots(1, 2)
        plt.subplot(1, 1)
        plt.title("Health")
        plt.xlabel("Round")
        plt.ylabel("Health")
        plt.horizontal_line(10)
        for y in range(0, 10):
            if horlin(10**y):
                asdf = 10**y
            else:
                break
        for x in range(1, 10):
            horlin(asdf*x)
        plt.subplot(1, 2)
        plt.title("Front line numbers")
    
    while war == True:
        if stats:
            roundp.append(rond)
            if rond != 1:
                t1h.append(sum(x.health for x in team1))
                t2h.append(sum(x.health for x in team2))
                fln.append(min(len(team1_front), len(team2_front)))
            plt.clear_data()
            plt.subplot(1, 1)
            plt.plot(roundp, t1h, label="Team 1", color="Blue")
            plt.plot(roundp, t2h, label="Team 2", color="Red")
            plt.ylim(0, round(1.5*max(t1h[0], t2h[0]), -1*(hd-1)))
            plt.xlim(0, None)
            plt.subplot(1, 2)
            plt.plot(roundp, fln)
            plt.ylim(0, round(fln[0]*1.5))
            plt.xlim(0, None)
            plt.clear_terminal()
            plt.show()
        rond += 1
        team1fa = len(team1_front)
        team2fa = len(team2_front)
        if team1fa < team2fa:
            minfront = team1fa
        else:
            minfront = team2fa
        for x in range(minfront):
            if not (team1_front and team2_front):
                team1_front, team2_front = assemble_fronts()
            melee_attack(team1_front, team2_front)
            team1, team1_front = check_dead(team1, team1_front)
            team2, team2_front = check_dead(team2, team2_front)
        if not (team1_front and team2_front):
            team1_front, team2_front = assemble_fronts()
        ranged_team_attack(team1, team2_front)
        ranged_team_attack(team2, team1_front)
        team1, team1_front = check_dead(team1, team1_front)
        team2, team2_front = check_dead(team2, team2_front)
        for x in team1_front|team2_front:
            x.attacked = False

        # checks for winners (team1 or team2 being empty)
        if not team1:
            war = False

        if not team2:
            war = False
        
        if stats:
            sleep(max(len(team1_full), len(team2_full))/2)
            pass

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

            def high_tables(team, teamf):
                if len(teamf) < 15:
                    header = f"{'Creature':<{maxname}} | Life | Kills"
                    print(header)
                    print("-"*len(header))
                    for x in sorted(team, key=lambda w: (w.name, w.kills), reverse=True):
                        print(f"{x.name:<{maxname}} | {round(x.health):>3}  | {x.kills}")
                    for x in sorted((y for y in teamf if y.health < 1), key=lambda w: (w.name, w.kills), reverse=True):
                        print(f"{x.name:<{maxname}} | {round(x.health):>3}  | {x.kills}")
                else:
                    header = f"{'Creature':<{maxname}} | Number | Average Life | Total Kills | Average Kills"
                    print(header)
                    print("-"*len(header))
                    nlt = list(x.name for x in team)
                    nltr = []
                    for y in nlt:
                        if y not in nltr:
                            nltr.append(y)
                    for x in nltr:
                        print(f"{x:<{maxname}} | {tracker(teamf, x):^6} | {round(statistics.fmean(y.health for y in teamf if y.name == x)):^12} | {sum((y.kills for y in teamf if y.name == x), 0):^10} | {round(statistics.fmean(y.kills for y in teamf if y.name == x), 2):^13}")

            high_tables(winteam, winteamf)
            lose = input("Would you like to see the other team's stats? (y/n) ")
            if lose == "y":
                high_tables(loseteam, loseteam)
        return None