# /// script
# requires-python = ">=3.9"
# ///

import json
import crea_asbly as ca
import battlesim as bs
from battle_worker import run_one_battle

# -------------------------
# CONFIG
# -------------------------

BASELINES = [
    ("MordorOrcSword", 1000),
    ("GondorianSword", 500),
    ("MountainDwarfAxe", 300),
    ("MordorOrcSword", 100),
    ("HighElfSwords", 75),
    ("HillTroll", 15),
    ("MordorOrcSword", 70),
    ("MordorOrcSword", 50),
    ("MordorOrcSpear", 30),
    ("MordorOrcSpear", 10),
    ("NumenoreanSpear", 70),
    ("Rohirrim", 400),
    ("WoodElfSwords", 100),
    ("HighElfSwords", 70),
    ("GondorianCaptain", 40)
]

TRIALS = 40

# fixed frontline so ranged behaves fairly
FRONTLINE_SUPPORT = {
    "MordorOrcSword": 1.5
}


# -------------------------
# BUILD FULL DICT
# -------------------------

def build_full_cre_dict(raw_dict):
    full = {}
    for key in raw_dict:
        merged = ca.inherit(key, raw_dict)
        merged.setdefault("ranged", False)
        merged.setdefault("value", 1)
        full[key] = merged
    return full


def is_ranged(unit, full):
    return full[unit].get("ranged", False)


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
    high = base_n * 5

    best = high

    for _ in range(12):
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

        needed = find_equilibrium(
            unit,
            raw,
            full,
            base_name,
            base_n
        )

        base_value = raw[base_name]["value"]

        if needed <= 0:
            continue

        value = (base_n / needed) * base_value
        estimates.append(value)

    return sum(estimates) / len(estimates) if estimates else 0


# -------------------------
# ENTRY POINT
# -------------------------

if __name__ == "__main__":

    with open("creatures.json", "r") as f:
        raw = json.load(f)

    full = build_full_cre_dict(raw)

    results = {}

    for unit in raw:

        if not is_ranged(unit, full):
            continue

        print(f"\nBalancing ranged unit: {unit}...")

        estimates = []

        for base_name, base_n in BASELINES:

            needed = find_equilibrium(
                unit,
                raw,
                full,
                base_name,
                base_n
            )

            base_value = raw[base_name]["value"]
            value = (base_n / max(needed, 1)) * base_value * 1.15

            estimates.append(value)

            print(f"  vs {base_name}: needed={needed}, value={round(value, 1)}")

        # average across baselines
        final_value = sum(estimates) / len(estimates) if estimates else 0

        results[unit] = round(final_value, -1)

        print(f"→ FINAL: {results[unit]}")

    # -------------------------
    # SAVE RESULTS
    # -------------------------

    for unit, value in results.items():
        raw[unit]["value"] = int(value)

    with open("creatures_ranged_balanced.json", "w") as f:
        json.dump(raw, f, indent=4)

    print("\nDone: creatures_ranged_balanced.json written")