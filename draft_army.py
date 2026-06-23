from simwars.campaign.player_team import PlayerTeam
from simwars.ui.team_ui import team_ui
from simwars.model.real_creatures import tier2
from simwars.model.crea_asbly import battlesetup, teamadd

team = PlayerTeam("campaign", set_army=False, give_ring=False, set_hero=False, set_nation=False)
team.units, _trash = team_ui(5000, tier2, set())
total_cash = 5000
for x in range(2):
    print("")
    team.units, _trash = team_ui((x+1)*10000, tier2, team.units)
    total_cash += (x+1)*10000

orcs = total_cash//100
battlesetup(team.units, 1, teamadd(set(), {"MordorOrcSword": orcs}), 1, narration=True, extended_stats=True, total_team_army_bonus=True)