import simwars.stat_modifiers.stat_multiplier as sm
from simwars.model.real_creatures import cre_dict, cre_file
import simwars.stat_modifiers.json_sorter as js
from simwars.paths import DATA_DIR

# value = int(input("How much money do you want to be able to spend? "))
# t1, t2 = crea_asbly.battlesetup(set(), value, set(), value, xp=0, sleep=False, immediate_show=True, extended_stats=True, army_bonuses=True)
cres = []
for creature, data in cre_dict.items():
    if data["resist"] or data["weak_to"]:
        cres.append(creature)
print(cres)