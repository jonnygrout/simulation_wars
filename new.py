from simwars.paths import DATA_DIR
import json
from simwars.campaign.gamestages import roundval
from simwars.model.crea_asbly import teamadd


with open(DATA_DIR / "gamestages.json") as f:
    gamestages = json.load(f)

for region in gamestages:
    costs_1 = []
    costs_2 = []
    for stage in enumerate(gamestages[region]["stages"]):
        if stage[0] < 3:
            costs_1.append(roundval(teamadd(set(), stage[1]), 1))
        else:
            costs_2.append(roundval(teamadd(set(), stage[1]), 1))
    if not costs_2:
        costs_2 = costs_1
    print(f"{region}: ({round(sum(costs_1) / len(costs_1), -1)}, {round(sum(costs_2) / len(costs_2), -1)}),")

avg_costs = {"Khazad-dum": (71700, 1183000),
"Numenor": (295000, 3314000),
"Gondor": (134900, 1835000),
"Rohan": (68870, 614000),
"Isengard": (45170, 394000),
"Mordor": (132330, 2036000),
"Gondolin": (214670, 2679000),
"Mirkwood": (97670, 97670),
"Harad": (25530, 145000),
"Goblin town": (3600, 3600)}