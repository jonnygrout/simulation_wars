import cls
import simsim

# makes battle simulations for fantesy monsters
team1 = []
team2 = []

def int_put(question, num=True):
        if Hi == "don't print":
            out = input()
        else:
            out = input(question)
        if num:
            out = int(out)
        return out

def custom_monster():
    global team1, team2
    Ch = int_put("What is it's health, goblins are 7, men are 10, trolls are 20, what's yours? ")
    CAr = int_put("What is it's armor, it goes from 0 to 40, 10 is average, what is yours? ")
    CAc = int_put("What is it's accuracy, it goes from -20 to 20, men are 3, what's yours? ")
    Cp = int_put("What is it's damage, men are 7, goblins are 3, trolls are 15, what's yours? ")
    Cat = int_put("How many attacks can your monster make, normal is 1, what's yours? ")
    Cr = int_put("Is your monster ranged? ", False)
    Cna = int_put("What it your custom monster's name? ", False)
    Ct = int_put("What team is your monster on, 1, or 2? ")
    Cnu = int_put("How many of this monster do you want on that team? ")
    if Ct == 1:
        for x in range(Cnu):
            team1.append(cls.custom(Ch, CAr, CAc, Cp, Cat, Cna, Cr))
        


# gets numbers for both sides troops, including if there are custom units
Hi = input("Hi how are you? ")
Go_1 = int_put("How many goblins are there in team 1? ")
Tr_1 = int_put("How many trolls do you want on team 1? ")
Hh_1 = int_put("How many helmed horrors do you want on team 1? ")
Men_1 = int_put("How many men do you want on team 1? ")
print(" ")
Go_2 = int_put("How many goblins are there in team 2? ")
Tr_2 = int_put("How many trolls do you want on team 2? ")
Hh_2 = int_put("How many helmed horrors do you want on team 2? ")
Men_2 = int_put("How many men do you want on team 2? ")
cu = int_put("Would you like to make a custom monster? ", False)
while cu == "yes":
    custom_monster()
    cu = int_put("Would you like to make another custom monster? ", False)

# making lists of the cls and number of thoose cls for each team
if Go_1 != 0:
    for x in range(Go_1):
        team1.append(cls.goblin())
if Go_2 != 0:
    for x in range(Go_2):
        team2.append(cls.goblin())
if Tr_1 != 0:
    for x in range(Tr_1):
        team1.append(cls.troll())
if Tr_2 != 0:
    for x in range(Tr_2):
        team2.append(cls.troll())
if Hh_1 != 0:
    for x in range(Hh_1):
        team1.append(cls.helmed_horror())
if Hh_2 != 0:
    for x in range(Hh_2):
        team2.append(cls.helmed_horror())
if Men_1 != 0:
    for x in range(Men_1):
        team1.append(cls.man())
if Men_2 != 0:
    for x in range(Men_2):
        team2.append(cls.man())

simsim.simulate_battle(team1, team2)