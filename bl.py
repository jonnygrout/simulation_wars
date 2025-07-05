import crea_asbly
import Creatures.LotrFinalCreatures as Lotr
import Creatures.Lotrparentcreatures as Lp

# crea_asbly.battlesetup(set(), 100000, set(), 100000)


def teamadd(team:set, num, cre):
    for x in range(num):
        team.add(cre())
    return team

t1 = teamadd(set(), 500, Lotr.MordorOrcSword)
t2 = teamadd(set(), 500, Lotr.MordorOrcSword)


crea_asbly.battlesetup(t1, 100000, t2, 100000)