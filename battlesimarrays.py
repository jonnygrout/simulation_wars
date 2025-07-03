import random
import statistics
import math

damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1, team2, Narration=False, Suprise=0, Sup_team=None, Champion=None):
    wsq1 = math.sqrt(len([x for x in team1 if x.ranged == False])/4)
    wsq2 = math.sqrt(len([x for x in team2 if x.ranged == False])/4)
    row1, col1 = (int(round(wsq1)+3+(math.sqrt(len([x for x in team1 if x.ranged == True])/4))), int(round(4*wsq1)+1))
    row2, col2 = (int(round(wsq2)+3+(math.sqrt(len([x for x in team2 if x.ranged == True])/4))), int(round(4*wsq2)+1))
    team1a = [[0]*row1 for x in range(col1)]
    team2a = [[0]*row2 for x in range(col2)]
    t1 = list(team1)
    t2 = list(team2)
    cre_ind_1 = {t1[x]:x for x in range(len(t1))}
    ind_cre_1 = {x:t1[x] for x in range(len(t1))}
    cre_ind_2 = {t2[x]:x for x in range(len(t2))}
    ind_cre_2 = {x:t2[x] for x in range(len(t2))}
    team1_melee = [x for x in team1 if x.ranged == False]
    team2_melee = [x for x in team2 if x.ranged == False]
    team1_ranged = [x for x in team1 if x.ranged == True]
    team2_ranged = [x for x in team2 if x.ranged == True]
    he = 0
    for row in team1a:
        if not team1_melee and he != 2:
            he += 1
            continue
        for item in range(len(row)):
            if not team1_melee and team1_ranged and he != 0:
                row[item] = cre_ind_1[team1_ranged[0]]
                team1_ranged.pop(0)
                continue
            if team1_melee:
                row[item] = cre_ind_1[team1_melee[0]]
                team1_melee.pop(0)
    he = 0
    for row in team2a:
        if not team2_melee and he != 2:
            he += 1
            continue
        for item in range(len(row)):
            if not team2_melee and team2_ranged and he != 0:
                row[item] = cre_ind_2[team2_ranged[0]]
                team2_ranged.pop(0)
                continue
            if team2_melee:
                row[item] = cre_ind_2[team2_melee[0]]
                team2_melee.pop(0)


    def damage(attacker, defender):
        # randomizes damage
        dam = 0
        if attacker.power == 1:
            dam =  1
        if attacker.power == 2:
            dam =  random.randint(1, 3)
        if 3 <= attacker.power <= 10:
            dam =  random.randint(attacker.power - 2, attacker.power + 2)
        if 11 <= attacker.power <= 20:
            dam =  random.randint(attacker.power - 4, attacker.power + 4)
        if 21 <= attacker.power <= 30:
            dam =  random.randint(attacker.power - 8, attacker.power + 8)
        if 31 <= attacker.power <= 50:
            dam =  random.randint(attacker.power - 12, attacker.power + 12)
        if 51 <= attacker.power <= 100:
            dam =  random.randint(attacker.power - 20, attacker.power + 20)
        if 101 <= attacker.power <= 1000:
            dam =  random.randint(attacker.power - 50, attacker.power + 50)
        if attacker.power > 1000:
            dam =  random.randint(attacker.power - 500, attacker.power + 500)
        # resistance and vurablility
        if attacker.damage_type in defender.resist:
            dam = 1*(dam/3)
        if attacker.damage_type in defender.weak_to:
            dam = 5*(dam/3)
        return dam
        

    def choose_target(d_team_front, d_team, d_teama):
        '''returns valid target'''
        can_hit = [x for x in d_teama[0] if x != 0]
        # checks if they can hit ranged
        if len([x.ranged for x in d_team]) == 1 and [x for x in d_team if x.ranged == True]:
            for row in d_teama:
                for item in len(row):
                    if row[item] != 0:
                        can_hit.append(row[item])
        target =  random.choice(can_hit)
        while target.ranged == True and False in [x.ranged for x in d_team]:
            if True in [x.ranged for x in d_team] and all(x == 0 for x in d_teama[0]):
                can_hit = d_team
            target =  random.choice(can_hit)
        return target

    
    def team_attack(a_team_front, a_team, a_team_dead, d_team_front, d_team, ateama, dteama):
        d_team_dead = set()
        a_ranged = {w for w in a_team|a_team_dead if w.ranged == True}
        d_teamfront_temp = set()
        for x in a_team_front|a_team_dead|a_ranged:
            for y in range(x.attacks):
                # checks for dead people and removes them
                d_team_dead.update(w for w in d_team if w.health <= 0)
                d_team = d_team - d_team_dead
                d_team_front -= d_team_dead
                d_teamfront_temp -= d_team_dead
                if not d_team:
                    break
                target = choose_target(d_team_front|d_teamfront_temp, d_team)
                # checks for a hit and does damage
                if (random.randrange(5, 18) + x.accuracy) >= target.armor:
                    tdamage = damage(x, target)
                    target.health -= tdamage
                    # checks for dead target and adds kill, then asigns someone to defencive temperary front line, wicth later becomes real front line
                    if target.health <= 0:
                        x.kills += 1
                        d_team_melee = [x for x in d_team if x.ranged == False]
                        if len(d_team_melee) > 15:
                            if round(4*(math.sqrt(len(d_team_melee)/4))) == len(d_team_front|d_teamfront_temp):
                                if d_team_melee:
                                    d_teamfront_temp.add(random.choice(d_team_melee))
                                else:
                                    d_teamfront_temp = set(d_team)
                        d_teamfront_temp = set(d_team_melee)
            if not d_team:
                break
        return a_team, d_team, d_team_dead, d_team_front, d_teamfront_temp

    # the actual battle
    team1_full = team1
    team2_full = team2
    team1_fullhealth = sum(x.health for x in team1)
    team2_fullhealth = sum(x.health for x in team2)
    war = True
    rond = 0
    team1_melee = {x for x in team1 if x.ranged == False}
    team2_melee = {x for x in team2 if x.ranged == False}
    if len(team1) > 15:
        team1_front_num = round(4*(math.sqrt(len(team1_melee)/4)))
        team1_front = set()
        if Champion:
            if Champion.ranged == False:
                team1_front.add(Champion)
        while len(team1_front) < team1_front_num and len(team1_melee) > team1_front_num:
            team1_front.add(random.choice(list(team1_melee)))
    else:
        team1_front = team1_melee
    if len(team2) > 15:
        team2_front_num = round(4*(math.sqrt(len(team2_melee)/4)))
        team2_front = set()
        while len(team2_front) < team2_front_num and len(team2_melee) > team2_front_num:
            team2_front.add(random.choice(list(team2_melee)))
    else:
        team2_front = team2_melee
    while war == True:
        team1_melee = {x for x in team1 if x.ranged == False}
        team2_melee = {x for x in team2 if x.ranged == False}
        if len(team1_melee) <= 15:
            team1_front = team1
        if len(team2_melee) <= 15:
            team2_front = team2
        rond += 1
        team1, team2, team2_dead, team2_front, team2frt = team_attack(team1_front, team1, set(), team2_front, team2)
        team2, team1, fred, team1_front, team1frt = team_attack(team2_front, team2, team2_dead, team1_front, team1)
        team2_front = team2_front|team2frt
        team1_front = team1_front|team1frt
        team1_melee = [q for q in team1 if q.ranged == False]
        team2_melee = [z for z in team2 if z.ranged == False]
        if len(team1) > 15:
            while len(team1_front) < team1_front_num and len(team1_melee) > team1_front_num:
                team1_front.add(random.choice(team1_melee))
        if len(team2) > 15:
            while len(team2_front) < team2_front_num and len(team2_melee) > team2_front_num:
                team2_front.add(random.choice([x for x in team2 if x.ranged == False]))

        # checks for winners (team1 or team2 being empty)
        if not team1:
            war = False

        if not team2:
            war = False

    return team1, team2, team1_full, rond, team1_fullhealth, team2_fullhealth, team2_full


