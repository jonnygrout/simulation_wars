import crea_asbly as ca
import battlesim as bs

def team_remaining_health(team):
    return sum(max(0, getattr(u, "health", 0)) for u in team)

def run_one_battle(args):
    team1_dict, team2_dict = args

    t1 = set()
    t2 = set()

    ca.teamadd(t1, team1_dict)
    ca.teamadd(t2, team2_dict)

    # 🔥 quick pre-check (unit count imbalance)
    if len(t1) > len(t2) * 5:
        return 999999
    if len(t2) > len(t1) * 5:
        return -999999

    r1, r2, *_ = bs.simulate_battle(t1, t2, stats=False, Sleep=False)

    hp1 = team_remaining_health(r1)
    hp2 = team_remaining_health(r2)

    return hp1 - hp2