import simwars.model.crea_asbly as crea_asbly

t1 = crea_asbly.teamadd(set(), {"MordorOrcSword": 1000, "Glorfindel": 20})
t2 = crea_asbly.teamadd(set(), {"MordorOrcSword": 1000})
crea_asbly.battlesetup(t1, 0, t2, 0, sleep=False, plot=False, imidiate_show=True)