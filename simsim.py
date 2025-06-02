import random
import statistics
damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
# makes battle simulations for fantesy monsters
def simulate_battle(team1, team2):

    def damage(amount):
        damages = ["slash", "smash", "stab", "fire", "cold", "acid", "poison", "radiant", "necrotic", "thunder", "force"]
        if amount == 1:
            return 1
        if amount == 2:
            return random.randint(1, 3)
        if 3 <= amount <= 10:
            return random.randint(amount - 2, amount + 2)
        if 11 <= amount <= 20:
            return random.randint(amount - 4, amount + 4)
        if 21 <= amount <= 30:
            return random.randint(amount - 8, amount + 8)
        if 31 <= amount <= 50:
            return random.randint(amount - 12, amount + 12)
        if 51 <= amount <= 100:
            return random.randint(amount - 20, amount + 20)
        if 101 <= amount <= 1000:
            return random.randint(amount - 50, amount + 50)
        if amount > 1000:
            return random.randint(amount - 500, amount + 500)

    def choose_target(de_team):
        '''returns valid target'''
        can_hit = de_team
        # checks if there are 1 or 2 types of ranged
        if len({x.ranged for x in de_team}) == 2:
            # seting what targets are valid
            can_hit = [x for x in de_team if x.ranged == False]
        return random.choice(list(can_hit))
    
    def team_attack(a_team, d_team):
            d_team_dead = set()
            for x in a_team:
                for y in range(x.attacks):
                    d_team_dead.update(x for x in d_team if x.health <= 0)
                    d_team = d_team - d_team_dead
                    if not d_team:
                        break
                    target = choose_target(d_team)
                    if (random.randrange(1, 20) + x.accuracy) >= target.armor:
                        tdamage = damage(x.power)
                        target.health -= tdamage
                        if target.health <= 0:
                            x.kills += 1
                if not d_team:
                    break
            return a_team, d_team, d_team_dead

    # the actual battle
    team1f = team1
    team2f = team2
    team1fh = sum(x.health for x in team1)
    team2fh = sum(x.health for x in team2)
    war = True
    rond = 0
    while war == True:
        rond += 1
        
        team1, team2, team2_dead = team_attack(team1, team2)
        team1, team2, fred = team_attack(team2|team2_dead, team1)

        # checks for winners (team1 or team2 being empty), then displays health of winning team
        if not team1:
            war = False
            print("team 2 won!")
            ht = input("would you like level 0, 1, or 2 table stats stats on your army? ")
            hs = input("would you like level 0, 1, or 2 percentage stats stats on your army? ")
            stats(team2, team2f, rond, int(ht), int(hs), team2fh, team1f)

        if not team2:
            war = False
            print("team 1 won!")
            ht = input("would you like level 0, 1, or 2 table stats stats on your army? ")
            hs = input("would you like level 0, 1, or 2 percentage stats stats on your army? ")
            stats(team1, team1f, rond, int(ht), int(hs), team1fh, team2f)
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