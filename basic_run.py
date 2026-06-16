import simwars.stat_modifiers.stat_multiplier as sm
from simwars.model.real_creatures import cre_dict, cre_file
import simwars.stat_modifiers.json_sorter as js
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import battlesetup, teamadd
from heapq import nlargest
import json


# value = int(input("How much money do you want to be able to spend? "))
# t1, t2 = battlesetup(set(), value, set(), value, xp=0, sleep=False, immediate_show=True, extended_stats=True, army_bonuses=True)
used = set()
with open(DATA_DIR / "gamestages.json", encoding="utf-8") as f:
    stages = json.load(f)

for region in stages.values():
    for creature in region["stages"]:
        used.update(creature)

not_used = [x for x in cre_dict if cre_dict[x]["final"] is True and x not in used]

inheritance = {k: cre_dict[k]["aainherits"] for k in not_used}
for x in inheritance:
    print(f"{x}: inherits from {inheritance[x]}")
# import json
# from pathlib import Path

# with open(DATA_DIR / "creatures.json", encoding="utf-8") as f:
#     raw_creatures = json.load(f)

# sorted_creatures = js.sort_creatures(raw_creatures)


# with open(DATA_DIR / "creatures.json", "w", encoding="utf-8") as f:
#     json.dump(sorted_creatures, f, indent=4, ensure_ascii=False)