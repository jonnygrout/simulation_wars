# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

#max 2000000
import plotext as plt
import crea_asbly as ca
import jsonclasses as js
import battlesim as bs
import statistics

def tester(gcr1, bcr1, gcr2=None, bcr2=None, bcr3=None, bcr4=None):
    def add_nnone(team:list, guy):
        if guy:
            team.append(guy)
    good = [gcr1]
    add_nnone(good, gcr2)
    bad = [bcr1]
    add_nnone(bad, bcr2)
    add_nnone(bad, bcr3)
    add_nnone(bad, bcr4)
    fred = [25000, 50000]
    # fred.append(100000)
    # fred.append(500000)
    # fred.append(800000)
    # fred.append(1000000)
    t1h = []
    t2h = []
    for x in fred:
        t1m = x
        t2m = x
        team1 = set()
        team2 = set()
        for w in range(round(5*round(x/100, -1))):
            fredy = 0
            if t1m >= ca.crereturn(good[w%len(good)]).value:
                team1 = ca.teamadd(team1, {good[w%len(good)]:1})
                t1m -= ca.crereturn(good[w%len(good)]).value
                fredy += 1
            if t2m >= ca.crereturn(bad[w%len(bad)]).value:
                team2 = ca.teamadd(team2, {bad[w%len(bad)]:1})
                t2m -= ca.crereturn(bad[w%len(bad)]).value
                fredy += 1
            if fredy == 0:
                break
        for y in range(5):
            t1, t2, team1_full, rond, team1_fullhealth, team2_fullhealth, team2_full = bs.simulate_battle(team1.copy(), team2.copy(), stats=False)
            t1h.append((sum(max(w.health, 0) for w in t1)/team1_fullhealth)*100)
            t2h.append((sum(max(w.health, 0) for w in t2)/team2_fullhealth)*100)
    return statistics.fmean(t1h), statistics.fmean(t2h)

t1, t2 = tester("HighElfSwords", "MordorOrcSword")
print(f"team 1: {t1}")
print(f"team 2: {t2}")