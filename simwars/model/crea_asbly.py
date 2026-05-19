from simwars.combat import battlesim
from simwars.model.real_creatures import cre_dict, tier2, inherit
from simwars.model.monster import Monster
from simwars.ui.team_ui import team_ui
from simwars.model.battlestats import stats


def teamadd(team:set, cre_num:dict, full_dict=cre_dict):
        for x in cre_num:
            for y in range(cre_num[x]):
                team.add(Monster(inherit(x, full_dict)))
        if len([1 for z in team if z.name == "Mumakil"]) >= 2:
            team.add(Monster(inherit("Mumakil_baby", full_dict)))
        return team

def crereturn(cre:str):
    if cre in cre_dict:
        return Monster(inherit(cre, cre_dict))
    else:
        return Monster(inherit("HighElf", cre_dict))

def test_team(team:set):
    tval = 0
    for x in team:
        tval += x.value
    return tval

def crename(cre:str):
    name = [cre_dict[x]["name"] for x in cre_dict if x == cre]
    return name[0]

def space_name(cr:str, re=False):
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
        if allowed:
            tier2 = allowed
        if forbiden:
            tier2 = [x for x in tier2 if x not in forbiden]
        tier2names(tier2, type)
        return None

def tier2names(tier2:list, type:int):
        block = "-"*32
        space = "" \
        ""
        for x in tier2:
            print(block)
            print(f"{x:<{32}}")
            print(block)
            for y in [w for w in cre_dict if cre_dict[w]["aainherits"] == x]:
                y_name = space_name(cre_dict[y]["name"])
                y_name += " "
                if type == 1:
                    print(f"{y_name:<{32}}")
                else:
                    val = cre_dict[y].get("value", 0)
                    maxim = max([len(cre_dict[c]["name"])+1 for c in cre_dict if cre_dict[c]["aainherits"] == x])
                    print(f"{y_name:-<{maxim}} : {val:<{32}}")
            print(space)
        return None

def battlesetup(team1:set, team1v:int, team2:set, team2v:int, allowed=None, forbiden=None, plot=True, stat=True, sleep=True, xp=False, imidiate_show=False, narration=False, nation="None"):
    global tier2
    available_tiers = list(tier2)
    if allowed:
        available_tiers = list(allowed)
    if forbiden:
        available_tiers = [x for x in available_tiers if x not in forbiden]

    if team1v != 0:
        new_units, team1v = team_ui(team1v, available_tiers, current_team=team1, nation=nation)
        team1 |= new_units
        if len([1 for z in team1 if z.name == "Mumakil"]) >= 2 and len([1 for z in team1 if "Oliphaunt" in z.name]) == 0:
            team1.add(Monster(inherit("Mumakil_baby", cre_dict)))
    if team2v != 0:
        new_units, team2v = team_ui(team2v, tier2, current_team=team2, nation=nation)
        team2 |= new_units
    team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2, stats=plot, xp=xp, Sleep=sleep, Narration=narration)
    if stat:
        if not imidiate_show:
            input("Stats:")
        if team1:
            print("team 1 won!")
            stats(team1, team1f, rond, 2, 2, team1fh, team2f)
            team2 = set()
        if team2:
            print("team 2 won!")
            stats(team2, team2f, rond, 2, 2, team2fh, team1f)
            team1 = set()
    return team1, team2