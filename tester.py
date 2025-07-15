import crea_asbly
import jsonclasses
import battlesim
import statistics

def teamake(cre, maxval):
    team = set()
    while True:
        team = crea_asbly.teamadd(team, {cre:1})
        maxval -= jsonclasses.cre_dict[cre]["value"]
        if maxval <= jsonclasses.cre_dict[cre]["value"]:
            break
    return team

def test(dict):
    for x in dict:
        tot = []
        why = [y for y in jsonclasses.cre_dict if jsonclasses.cre_dict[y]["name"] == x]
        t1 = teamake(why[0], max(20*dict[x], 10000))
        t2 = teamake("MordorOrcSword", max(20*dict[x], 10000))
        for y in range(5):
            team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(t1.copy(), t2.copy(), stats=False)
            if team1:
                tot.append(100*sum(max(w.health, 0) for w in team1)/team1fh)
            if team2:
                tot.append(-100*(sum(max(w.health, 0) for w in team2)/team2fh))
        print(f"{x}: {statistics.fmean(tot)}")