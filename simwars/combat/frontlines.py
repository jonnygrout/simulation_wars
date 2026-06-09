import random


def frontnumbers(team, Chokepoint=None):
    melee_num = 0
    ranged_num = 0

    for x in team.units:
        if x.ranged:
            ranged_num += 1
        else:
            melee_num += 1

    if melee_num > 12:
        num = round((melee_num * 3) ** 0.6)*team.formation_bonus

        if melee_num < num:
            num = melee_num

    elif melee_num == 0:
        num = max(round(ranged_num / 2.5), 15)*team.formation_bonus

    else:
        num = max(round(melee_num + ranged_num) / 4, 10*team.formation_bonus)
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
        teamf = set(sorted(teamf, key=lambda u: (u.front_first), reverse=True)[:maxi])
        teamf = set(random.sample(tuple(teamf), maxi))
        size = maxi

    needed = maxi - size

    if needed <= 0:
        return teamf

    melee_pool = []
    ranged_pool = []

    append_melee = melee_pool.append
    append_ranged = ranged_pool.append

    team = set(random.sample(list(team), len(team)))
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
            teamf.update(sorted(melee_pool, key=lambda u: u.front_first, reverse=True)[:needed])

    elif ranged_pool:
        if len(ranged_pool) <= needed:
            teamf.update(ranged_pool)
        else:
            teamf.update(sorted(ranged_pool, key=lambda u: u.front_first, reverse=True)[:needed])

    return teamf


def compute_frontlines(team1, team2, maxi, Chokepoint=None):
    t1n = team1.teamfn
    t2n = team2.teamfn

    # --- base scaling ---
    t1_maxi = frontnumbers(team1, Chokepoint=Chokepoint) * 0.25 + maxi * 0.75
    t2_maxi = min(frontnumbers(team2, Chokepoint=Chokepoint) * 0.25 + maxi * 0.75, t1_maxi * 1.45)
    t1_maxi = min(t1_maxi, t2_maxi * 1.45)

    # --- override rules (small teams break formations) ---

    if t2n <= 4:
        t1_maxi = t2n * 6  # mid of 6-8x
    elif t2n < 15:
        t1_maxi = t2n * 2

    if t1n <= 4:
        t2_maxi = t1n * 6
    elif t1n < 15:
        t2_maxi = t1n * 2

    # --- override rules (chokepoint) ---
    if Chokepoint:
        t1_maxi = min(t1_maxi, Chokepoint)
        t2_maxi = min(t2_maxi, Chokepoint)

    # --- formation bonus ---
    t1_maxi *= team1.formation_bonus*team2.formation_bonus
    t2_maxi *= team2.formation_bonus*team1.formation_bonus

    # --- final application ---
    team1.frontline = frontline(team1.units, round(t1_maxi), teamf=team1.frontline, Chokepoint=Chokepoint)
    team2.frontline = frontline(team2.units, round(t2_maxi), teamf=team2.frontline, Chokepoint=Chokepoint)

    return None


def assemble_fronts(team1, team2, Chokepoint=None):
    team1_n = frontnumbers(team1, Chokepoint)
    team2_n = frontnumbers(team2, Chokepoint)
    ad1 = ad2 = 0
    tot = max(team1_n, team2_n)
    if team1_n > 1.3 * team2_n and team2_n != 0:
        ad1 = team1_n * 0.2
        if team1_n > 5 * team2_n:
            ad1 = team1_n * 1.8
            if team2_n < 13:
                ad1 = team2_n * 2.5
    if team2_n > 1.3 * team1_n and team1_n != 0:
        ad2 = team2_n * 0.2
        if team2_n > 5 * team1_n:
            ad2 = team2_n * 1.8
            if team1_n < 13:
                ad2 = team1_n * 2.5
    if random.random() > 0.03:
        team1.frontline = frontline(team1.units, round(tot + ad1), teamf=team1.frontline, Chokepoint=Chokepoint)
        team2.frontline = frontline(team2.units, round(tot + ad2), teamf=team2.frontline, Chokepoint=Chokepoint)
    else:
        team1.frontline = frontline(team1.units, round(tot + ad1), Chokepoint=Chokepoint)
        team2.frontline = frontline(team2.units, round(tot + ad2), Chokepoint=Chokepoint)
    return team1.frontline, team2.frontline


def fix_fronts(team, maxi, Chokepoint=None):
    return frontline(team.units, maxi*team.formation_bonus, teamf=team.frontline, Chokepoint=Chokepoint)
