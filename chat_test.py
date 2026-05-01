# /// script
# requires-python = ">=3.9"
# ///

import crea_asbly as ca
import battlesim as bs
import json
from multiprocessing import Pool, cpu_count
from battle_worker import run_one_battle

MODE = "accurate"   # "fast" or "accurate"
if MODE == "fast":
    ITERATIONS = 12
    TRIALS_EARLY = 8
    TRIALS_MID = 15
    TRIALS_LATE = 25
    PARALLEL_THRESHOLD = 9999   # ❌ disable multiprocessing (huge speed gain)
    MAX_HIGH = 2000             # cap search
elif MODE == "accurate":
    ITERATIONS = 25
    TRIALS_EARLY = 20
    TRIALS_MID = 40
    TRIALS_LATE = 60
    PARALLEL_THRESHOLD = 999999     # ✅ allow multiprocessing
    MAX_HIGH = 3000
LAST_RESULTS = {}
SIM_CACHE = {}
RANGED_SUPPORT = {
    "MordorOrcSword": 1  # 1:1 screen ratio
}
# -------------------------------
# Utility: Remaining HP
# -------------------------------

def team_remaining_health(team):
    """Sum remaining health (dead units count as 0)"""
    return sum(max(0, getattr(u, "health", 0)) for u in team)

def is_ranged(unit_name, full_dict):
    return full_dict[unit_name].get("ranged", False)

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
        merged.setdefault("ability", None)
        merged.setdefault("name", key)

        full[key] = merged

    return full
# -------------------------------
# Simulation: many battles
# -------------------------------
def simulate_many_hp(team1_dict, team2_dict, trials=60):

    key = (
    tuple(sorted(team1_dict.items())),
    tuple(sorted(team2_dict.items()))
    )

    if key in SIM_CACHE:
        return SIM_CACHE[key]

    # 🔥 AUTO SWITCH
    if trials < PARALLEL_THRESHOLD:
        # --- sequential ---
        total_diff = 0

        for i in range(trials):
            total_diff += run_one_battle((team1_dict, team2_dict))

            # 🔥 early convergence
            if i >= 5:
                avg = total_diff / (i + 1)

                # clearly decided
                if abs(avg) > 50:
                    return avg
    else:
        # --- parallel ---
        with Pool(cpu_count()) as p:
            results = p.map(
                run_one_battle,
                [(team1_dict, team2_dict)] * trials
            )
        total_diff = sum(results)

    result = total_diff / trials
    SIM_CACHE[key] = result

    return result


# -------------------------------
# Core Balancer
# -------------------------------
def balance_units_hp(unit_a, unit_b, base_n=1000, raw=None):
    """
    2-pass system:
    Pass 1 = fast rough estimate
    Pass 2 = precise refinement
    """

# ---------------------------
# PASS 1 — SMART STEPPING (FAST)
# ---------------------------

    guess = (raw[unit_a]["value"]/raw[unit_b]["value"])*base_n

    for step in [0.5, 0.25, 0.1, 0.05]:
        team_b = {unit_b: int(guess)}

        # add ranged support
        if is_ranged(unit_b, FULL_DICT):
            for m, ratio in RANGED_SUPPORT.items():
                team_b[m] = int(guess * ratio)

        diff = simulate_many_hp(
            {unit_a: base_n},
            team_b,
            trials=8
        )

        # adjust guess
        if diff > 0:
            guess *= (1 + step*(len(str(round(diff)))/4))
        else:
            guess *= (1 - step*(len(str(round(diff)))/4))

    coarse = max(1, int(guess))

    # ---------------------------
    # PASS 2 — PRECISION REFINEMENT
    # ---------------------------
    # --- value-based estimate ---
    value_a = raw[unit_a]["value"]
    value_b = raw[unit_b]["value"]

    # avoid divide-by-zero
    if value_b <= 0:
        value_b = 1

    #estimate = int((base_n * value_a) / value_b)
    estimate = round(coarse)

    # clamp to sane bounds
    estimate = max(1, min(estimate, base_n * 3))

    low = max(1, int(estimate * 0.5))
    high = int(estimate * 1.5)

    best = coarse

    for i in range(12):  # 🔥 small but high quality
        mid = (low + high) // 2

        team_b = {unit_b: mid}

        if is_ranged(unit_b, FULL_DICT):
            for m, ratio in RANGED_SUPPORT.items():
                team_b[m] = int(mid * ratio)

        diff = simulate_many_hp(
            {unit_a: base_n},
            team_b,
            trials=25
        )

        if abs(diff) < 1:
            return mid

        if diff > 0:
            low = mid + round(len(str(round(diff)))/2)
        else:
            high = mid - round(len(str(round(diff)))/2)

        best = mid

    return best


