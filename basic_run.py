import simwars.model.crea_asbly as crea_asbly
import simwars.model.real_creatures as rs
from simwars.paths import DATA_DIR
import json

t1 = crea_asbly.teamadd(set(), {"GondorianSpear": 100, "Turin":1})
t2 = crea_asbly.teamadd(set(), {"GondorianSpear": 100})
crea_asbly.battlesetup(t1, 0, t2, 0, sleep=False, plot=False, imidiate_show=True)

list = [rs.cre_dict[x]["name"] for x in rs.cre_dict]
print(list)