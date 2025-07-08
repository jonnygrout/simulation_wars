import Creatures.LotrFinalCreatures as L
import Creatures.Lotrparentcreatures as Lp
import battlesim
import Lotr_Creatures as Lc
import jsonclasses

def teamadd(team:set, num, cre, dictc=None):
    if dictc:
        for x in range(num):
            team.add(cre(jsonclasses.cre_dict))
    else:
        for x in range(num):
            team.add(cre())
    return team

def dname(cr:str, re=False):
    crn = ""
    for y in cr:
        if re == True:
            if y == ".":
                y = " "
            crn += y
        else:
            if y == " ":
                y = "."
            crn += y
    return crn

def print_creatures(type:int, allowed:list=[], forbiden:list=[]):
        '''type 1: names, type 2: names and values'''
        space = "" \
            ""
        teir2 = ["HighElf", "WoodElf", "MountainDwarf", "VolcanoDwarf", "MordorOrc", "UrukHai", "Goblin", "Gondorian", "Numenorean", "Troll", "BlackNumenorean", "Rohirim", "Ent", "Haradrim", "Ringwraith", "Dunedain"]
        if allowed:
            teir2 = allowed
        if forbiden:
            teir2 = [x for x in teir2 if x not in forbiden]
        teir2names(teir2, type)
        return None

def teir2names(teir2:list, type:int):
        block = "-"*32
        space = "" \
        ""
        for x in teir2:
            print(block)
            print(f"{x.name:<{32}}")
            print(block)
            for y in [w["name"] for w in Lc.creatures if w["aainherit"] == y]:
                y_name = dname(y.name)
                y_name += " "
                if type == 1:
                    print(f"{y_name:<{32}}")
                else:
                    print(f"{y_name:-<{max([len(z.name)+1 for z in x.__subclasses__()])}} : {y.value:<{32}}")
            print(space)
        return None

def battlesetup(team1:set, team1v:int, team2:set, team2v:int, allowed:list=[], forbiden:list=[]):

    def string_lotr(string:str):
        nr = [x for x in L.all_creatures if x.name == dname(string, re=True)]
        return nr[0]

    def assemble_team(team1:set, total_value:int):
        if not team1:
            value = total_value
        if total_value == 0:
            value = sum(x.value for x in team1)
        t2 = []
        t2n = []
        team2 = set()
        t2_value = 0
        input("Here are your choices, with the names and values:" \
        "")
        print_creatures(2, allowed=allowed, forbiden=forbiden)
        while True:
            t2 = input(f"You have {value-t2_value} money left to spend. What type of creature would you like on this team? ")
            if t2 == "no":
                break
            t2 = string_lotr(t2)
            t2n = (int(input(f"How many of them? ")))
            ra = 0
            while ra != t2n:
                if t2_value+t2.value > value:
                    print("You can't have that many of that creature, so we added as many as we could before you ran out of money, try to buy something not so expensive.")
                    break
                else:
                    t2_value += t2.value
                    team2.add(t2())
                    ra += 1
            if value-t2_value < 20:
                break
        return team2

    if not team1:
        team1 = assemble_team(team1, team1v)
    if not team2:
        team2 = assemble_team(team2, team2v)
    team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2, stats=False)
    input("Stats:")
    if team1:
        print("team 1 won!")
        battlesim.stats(team1, team1f, rond, 2, 2, team1fh, team2f)
    if team2:
        print("team 2 won!")
        battlesim.stats(team2, team2f, rond, 2, 2, team2fh, team1f)
    return team1, team2

# battlesetup(set(), 5000, set(), 5000)