# /// script
# requires-python = ">=3.9"
# ///

import math
import random
import json
import crea_asbly as ca
import battlesim as bs
import os


# -------------------------------
# DATA LOADING HELPERS
# -------------------------------

def get_subunits_of(parent_name, raw_dict, full_dict):
    return [
        k for k, v in raw_dict.items()
        if v.get("aainherits") == parent_name
        and full_dict[k].get("final", False)
        and not full_dict[k].get("ranged", False)
        ]


def build_full_cre_dict(raw_dict):
    full = {}

    for key in raw_dict:
        merged = ca.inherit(key, raw_dict)

        merged.setdefault("health", 0)
        merged.setdefault("armor", 0)
        merged.setdefault("accuracy", 0)
        merged.setdefault("power", 0)
        merged.setdefault("attacks", 1)
        merged.setdefault("value", 0)
        merged.setdefault("name", key)

        full[key] = merged

    return full

# -------------------------------
# STRATEGY SAMPLER (NEW CORE)
# -------------------------------

# -------------------------------
# CORE SIMULATION (CLEAN)
# -------------------------------

def simulate_once(unit_a, unit_b, n_a, n_b, seed):
    random.seed(seed)

    a = set()
    b = set()

    ca.teamadd(a, {unit_a: n_a})
    ca.teamadd(b, {unit_b: n_b})

    r1, r2, *_ = bs.simulate_battle(a, b, stats=False, Sleep=False, xp=False)

    hp1 = sum(max(0, u.health) for u in r1)
    hp2 = sum(max(0, u.health) for u in r2)

    return hp1 - hp2


# -------------------------------
# BALANCE SOLVER (FIXED)
# -------------------------------
SIM_CACHE = {}
def solve_unit_value(unit_a, unit_b, base_n, baseline_value):

    def score(n_b):
        key = (unit_a, unit_b, base_n, n_b)

        if key in SIM_CACHE:
            return SIM_CACHE[key]

        total = 0
        trials = 16
        for i in range(trials):
            total += simulate_once(unit_a, unit_b, base_n, n_b, seed=i)

            if i >= 3:
                avg = total / (i + 1)

                if abs(avg) > base_n * 0.5:
                    return avg

        result = total / trials
        SIM_CACHE[key] = result
        return result

    # target: HP difference ≈ 0 (balanced)
    low = 1
    high = base_n * 10

    best = high

    for _ in range(16):
        mid = (low + high) // 2
        diff = score(mid)

        if abs(diff) < 1e-3:
            return mid

        if diff > 0:
            # A wins → B too weak → increase B
            low = mid + 1
        else:
            high = mid - 1

        best = int(round(mid))

    return best


# -------------------------------
# VALUE ESTIMATION (FIXED)
# -------------------------------

def evaluate_unit(raw, unit, baselines):
    estimates = []

    for base_name, base_count in baselines:
        needed = solve_unit_value(
            base_name,
            unit,
            base_count,
            raw[base_name]["value"]
        )

        if needed <= 0:
            continue

        value = (base_count / needed) * raw[base_name]["value"]
        estimates.append(value)

    return sum(estimates) / len(estimates) if estimates else 0


# -------------------------------
# MAIN BALANCER
# -------------------------------

def run_balancer(raw, units, baselines):
    
    results = {}

    baseline_set = {b[0] for b in baselines}

    for unit in units:
        if unit in baseline_set:
            results[unit] = raw[unit]["value"]
            continue
        print(f"Balancing {unit}...", end=" ")

        value = evaluate_unit(raw, unit, baselines)

        results[unit] = round(value)

        # ✅ THIS is the important fix
        print(f"{results[unit]}   |   {round(results[unit]/100, 2)}")

    return results


# -------------------------------
# ENTRY POINT
# -------------------------------

with open("creatures.json") as f:
    raw = json.load(f)

FULL = build_full_cre_dict(raw)

parents = ["HighElf", "WoodElf", "MountainDwarf", "VolcanoDwarf", "MordorOrc", "UrukHai", "Goblin", "Gondorian", "Numenorean", "Troll", "BlackNumenorean", "Eorlingas", "Ents", "Haradrim", "Ringwraith", "Dunedain"]

units = []
for p in parents:
    units.extend(get_subunits_of(p, raw, FULL))

baselines = [
    ("MordorOrcSword", 1500),
    ("HighElfSwords", 150),
    ("MountainDwarfAxe", 150),
    ("UrukHaiSpear", 1000),
    ("HillTroll", 80),
    ("MordorOrcSword", 1500),
    ("UrukHaiSpear", 1000),
]

results = run_balancer(FULL, units, baselines)
# -------------------------------
# SAVE RESULTS TO JSON
# -------------------------------

output_file = "creatures.json"

updated = raw.copy()

for unit, value in results.items():
    if unit in updated:
        updated[unit]["value"] = int(round(value, -1))

os.rename("creatures.json", "outdated_creatures.json")

with open(output_file, "w") as f:
    json.dump(updated, f, indent=4)

print(f"Saved to {output_file}")

print(results)