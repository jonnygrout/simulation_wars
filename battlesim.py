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
def simulate_battle(team1, team2, Narration=False, Suprise=0, Sup_team=None, Champion=None):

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
        

    def choose_target(d_team_front, d_team):
        '''returns valid target'''
        can_hit = d_team_front
        # checks if they can hit ranged
        if True in [x.ranged for x in d_team] and not d_team_front:
            can_hit = d_team
        target =  random.choice(list(can_hit))
        while target.ranged == True and False in [x.ranged for x in d_team]:
            if True in [x.ranged for x in d_team] and not d_team_front:
                can_hit = d_team
            target =  random.choice(list(can_hit))
        return target

    
    def team_attack(a_team_front:set, a_team:set, a_team_dead:set, d_team_front:set, d_team:set):
        r = 0
        d_team_dead = set()
        a_ranged = {w for w in a_team|a_team_dead if w.ranged == True}
        d_teamfront_temp = set()
        for x in a_team_front|a_team_dead|a_ranged:
            for y in range(x.attacks):
                # checks for dead people and removes them
                if not d_team:
                    break
                if not d_team_front|d_teamfront_temp:
                    break
                target = choose_target(d_team_front|d_teamfront_temp, d_team)
                # checks for a hit and does damage
                if (random.randrange(5, 18) + x.accuracy) >= target.armor:
                    tdamage = damage(x, target)
                    target.health -= tdamage
                    # checks for dead target and adds kill, then asigns someone to defencive temperary front line, wicth later becomes real front line
                    if target.health <= 0:
                        x.kills += 1
                        d_team_dead.add(target)
                        if target not in d_team:
                            print("hi")
                        d_team.remove(target)
                        print(target, id(target))
                        if target in d_team_front:
                            d_team_front.remove(target)
                        if target in d_teamfront_temp:
                            d_teamfront_temp.remove(target)
                        d_team_melee = {x for x in d_team if x.ranged == False}
                        if len(d_team_melee) > 15: # and r < round(8*(math.sqrt(len(d_team_melee)/4))):
                            if round(4*(math.sqrt(len(d_team_melee)/4))) >= len(d_team_front|d_teamfront_temp):
                                if d_team_melee:
                                    d_teamfront_temp.add(random.choice(list(d_team_melee-(d_team_front|d_teamfront_temp))))
                                    r += 1
                                else:
                                    d_teamfront_temp = d_team
                        else:
                            d_teamfront_temp = d_team_melee
            if not d_team:
                break
        return a_team, d_team, d_team_dead, d_team_front, d_teamfront_temp

    def horlin(num):
        if hh > num:
            plt.horizontal_line(num, color="Black")
            return True
        return False

    # the actual battle
    team1_full = team1
    team2_full = team2
    team1_fullhealth = sum(x.health for x in team1)
    team2_fullhealth = sum(x.health for x in team2)
    war = True
    rond = 0
    roundp = []
    asdf = 0
    t1h = []
    t2h = []
    t1h.append(sum(x.health for x in team1))
    t2h.append(sum(x.health for x in team2))
    hd = len(str(max(t1h[0], t2h[0])))
    hh = max(t1h[0], t2h[0])
    plt.clear_terminal()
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
    team1_melee = {x for x in team1 if x.ranged == False}
    team2_melee = {x for x in team2 if x.ranged == False}
    if len(team1) > 15:
        team1_front_num = round(4*(math.sqrt(len(team1_melee)/4)))
        team1_front = set()
        if Champion:
            if Champion.ranged == False:
                team1_front.add(Champion)
        while len(team1_front) < team1_front_num and len(team1_melee) >= team1_front_num:
            team1_front.add(random.choice(list(team1_melee-team1_front)))
    else:
        team1_front = team1_melee
    if len(team2) > 15:
        team2_front_num = round(4*(math.sqrt(len(team2_melee)/4)))
        team2_front = set()
        while len(team2_front) < team2_front_num and len(team2_melee) >= team2_front_num:
            team2_front.add(random.choice(list(team2_melee-team2_front)))
    else:
        team2_front = team2_melee
    while war == True:
        team1_melee = {x for x in team1 if x.ranged == False}
        team2_melee = {x for x in team2 if x.ranged == False}
        if len(team1_melee) <= 15:
            team1_front = team1
        if len(team2_melee) <= 15:
            team2_front = team2
        roundp.append(rond)
        if rond != 0:
            t1h.append(sum(x.health for x in team1))
            t2h.append(sum(x.health for x in team2))
        # plt.clear_data()
        # plt.plot(roundp, t1h, label="Team 1", color="Blue")
        # plt.plot(roundp, t2h, label="Team 2", color="Red")
        # plt.ylim(0, round(1.5*max(t1h[0], t2h[0]), -1*(hd-1)))
        # plt.xlim(0, None)
        # plt.clear_terminal()
        # plt.show()
        rond += 1
        team1, team2, team2_dead, team2_front, team2frt = team_attack(team1_front, team1, set(), team2_front, team2)
        team2, team1, fred, team1_front, team1frt = team_attack(team2_front, team2, team2_dead, team1_front, team1)
        team2_front = team2_front|team2frt
        team1_front = team1_front|team1frt
        team1_melee = {q for q in team1 if q.ranged == False}
        team2_melee = {z for z in team2 if z.ranged == False}
        if len(team1_melee) > 15:
            while len(team1_front) < team1_front_num and len(team1_melee) >= team1_front_num:
                team1_front.add(random.choice(list(team1_melee-team1_front)))
        if len(team2_melee) > 15:
            while len(team2_front) < team2_front_num and len(team2_melee) >= team2_front_num:
                team2_front.add(random.choice(list(team2_melee-team2_front)))

        # checks for winners (team1 or team2 being empty)
        if not team1:
            war = False

        if not team2:
            war = False
        
        sleep(max(len(team1_full), len(team2_full))/2)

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