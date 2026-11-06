# /// script
# requires-python = ">=3.9"
# ///


import json
import simwars.model.crea_asbly as ca
import simwars.combat.battlesim as bs
import os
from simwars.model.real_creatures import build_full_cre_dict
import copy
from simwars.paths import DATA_DIR
import time


# -------------------------------
# DATA LOADING HELPERS
# -------------------------------


def resolve_units(selection, avoid, raw_dict, full_dict):
    """
    selection can be:
    - a string (single unit OR parent)
    - a list of mixed units/parents
    """

    if isinstance(selection, str):
        selection = [selection]

    units = set()

    for item in selection:
        # case 1: exact unit
        if item in raw_dict and full_dict[item].get("final", False) and item not in avoid:
            units.add(item)
            if full_dict[item].get("ranged", False):
                print(f"Warning: Testing ranged unit {item}")
            continue

        # case 2: treat as parent → get all children
        children = get_subunits_of(item, raw_dict, full_dict)

        if children:
            for child in children:
                if not full_dict[child].get("ranged", True) and child not in avoid:
                    units.add(child)
        else:
            if item in avoid:
                print(f"Warning: {item} is in your avoid list")
            else:
                print(f"⚠️ Warning: '{item}' not found as unit or parent")

    return sorted(units)


def get_subunits_of(parent_name, raw_dict, full_dict):
    return [
        k
        for k, v in raw_dict.items()
        if v.get("aainherits") == parent_name
        and full_dict[k].get("final", False)
        and not full_dict[k].get("ranged", False)
    ]


# -------------------------------
# CORE SIMULATION (CLEAN)
# -------------------------------


def simulate_once(unit_a, unit_b, n_a, n_b, seed, full_base, full_test, extended_return=False, team_a=None, team_b=None):

    if team_a:
        a = team_a
    else:
        a = ca.teamadd(set(), {unit_a: n_a}, full_base)  # baseline stats
    if team_b:
        b = team_b
    else:
        b = ca.teamadd(set(), {unit_b: max(n_b, 1)}, full_test)  # test stats

    _t, _t, r1, _t, _t, _t, r2, = bs.simulate_battle(a, b, stats=False, sleep=False, xp=0)

    hp1 = round(sum(max(0, u.health) for u in r1))
    hp2 = round(sum(max(0, u.health) for u in r2))

    if extended_return:
        damage_a = round(sum(getattr(u, "battle_damage", 0) for u in r1))
        damage_b = round(sum(getattr(u, "battle_damage", 0) for u in r2))
        dam_tot = damage_a + damage_b
        hp1m = round(sum(max(0, u.max_health) for u in r1))
        hp2m = round(sum(max(0, u.max_health) for u in r2))

        return {
            "damage_a": damage_a/dam_tot,
            "damage_b": damage_b/dam_tot,
            "survival_a": hp1/hp1m,
            "survival_b": hp2/hp2m,
        }

    return (hp1 - hp2) / max(hp1 + hp2, 1)


# -------------------------------
# BALANCE SOLVER (FIXED)
# -------------------------------
SIM_CACHE = {}


def solve_unit_value(unit_a, unit_b, base_n, baseline_value, full_base, full_test, s_unit=None):

    def score(n_b):
        key = (unit_a, unit_b, base_n, n_b, id(full_base), id(full_test))
        if s_unit:
            key = (unit_a, s_unit, base_n, n_b, id(full_base), id(full_test))

        if key in SIM_CACHE:
            return SIM_CACHE[key]

        total = 0
        trials = 11 #!! 11
        for i in range(trials):
            total += simulate_once(
                unit_a,
                unit_b,
                base_n,
                n_b,
                seed=i,
                full_base=full_base,
                full_test=full_test,
                team_b=None if not s_unit else set(s_unit.copy(n_b, copy_exact=True))
            )

            if i >= 2:
                avg = total / (i + 1)

                if abs(avg) > 0.05:
                    return avg

                if abs(avg) < 0.08:
                    trials = 13

        result = total / trials
        SIM_CACHE[key] = result
        return result

    # target: HP difference ≈ 0 (balanced)
    a_val = full_test[unit_a]["value"]
    if s_unit:
        b_val = s_unit.level_value
    else:
        b_val = full_test[unit_b]["value"]
    low = max(round((base_n * a_val) / max(b_val, 1) / 4), 1)
    high = max(
        10,
        round((base_n * a_val) / max(b_val, 1) * 3),
    )

    best = high

    for _ in range(11): #!! 11
        mid = (low + high) // 2
        diff = score(mid)

        if abs(diff) < 0.02:
            return mid

        if diff > 0:
            # A wins → B too weak → increase B
            low = mid + 1
        else:
            high = mid - 1

        best = round(mid)
        if diff == -1.0 and high == 1:
            break

    return best


