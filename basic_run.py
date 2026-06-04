import simwars.model.crea_asbly as crea_asbly
from simwars.paths import DATA_DIR
import json
import simwars.model.real_creatures as rs
import unicodedata

value = int(input("How much money do you want to be able to spend? "))
crea_asbly.battlesetup(set(), value, set(), value, sleep=True, plot=True, immediate_show=True, narration=True)