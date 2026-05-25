from simwars.model.crea_asbly import teamadd
from simwars.model.monster import Monster
from simwars.paths import DATA_DIR
import json

def team_recover() -> set[Monster]:
    try:
        with open(DATA_DIR / "saved_team.json", "r") as f:
            team_data = json.load(f)
        team = set()
        for unit_data in team_data:
            team.add(Monster(unit_data))
        return team
    except FileNotFoundError:
        print("No saved team found. Starting with an empty team.")
        return set()