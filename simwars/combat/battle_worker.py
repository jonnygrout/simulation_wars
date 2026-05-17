import simwars.model.crea_asbly as ca
import simwars.combat.battlesim as bs

def team_remaining_health(team):
    return sum(max(0, getattr(u, "health", 0)) for u in team)

def run_one_battle(args):
    team1_dict, team2_dict = args

    t1 = set()
    t2 = set()

    ca.teamadd(t1, team1_dict)
    ca.teamadd(t2, team2_dict)

    r1, r2, *_ = bs.simulate_battle(t1, t2, stats=False, Sleep=False, xp=False)

    # 🔥 normalize by starting size, not remaining size
    start1 = sum(team1_dict.values())
    start2 = sum(team2_dict.values())

    hp1 = sum(max(0, u.health) for u in r1) / start1
    if start2 == 0:
        return hp1
    hp2 = sum(max(0, u.health) for u in r2) / start2

    return hp1 - hp2