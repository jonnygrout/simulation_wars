from simwars.combat import battlesim
from simwars.model.real_creatures import cre_dict, tier2, inherit
from simwars.model.monster import Monster
from simwars.ui.team_ui import team_ui
from simwars.combat.battlestats import stats
from simwars.model.team_functions import flanking, testudo, wedge, square, regular
from simwars.model.army_bonuses import apply_army_bonuses
from simwars.paths import DATA_DIR
import json

formation_dict = {
    "flanking": flanking,
    "testudo": testudo,
    "wedge": wedge,
    "square": square
}

def teamadd(team: set[Monster], cre_num: dict[str:int], full_dict=cre_dict) -> set[Monster]:
    for x in cre_num:
        for _y in range(cre_num[x]):
            team.add(Monster.from_dict(inherit(x, full_dict)))
    if len([1 for z in team if z.name == "Mumakil"]) >= 2:
        team.add(Monster.from_dict(inherit("Mumakil_baby", full_dict)))
    return team

def update_team(team:set[Monster]):
    for x in team:
        x.total_kills = x.kills
        x.battle_damage = 0
        x.reset_battle_stat_changes()

def crereturn(cre: str) -> Monster:
    if cre in cre_dict:
        return Monster.from_dict(inherit(cre, cre_dict))
    else:
        return Monster.from_dict(inherit("HighElf", cre_dict))


def test_team(team: set[Monster]) -> Monster:
    tval = 0
    for x in team:
        tval += x.value
    return tval


def crename(cre: str) -> str:
    name = [cre_dict[x]["name"] for x in cre_dict if x == cre]
    return name[0]


def battlesetup(
    team1: set[Monster],
    team1v: int,
    team2: set[Monster],
    team2v: int,
    allowed= None,
    forbidden = None,
    plot: bool = True,
    stat: bool = True,
    sleep: bool = True,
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
    total_team_army_bonus=False
) -> tuple[set[Monster], set[Monster]]:
    global tier2
    available_tiers = list(tier2)
    if allowed:
        available_tiers = list(allowed)
    if forbidden:
        available_tiers = [x for x in available_tiers if x not in forbidden]

    if team1v != 0:
        new_units, team1v = team_ui(team1v, available_tiers, current_team=team1, nation=nation, only_purchased=True, new_try=False)
        if army_bonuses:
            apply_army_bonuses(new_units)
        team1 |= new_units
        if (
            len([1 for z in team1 if z.name == "Mumakil"]) >= 2
            and len([1 for z in team1 if "Oliphaunt" in z.name]) == 0
        ):
            team1.add(Monster.from_dict(inherit("Mumakil_baby", cre_dict)))
        if set_formations:
            team1_formation_bonus = formation_dict.get(input("What kind of formation do you want to have: flanking, testudo, wedge, or square? "), regular)(team1)

    if team2v != 0:
        new_units, team2v = team_ui(team2v, tier2, current_team=team2, nation=nation, only_purchased=True, new_try=False)
        if army_bonuses:
            apply_army_bonuses(new_units)
        team2 |= new_units
        if set_formations:
            team2_formation_bonus = formation_dict.get(input("What kind of formation do you want to have: flanking, testudo, wedge, or square? "), regular)(team2)

    if total_team_army_bonus:
        for x in team1:
            x.in_block = False
            x.delete_bonus_change("block")
        apply_army_bonuses(team1, checking_all=True)

    team_ui(1, tier2, current_team=team1, nation=nation, only_purchased=True, new_try=False)
    team_dict = [x.to_dict() for x in team1]
    with open(DATA_DIR / "saved_team.json", "w") as f:
        json.dump(team_dict, f, indent=4)
    team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(
        team1, team2, stats=plot, xp=xp, sleep=sleep, narration=narration, Chokepoint=chokepoint, formation_1_bonus=team1_formation_bonus, formation_2_bonus=team2_formation_bonus)
    if stat:
        if not immediate_show:
            input("Stats:")
        if team1:
            print("team 1 won!")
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
