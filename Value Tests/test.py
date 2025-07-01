import Creatures.LotrFinalCreatures as L
import battlesim
def test(cr):
    team1a = 0
    team2a = 0
    number = 100
    value_max = 50000
    t1s = cr
    team1t1 = t1s
    team1t2 = t1s
    t2s = L.MordorOrcSword
    team2t1 = t2s
    team2t2 = t2s
    for x in range(number):
        team1 = set()
        team1v = 0
        team2 = set()
        team2v = 0
        while True:
            team1.add(team1t1())
            team1v += team1t1.value
            if team1v >= value_max:
                break
            team1.add(team1t2())
            team1v += team1t2.value
            if team1v >= value_max:
                break
        while True:
            team2.add(team2t1())
            team2v += team2t1.value
            if team2v >= value_max:
                break
            team2.add(team2t2())
            team2v += team2t2.value
            if team2v >= value_max:
                break
        if number%2 == 0:
            team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2)
        else:
            team2, team1, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team2, team1)
        team1a += len(team1)
        team2a += len(team2)
    return round((team1a-team2a)/500, -1)
print(test(L.BlackNumenoreanCaptain))