def get_final_units(cre_dict):
    units = []
    for k, v in cre_dict.items():
        if v.get("final") is True:
            units.append(k)
    return units

# -------------------------------
# Optional: Normalized version
# (less bias toward large teams)
# -------------------------------
def simulate_many_hp_normalized(team1_dict, team2_dict, trials=60):
    total_diff = 0

    for _ in range(trials):
        t1 = set()
        t2 = set()

        ca.teamadd(t1, team1_dict)
        ca.teamadd(t2, team2_dict)

        r1, r2, *_ = bs.simulate_battle(t1, t2, stats=False, Sleep=False, xp=False)

        hp1 = team_remaining_health(r1) / max(1, len(r1))
        hp2 = team_remaining_health(r2) / max(1, len(r2))

        total_diff += (hp1 - hp2)

    return total_diff / trials


# -------------------------------
# Entry Point
# -------------------------------
if __name__ == "__main__":

    # load original JSON
    with open("creatures.json", "r") as f:
        raw = json.load(f)

    FULL_DICT = build_full_cre_dict(raw)

    BASELINES = [
    ("MordorOrcSword", 1000),
    ("MordorOrcSword", 1500),
    ("MordorOrcSword", 2000),
    ]
    B_values = {"MordorOrcSword": 100}
    # 🔍 get all melee final units

    full = build_full_cre_dict(raw)
    units = get_final_units(full)

    BASELINE = "MordorOrcSword"
    BASE_N = 100

    results = {}

    for unit in units:
        SIM_CACHE.clear()
        if unit == BASELINE:
            results[unit] = BASE_N
            continue

        print(f"Balancing {unit}...")

        values = []

        for base_name, base_count in BASELINES:

            if unit == base_name:
                continue

            test_count = base_count

            # 🔥 downscale armies in fast mode
            if MODE == "fast":
                if base_count >= 1000:
                    test_count = 300
                elif base_count >= 700:
                    test_count = 250
                elif base_count >= 200:
                    test_count = 120

                # 🔥 quick stat heuristic
            a = FULL_DICT[base_name]
            b = FULL_DICT[unit]

            if b["health"] * b["power"] < a["health"] * a["power"] * 0.2:
                needed = base_count * 3  # clearly weak
                continue

            needed = balance_units_hp(
                base_name,
                unit,
                base_n=test_count,
                raw=raw
            )
            if needed <= 0:
                continue

            baseline_value = B_values[base_name]

            value_estimate = (base_count / needed) * baseline_value

            # 🔥 subtract melee contribution if ranged
            if is_ranged(unit, FULL_DICT):
                support_value = 0

                for m, ratio in RANGED_SUPPORT.items():
                    support_value += ratio * raw[m]["value"]

                value_estimate -= support_value
            values.append(value_estimate)

        if values:
            avg_value = sum(values) / len(values)
            results[unit] = round(avg_value, -1)
        else:
            results[unit] = raw[unit]["value"]
        print(round(value_estimate, -1))

    # -------------------------
    # convert to values
    # -------------------------
    for unit, value in results.items():
        raw[unit]["value"] = int(round(max(1, value), -1))

    # -------------------------
    # save new file
    # -------------------------
    with open("creatures_balanced.json", "w") as f:
        json.dump(raw, f, indent=4)

    print("\nDone: creatures_balanced.json written")