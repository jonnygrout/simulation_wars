import random
import statistics
import math

damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1, team2):

    def damage(attacker, defender):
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
        if attacker.damage_type in defender.resist:
            dam = 1*(dam/3)
        if attacker.damage_type in defender.weak_to:
            dam = 5*(dam/3)
        return dam
        

    def choose_target(de_teamfr, de_team):
        '''returns valid target'''
        can_hit = de_teamfr
        # checks if there are 1 or 2 types of ranged
        if len({x.ranged for x in de_team}) == 2:
            # seting what targets are valid
            can_hit = [x for x in de_teamfr if x.ranged == False]
        return random.choice(list(can_hit))
    
    def team_attack(a_teamfr, a_team, a_teamd, d_teamfr, d_team):
            d_team_dead = set()
            a_ranged = {w for w in a_team|a_teamd if w.ranged == True}
            d_teamfrt = set()
            for x in a_teamfr|a_teamd|a_ranged:
                for y in range(x.attacks):
                    d_team_dead.update(w for w in d_team if w.health <= 0)
                    d_team = d_team - d_team_dead
                    d_teamfr -= d_team_dead
                    if not d_team:
                        break
                    target = choose_target(d_teamfr|d_teamfrt, d_team)
                    if (random.randrange(1, 20) + x.accuracy) >= target.armor:
                        tdamage = damage(x, target)
                        target.health -= tdamage
                        if target.health <= 0:
                            x.kills += 1
                            d_teamfrt.add(random.choice([x for x in d_team if x.ranged == False]))
                if not d_team:
                    break
            return a_team, d_team, d_team_dead, d_teamfr, d_teamfrt

    # the actual battle
    team1f = team1
    team2f = team2
    team1fh = sum(x.health for x in team1)
    team2fh = sum(x.health for x in team2)
    war = True
    rond = 0
    while war == True:
        team1m = {x for x in team1 if x.ranged == False}
        team2m = {x for x in team2 if x.ranged == False}
        if len(team1) > 15:
            team1fr = set()
            team1frn = round(4*(math.sqrt(len(team1m)/4)))
            for x in range(team1frn):
                team1fr.add(random.choice([x for x in team1 if x.ranged == False]))
        else:
            team1fr = team1m
        if len(team2) > 15:
            team2frn = round(4*(math.sqrt(len(team2m)/4)))
            team2fr = set()
            for x in range(team2frn):
                team2fr.add(random.choice([x for x in team2 if x.ranged == False]))
        else:
            team2fr = team2m
        rond += 1
        emp = set()
        team1, team2, team2_dead, team2fr, team2frt = team_attack(team1fr, team1, emp, team2fr, team2)
        team2fr = team2fr|team2frt
        team2, team1, fred, team1fr, team1frt = team_attack(team2fr, team2, team2_dead, team1fr, team1)
        team1fr = team1fr|team1frt

        # checks for winners (team1 or team2 being empty)
        if not team1:
            war = False

        if not team2:
            war = False

    return team1, team2, team1f, rond, team1fh, team2fh, team2f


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
            print(f"The average life of your alive creatures is {ahm}, your starting army had average life of {dhm}, you have lost {abs(ahp)} or your army's health total.")
            print("These are your alive units:")
            for x in (x.name for x in winteam):
                print(f"{x:<{maxname}} : {tracker(winteam, x)}")
            dhse = sum(x.health for x in loseteam)
            print(f"You won in {rond} rounds, which means you dealt an average of {abs(round(dhse/rond, 1))} damage a round.")

        if table_level == 1:
            header = f"{'Creature':<{maxname}} | Life | Kills"
            print(header)
            print("-"*len(header))
            for x in winteam:
                print(f"{x.name:<{maxname}} | {x.health:>3}  | {x.kills}")

        if table_level == 2:
            header = f"{'Creature':<{maxname}} | Life | Kills"
            print(header)
            print("-"*len(header))
            for x in winteamf:
                print(f"{x.name:<{maxname}} | {x.health:>3}  | {x.kills}")

        return None