def stats(winteam, winteamf, rond, table_level, perc_level, winteamh, loseteam):
        
        def tracker(list, name):
            instances = 0
            for x in list:
                if x.name == name:
                    instances += 1
            return instances
        
        maxname = max(max(len(x.name) for x in winteamf), 8)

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

        if table_level == 2:
            if len(winteamf) < 15:
                header = f"{'Creature':<{maxname}} | Life | Kills"
                print(header)
                print("-"*len(header))
                for x in sorted(winteam, key=lambda w: (w.name, w.kills), reverse=True):
                    print(f"{x.name:<{maxname}} | {round(x.health):>3}  | {x.kills}")
                for x in sorted((y for y in winteamf if y.health < 1), key=lambda w: (w.name, w.kills), reverse=True):
                    print(f"{x.name:<{maxname}} | {round(x.health):>3}  | {x.kills}")
            else:
                header = f"{'Creature':<{maxname}} | Number | Average Life | Total Kills"
                print(header)
                print("-"*len(header))
                nlt = list(x.name for x in winteamf)
                nltr = []
                for y in nlt:
                    if y not in nltr:
                        nltr.append(y)
                for x in nltr:
                    print(f"{x:<{maxname}} | {tracker(winteamf, x):^6} | {round(statistics.fmean(y.health for y in winteamf if y.name == x)):^12} | {sum((y.kills for y in winteamf if y.name == x), 0):^10}")
        return None