import simwars.model.crea_asbly as crea_asbly
from simwars.paths import DATA_DIR
import json

t1 = crea_asbly.teamadd(set(), {"MordorOrcSword": 101})
t2 = crea_asbly.teamadd(set(), {"MordorOrcSword": 101})
crea_asbly.battlesetup(t1, 0, t2, 0, sleep=False, plot=False, immediate_show=True)

import json

with open(DATA_DIR / "saved_team.json", "r") as team_file:
    saved = json.load(team_file)

# keep only strong units
saved = [
    unit for unit in saved
    if unit["level"] > 15 and unit["value"] >= 1500
]

with open(DATA_DIR / "saved_team.json", "w") as team_file:
    json.dump(saved, team_file, indent=4)

# list = [rs.cre_dict[x]["name"] for x in rs.cre_dict]
# print(list)
