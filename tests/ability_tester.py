import json
import copy

from simwars.paths import DATA_DIR
from tests.chat_test import run_balancer, build_full_cre_dict, resolve_units


# -----------------------------------
# CONFIG
# -----------------------------------

ABILITY_POOL = ["assasinate", "disengage", "focus", "headhunter", "duelist", "chain_attack", "armor_break", "cripple", "revenge", "terror", "stun", "double_strike", "pierce", "execute", "crit", "dread", "charge", "soul_harvest", "thorns", "berserk", "block", "fear", "lifesteal", "shieldwall", "slow", "unyielding", "hunter", "cleave", "reincarnate", "explode", "splash", "regenerate", "formation_break", "warcry"]

TEST_SELECTION = [
    "MountainDwarfChariot",
    "MountainDwarfChariot",
    "MountainDwarfAxe",
    "HighElfSwords",
    "MordorOrcSword",
    "UrukHaiSpear",
    "WoodElfSwords"
]

unit_balance_offsets = {
    "HighElfSwords": 74,
    "MordorOrcSword": -1.5,
    "MountainDwarfAxe": 72.8,
    "MountainDwarfChariot": 2,
    "UrukHaiSpear": 35.0,
    "WoodElfSwords": 41
}

# -----------------------------------
# LOAD BASE DATA
# -----------------------------------

with open(DATA_DIR / "creatures.json") as f:
    raw_base = json.load(f)

with open(DATA_DIR / "skilltester.json") as f:
    raw_test_original = json.load(f)


# -----------------------------------
# RESULTS STORAGE
# -----------------------------------

ability_results = {}
level_results = {}


# -----------------------------------
# MAIN LOOP
# -----------------------------------

for ability in ABILITY_POOL:
    print(f"\n===== TESTING ABILITY: {ability} =====")

    # deep copy so we reset every time
    raw_test = copy.deepcopy(raw_test_original)

    FULL_BASE = build_full_cre_dict(raw_base)
    FULL_TEST = build_full_cre_dict(raw_test)

    units = resolve_units(TEST_SELECTION, raw_test, FULL_TEST)

    for unit in units:
        raw_test[unit]["abilities"] = {ability: 1}

    # rebuild full dicts each run
    FULL_TEST = build_full_cre_dict(raw_test)

    units = resolve_units(TEST_SELECTION, raw_test, FULL_TEST)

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
        change_dict=unit_balance_offsets
    )

    avg_change = round(sum(changes) / len(changes) if changes else 0, 1)

    ability_results[ability] = avg_change

    print(f"ABILITY {ability} → avg change per 100 value: {avg_change}")

# for ability in ABILITY_POOL:
#     print(f"\n===== TESTING ABILITY: {ability} =====")

#     # deep copy so we reset every time
#     raw_test = copy.deepcopy(raw_test_original)

#     FULL_BASE = build_full_cre_dict(raw_base)
#     FULL_TEST = build_full_cre_dict(raw_test)

#     units = resolve_units(TEST_SELECTION, raw_test, FULL_TEST)

#     for unit in units:
#         raw_test[unit]["abilities"] = {ability: 1}

#     # rebuild full dicts each run
#     FULL_TEST = build_full_cre_dict(raw_test)

#     units = resolve_units(TEST_SELECTION, raw_test, FULL_TEST)

#     baselines = [
#         ("MordorOrcSword", 800),
#         ("HighElfSwords", 80),
#         ("MountainDwarfAxe", 80),
#         ("HillTroll", 50),
#         ("UrukHaiSpear", 500),
#     ]

#     results, changes = run_balancer(
#         raw_base,
#         raw_test,
#         FULL_BASE,
#         FULL_TEST,
#         units,
#         baselines
#     )

#     avg_change = sum(changes) / len(changes) if changes else 0

#     ability_results[ability] = avg_change

#     print(f"ABILITY {ability} → avg change per 100 value: {avg_change}")


# -----------------------------------
# SAVE RESULTS
# -----------------------------------

with open(DATA_DIR / "ability_results.json", "w") as f:
    json.dump(ability_results, f, indent=4)
print(ability_results)
print("\nFINAL RESULTS:")
for k, v in ability_results.items():
    print(f"{k}: {v}")