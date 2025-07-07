import random
import crea_asbly
import Creatures.LotrFinalCreatures as Lotr
import Creatures.Lotrparentcreatures as Lp
import TestValue as tv

def teamadd(team:set, num, cre):
    for x in range(num):
        team.add(cre())
    return team

def erebor_stage1(t1):
    t2 = teamadd(teamadd(set(), 3, Lotr.MountainDwarfAxe), 5, Lotr.MountainDwarfShield)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.MountainDwarf, Lp.VolcanoDwarf])
def erebor_stage2(t1):
    t2 = teamadd(teamadd(teamadd(set(), 15, Lotr.MountainDwarfAxe), 5, Lotr.MountainDwarfCrossbow), 20, Lotr.VolcanoDwarfBroadsword)
    return crea_asbly.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=[Lp.MountainDwarf, Lp.VolcanoDwarf])
def erebor_stage3(t1):
    t2 = teamadd(teamadd(teamadd(set(), 5, Lotr.MountainDwarfChariot), 40, Lotr.MountainDwarfAxe), 10, Lotr.MountainDwarfCrossbow)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.MountainDwarf, Lp.VolcanoDwarf])
def erebor_stage4(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(teamadd(set(), 15, Lotr.MountainDwarfChariot), 100, Lotr.MountainDwarfAxe), 4, Lotr.MountainDwarfCaptain), 10, Lotr.MountainDwarfCrossbow), 3, Lotr.VolcanoDwarfCaptain)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.MountainDwarf, Lp.VolcanoDwarf])

def numenor_stage1(t1):
    t2 = teamadd(teamadd(teamadd(set(), 4, Lotr.NumenoreanBow), 7, Lotr.NumenoreanSpear), 10, Lotr.NumenoreanSword)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.Numenorean])
def numenor_stage2(t1):
    t2 = teamadd(teamadd(teamadd(set(), 15, Lotr.NumenoreanBow), 15, Lotr.NumenoreanCavalry), 30, Lotr.NumenoreanSword)
    return crea_asbly.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=[Lp.Numenorean])
def numenor_stage3(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 2, Lotr.NumenoreanCaptain), 20, Lotr.NumenoreanBow), 20, Lotr.NumenoreanCavalry), 100, Lotr.NumenoreanSpear)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.Numenorean])
def numenor_stage4(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 5, Lotr.NumenoreanCaptain), 30, Lotr.NumenoreanBow), 35, Lotr.NumenoreanCavalry), 300, Lotr.NumenoreanSpear)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.Numenorean])

def gondor_stage1(t1):
    t2 = teamadd(teamadd(teamadd(set(), 4, Lotr.GondorianBow), 7, Lotr.GondorianSpear), 10, Lotr.GondorianSword)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.Gondorian])
def gondor_stage2(t1):
    t2 = teamadd(teamadd(set(), 20, Lotr.GondorianBow), 50, Lotr.GondorianSpear)
    return crea_asbly.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=[Lp.Gondorian])
def gondor_stage3(t1):
    t2 = teamadd(teamadd(teamadd(set(), 20, Lotr.GondorianBow), 2, Lotr.GondorianCaptain), 120, Lotr.GondorianSword)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.Gondorian])
def gondor_stage4(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 5, Lotr.GondorianCaptain), 40, Lotr.GondorianBow), 50, Lotr.GondorianSpear), 200, Lotr.GondorianSword)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.Gondorian])

def rohan_stage1(t1):
    t2 = teamadd(set(), 15, Lotr.Rohirrim)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.Rohirim, Lp.Ent])
def rohan_stage2(t1):
    t2 = teamadd(teamadd(set(), 30, Lotr.Rohirrim), 1, Lotr.RohirrimCaptain)
    return crea_asbly.battlesetup(t1, 1.22*tv.test_team(t2), t2, 0, forbiden=[Lp.Rohirim, Lp.Ent])
def rohan_stage3(t1):
    t2 = teamadd(teamadd(teamadd(set(), 100, Lotr.Rohirrim), 3, Lotr.RohirrimCaptain), 1, Lotr.Ent)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.Rohirim, Lp.Ent])

