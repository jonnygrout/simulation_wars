from simwars.model.real_creatures import cre_dict
from simwars.model.crea_asbly import teamadd, battlesetup
import random

team1 = teamadd(set(), {"HighElfSwords": 300, "TookBow":300})
team2 = teamadd(set(), {"HighElfSwords": 300, "TookBow":300})

random.seed(0)
battlesetup(team1, 0, team2, 0, narration=False, extended_stats=True, sleep=0, plot=True, immediate_show=True, )

# finals = {cre_dict[x]["name"]: cre_dict[x]["value"] for x in cre_dict if cre_dict[x]["final"]}
# for x in finals:
#     print(x, finals[x])