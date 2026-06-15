import simwars.stat_modifiers.stat_multiplier as sm
from simwars.model.real_creatures import cre_dict, cre_file
import simwars.stat_modifiers.json_sorter as js
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import battlesetup, teamadd
from heapq import nlargest


# value = int(input("How much money do you want to be able to spend? "))
# t1, t2 = battlesetup(set(), value, set(), value, xp=0, sleep=False, immediate_show=True, extended_stats=True, army_bonuses=True)

scores = {}
good = ["heal_army", "shieldwall", "banner", "warcry"]
for creature, data in cre_dict.items():
    if data["final"] == True and any(x for x in good if x in data["abilities"]):
        scores[creature] = sum(data["abilities"][x] for x in data["abilities"] if x in good)/data["value"]

top_scores = {k: scores[k] for k in nlargest(5, scores, key=scores.get)}
print(top_scores)


# import json
# from pathlib import Path

# with open(DATA_DIR / "creatures.json", encoding="utf-8") as f:
#     raw_creatures = json.load(f)

# sorted_creatures = js.sort_creatures(raw_creatures)


# with open(DATA_DIR / "creatures.json", "w", encoding="utf-8") as f:
#     json.dump(sorted_creatures, f, indent=4, ensure_ascii=False)