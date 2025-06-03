import simsim
import Lotrcreatures
import LotrFinalCreatures
import statistics

def valuetester(creature):
    average_value = []
    for t in range(8):
        value = []
        for y in range(8):
            health = []
            for w in range(8):
                Orcs = set()
                Other = set()
                for x in range(50):
                    Orcs.add(LotrFinalCreatures.MordorOrcSword())
                    Other.add(creature())
                Orcs, Others, Orcsf, rond, Orcsfh, Otherfh, Otherf = simsim.simulate_battle(Orcs, Other)
                if not Orcs:
                    ahs = sum(y.health for y in Other)
                    ahp = round(1/(1-(ahs/Otherfh)), 2)
                    health.append(ahp)
                if not Other:
                    ahs = sum(w.health for w in Orcs)
                    ahp = round(1/(1-(ahs/Orcsfh)), 2)
                    health.append(-1*ahp)

            value.append(round(statistics.fmean(health)*100))

        average_value.append(round(statistics.fmean(value), -1))
    aavalue = round(statistics.fmean(average_value), -1)
    print(f"{creature.name} : {aavalue-10}")

for b in range(len(LotrFinalCreatures.all_creatures)):
    valuetester(LotrFinalCreatures.all_creatures[b])
