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

BASELINE = "MordorOrcSword"
BASE_N = 1000

TRIALS = 40

# fixed frontline so ranged behaves fairly
FRONTLINE_SUPPORT = {
    "MordorOrcSword": 1.5   # 1 melee per ranged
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

    for _ in range(trials):
        diff = run_one_battle((team1, team2))
        total += diff

    return total / trials


# -------------------------
# CORE BALANCER (HP BASED)
# -------------------------

def find_equilibrium(unit, raw, full):
    """
    Find number of ranged units needed to equal BASE_N baseline units
    using HP difference convergence (stable)
    """

    guess = 50   # start small

    for _ in range(20):

        # build teams
        team_ranged = {unit: int(guess)}

        # add fixed frontline
        for m, ratio in FRONTLINE_SUPPORT.items():
            team_ranged[m] = int(guess * ratio)

        team_base = {BASELINE: BASE_N}

        diff = simulate(team_base, team_ranged)

        # adjust guess based on HP diff
        if diff > 0:
            guess *= 1.2   # ranged too weak → increase
        else:
            guess *= 0.8   # ranged too strong → decrease

        guess = max(1, guess)

        # convergence
        if abs(diff) < 5:
            break

    return int(guess)


# -------------------------
# VALUE CALCULATION
# -------------------------

def compute_value(unit, needed, raw):
    """
    Stable value calculation (no explosion)
    """

    base_value = raw[BASELINE]["value"]

    # effective ratio
    ratio = BASE_N / max(needed, 1)

    # subtract frontline contribution
    frontline_value = sum(
        raw[m]["value"] * r for m, r in FRONTLINE_SUPPORT.items()
    )

    value = (ratio * base_value) - frontline_value

    return max(1, round(value, -1))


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

        print(f"Balancing ranged unit: {unit}...")

        needed = find_equilibrium(unit, raw, full)

        value = compute_value(unit, needed, raw)

        results[unit] = value

        print(f"{unit}: needed={needed} → value={value}")

    # -------------------------
    # SAVE RESULTS
    # -------------------------

    for unit, value in results.items():
        raw[unit]["value"] = int(value)

    with open("creatures_ranged_balanced.json", "w") as f:
        json.dump(raw, f, indent=4)

    print("\nDone: creatures_ranged_balanced.json written")