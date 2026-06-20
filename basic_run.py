from simwars.model.real_creatures import cre_dict
from simwars.paths import DATA_DIR
import json
from simwars.model.nations import GOOD, EVIL
from simwars.model.real_creatures import cre_dict


# value = int(input("How much money do you want to be able to spend? "))
# t1, t2 = battlesetup(set(), value, set(), value, xp=0, sleep=False, immediate_show=True, extended_stats=True, army_bonuses=True)

good_c = [x for x in cre_dict if cre_dict[x]["final"] is True and cre_dict[x]["aainherits"] not in GOOD+EVIL and x != "Monster"]
for x in good_c:
    print(x)