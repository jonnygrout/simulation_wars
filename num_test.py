# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import crea_asbly as ca
import battlesim as bs
import random

def test(cre, cre2=None, plot=True):
    good = [cre]
    if cre2:
        good.append(cre2)
    bad1 = "MordorOrcSword"
    bad = [bad1]
    t1n = []
    ylist = []
    num = 500
    for y in range(20):
        gteam = set()
        bteam = set()
        ca.teamadd(gteam, {good[0]:num})
        ca.teamadd(bteam, {bad[0]:500})
        t1n.append(len(gteam))
        ylist.append(y)
        if not ([x.health for x in gteam if x.health > 0] and [x.health for x in bteam if x.health > 0]):
            print("uh oh")
        t1, t2, we, we, we, we, we = bs.simulate_battle(gteam, bteam, stats=False)
        num += round((len(t2)-len(t1))/2)
        if plot:
            plt.clear_data()
            plt.title("test team members")
            plt.plot(ylist, t1n)
            plt.clear_terminal()
            plt.show()

test("MordorOrcCaptain")