import Creatures.LotrFinalCreatures as L
import Creatures.Lotrparentcreatures as Lp
import battlesim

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
        
def battlesetup(team1, team1v, team2, team2v):
    def print_names_values(type):
        space = "" \
            ""
        teir3 = [Lp.Elf, Lp.Dwarf, Lp.Orc]
        teir2 = [Lp.Gondorian, Lp.Numenorean, Lp.Troll, Lp.BlackNumenorean, Lp.Rohirim, Lp.Ent, Lp.Haradrim, Lp.Ringwraith, Lp.Dunedain]
        for w in teir3:
            print(f"{w.name:<40}")
            teir2names(w.__subclasses__(), type)
            print(space*2)
        teir2names(teir2, type)
        return None

    def teir2names(teir2, type):
        block = "-"*32
        space = "" \
        ""
        for x in teir2:
            print(block)
            print(f"{x.name:<{32}}")
            print(block)
            for y in x.__subclasses__():
                if type == 1:
                    print(f"{y.name:<{32}}")
                else:
                    y_name = dname(y.name)
                    y_name += " "
                    print(f"{y_name:-<{max([len(z.name)+1 for z in x.__subclasses__()])}} : {y.value:<{32}}")
            print(space)
        return None

    def string_lotr(string):
        nr = [x for x in L.all_creatures if x.name == dname(string, re=True)]
        return nr[0]

    def assemble_team(team1, total_value):
        if not team1:
            value = total_value
        if total_value == 0:
            value = sum(x.value for x in team1)
        t2 = []
        t2n = []
        team2 = set()
        t2_value = 0
        print("Here are your choices, with the names and values:" \
        "")
        print_names_values(2)
        while True:
            t2 = (string_lotr(input(f"You have {value-t2_value} money left to spend. What type of creature would you like on this team? ")))
            t2n = (int(input(f"How many of them? ")))
            ra = 0
            while ra != t2n:
                t2_value += t2.value
                if t2_value > value:
                    print("You can't have that many of that creature, so we added as many as we could before you ran out of money, try to buy something not so expensive.")
                    break
                else:
                    team2.add(t2())
                    ra += 1
            if t2_value > (value-70):
                break
        return team2

    team1 = assemble_team(team1, team1v)
    team2 = assemble_team(team2, team2v)
    team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2)
    if team1:
        print("team 1 won!")
        battlesim.stats(team1, team1f, rond, 2, 2, team1fh, team2f)
    if team2:
        print("team 2 won!")
        battlesim.stats(team2, team2f, rond, 2, 2, team2fh, team1f)

battlesetup(set(), 1000, set(), 1000)