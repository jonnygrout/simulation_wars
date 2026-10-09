from simwars.campaign.player_team import PlayerTeam
from simwars.ui.team_ui import team_ui
from simwars.model.real_creatures import tier2, cre_dict
from simwars.model.crea_asbly import battlesetup, teamadd


while True:
    try:
        tot_money = int(input("How much money is allowed for each team? "))
    except Exception:
        print("Enter a counting number.")
        tot_money = False
    if tot_money:
        break

battlesetup(set(), tot_money, set(), tot_money, narration=True, extended_stats=True, titles=True, audio_level=1)