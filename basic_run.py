import simwars.model.crea_asbly as crea_asbly
import simwars.model.real_creatures as rs

t1 = crea_asbly.teamadd(set(), {"MordorOrcSword": 100})
t2 = crea_asbly.teamadd(set(), {"MordorOrcSword": 100})
crea_asbly.battlesetup(t1, 0, t2, 0, sleep=False, plot=False, imidiate_show=True)

print(rs.tier2)