from simwars.campaign.player_team import PlayerTeam
from simwars.ui.team_ui import team_ui
from simwars.model.real_creatures import tier2, cre_dict
from simwars.model.crea_asbly import battlesetup, teamadd, build_perc_team
from math import floor


if __name__ == "__main__":
    team = PlayerTeam("campaign", set_army=False, give_ring=False, set_hero=False, set_nation=False)
    team.units, _trash = team_ui(5000, tier2, set(), new_try=True)
    total_cash = 5000
    cash_amount = 15000
    for x in range(4):
        print("")
        team.units, _trash = team_ui((x+1)*cash_amount, tier2, team.units, new_try=True)
        total_cash += (x+1)*cash_amount

    enemy_value = total_cash * (1+(team.difficulty/6))
    battlesetup(team.units, 1, build_perc_team(total_cash, {"MordorOrcSword":0.25,
                          "MordorOrcSpear":0.1,
                          "MountainTroll":0.15,
                          "GoblinFanatic":0.05,
                          "Grond":0.05,
                          "MordorOrcBow":0.15,
                          "MordorOrcWarg":0.1,
                          "MordorOrcCaptain":0.075,
                          "MorannonOrc":0.075}, "MordorOrcSword", True), 0, narration=True, extended_stats=True, total_team_army_bonus=True)
