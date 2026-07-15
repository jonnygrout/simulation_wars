from simwars.model.real_creatures import cre_dict
from simwars.model.crea_asbly import teamadd, battlesetup

# team1 = teamadd(set(), {"Aragorn": 1,
#     "GondorianSword": 10})
# team2 = teamadd(set(), {"MordorOrcSword": 100})


# battlesetup(team1, 0, team2, 0, narration=True, extended_stats=True)

finals = {cre_dict[x]["name"]: cre_dict[x]["value"] for x in cre_dict if cre_dict[x]["final"]}
for x in finals:
    print(x, finals[x])
