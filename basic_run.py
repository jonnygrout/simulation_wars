import simwars.model.crea_asbly as crea_asbly

t1 = crea_asbly.teamadd(set(), {"MordorOrcSword": 101})
t2 = crea_asbly.teamadd(set(), {"MordorOrcSword": 101})
crea_asbly.battlesetup(t1, 0, t2, 0, sleep=False, plot=False, immediate_show=True)

# list = [rs.cre_dict[x]["name"] for x in rs.cre_dict]
# print(list)
