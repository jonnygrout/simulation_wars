import simwars.model.crea_asbly as crea_asbly
import simwars.model.team_functions as tf


value = int(input("How much money do you want to be able to spend? "))
t1, t2 = crea_asbly.battlesetup(set(), value, set(), value, sleep=True, plot=True, immediate_show=True, narration=True, extended_stats=True, set_formations=True)