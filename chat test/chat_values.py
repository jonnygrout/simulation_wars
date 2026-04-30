import random
import crea_asbly

BASE_UNIT = "MordorOrcSword"
BASE_VALUE = 100

# Only include units you KNOW exist
TEST_OPPONENTS = [
    "MordorOrcSword",      # weak (baseline)
    #"GondorianSword",      # human
    #"DunedainSword",       # super human
    #"HighElfSword",        # elf
    #"MountainDwarfSword",  # dwarf
    #"TrollSword"           # heavy
]

# -----------------------------
# TEAM CREATION
# -----------------------------
def make_team(unit_name, value, budget=10000):
    count = max(1, int(budget / value))
    return crea_asbly.teamadd(set(), {unit_name: count})

# -----------------------------
# SINGLE MATCHUP TEST
# -----------------------------
def matchup_score(unit, opponent, values, trials=3):
    # SAFETY CHECK
    if opponent not in values:
        print(f"[WARNING] Missing value for {opponent}, skipping")
        return 0

    score = 0

    for _ in range(trials):
        t1 = make_team(unit, values[unit])
        t2 = make_team(opponent, values[opponent])

        result1, result2 = crea_asbly.battlesetup(t1, 0, t2, 0, stat=False, plot=False)

        if result1:  # win
            margin = len(result1) / max(1, len(t1))
            score += 1 + margin   # reward strong wins
        elif result2:  # loss
            margin = len(result2) / max(1, len(t2))
            score -= 1 + margin   # punish bad losses

    return score / trials

# -----------------------------
# PERFORMANCE AGAINST ALL TYPES
# -----------------------------
def measure_performance(unit, values):
    total = 0
    count = 0

    for opponent in TEST_OPPONENTS:
        if opponent == unit:
            continue
        if opponent not in values:
            continue

        total += matchup_score(unit, opponent, values)
        count += 1

    return total / max(1, count)

# -----------------------------
# MAIN AUTO-BALANCER
# -----------------------------
def auto_balance(units, iterations=6):
    # initialize all values
    values = {u: BASE_VALUE for u in units}

    for i in range(iterations):
        print(f"\n=== ITERATION {i+1} ===")

        for unit in units:
            if unit == BASE_UNIT:
                continue

            perf = measure_performance(unit, values)

            # smarter adjustment scaling
            adjustment = int(perf * 25)

            # clamp adjustment so it doesn't explode
            adjustment = max(-50, min(50, adjustment))

            values[unit] += adjustment

            # prevent collapse
            values[unit] = max(10, values[unit])

            print(f"{unit:<25} perf={perf:+.2f}  -> {values[unit]}")

    return values

# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    units = [
        "MordorOrcSword",
        "GondorianSword",
        "DunedainSword",
        "HighElfSwords",
        "MountainDwarfAxe",
        "CaveTroll"
    ]

    results = auto_balance(units, iterations=8)

    print("\n=== FINAL VALUES ===")
    for k, v in results.items():
        print(f"{k:<25} : {v}")