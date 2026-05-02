# /// script
# requires-python = ">=3.9"
# ///

import crea_asbly as ca
import battlesim as bs
import json
from multiprocessing import Pool, cpu_count
from battle_worker import run_one_battle

def get_subunits_of(parent_name, raw_dict, final_only=True):
    result = []
    for x in raw_dict:
        if raw_dict[x]["aainherits"] == parent_name:
            result.append(x)
    # 🔥 filter out ranged units here
    result = [
        u for u in result
        if not raw[u].get("ranged", False)
    ]
    return result

def get_final_units(cre_dict, include_ranged=False):
    return [
        k for k, v in cre_dict.items()
        if v.get("final", False)
        and (include_ranged or not v.get("ranged", False))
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
            merged.setdefault("ability", None)
            merged.setdefault("name", key)

            full[key] = merged

        return full

def test_all_units(raw, units_to_test, baselines, B_values, save=False, output_file="creatures_balanced.json", MODE="accurate"):
    FULL_DICT = build_full_cre_dict(raw)
    SIM_CACHE = {}

    # -------------------------------
    # Utility: Remaining HP
    # -------------------------------

    def team_remaining_health(team):
        """Sum remaining health (dead units count as 0)"""
        return sum(max(0, getattr(u, "health", 0)) for u in team)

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
        if trials < 99999999:
            # --- sequential ---
            total_diff = 0

            for i in range(trials):
                total_diff += simulate_many_hp_normalized((team1_dict, team2_dict))

                # 🔥 early convergence
                if i >= 5:
                    avg = total_diff / (i + 1)

                    # clearly decided
                    if i > 30 and abs(avg) < 0.5:
                        return avg
        else:
            # --- parallel ---
            with Pool(cpu_count()) as p:
                results = p.map(
                    simulate_many_hp_normalized,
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

            diff = simulate_many_hp_normalized(
                {unit_a: base_n},
                team_b,
                trials=8
            )

            # adjust guess
            diff = max(-2, min(2, diff))
            if diff > 0:
                guess *= (1 + step * diff * 0.1)
            else:
                guess *= (1 - step * diff * 0.1)

        coarse = max(1, int(guess))

        # ---------------------------
        # PASS 2 — PRECISION REFINEMENT
        # ---------------------------
        # --- value-based estimate ---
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

            diff = simulate_many_hp_normalized(
                {unit_a: base_n},
                team_b,
                trials=25
            )

            if abs(diff) < 0.02:
                return mid

            step = max(1, int(abs(diff) * base_n * 0.1))

            if diff > 0:
                low = mid + step
            else:
                high = mid - step

            best = mid

        return best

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

            hp1 = team_remaining_health(r1)
            hp2 = team_remaining_health(r2)

            total_diff += (hp1 - hp2)

        return total_diff / trials


    # -------------------------------
    # Entry Point
    # -------------------------------

    FULL_DICT = build_full_cre_dict(raw)

    BASELINES = baselines
    # 🔍 get all melee final units

    units = units_to_test

    results = {}

    for unit in units:
        baseline_names = {name for name, _ in baselines}

        if unit in baseline_names:
            results[unit] = B_values[unit]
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
                print("Wow, this unit is strong")
                continue

            baseline_value = B_values[base_name]

            value_estimate = (base_count / needed) * baseline_value

            values.append(value_estimate)
            print(base_name)

        if values:
            avg_value = sum(values) / len(values)
            results[unit] = round(avg_value, -1)
            print(int(results[unit]))
        else:
            results[unit] = raw[unit]["value"]

    if save:
        # -------------------------
        # convert to values
        # -------------------------
        for unit, value in results.items():
            raw[unit]["value"] = int(round(max(1, value), -1))

        # -------------------------
        # save new file
        # -------------------------
        with open(output_file, "w") as f:
            json.dump(raw, f, indent=4)

        print(f"\nDone: {output_file} written")
    return results
    

with open("creatures.json") as f:
    raw = json.load(f)

# 🔹 get all Mordor Orc variants
parents = ["BlackNumenorean"]

units = []
for p in parents:
    units.extend(get_subunits_of(p, raw))

all_results = []

for x in range(1):
    number = 5000 * (x + 1)

    result = test_all_units(
        raw,
        units_to_test=units,
        baselines=[
            ("MordorOrcSword", number),
        ],
        B_values={"MordorOrcSword": 100},
        save=True
    )
    print(result)

    all_results.append(result)

# -------------------------
# AVERAGE PER UNIT
# -------------------------
avg_results = {}

for result in all_results:
    for unit, value in result.items():
        avg_results.setdefault(unit, []).append(value)

# compute averages
for unit in avg_results:
    avg_results[unit] = round(sum(avg_results[unit]) / len(avg_results[unit]), -1)

print(avg_results)