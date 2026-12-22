from simwars.combat import battlesim
from simwars.model.real_creatures import cre_dict, tier2, inherit, final_creatures_list
from simwars.model.monster import Monster
from simwars.ui.team_ui import team_ui
from simwars.combat.battle_stats import stats
from simwars.model.team_functions import flanking, testudo, wedge, square, regular
from simwars.ui.formation_ui import set_formations_ui
from math import floor

formation_dict = {
    "flanking": flanking,
    "testudo": testudo,
    "wedge": wedge,
    "square": square
}

def make_number(thing: str, default:int|float=0, mini=0, maxi=None):
    try:
        turn = int(thing)
    except Exception:
        turn = default
    turn = max(turn, mini)
    if maxi:
        turn = min(turn, maxi)
    return round(turn)

def build_perc_team(total_value, perc_dict, default_add, team_set=False):
    team_dict = {cre: 0 for cre in perc_dict}
    remaining_value = total_value
    sor_perc_dict = {i: perc_dict[i] for i in sorted(perc_dict, key=lambda x: perc_dict[x])}

    for creature, percent in sor_perc_dict.items():
        spend = floor(total_value * percent)
        number = floor(spend / cre_dict[creature]["value"])
        if number > 0:
            team_dict[creature] += number
            remaining_value -= number * cre_dict[creature]["value"]

    for creature, percent in sor_perc_dict.items():
        spend = min(floor(total_value * percent * 2), remaining_value)
        number = floor(spend / cre_dict[creature]["value"])
        if number > 0:
            team_dict[creature] += number
            remaining_value -= number * cre_dict[creature]["value"]

    # Spend whatever remains on the default unit
    if remaining_value >= cre_dict[default_add]["value"]:
        number = round(remaining_value / cre_dict[default_add]["value"])

        if default_add in team_dict:
            team_dict[default_add] += number
        else:
            team_dict[default_add] = number

    if team_set:
        return teamadd(set(), team_dict)

    return team_dict

def teamadd(team: set[Monster], cre_num: dict[str:int], full_dict=None, pc=1) -> set[Monster]:
    '''pc = 0 means all monster are the same, pc = 1 means stat randomization, pc=2 means chance of titles'''
    if full_dict is None:
        full_dict = cre_dict
    for x in cre_num:
        for _y in range(cre_num[x]):
            data = inherit(x, full_dict)

            team.add(Monster.from_dict(data, x, player_controlled=pc))
    return team

def build_team(total_value, composition, default_add=None, team_set=False):
    """
    Build an army worth approximately total_value.

    composition:
        {
            "CreatureName": percentage,
            ...
        }

    default_add:
        Creature used to spend any remaining value.

    team_set:
        If True, return a set of creature objects instead of a dictionary.
    """

    team_dict = {}

    for creature, percent in composition.items():
        spend = floor(total_value * percent)
        number = round(spend / cre_dict[creature]["value"])

        if number > 0:
            team_dict[creature] = number

        total_value -= number * cre_dict[creature]["value"]

    # Spend whatever remains on the default unit.
    if default_add and total_value >= cre_dict[default_add]["value"]:
        number = round(total_value / cre_dict[default_add]["value"])
        team_dict[default_add] = team_dict.get(default_add, 0) + number

    if team_set:
        return teamadd(set(), team_dict)

    return team_dict

def update_team(team:set[Monster]):
    for x in team:
        x.reset_battle_stat_changes(0)

