import random
from jsonclasses import inherit, cre_dict
from battlesim import simulate_battle


# ---------- CONFIG ----------
BUDGET = 5000
TRIALS = 50

ARCHER_RATIO = 0.3   # % of budget spent on archers
SUPPORT_RATIO = 0.7  # melee support


# ---------- HELPERS ----------
def build_army(unit_key, budget):
    unit = inherit(unit_key, cre_dict)
    cost = unit["value"]

    count = budget // cost
    return [unit_key] * int(count)


def build_mixed_army(ranged_key, melee_key, budget):
    ranged_budget = int(budget * ARCHER_RATIO)
    melee_budget = int(budget * SUPPORT_RATIO)

    army = []
    army += build_army(ranged_key, ranged_budget)
    army += build_army(melee_key, melee_budget)

    return army


def make_team(unit_list):
    team = set()
    from jsonclasses import Monster

    for key in unit_list:
        team.add(Monster(inherit(key, cre_dict)))

    return team


# ---------- TEST FUNCTION ----------
def test_matchup(army1_keys, army2_keys):
    wins1 = 0
    wins2 = 0

    for _ in range(TRIALS):
        team1 = make_team(army1_keys)
        team2 = make_team(army2_keys)

        t1, t2, *_ = simulate_battle(team1, team2, stats=False)

        if t1:
            wins1 += 1
        else:
            wins2 += 1

    return wins1, wins2


# ---------- MAIN TEST ----------
def run_tests():
    print("Testing value balance...\n")

    # Example: Archer vs Infantry
    archer = "GondorianBow"
    melee = "GondorianSword"

    army_archer = build_mixed_army(archer, melee, BUDGET)
    army_melee = build_army(melee, BUDGET)

    w1, w2 = test_matchup(army_archer, army_melee)

    print(f"{archer}+support vs {melee}")
    print(f"Wins: {w1} - {w2}")
    print(f"Winrate: {w1 / TRIALS:.2f}")


if __name__ == "__main__":
    run_tests()