import battlesim
import crea_asbly
import jsonclasses as L

t = crea_asbly.teamadd(set(), 20, L.Monster, dictc=L.inherit("HighElf", L.cre_dict))
for x in t:
    print(x.name)