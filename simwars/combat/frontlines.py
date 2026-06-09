import random


def frontnumbers(team, Chokepoint=None, for_bonus=1):
    melee_num = 0
    ranged_num = 0

    for x in team:
        if x.ranged:
            ranged_num += 1
        else:
            melee_num += 1

    if melee_num > 12:
        num = round((melee_num * 3) ** 0.6)*for_bonus

        if melee_num < num:
            num = melee_num

    elif melee_num == 0:
        num = max(round(ranged_num / 2.5), 15)*for_bonus

    else:
        num = max(round(melee_num + ranged_num) / 4, 10*for_bonus)
    if Chokepoint and num > Chokepoint:
        num = Chokepoint
    return num


def frontline(team, maxi, teamf:set|None=None, Chokepoint=None):
    if not teamf:
        teamf = set()

    maxi = round(maxi)
    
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


def compute_frontlines(team1_front, team2_front, team1, team2, maxi, Chokepoint=None, for_bonus1=1, for_bonus2=1):
    t1n = len(team1)
    t2n = len(team2)

    # --- base scaling ---
    t1_maxi = frontnumbers(team1, Chokepoint, for_bonus1*for_bonus2) * 0.25 + maxi * 0.75
    t2_maxi = min(frontnumbers(team2, Chokepoint, for_bonus2*for_bonus1) * 0.25 + maxi * 0.75, t1_maxi * 1.6)
    t1_maxi = min(t1_maxi, t2_maxi * 1.6)

    # --- override rules (small teams break formations) ---

    if t2n <= 4:
        t1_maxi = int(t2n * 7)  # mid of 6-8x
    elif t2n < 15:
        t1_maxi = round(t2n * 2.5)

    if t1n <= 4:
        t2_maxi = int(t1n * 7)
    elif t1n < 15:
        t2_maxi = round(t1n * 2.5)

    # --- final application ---
    team1_front = frontline(team1, round(t1_maxi), teamf=team1_front, Chokepoint=Chokepoint)
    team2_front = frontline(team2, round(t2_maxi), teamf=team2_front, Chokepoint=Chokepoint)

    return team1_front, team2_front


def assemble_fronts(team1, team2, team1_front=None, team2_front=None, Chokepoint=None, for_bonus1=1, for_bonus2=1):
    team1_n = frontnumbers(team1, Chokepoint, for_bonus1*for_bonus2)
    team2_n = frontnumbers(team2, Chokepoint, for_bonus2*for_bonus1)
    ad1 = ad2 = 0
    tot = max(team1_n, team2_n)
    if team1_n > 1.3 * team2_n and team2_n != 0:
        ad1 = round(team1_n * 0.2)
        if team1_n > 5 * team2_n:
            ad1 = round(team1_n * 2)
            if team2_n < 13:
                ad1 = team2_n * 3
    if team2_n > 1.3 * team1_n and team1_n != 0:
        ad2 = round(team2_n * 0.2)
        if team2_n > 5 * team1_n:
            ad2 = round(team2_n * 2)
            if team1_n < 13:
                ad2 = team1_n * 3
    if random.random() > 0.03:
        team1_front = frontline(team1, round(tot + ad1), teamf=team1_front, Chokepoint=Chokepoint)
        team2_front = frontline(team2, round(tot + ad2), teamf=team2_front, Chokepoint=Chokepoint)
    else:
        team1_front = frontline(team1, round(tot + ad1), Chokepoint=Chokepoint)
        team2_front = frontline(team2, round(tot + ad2), Chokepoint=Chokepoint)
    return team1_front, team2_front


def fix_fronts(team, team_front, maxi, Chokepoint=None, for_bonus=1):
    return frontline(team, maxi*for_bonus, teamf=team_front, Chokepoint=Chokepoint)