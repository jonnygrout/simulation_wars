import random
import classes

# makes battle simulations for fantesy monsters
# goblins, Trolls, Helmed Horrors, and Men.

# gets numbers for both sides troops, including if there are custom units
Go_1 = int(input("How many goblins are there in team 1? "))
Tr_1 = int(input("How many trolls do you want on team 1? "))
Hh_1 = int(input("How many helmed horrors do you want on team 1? "))
Men_1 = int(input("How many men do you want on team 1? "))
Cu_1 = 0
Cu1 = input("Would you like to make a custom unit to add? ")
if Cu1 == "yes":
    Ch = int(input("What is it's health, goblins are 7, men are 10, trolls are 20, what's yours? "))
    CAr = int(input("What is it's armor, it goes from 0 to 40, 10 is average, what is yours? "))
    CAc = int(input("What is it's accuracy, it goes from -20 to 20, men are 3, what's yours? "))
    Cp = int(input("What is it's damage, men are 7, goblins are 3, trolls are 15, what's yours? "))
    Cu_1 = 1
print(" ")
Go_2 = int(input("How many goblins are there in team 2? "))
Tr_2 = int(input("How many trolls do you want on team 2? "))
Hh_2 = int(input("How many helmed horrors do you want on team 2? "))
Men_2 = int(input("How many men do you want on team 2? "))
Cu_2 = 0
Cu2 = input("Would you like to make a custom unit to add? ")
if Cu1 == "yes" and Cu2 == "yes":
    print("you can only have 1 custom unit type at a time right now. sorry :(")
elif Cu2 == "yes":
    Ch = int(input("What is it's health, goblins are 7, men are 10, trolls are 20, what's yours? "))
    CAr = int(input("What is it's armor, it goes from 0 to 40, 10 is average, what is yours? "))
    CAc = int(input("What is it's accuracy, it goes from -20 to 20, men are 3, what's yours? "))
    Cp = int(input("What is it's damage, men are 7, goblins are 3, trolls are 15, what's yours? "))
    Cu_2 = 1

# randomfiying damage function
def damage(amount):
    if amount == 1:
        return 1
    if amount == 2:
        return random.randint(1, 3)
    if 3 <= amount <= 10:
        return random.randint(amount - 2, amount + 2)
    if 11 <= amount <= 20:
        return random.randint(amount - 4, amount + 4)
    if 21 <= amount <= 30:
        return random.randint(amount - 8, amount + 8)
    if 31 <= amount <= 50:
        return random.randint(amount - 12, amount + 12)
    if 51 <= amount <= 100:
        return random.randint(amount - 20, amount + 20)
    if 101 <= amount <= 1000:
        return random.randint(amount - 50, amount + 50)
    if amount > 1000:
        return random.randint(amount - 500, amount + 500)

# making lists of the classes and number of thoose classes for each team
team1 = []
team2 = []
if Go_1 != 0:
    for x in range(Go_1):
        team1.append(classes.goblin())
if Go_2 != 0:
    for x in range(Go_2):
        team2.append(classes.goblin())
if Tr_1 != 0:
    for x in range(Tr_1):
        team1.append(classes.troll())
if Tr_2 != 0:
    for x in range(Tr_2):
        team2.append(classes.troll())
if Hh_1 != 0:
    for x in range(Hh_1):
        team1.append(classes.helmed_horror())
if Hh_2 != 0:
    for x in range(Hh_2):
        team2.append(classes.helmed_horror())
if Men_1 != 0:
    for x in range(Men_1):
        team1.append(classes.man())
if Men_2 != 0:
    for x in range(Men_2):
        team2.append(classes.man())
if Cu_1 != 0:
    for x in range(Cu_1):
        team1.append(classes.custom())
if Cu_2 != 0:
    for x in range(Cu_2):
        team1.append(classes.custom())

# sets offence and defence lists for each team, including messy custom units
team1D = []
team1O = []
team2D = []
team2O = []
if Cu_1 == 0:
    for x in range(len(team1)):
        D_add = team1[x].defend()
        team1D.append(D_add)
        O_add = team1[x].attack()
        team1O.append(O_add)
else:
    for x in range(len(team1)-1):
        team1D.append(team1[x].defend())
        team1O.append(team1[x].attack())
    team1D.append(team1[-1].defend(Ch, CAr))
    team1O.append(team1[-1].attack(CAc, Cp))
if Cu_2 == 0:
    for x in range(len(team2)):
        team2D.append(team2[x].defend())
        team2O.append(team2[x].attack())
else:
    for x in range(len(team2)-1):
        team2D.append(team2[x].defend())
        team2O.append(team2[x].attack())
    team2D.append(team2[-1].defend(Ch, CAr))
    team2O.append(team2[-1].attack(CAc, Cp))

# the actual battle
war = True
while war == True:
    
    # getting rid of annoying range - indexing problems
    if len(team1) == 1:
        tartop1 = 1
    else:
        tartop1 = len(team1)-1
    if len(team2) == 1:
        tartop2 = 1
    else:
        tartop2 = len(team2)-1

    # team 1 all attack a random team 2 member, sees if they hit, then does damage
    for x in range(len(team1)):
        target = random.randint(0, tartop2)
        if (random.randint(1, 20) + team1O[x]["accuracy"]) >= team2D[target]["armor"]:
            tdamage = damage(team1O[x]["power"])
            team2D[target]["health"] -= tdamage

    # team 2 all attacks a random team 1 member, sees if they hit, then does damage
    for x in range(len(team2)):
        target = random.randint(0, tartop1)
        if (random.randint(1, 20) + team2O[x]["accuracy"]) >= team1D[target]["armor"]:
            tdamage = damage(team2O[x]["power"])
            team1D[target]["health"] -= tdamage

    # checks for dead members, and removes them on both sides
    for x in range(len(team1D)-1, -1, -1):
        if team1D[x]["health"] <= 0:
            del team1[x]
            del team1D[x]
            del team1O[x]

    for x in range(len(team2D)-1, -1, -1):
        if team2D[x]["health"] <= 0:
            del team2[x]
            del team2D[x]
            del team2O[x]

    # checks for winners, then displays health of winning team
    if len(team1) == 0 or len(team2) == 0:
        war = False
        if len(team1) == 0:
            print("team 2 won!")
            t2a = len(team2)
            Hy = input(f"team 2 has {t2a} members alive, would you like to see their health? ")
            if Hy == "yes":
                print("The order is goblins health first, then trolls, then helmed horrers, then men")
                print(f"Their healths are")
                for x in range(tartop2):
                    print(team2D[x]["health"])
        if len(team2) == 0:
            print("team 1 won!")
            t1a = len(team1)
            Hy = input(f"team 1 has {t1a} members alive, would you like to see their health? ")
            if Hy == "yes":
                print("The order is goblins health first, then trolls, then helmed horrers, then men")
                print(f"Their healths are")
                for x in range(tartop1):
                    print(team1D[x]["health"])


