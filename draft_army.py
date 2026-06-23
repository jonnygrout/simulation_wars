from simwars.campaign.player_team import PlayerTeam
from simwars.ui.team_ui import team_ui
from simwars.model.real_creatures import tier2
from simwars.model.crea_asbly import battlesetup, teamadd

team = PlayerTeam("campaign", set_army=False, give_ring=False, set_hero=False, set_nation=False)
team.units, _trash = team_ui(500, tier2, set())
recruitment_number = 5
for x in range(recruitment_number):
    team.units, _trash = team_ui(x*1000, tier2, team.units)

orcs = 500 + recruitment_number*1000
battlesetup(team.units, 0, teamadd(set(), {"MordorOrcSword": orcs}))