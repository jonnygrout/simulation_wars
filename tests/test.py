# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import battlesim
import jsonclasses as jc
import crea_asbly as ca

def test(cr, cr2=None):
    team1a = 0
    team2a = 0
    number = 50
    value_max = 25000
    t1s = cr
    team1t1 = t1s
    team1t2 = t1s
    if cr2:
        team1t2 = cr2
    t2s = "MordorOrcSword"
    team2t1 = t2s
    team2t2 = t2s
    team2t3 = t2s
    team2t4 = t2s
    teamh = []
    plt.xlabel("Round")
    plt.ylabel("win")
    plt.title("Wins")
    for x in range(number):
        team1 = set()
        team1v = 0
        team2 = set()
        team2v = 0
        while True:
            ca.teamadd(team1, {team1t1:1})
            team1v += jc.cre_dict[team1t1]["value"]
            if team1v >= value_max:
                break
            ca.teamadd(team1, {team1t2:1})
            team1v += jc.cre_dict[team1t2]["value"]
            if team1v >= value_max:
                break
        while True:
            ca.teamadd(team2, {team2t1:1})
            team2v += jc.cre_dict[team2t1]["value"]
            if team2v >= value_max:
                break
            ca.teamadd(team2, {team2t2:1})
            team2v += jc.cre_dict[team2t2]["value"]
            if team2v >= value_max:
                break
            ca.teamadd(team2, {team2t3:1})
            team2v += jc.cre_dict[team2t3]["value"]
            if team2v >= value_max:
                break
            ca.teamadd(team2, {team2t4:1})
            team2v += jc.cre_dict[team2t4]["value"]
            if team2v >= value_max:
                break
        team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2, stats=False)
        team1a += sum(x.health for x in team1)
        team2a += sum(x.health for x in team2)
        teamh.append(round(len(team1)-len(team2)/2, -1))
        # num.append(x)
        # plt.clear_data()
        # plt.plot(num, teamh)
        # lim = max(max(teamh), 40)
        # plt.ylim(-1*lim, lim)
        # for x in range(9):
        #     plt.horizontal_line(((x+1)*10)-50)
        # plt.clear_terminal()
        # plt.show()
        # time.sleep(0.2)
    if team1:
        return (((team1a-team2a)/(number))/team1fh)*100
    else:
        return (((team1a-team2a)/(number))/team2fh)*100
    
#