def evaluate_unit(raw_base, raw_test, unit, baselines, full_base, full_test, s_unit=None, no_print=False):

    estimates = []

    for base_name, base_count in baselines:
        if not no_print:
            print(f"  - vs {base_name}", end="")
        needed = solve_unit_value(
            base_name,
            unit,
            base_count,
            raw_base[base_name]["value"],  # 👈 baseline value comes from baseline file
            full_base,
            full_test,
            s_unit=s_unit
        )

        if needed <= 0:
            continue

        value = (base_count / needed) * raw_base[base_name]["value"]
        estimates.append(value)
        if not no_print:
            print(f" → value ≈ {round(value)}")

    return sum(estimates) / len(estimates) if estimates else 0


# -------------------------------
# MAIN BALANCER
# -------------------------------


def run_balancer(raw_base, raw_test, full_base, full_test, units, baselines, change_dict=None, no_print=False, specific_unit=None):
    if change_dict is None:
        change_dict = {}

    results = {}
    changes = []
    if specific_unit:
        units = [specific_unit.key]
    for unit in units:
        try:
            if not no_print:
                print(f"Balancing {unit} ...")
            if not specific_unit and "goblin" in full_test[unit].get("name", "Monster").lower():
                mod_baselines = {(k, round(v/4)) for k, v in baselines}
            else:
                mod_baselines = baselines
            if specific_unit:
                val = specific_unit.level_value
            else:
                val = full_test[unit].get("value", 100)
            if val < 5000:
                mod_baselines = {(k, round(v/2)) for k, v in baselines}
            if val < 100:
                mod_baselines = {(k, round(v/2)) for k, v in baselines}
            if val < 50:
                mod_baselines = {(k, round(v*0.75)) for k, v in baselines}
            value = evaluate_unit(raw_base, raw_test, unit, mod_baselines, full_base, full_test, s_unit=specific_unit, no_print=no_print)

            results[unit] = round(value)
            # How much value change is there per 100 units of value
            change = round(
                ((results[unit] - val) - change_dict.get(unit, 0))
                / (val / 100)
            )
            changes.append(change)

            if not no_print:
                print(
                    f"{results[unit]}   |   {round(results[unit] / 100, 2)}   |   {round(results[unit] - val - change_dict.get(unit, 0))}"
                )
        except KeyboardInterrupt:
            print(f"\nInterrupted by user.")
            time.sleep(1)
            break

    return results, changes


# -------------------------------
# ENTRY POINT
# -------------------------------
def balance(creatures:list, not_creatures:list=None, save=True, full_base=None, full_test=None, no_print=False, specific_unit=None):

    if not not_creatures:
        not_creatures = []
    with open(DATA_DIR / "creatures.json") as f:
        raw_base = json.load(f)

    with open(DATA_DIR / "creatures.json") as f:
        raw_test = json.load(f)

    FULL_BASE = full_base if full_base else build_full_cre_dict(raw_base)
    FULL_TEST = full_test if full_test else build_full_cre_dict(raw_test)

    # --------------------------------
    # CHOOSE WHAT TO TEST
    # --------------------------------
    if not specific_unit:
        TEST_SELECTION = creatures

        units = resolve_units(TEST_SELECTION, not_creatures, raw_test, FULL_TEST)

    else:
        units = [specific_unit]

    baselines = [
        ("MordorOrcSword", 5000),
        ("HighElfSwords", 3500),
        ("MountainDwarfAxe", 3500),
        ("HillTroll", 1500),
        ("UrukHaiSpear", 3000),
        ("NumenoreanSword", 2000),
        ("MordorOrcSword", 2000),
        ("EasterlingKataphrakt", 2000)
    ]
    output_file = "creatures.json"

        

    updated = copy.deepcopy(raw_base)
    # try:
    if True:
        results, changes = run_balancer(raw_base, raw_test, FULL_BASE, FULL_TEST, units, baselines, no_print=no_print, specific_unit=specific_unit)
        # -------------------------------
        # SAVE RESULTS TO JSON
        # -------------------------------

        if not no_print:
            r = print("Ready to update file? ")


        for unit, value in results.items():
            if unit in updated:
                updated[unit]["value"] = int(value)

    # except Exception as e:
    #     input(e)
    #     pass

    if save:

        os.rename(DATA_DIR / "creatures.json", DATA_DIR / "outdated_creatures.json")

        with open(DATA_DIR / output_file, "w") as f:
            json.dump(updated, f, indent=4)

        print(f"Saved to {output_file}")

    return results

    # print((sum(changes)/len(changes))-2.75)
if __name__ == "__main__":
    not_done_units = []
    to_not_to = []
    balance(["WolfoftheNorth"], to_not_to)