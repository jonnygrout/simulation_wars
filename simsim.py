import random
import statistics

# makes battle simulations for fantesy monsters
def simulate_battle(team1, team2):
    def separate(list):
        nlistn = []
        for x in list:
            if x.name not in nlistn:
                nlistn.append(x.name)
        return nlistn

    def pad(string, length):
        while len(string) < length:
            string = string + " "
        return string

    def tracker(list, name):
        instances = 0
        for x in list:
            if x.name == name:
                instances += 1
        return instances

    def damage(amount):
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

    def stats(winteam, winteamf, rond, table_level, perc_level, winteamh, loseteam):
        if perc_level >= 1:
            print(f"The winning team still has {len(winteam)} alive out of {len(winteamf)}")
        if perc_level == 2:
            ahm = round(statistics.fmean([x.health for x in winteam ]))
            dhm = round(statistics.fmean([x for x in winteamh]))
            ahs = sum([x.health for x in winteam])
            dhs = sum([x.health for x in winteamf])
            ahp = round((1-(ahs/dhs))*100, 1)
            print(f"The average life of your alive creatures is {ahm}, your starting army had average life of {dhm}, you have lost {abs(ahp)} or your army's health total.")
            print("These are your alive units:")
            names = separate(winteam)
            lnames = [len(x) for x in names]
            lnames.append(8)
            for x in names:
                print(f"{pad(x, max(lnames))} : {tracker(winteam, x)}")
            dhse = sum([x.health for x in loseteam])
            print(f"You won in {rond} rounds, which means you dealt an average of {abs(round(dhse/rond, 1))} damage a round.")
        if table_level == 1:
            print(f"{pad('Creature', max(lnames))}| Health")
            for x in winteam:
                print(f"{pad(x.name, max(lnames))} | {x.health}")
        if table_level == 2:
            print(f"{pad('Creature', max(lnames))} {pad('Health', 6)}    Kills")
            for x in winteamf:
                print(f"{pad(x.name, max(lnames))} | {pad(str(x.health), 6)} | {x.kills}")
        return None

    def choose_target(de_team, ranged):
        th = 0
        tar = random.randrange(0, len(de_team))
        target = de_team[tar]
        if not ranged:
            while target.health <= 0 and th != len(de_team) and target.ranged == False:
                target = de_team[th]
                th += 1
        else:
            while target.health <= 0 and th != len(de_team):
                target = de_team[th]
                th += 1
        return target
    
    def range_check(team):
        ru = []
        for x in team:
            if x.ranged == False:
                ru.append(x)
        if len(ru) == len(team):
            return True
        else:
            return False

    # the actual battle
    team1f = team1
    team2f = team2
    team1fh = []
    team2fh = []
    for x in team1f:
        team1fh.append(x.health)
    for x in team2f:
        team2fh.append(x.health)
    war = True
    rond = 0
    while war == True:
        range1 = range_check(team1)
        range2 = range_check(team2)
        rond += 1
        # team 1 all attack a random team 2 member, sees if they hit, then does damage
        for x in team1:
            target = choose_target(team2, range2)
            if x.attacks == 1:
                if (random.randrange(1, 20) + x.accuracy) >= target.armor:
                    tdamage = damage(x.power)
                    target.health -= tdamage
                    if target.health <= 0:
                        x.kills += 1
            else:
                for y in range(x.attacks):
                    if (random.randrange(1, 20) + x.accuracy) >= target.armor:
                        tdamage = damage(x.power)
                        target.health -= tdamage
                        if target.health <= 0:
                            target = choose_target(team2, range2)
                            x.kills += 1

        # team 2 all attacks a random team 1 member, sees if they hit, then does damage
        for x in team2:
            target = choose_target(team1, range1)
            if x.attacks == 1:
                if (random.randrange(1, 20) + x.accuracy) >= target.armor:
                    tdamage = damage(x.power)
                    target.health -= tdamage
                    if target.health <= 0:
                        x.kills += 1
            else:
                for y in range(x.attacks):
                    if (random.randrange(1, 20) + x.accuracy) >= target.armor:
                        tdamage = damage(x.power)
                        target.health -= tdamage
                        if target.health <= 0:
                            target = choose_target(team1, range1)
                            x.kills += 1

        # checks for dead members, and removes them on both sides
        team1 = [x for x in team1 if x.health > 0]

        team2 = [x for x in team2 if x.health > 0]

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
    return team1, team2


