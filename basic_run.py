import simwars.model.crea_asbly as crea_asbly
import simwars.model.team_functions as tf
import simwars.model.real_creatures as rc


#value = int(input("How much money do you want to be able to spend? "))
value = 0
t1, t2 = crea_asbly.battlesetup(crea_asbly.teamadd(set(), {"Aragorn": 5}), value, crea_asbly.teamadd(set(), {"HillTroll": 100}), value, xp=0, sleep=False, immediate_show=True, extended_stats=True)