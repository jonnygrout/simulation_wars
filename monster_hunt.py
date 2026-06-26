from simwars.campaign.player_team import PlayerTeam
from simwars.model.crea_asbly import battlesetup, teamadd
from simwars.ui.team_ui import team_ui
from simwars.ui.formation_ui import set_formations_ui
from math import floor
from simwars.model.real_creatures import cre_dict

def build_evil_team(total_value):
    team_dict = {}
    default_add = "MordorOrcSword"
    evil_perc_dict = {"MordorOrcSword":0.25,
                      "MordorOrcSpear":0.1,
                      "MountainTroll":0.15,
                      "GoblinFanatic":0.05,
                      "Grond":0.05,
                      "MordorOrcBow":0.15,
                      "MordorOrcWarg":0.1,
                      "MordorOrcCaptain":0.075,
                      "MorannonOrc":0.075}
    for creature, percent in evil_perc_dict.items():
        spend = floor(total_value*percent)
        number = spend//cre_dict[creature]["value"]
        team_dict[creature] = number
        total_value -= number*cre_dict[creature]["value"]

    if total_value >= cre_dict[default_add]["value"]:
        number = total_value//cre_dict[default_add]["value"]
        if default_add in team_dict:
            team_dict[default_add] += number
        else:
            team_dict[default_add] = number

    return team_dict

# Monsters: Dragon, Fell Beast, Balrog, Nazgul, ...
monster = "DragonOfTheNorth"
team = PlayerTeam("campaign", False, give_ring=False)
for x in range(15):
    team = team_ui(1500*(x/2), current_team=team.units, nation=team.nation)
    battlesetup(team, 0, teamadd(set(), build_evil_team(1000*(x/2))), 0, xp=1, narration=True, extended_stats=True, team1_formation_bonus=team.formation)

battlesetup(team, 0, teamadd(set(), {"DragonOfTheNorth":1}), 0, narration=True, extended_stats=True, team1_formation_bonus=team.formation, total_team_army_bonus=True)