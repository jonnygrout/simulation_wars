import simwars.stat_modifiers.stat_multiplier as sm
from simwars.model.real_creatures import cre_dict

# value = int(input("How much money do you want to be able to spend? "))
# t1, t2 = crea_asbly.battlesetup(set(), value, set(), value, xp=0, sleep=False, immediate_show=True, extended_stats=True, army_bonuses=True)

for creature, data in cre_dict.items():
    if data["final"] == True:
        print(f"{data["name"]}: {round(data["value"], -1)}")