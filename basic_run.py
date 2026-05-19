import simwars.model.crea_asbly as crea_asbly

t1 = crea_asbly.teamadd(set(), {"Fingolfin": 1})
t2 = crea_asbly.teamadd(set(), {"MordorOrcSword": 10})
crea_asbly.battlesetup(t1, 0, t2, 0, sleep=False, plot=False, imidiate_show=True)