import simwars.model.crea_asbly as crea_asbly
import simwars.model.team_functions as tf


#value = int(input("How much money do you want to be able to spend? "))
value = 0
t1, t2 = crea_asbly.battlesetup(crea_asbly.teamadd(set(), {"TookSword": 200, "TookBow": 100}), value, crea_asbly.teamadd(set(), {"TookSword": 200, "TookBow": 100}), value, sleep=False, plot=True, immediate_show=True, narration=True, extended_stats=True)
