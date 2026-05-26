# /// script
# requires-python = ">=3.9"
# ///

import json

import simwars.model.crea_asbly as ca
import simwars.combat.battlesim as bs
from simwars.paths import DATA_DIR
from simwars.ui.team_ui import team_ui
from simwars.model.real_creatures import cre_dict, tier2
from simwars.model.levels import level_up
from simwars.model.team_recover import team_recover


# -------------------------
# CONFIG
# -------------------------

TOTAL_VALUE = 1000000000000

ENEMY_ARMY = {
    "MordorOrcSword": 0
}


# -------------------------
# XP LEVELING
# -------------------------

def level_unit(unit, target_level, num_unit):
    """
    Proper leveling using xp_to_next()
    """
    while getattr(unit, "level", 1) < target_level:
        unit.gain_xp(int(unit.xp_to_next()), num_unit)


def apply_levels(team, level_map):
    for unit in team:
        num_unit = len([1 for x in team if x.name == unit.name])
        key = getattr(unit, "key", unit.base_name)
        if key in level_map:
            level_unit(unit, level_map[key], num_unit)


# -------------------------
# LEVEL INPUT
# -------------------------

def choose_levels(team_set):
    """
    Ask once per unit TYPE (not per unit)
    """
    seen = set()
    level_map = {}

    print("\n--- Set Levels ---")

    for unit in team_set:
        key = getattr(unit, "key", unit.base_name)

        if not key or key in seen:
            continue

        seen.add(key)

        lvl = input(f"Level for {key}? (default 1): ")

        try:
            lvl = int(lvl)
        except ValueError:
            lvl = 1

        level_map[key] = max(1, lvl)

    return level_map


# -------------------------
# BUILD ENEMY
# -------------------------

def build_enemy():
    team = set()
    ca.teamadd(team, ENEMY_ARMY)
    return team


# -------------------------
# MAIN FLOW
# -------------------------

if __name__ == "__main__":

    # -------------------------
    # TEAM UI
    # -------------------------

    player_team, remaining = team_ui(
        tot_value=TOTAL_VALUE,
        tier2=tier2,
        current_team=None
    )

    if not player_team:
        print("No army selected.")
        exit()

    # -------------------------
    # LEVEL SELECTION
    # -------------------------
    level_map = choose_levels(player_team)
    apply_levels(player_team, level_map)

    # -------------------------
    # ENEMY
    # -------------------------

    enemy_team = build_enemy()

    print("\nEnemy Army:")
    for k, v in ENEMY_ARMY.items():
        print(f"{k} x{v}")

    # -------------------------
    # BATTLE
    # -------------------------

    print("\n--- BATTLE START ---")

    result = ca.battlesetup(
        player_team,
        0,
        enemy_team,
        0,
        stat=True,     # ✅ plots enabled
        sleep=True,     # ✅ animation timing
        xp=0,
        plot=True
    )

    show = input("Do you want to see your units? (y/n) ")
    if show == "y":
        team_ui(
        tot_value=0,
        tier2=tier2,
        current_team=result[0]
        )

    team_dict = [x.to_dict() for x in player_team]
    with open(DATA_DIR / "saved_team.json", "w") as f:
        json.dump(team_dict, f, indent=4)