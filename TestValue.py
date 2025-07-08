import Creatures.LotrFinalCreatures as L
import crea_asbly
import jsonclasses as js

def test_type():
    def string_lotr(string):
        nr = [x for x in js.cre_dict if x["name"] == crea_asbly.dname(string, re=True)]
        return nr[0]
    t1v = 0
    crea_asbly.print_creatures(2)
    while True:
        t1 = (input(f"What else would you like on team 1? "))
        if t1 == "no":
            break
        t1n = (int(input(f"How many of them? ")))
        t1v += string_lotr(t1).value * t1n
    print(f"Team 1 value: {t1v}")

def test_team(team:set):
    tval = 0
    for x in team:
        tval += x.value
    return tval
