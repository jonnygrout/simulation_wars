# /// script
# requires-python = ">=3.9"
# ///

import json
from simwars.combat.battle_worker import run_one_battle
from simwars.paths import DATA_DIR
from simwars.model.real_creatures import build_full_cre_dict

# -------------------------
# CONFIG
# -------------------------

BASELINES = [
    ("MordorOrcSword", 1500),
    ("GondorianSword", 100),
    ("MountainDwarfAxe", 1300),
    ("MordorOrcSword", 1000),
    ("HighElfSwords", 750),
    ("HillTroll", 500),
    ("MordorOrcSword", 100),
    ("NumenoreanSpear", 100),
    ("Rohirrim", 800),
    ("WoodElfSwords", 500),
    ("HighElfSwords", 20),
    ("GondorianCaptain", 100),
    ("HillTroll", 60),
]


TRIALS = 12

# fixed frontline so ranged behaves fairly
FRONTLINE_SUPPORT = {"MordorOrcSword": 1.5}


def is_ranged(unit, full, list, nono):
    use = full[unit].get("ranged", False)
    if full[unit].get("final", False) is False or unit in nono:
        use = False
    if unit not in list:
        use = False
    if full[unit].get("aainherits", False) in list or unit in list:
        use = True
    return use


# -------------------------
# SIMULATION
# -------------------------


def simulate(team1, team2, trials=TRIALS):
    total = 0

    size = sum(team1.values()) + sum(team2.values())

    for _ in range(trials):
        diff = run_one_battle((team1, team2))
        total += diff / max(size, 1)

    return total / trials


# -------------------------
# CORE BALANCER (HP BASED)
# -------------------------


def find_equilibrium(unit, raw, full, base_name, base_n):

    def score(n_ranged):
        team_ranged = {unit: int(n_ranged)}
        team_base = {base_name: base_n}

        # add same support symmetry
        for m, ratio in FRONTLINE_SUPPORT.items():
            team_ranged[m] = int(n_ranged * ratio)
            team_base[m] = int(base_n * ratio)

        return simulate(team_base, team_ranged)

    low = 1
    expected_ratio = raw[base_name]["value"] / max(full[unit]["value"], 1)
    high = int(base_n * expected_ratio * 3)

    best = high

    for _ in range(10):
        mid = (low + high) // 2
        diff = score(mid)

        best = mid

        if abs(diff) < 0.001:
            return mid

        if diff > 0:
            low = mid + 1
        else:
            high = mid - 1

    return best


# -------------------------
# VALUE CALCULATION
# -------------------------


def evaluate_unit(raw, unit, full, baselines):
    estimates = []

    for base_name, base_n in baselines:
        needed = find_equilibrium(unit, raw, full, base_name, base_n)

        base_value = raw[base_name]["value"]

        if needed <= 0:
            continue

        value = (base_n / needed) * base_value * 1.6
        estimates.append(value)

    return sum(estimates) / len(estimates) if estimates else 0


# -------------------------
# ENTRY POINT
# -------------------------

if __name__ == "__main__":
    with open(DATA_DIR / "creatures.json") as f:
        raw = json.load(f)

    full = build_full_cre_dict(raw)

    results = {}
    test = ["Trebuchet", "IsengardBallista", "GondorianBow", "Bard"]
    balanced_units = [
    "TookBow",
    "BandobrasTook",
    "BlackNumenoreanBow",
    "DunedainBow",
    "DunedainCaptain",
    "Beleg",
    "GoblinBow",
    "Trebuchet",
    "GondorianBow",
    "Bard",
    "HaradrimBow",
    "HighElfBow",
    "Saruman",
    "MordorOrcBow",
    "MountainDwarfCrossbow",
    "NumenoreanBow",
]
    for unit in raw:
        if not is_ranged(unit, full, test, balanced_units):
            continue

        print(f"\nBalancing ranged unit: {unit}...")

        estimates = []

        for base_name, base_n in BASELINES:
            needed = find_equilibrium(unit, raw, full, base_name, base_n)

            base_value = raw[base_name]["value"]
            value = (base_n / max(needed, 1)) * base_value
            if full[unit]["ranged"] is True:
                value *= 1.35

            estimates.append(value)

            print(f"  vs {base_name}: needed={needed}, value={round(value, 1)}")

        # average across baselines
        final_value = sum(estimates) / len(estimates) if estimates else 0

        results[unit] = round(final_value)

        print(f"→ FINAL: {results[unit]}")

    # -------------------------
    # SAVE RESULTS
    # -------------------------

    for unit, value in results.items():
        raw[unit]["value"] = int(value)

    input("update file? ")

    with open(DATA_DIR / "creatures.json", "w") as f:
        json.dump(raw, f, indent=4)

    print("\nDone: creatures.json written")
