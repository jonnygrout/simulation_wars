# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import tests.tester as tester
import jsonclasses as js
import tests.test as test

cre = js.cre_dict
pdict = []
pdict2 = {}
for x in [w for w in cre if js.inherit(w, cre)["final"] is True and js.inherit(w, cre)["name"] != "Monster" and js.inherit(w, cre)["aainherits"] == 'HighElf']:
    addt = []
    cvt = []
    itera = []
    ro = 0
    while True:
        cvt.append(cre[x]["value"])
        itera.append(ro)
        add = test.test(x)
        if add > 0:
            add = 10
        if add < 0:
            add = -10
        if add == 0:
            break
        cre[x]["value"] += add
        addt.append(add)
        if len(addt) >= 3:
            if addt[-1] > 0 and addt[-2] < 0:
                if abs(addt[-1]) > abs(addt[-2]):
                    cre[x]["value"] -= 10
                    break
                else:
                    cre[x]["value"] += 10
                    break
            if addt[-2] > 0 and addt[-1] < 0:
                if abs(addt[-1]) > abs(addt[-2]):
                    cre[x]["value"] -= 10
                    break
                else:
                    cre[x]["value"] += 10
                    break
        ro += 1
    pdict.append(cre[x])
    pdict2[cre[x]["name"]] = cre[x]["value"]
for x in pdict:
    print(x)
print("")
print(pdict2)
tester.test(pdict2)