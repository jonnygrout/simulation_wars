import random
import crea_asbly
# crea_asbly.battlesetup(set(), 100000, set(), 100000)


{"Ent":1, "EntCaptain":1}
t1 = crea_asbly.teamadd(set(), {"GondorianSword":5000})
t2 = crea_asbly.teamadd(set(), {"MordorOrcSword":5000})

crea_asbly.battlesetup(t1, 10000, t2, 10000)