def crereturn(cre: str, pc=1) -> Monster:
    if cre in cre_dict:
        return Monster.from_dict(inherit(cre, cre_dict), cre, player_controlled=pc)
    else:
        return Monster.from_dict(inherit("HighElf", cre_dict), "HighElf", player_controlled=pc)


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
    allowed:list | None= None,
    forbidden:list | None = None,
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
    team2_name=None,
    campaign_team=None,
    pause=False,
    titles=False,
    audio_level=0
) -> tuple[set[Monster], set[Monster]]:
    def battle(battle_function, sleep):
            team1, team2, team1f, rond, team1fh, team2fh, team2f = battle_function(sleep)
            if stat:
                    if not immediate_show:
                        input("Stats:")
                    if team1:
                        print(f"{team1_name if team1_name else 'team 1'} won!")
                        stats(team1, team1f, rond, 2, 2, team1fh, team2f) if not extended_stats else stats(team1, team1f, rond, 2, 2, team1fh, team2f, True)
                        team2 = set()
                    if team2:
                        print(f"{team2_name if team2_name else 'team 2'} won!")
                        stats(team2, team2f, rond, 2, 2, team2fh, team1f) if not extended_stats else stats(team2, team2f, rond, 2, 2, team2fh, team1f, True)
                        team1 = set()

                    update_team(team1)
                    update_team(team2)
            return team1, team2
    cant_buy = []
    pc = 1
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
        pc = 2
        audio_level = campaign_team.audio_level
        sleep=campaign_team.time
    if allowed:
        cant_buy = [x for x in final_creatures_list if x not in allowed and cre_dict[x]["aainherits"] not in allowed]
    if forbidden:
        for x in forbidden:
            if x in tier2:
                cant_buy.extend(z for z in final_creatures_list if cre_dict[z]["aainherits"] == x)
            else:
                cant_buy.append(x)

    if team1v != 0:
        new_units, team1v = team_ui(team1v, tier2, current_team=team1, nation=nation, only_purchased=True, new_try=False, forbidden_units=cant_buy, give_titles=(pc == 2), audio_level=audio_level)
        team1 |= new_units
    if team1_fortress:
        team1, chokepoint = team1_fortress(team1)
    if army_bonuses or team1_army_bonus:
        set_formations_ui(team1)
    if set_formations:
        team1_formation_bonus = formation_dict.get(input("What kind of army arrangement do you want to have: flanking, testudo, wedge, or square? "), regular)(team1)

    if team2v != 0:
        new_units, team2v = team_ui(team2v, tier2, current_team=team2, nation=nation, only_purchased=True, new_try=False, forbidden_units=cant_buy, audio_level=audio_level)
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
        try:
            input("press enter to start battle")
        except KeyboardInterrupt:
            exit()

    if any("Fingolfin" in x.id for x in team1|team2) and narration:
        fingolfins1 = [x for x in team1 if x.id == "Fingolfin"]
        fingolfins2 = [x for x in team2 if x.id == "Fingolfin"]
        pack = [(fingolfins1, team1, team2), (fingolfins2, team2, team1)]
        for fin_group, fri_team, emy_team in pack:
            for fingolfin in fin_group:
                if len(emy_team) == 1:
                    break
                if fingolfin.health <= 0:
                    continue
                enemy = sorted(emy_team, key=lambda x: x.level_value, reverse=True)[0]
                input(f"High King Fingolfin of the Noldor challenges {enemy.display_name} to a duel of single combat.")
                _fingolfin_team, enemy_team = battle(lambda x: battlesim.simulate_battle({fingolfin}, {enemy}, stats=plot, xp=xp, sleep=x, narration=narration,
                                                           random_stuff=random_stuff, unit_titles=titles), sleep)
                if not enemy_team:
                    emy_team.remove(enemy)
                    input(f"High King Fingolfin of the Noldor has beated {enemy.display_name} in single combat.")
                else:
                    fri_team.remove(fingolfin)
                    input(f"{enemy.display_name} has beated Fingolfin in single combat! Wow.")






    team1, team2 = battle(lambda x: battlesim.simulate_battle(
        team1, team2, stats=plot, xp=xp, sleep=x, narration=narration, Chokepoint=chokepoint, formation_1_bonus=team1_formation_bonus, formation_2_bonus=team2_formation_bonus,
        team_1_ambushed=team1_ambushed, team_2_ambushed=team2_ambushed, random_stuff=random_stuff, unit_titles=titles), sleep)

    if want_gold:
        return team1, team2, team1v, team2v
    return team1, team2
