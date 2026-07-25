from simwars.combat import battlesim
from simwars.model.real_creatures import cre_dict, tier2, inherit, tier1, final_creatures_list
from simwars.model.monster import Monster
from simwars.ui.team_ui import team_ui
from simwars.combat.battle_stats import stats
from simwars.model.team_functions import flanking, testudo, wedge, square, regular
from simwars.ui.formation_ui import set_formations_ui

formation_dict = {
    "flanking": flanking,
    "testudo": testudo,
    "wedge": wedge,
    "square": square
}

def teamadd(team: set[Monster], cre_num: dict[str:int], full_dict=cre_dict) -> set[Monster]:
    for x in cre_num:
        for _y in range(cre_num[x]):
            team.add(Monster.from_dict(inherit(x, full_dict), x))
    if len([1 for z in team if z.name == "Mumakil"]) >= 2:
        team.add(Monster.from_dict(inherit("Mumakil_baby", full_dict), "Mumakil_baby"))
    return team

def plural(name:str):
    if "man" in name:
        name = name.replace("man", "men")
    else:
        name = name + "s"
    return name

def update_team(team:set[Monster]):
    for x in team:
        x.reset_battle_stat_changes(0)

def crereturn(cre: str) -> Monster:
    if cre in cre_dict:
        return Monster.from_dict(inherit(cre, cre_dict), cre)
    else:
        return Monster.from_dict(inherit("HighElf", cre_dict), "HighElf")


def test_team(team: set[Monster]) -> int:
    tval = 0
    for x in team:
        tval += x.value
    return tval

def test_dict_team(team: dict) -> int:
    tval = 0
    for x in team:
        tval += cre_dict.get(x)["value"]*team[x]
    return tval


def crename(cre: str) -> str:
    name = [cre_dict[x]["name"] for x in cre_dict if x == cre]
    return name[0]


def battlesetup(
    team1: set[Monster],
    team1v: int,
    team2: set[Monster],
    team2v: int,
    allowed:list= None,
    forbidden:list = None,
    plot: bool = True,
    stat: bool = True,
    sleep: int = 1,
    xp: int = 0,
    immediate_show: bool = False,
    narration: bool = False,
    nation: str = "None",
    want_gold: bool = False,
    extended_stats: bool = False,
    team1_formation_bonus=1,
    team2_formation_bonus=1,
    chokepoint=False,
    set_formations=False,
    army_bonuses=False,
    total_team_army_bonus=False,
    team1_army_bonus=False,
    team2_army_bonus=False,
    team1_ambushed=0,
    team2_ambushed=0,
    team1_fortress=False,
    team2_fortress=False,
    random_stuff=False,
    team1_name=None,
    campaign_team=None,
    pause=False,
    titles=False
) -> tuple[set[Monster], set[Monster]]:
    cant_buy = []
    if campaign_team:
        team1_name = campaign_team.name
        random_stuff = True
        total_team_army_bonus = True
        team1_formation_bonus = campaign_team.formation
        want_gold = True
        extended_stats = True
        nation = campaign_team.nation
        narration = True
        xp = 1 if xp == 0 else xp
        allowed = campaign_team.allowed_units
        titles = True
    if allowed:
        cant_buy = [x for x in final_creatures_list if x not in allowed and cre_dict[x]["aainherits"] not in allowed]
    if forbidden:
        for x in forbidden:
            if x in tier2:
                cant_buy.extend(z for z in final_creatures_list if cre_dict[z]["aainherits"] == x)
            else:
                cant_buy.append(x)

    if team1v != 0:
        new_units, team1v = team_ui(team1v, tier2, current_team=team1, nation=nation, only_purchased=True, new_try=False, forbidden_units=cant_buy)
        team1 |= new_units
    if team1_fortress:
        team1, chokepoint = team1_fortress(team1)
    if army_bonuses or team1_army_bonus:
        set_formations_ui(team1)
    if (
        len([1 for z in team1 if z.name == "Mumakil"]) >= 2
        and len([1 for z in team1 if "Oliphaunt" in z.name]) == 0
    ):
        team1.add(Monster.from_dict(inherit("Mumakil_baby", cre_dict), "Mumakil_baby"))
    if set_formations:
        team1_formation_bonus = formation_dict.get(input("What kind of army arrangement do you want to have: flanking, testudo, wedge, or square? "), regular)(team1)

    if team2v != 0:
        new_units, team2v = team_ui(team2v, tier2, current_team=team2, nation=nation, only_purchased=True, new_try=False, forbidden_units=cant_buy)
        team2 |= new_units

    if team2_fortress:
        team2, chokepoint = team2_fortress(team2)

    if army_bonuses or team2_army_bonus:
        set_formations_ui(team2)

    if set_formations:
        team2_formation_bonus = formation_dict.get(input("What kind of army arrangement do you want to have: flanking, testudo, wedge, or square? "), regular)(team2)


    if total_team_army_bonus:
        set_formations_ui(team1)

    if pause:
        input("")

    team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(
        team1, team2, stats=plot, xp=xp, sleep=sleep, narration=narration, Chokepoint=chokepoint, formation_1_bonus=team1_formation_bonus, formation_2_bonus=team2_formation_bonus,
        team_1_ambushed=team1_ambushed, team_2_ambushed=team2_ambushed, random_stuff=random_stuff, unit_titles=titles)
    if stat:
        if not immediate_show:
            input("Stats:")
        if team1:
            print(f"{"team 1" if not team1_name else team1_name} won!")
            stats(team1, team1f, rond, 2, 2, team1fh, team2f) if not extended_stats else stats(team1, team1f, rond, 2, 2, team1fh, team2f, True)
            team2 = set()
        if team2:
            print("team 2 won!")
            stats(team2, team2f, rond, 2, 2, team2fh, team1f) if not extended_stats else stats(team2, team2f, rond, 2, 2, team2fh, team1f, True)
            team1 = set()

        update_team(team1)
        update_team(team2)

    if want_gold:
        return team1, team2, team1v, team2v
    return team1, team2
