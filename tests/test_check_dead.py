from simwars.combat.battlesim import check_dead, TeamState

def test_check_dead():
    team = TeamState({"Tom", "Fred"}, {"Tom"}, {"Tom"}, 0)
    check_dead(team)
    assert "Tom" not in team.units and "Tom" not in team.frontline