def isengaurd_stage1(t1):
    t2 = teamadd(teamadd(set(), 5, Lotr.UrukHaiSpear), 8, Lotr.UrukHaiSword)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.UrukHai])
def isengaurd_stage2(t1):
    t2 = teamadd(teamadd(teamadd(set(), 20, Lotr.UrukHaiSpear), 5, Lotr.UrukHaiCrossbow), 2, Lotr.UrukHaiWarg)
    return crea_asbly.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=[Lp.UrukHai])
def isengaurd_stage3(t1):
    t2 = teamadd(teamadd(teamadd(set(), 80, Lotr.UrukHaiSword), 1, Lotr.UrukHaiCaptain), 20, Lotr.UrukHaiCrossbow)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.UrukHai])
def isengaurd_stage4(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 5, Lotr.UrukHaiCaptain), 20, Lotr.UrukHaiWarg), 50, Lotr.UrukHaiCrossbow), 200, Lotr.UrukHaiSpear)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.UrukHai])

def mordor_stage1(t1):
    t2 = teamadd(teamadd(set(), 15, Lotr.MordorOrcSword), 5, Lotr.MordorOrcSpear)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.MordorOrc, Lp.Troll, Lp.Ringwraith])
def mordor_stage2(t1):
    t2 = teamadd(teamadd(teamadd(set(), 1, Lotr.MordorOrcCaptain), 50, Lotr.MordorOrcSword), 5, Lotr.MordorOrcBow)
    return crea_asbly.battlesetup(t1, 1.44*tv.test_team(t2), t2, 0, forbiden=[Lp.MordorOrc, Lp.Troll, Lp.Ringwraith])
def mordor_stage3(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 3, Lotr.MordorOrcCaptain), 15, Lotr.MordorOrcBow), 150, Lotr.MordorOrcSword), 20, Lotr.MordorOrcWarg)
    return crea_asbly.battlesetup(t1, 1.22*tv.test_team(t2), t2, 0, forbiden=[Lp.MordorOrc, Lp.Troll, Lp.Ringwraith])
def mordor_stage4(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 5, Lotr.MordorOrcCaptain), 30, Lotr.MordorOrcBow), 300, Lotr.MordorOrcSword), 5, Lotr.MountainTroll)
    return crea_asbly.battlesetup(t1, 1.9*tv.test_team(t2), t2, 0, forbiden=[Lp.MordorOrc, Lp.Troll, Lp.Ringwraith])
def mordor_stage5(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(set(), 1, Lotr.RingWraithCaptain), 10, Lotr.MordorOrcCaptain), 50, Lotr.MordorOrcBow), 3, Lotr.NazgulMounted), 15, Lotr.MountainTroll), 800, Lotr.MordorOrcSword), 40, Lotr.MordorOrcWarg)
    return crea_asbly.battlesetup(t1, 1.8*tv.test_team(t2), t2, 0, forbiden=[Lp.MordorOrc, Lp.Troll, Lp.Ringwraith])

def rivendell_stage1(t1):
    t2 = teamadd(teamadd(set(), 7, Lotr.HighElfSpear), 5, Lotr.HighElfBow)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.HighElf])
def rivendell_stage2(t1):
    t2 = teamadd(teamadd(teamadd(set(), 20, Lotr.HighElfSwords), 13, Lotr.HighElfBow), 7, Lotr.HighElfCavalry)
    return crea_asbly.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=[Lp.HighElf])
def rivendell_stage3(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 20, Lotr.HighElfBow), 1, Lotr.HighElfCaptain), 50, Lotr.HighElfSwords), 10, Lotr.HighElfCavalry)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.HighElf])
def rivendell_stage4(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(teamadd(set(), 35, Lotr.HighElfBow), 4, Lotr.HighElfCaptain), 100, Lotr.HighElfSwords), 20, Lotr.HighElfCavalry), 25, Lotr.HighElfSpear)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.HighElf])

def mirkwood_stage1(t1):
    t2 = teamadd(teamadd(set(), 5, Lotr.WoodElfBow), 5, Lotr.WoodElfSwords)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.WoodElf])
