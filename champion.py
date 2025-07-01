import Creatures.LotrFinalCreatures as L
import battlesim
import Creatures.Lotrparentcreatures as Lp
t1 = []
t1n = []
t2 = []
t2n = []
team1 = set()
team2 = set()
def names():
    block = "-------------------------"
    space = "" \
    ""
    teir3 = [Lp.Elf, Lp.Dwarf, Lp.Orc]
    for w in teir3:
        print(w.name)
        for x in w.__subclasses__():
            print(block)
            print(x.name)
            print(block)
            for y in x.__subclasses__():
                print(y.name)
            print(space)
        print(space*2)
    teir2 = [Lp.Gondorian, Lp.Numenorean, Lp.Troll, Lp.BlackNumenorean, Lp.Rohirim, Lp.Haradrim, Lp.Ringwraith, Lp.Dunedain]
    for x in teir2:
        print(block)
        print(x.name)
        print(block)
        for y in x.__subclasses__():
            print(y.name)
        print(space)
    return None
    
names()
champ = input(f"Who would you like your champion to be? ")
def string_lotr(string):
    nr = [x for x in L.all_creatures if x.name == string]
    return nr[0]
champ = string_lotr(champ)
def champify(champ):
    champ.health += round(champ.health/2)
    champ.armor += 3
    champ.accuracy += 5
    champ.power += round(champ.power/3) + 2
    champ.attacks += 1
    champ.name = input("What is the champion's name? ")
    champ.champion = True
    return champ
champion = champify(champ())
team1.add(champion)
print("Your champion is on team 1.")
names()
while True:
    t1.append(input(f"What else would you like on team 1? "))
    t1n.append(int(input(f"How many of them? ")))
    t1e = input("Would you like to add more to team 1? ")
    if t1e == "no":
        break
names()
while True:
    t2.append(input(f"What else would you like on team 2? "))
    t2n.append(int(input(f"How many of them? ")))
    t2e = input("Would you like to add more to team 2? ")
    if t2e == "no":
        break
for x in range(len(t1)):
    ra = 0
    while ra != t1n[x]:
        team1.add(string_lotr(t1[x])())
        ra += 1
for x in range(len(t2)):
    ra = 0
    while ra != t2n[x]:
        team2.add(string_lotr(t2[x])())
        ra += 1

team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2, Champion=champion)
if team1:
    print("team 1 won!")
    battlesim.stats(team1, team1f, rond, 3, 1, team1fh, team2f)
if team2:
    print("team 2 won!")
    battlesim.stats(team2, team2f, rond, 3, 1, team2fh, team1f)