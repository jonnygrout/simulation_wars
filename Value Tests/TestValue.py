import Creatures.LotrFinalCreatures as L
def string_lotr(string):
    nr = [x for x in L.all_creatures if x.name == string]
    return nr[0]
t1v = 0
t2v = 0
names = [x.name for x in L.all_creatures]
while True:
    t1 = (input(f"What else would you like on team 1? {names}"))
    t1n = (int(input(f"How many of them? ")))
    t1e = input("Would you like to add more to team 1? ")
    t1v += string_lotr(t1).value * t1n
    if t1e == "no":
        break
while True:
    t2 = (input(f"What else would you like on team 2? {names}"))
    t2n = (int(input(f"How many of them? ")))
    t2e = input("Would you like to add more to team 2? ")
    t2v += string_lotr(t2).value * t2n
    if t2e == "no":
        break
print(f"Team 1 value: {t1v}")
print(f"Team 2 value: {t2v}")