def mirkwood_stage2(t1):
    t2 = teamadd(teamadd(set(), 15, Lotr.WoodElfSwords), 20, Lotr.WoodElfBow)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.WoodElf])
def mirkwood_stage3(t1):
    t2 = teamadd(teamadd(teamadd(set(), 45, Lotr.WoodElfBow), 2, Lotr.WoodElfCaptain), 50, Lotr.WoodElfSwords)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.WoodElf])

def harad_stage1(t1):
    t2 = teamadd(teamadd(set(), 5, Lotr.HaradrimSword), 5, Lotr.HaradrimSpear)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.Haradrim])
def harad_stage2(t1):
    t2 = teamadd(teamadd(teamadd(set(), 15, Lotr.HaradrimSpear), 5, Lotr.HaradrimSword), 5, Lotr.HaradrimBow)
    return crea_asbly.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=[Lp.Haradrim])
def harad_stage3(t1):
    t2 = teamadd(teamadd(teamadd(set(), 50, Lotr.HaradrimSpear), 15, Lotr.HaradrimBow), 1, Lotr.HaradrimCaptain)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.Haradrim])
def harad_stage4(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 150, Lotr.HaradrimSpear), 3, Lotr.HaradrimCaptain), 30, Lotr.HaradrimBow), 2, Lotr.HaradrimMumikil)
    return crea_asbly.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=[Lp.Haradrim])

def misty_mountains_stage1(t1):
    t2 = teamadd(set(), 10, Lotr.GoblinSword)
    return crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=[Lp.Goblin])
def misty_mountains_stage2(t1):
    t2 = teamadd(teamadd(set(), 25, Lotr.GoblinSword), 5, Lotr.GoblinBow)
    return crea_asbly.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=[Lp.Goblin])
def misty_mountains_stage3(t1):
    t2 = teamadd(teamadd(teamadd(teamadd(set(), 2, Lotr.CaveTroll), 2, Lotr.GoblinCaptain), 10, Lotr.GoblinBow), 100, Lotr.GoblinSword)
    return crea_asbly.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=[Lp.Goblin])


def Dagarlad(side, t1):
    input("You will be fighting at the battle of Dagarlad, where elendil and gilgalad defeted Salron forces and Isildur took the ring of power.")
    if side % 2 == 0:
        input("You will fight against the forces of Salron.")
        t2 = teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(set(), 50, Lotr.UrukHaiSpear), 1, Lotr.RingWraithCaptain), 10, Lotr.MordorOrcCaptain), 50, Lotr.MordorOrcBow), 5, Lotr.NazgulMounted), 20, Lotr.MountainTroll), 800, Lotr.MordorOrcSword), 40, Lotr.MordorOrcWarg)
        t1, t2 = crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=[Lp.Dunedain, Lp.Gondorian, Lp.HighElf, Lp.Numenorean, Lp.MountainDwarf, Lp.Ent, Lp.Rohirim, Lp.WoodElf, Lp.VolcanoDwarf])
        if t2:
            input("You have failed, and been defeted by Salron.")
        if t1:
            input("You have sucseded and though isildor took the ring, we know it plays out well in the end.")
    else:
        input("You will be fighting against the great allience of elves and men, along with gilgaled and elendil.")
        t2 = teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(set(), 20, Lotr.NumenoreanCavalry), 50, Lotr.HighElfBow), 3, Lotr.HighElfCaptain), 120, Lotr.HighElfSwords), 50, Lotr.WoodElfBow), 120, Lotr.NumenoreanSpear), 3, Lotr.NumenoreanCaptain), 350, Lotr.GondorianSpear), 5, Lotr.GondorianCaptain)
        t1, t2 = crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=[Lp.MordorOrc, Lp.UrukHai, Lp.Goblin, Lp.Troll, Lp.BlackNumenorean, Lp.Haradrim, Lp.Ringwraith])
        if t2:
            input("You have failed and the good guys won!")
        if t1:
            input("You have defeted the good guys and now may rule middle earth in bloody peace.")

