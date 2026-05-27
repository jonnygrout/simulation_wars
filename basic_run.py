import simwars.model.crea_asbly as crea_asbly
from simwars.paths import DATA_DIR
import json
import simwars.model.real_creatures as rs

t1 = crea_asbly.teamadd(set(), {"UrukHaiSpear": 100, "UrukHaiCrossbow": 20})
t2 = crea_asbly.teamadd(set(), {"MordorOrcSword": 100, "MordorOrcBow": 20})
crea_asbly.battlesetup(t1, 0, t2, 0, sleep=False, plot=False, immediate_show=True)

creatures = [rs.cre_dict[x]["name"] for x in rs.cre_dict if rs.cre_dict[x]["final"] is True]
print(creatures)
