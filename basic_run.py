import simwars.model.crea_asbly as crea_asbly

value = int(input("How much money do you want to be able to spend? "))
crea_asbly.battlesetup(set(), value, set(), value, sleep=True, plot=True, immediate_show=True, narration=True, extended_stats=True)