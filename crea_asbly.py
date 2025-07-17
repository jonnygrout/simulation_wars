import battlesim
from jsonclasses import inherit, Monster, cre_dict


def teamadd(team:set, cre_num:dict):
    '''cre_num is dict of {name:number} like {"MordorOrcSword":100}'''
    for x in cre_num:
        for y in range(cre_num[x]):
            team.add(Monster(inherit(x, cre_dict)))
    return team

def crereturn(cre:str):
    return Monster(inherit(cre, cre_dict))

def crename(cre:str):
    name = [cre_dict[x]["name"] for x in cre_dict if x == cre]
    return name[0]

def dname(cr:str, re=False):
    crn = ""
    for y in cr:
        if re is True:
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
        teir2 = ["HighElf", "WoodElf", "MountainDwarf", "VolcanoDwarf", "MordorOrc", "UrukHai", "Goblin", "Gondorian", "Numenorean", "Troll", "BlackNumenorean", "Rohirrims", "Ents", "Haradrim", "Ringwraith", "Dunedain"]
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
            print(f"{x:<{32}}")
            print(block)
            for y in [w for w in cre_dict if cre_dict[w]["aainherits"] == x]:
                y_name = dname(cre_dict[y]["name"])
                y_name += " "
                if type == 1:
                    print(f"{y_name:<{32}}")
                else:
                    val = cre_dict[y]["value"]
                    maxim = max([len(cre_dict[c]["name"])+1 for c in cre_dict if cre_dict[c]["aainherits"] == x])
                    print(f"{y_name:-<{maxim}} : {val:<{32}}")
            print(space)
        return None

def battlesetup(team1:set, team1v:int, team2:set, team2v:int, allowed:list=[], forbiden:list=[], stat=True):

    def assemble_team(total_value:int):
        value = total_value
        t2 = []
        t2n = []
        team2 = set()
        t2_value = 0
        input("Here are your choices, with the names and values:" \
        "")
        print_creatures(2, allowed=allowed, forbiden=forbiden)
        while True:
            t2 = input(f"You have {value-t2_value} money left to spend. What type of creature would you like on this team? ")
            if t2 == "no" or t2 == "":
                break
            li = [x for x in cre_dict if cre_dict[x]["name"] == dname(t2, re=True)]
            while li == []:
                print("invalid answer, try again.")
                t2 = input(f"You have {value-t2_value} money left to spend. What type of creature would you like on this team? ")
            t2 = li[0]
            t2n = (int(input(f"How many of them? ")))
            ra = 0
            while ra != t2n:
                if t2_value + cre_dict[t2]["value"] > value:
                    print("You can't have that many of that creature, so we added as many as we could before you ran out of money, try to buy something not so expensive.")
                    break
                else:
                    t2_value += cre_dict[t2]["value"]
                    teamadd(team2, {t2:1})
                    ra += 1
            if value-t2_value < 20:
                break
        return team2

    if not team1:
        team1 = assemble_team(team1v)
    if not team2:
        team2 = assemble_team(team2v)
    team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2, stats=stat)
    if stat:
        input("Stats:")
        if team1:
            print("team 1 won!")
            battlesim.stats(team1, team1f, rond, 2, 2, team1fh, team2f)
        if team2:
            print("team 2 won!")
            battlesim.stats(team2, team2f, rond, 2, 2, team2fh, team1f)
    return team1, team2

# battlesetup(set(), 5000, set(), 5000)