def Helms_Deep(side, t1):
    input("You will fight in the battle of Helms Deep wicth determind the fate of the wizard soruman and the ridders of Rohan.")
    if side % 2 == 0:
        input("You will make an army for the Rohirrim, and because you might need it you will be able to call on elves to help you, like in the movie, you will also have mountain dwarves (for gimli), and numenorean (for Aragorn).")
        t2 = teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(set(), 350, Lotr.UrukHaiSpear), 10, Lotr.UrukHaiCaptain), 50, Lotr.UrukHaiCrossbow), 200, Lotr.UrukHaiSword), 20, Lotr.UrukHaiWarg), 10, Lotr.HillTroll)
        t1, t2 = crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=[Lp.Rohirim, Lp.Numenorean, Lp.MountainDwarf, Lp.HighElf, Lp.WoodElf, Lp.Ent])
        if t2:
            input("You have failed. the rohirrim were crushed, and then later on in the battle of the pelenor fields, gondor even with aragorn was defeted by the lack of rohan flank attacks.")
        if t1:
            input("You have succeded and betten soruman, and rohan will now be able to gather their forces and march to the aid of gondor.")
    else:
        input("You will fight against the rohirrim. You will have the Uruk Hai on your side, along with Trolls, Goblins, and Harad (for the dunlanders)")
        t2 = teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(set(), 3, Lotr.MountainDwarfCaptain), 3, Lotr.NumenoreanCaptain), 450, Lotr.Rohirrim), 6, Lotr.RohirrimCaptain), 8, Lotr.Ent), 120, Lotr.HighElfSwords), 20, Lotr.HighElfBow), 3, Lotr.WoodElfCaptain)
        t1, t2 = crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=[Lp.UrukHai, Lp.Troll, Lp.Goblin, Lp.Haradrim])
        if t2:
            input("You have failed, Rohan will be able to fight at the aid of gondor.")
        if t1:
            input("You have succeded, and have stoped rohan from progressing in the war of the ring.")

def Pelenor_Fields(side, t1):
    input("You will fight in the battle of Pelenor Fields wicth determind the fate of gondor and rohan.")
    if side % 2 == 0:
        input("You will make an army for gondor, with access to gondorians, dunidian, rohan, numenoreans, ents, and numenoreans (for Aragorn)")
        t2 = teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(set(), 5, Lotr.HaradrimCaptain), 1, Lotr.RingWraithCaptain), 9, Lotr.Nazgul), 600, Lotr.MordorOrcSword), 10, Lotr.MordorOrcCaptain), 40, Lotr.MordorOrcBow), 20, Lotr.MountainTroll), 5, Lotr.HaradrimMumikil), 400, Lotr.HaradrimSword)
        t1, t2 = crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=[Lp.Rohirim, Lp.Numenorean, Lp.Gondorian, Lp.Dunedain, Lp.Ent])
        if t2:
            input("You have failed. the gondor was defeted along with rohan. Salron has won and now rules middle earth.")
        if t1:
            input("You have succeded and Salron's forces have been defeted, like the book.")
    else:
        input("You will fight against the gondor, rohan, the dunidain, and the fellowship of the ring.")
        t2 = teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(teamadd(set(), 3, Lotr.WoodElfCaptain), 2, Lotr.DunedainCaptain), 40, Lotr.DunedainSword), 3, Lotr.MountainDwarfCaptain), 3, Lotr.NumenoreanCaptain), 350, Lotr.Rohirrim), 5, Lotr.RohirrimCaptain), 4, Lotr.GondorianCaptain), 50, Lotr.GondorianBow), 550, Lotr.GondorianSword)
        t1, t2 = crea_asbly.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=[Lp.UrukHai, Lp.Troll, Lp.Goblin, Lp.Haradrim, Lp.BlackNumenorean, Lp.MordorOrc, Lp.Ringwraith])
        if t2:
            input("You have failed, gondor has defeted barad-dur, and Salron has lost.")
        if t1:
            input("You have succeded, godor and rohan at once, you now have almost free reign at most of the world.")