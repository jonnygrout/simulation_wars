import json
import copy

from simwars.paths import DATA_DIR
from tests.chat_test import run_balancer, build_full_cre_dict, resolve_units
from simwars.model.army_bonuses import ARMY_BONUSES, build_formation, apply_formation
from simwars.model.crea_asbly import teamadd

FORMATION_TEST_LIST = [
    "dodge"
]


DEFAULT_TAG_SELECTION = [
    "MountainDwarfChariot",
    "MountainDwarfChariot",
    "MountainDwarfAxe",
    "HighElfSwords",
    "MordorOrcSword",
    "UrukHaiSpear",
    "WoodElfSwords",
]

# -----------------------------------
# LOAD BASE DATA
# -----------------------------------

with open(DATA_DIR / "creatures.json") as f:
    raw_base = json.load(f)

for formation in FORMATION_TEST_LIST:
    if formation not in ARMY_BONUSES:
        print(f"--Formation {formation} is not a valid formation--")
        continue
    formation_info = ARMY_BONUSES[formation]
    units = teamadd(units, {DEFAULT_TAG_SELECTION[tag]: count for tag, count in formation_info["requirements"].items()})
    print(f"\n===== TESTING FORMATION: {formation} =====")

    # deep copy so we reset every time
    raw_test = copy.deepcopy(raw_base)

    FULL_BASE = build_full_cre_dict(raw_base)
    FULL_TEST = build_full_cre_dict(raw_test)

    units = resolve_units(TEST_SELECTION, [], raw_test, FULL_TEST)

    for unit in units:
        raw_test[unit]["abilities"] = {ability: 1}

    # rebuild full dicts each run
    FULL_TEST = build_full_cre_dict(raw_test)

    units = resolve_units(TEST_SELECTION, [], raw_test, FULL_TEST)

    baselines = [
        ("MordorOrcSword", 400),
        ("HighElfSwords", 200),
        ("MountainDwarfAxe", 200),
        ("HillTroll", 150),
        ("UrukHaiSpear", 400),
    ]

    results, changes = run_balancer(
        raw_base,
        raw_test,
        FULL_BASE,
        FULL_TEST,
        units,
        baselines,
    )

    avg_change = round(sum(changes) / len(changes) if changes else 0, 1)

    ability_results[ability] = avg_change

    print(f"ABILITY {ability} → avg change per 100 value: {avg_change}")


# -----------------------------------
# SAVE RESULTS
# -----------------------------------

# with open(DATA_DIR / "ability_results.json", "w") as f:
#     json.dump(ability_results, f, indent=4)
print(ability_results)
print("\nFINAL RESULTS:")
for k, v in ability_results.items():
    print(f"{k}: {v}")


print("Calculated Values:")
for k, v in ability_results.items():
    print(f"{k}: {round((v + 19.8) * 0.675, 1)}")