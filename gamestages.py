import random
import crea_asbly as ca
import Creatures.LotrFinalCreatures as Lotr
import Creatures.Lotrparentcreatures as Lp
import TestValue as tv



def erebor_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 3, "MountainDwarfAxe"), 5, "MountainDwarfShield")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])
def erebor_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 15, "MountainDwarfAxe"), 5, "MountainDwarfCrossbow"), 20, "VolcanoDwarfBroadsword")
    return ca.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])
def erebor_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 5, "MountainDwarfChariot"), 40, "MountainDwarfAxe"), 10, "MountainDwarfCrossbow")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])
def erebor_stage4(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 15, "MountainDwarfChariot"), 100, "MountainDwarfAxe"), 4, "MountainDwarfCaptain"), 10, "MountainDwarfCrossbow"), 3, "VolcanoDwarfCaptain")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])

def numenor_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 4, "NumenoreanBow"), 7, "NumenoreanSpear"), 10, "NumenoreanSword")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["Numenorean"])
def numenor_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 15, "NumenoreanBow"), 15, "NumenoreanCavalry"), 30, "NumenoreanSword")
    return ca.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=["Numenorean"])
def numenor_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 2, "NumenoreanCaptain"), 20, "NumenoreanBow"), 20, "NumenoreanCavalry"), 100, "NumenoreanSpear")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["Numenorean"])
def numenor_stage4(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 5, "NumenoreanCaptain"), 30, "NumenoreanBow"), 35, "NumenoreanCavalry"), 300, "NumenoreanSpear")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["Numenorean"])

def gondor_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 4, "GondorianBow"), 7, "GondorianSpear"), 10, "GondorianSword")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["Gondorian"])
def gondor_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 20, "GondorianBow"), 50, "GondorianSpear")
    return ca.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=["Gondorian"])
def gondor_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 20, "GondorianBow"), 2, "GondorianCaptain"), 120, "GondorianSword")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["Gondorian"])
def gondor_stage4(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 5, "GondorianCaptain"), 40, "GondorianBow"), 50, "GondorianSpear"), 200, "GondorianSword")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["Gondorian"])

def rohan_stage1(t1):
    t2 = ca.teamadd(set(), 15, "Rohirrim")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["Rohirim", "Ent"])
def rohan_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 30, "Rohirrim"), 1, "RohirrimCaptain")
    return ca.battlesetup(t1, 1.22*tv.test_team(t2), t2, 0, forbiden=["Rohirim", "Ent"])
def rohan_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 100, "Rohirrim"), 3, "RohirrimCaptain"), 1, "Ent")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["Rohirim", "Ent"])

def isengaurd_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 5, "UrukHaiSpear"), 8, "UrukHaiSword")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["UrukHai"])
def isengaurd_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 20, "UrukHaiSpear"), 5, "UrukHaiCrossbow"), 2, "UrukHaiWarg")
    return ca.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=["UrukHai"])
def isengaurd_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 80, "UrukHaiSword"), 1, "UrukHaiCaptain"), 20, "UrukHaiCrossbow")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["UrukHai"])
def isengaurd_stage4(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 5, "UrukHaiCaptain"), 20, "UrukHaiWarg"), 50, "UrukHaiCrossbow"), 200, "UrukHaiSpear")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["UrukHai"])

def mordor_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 15, "MordorOrcSword"), 5, "MordorOrcSpear")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
def mordor_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 1, "MordorOrcCaptain"), 50, "MordorOrcSword"), 5, "MordorOrcBow")
    return ca.battlesetup(t1, 1.44*tv.test_team(t2), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
def mordor_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 3, "MordorOrcCaptain"), 15, "MordorOrcBow"), 150, "MordorOrcSword"), 20, "MordorOrcWarg")
    return ca.battlesetup(t1, 1.22*tv.test_team(t2), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
def mordor_stage4(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 5, "MordorOrcCaptain"), 30, "MordorOrcBow"), 300, "MordorOrcSword"), 5, "MountainTroll")
    return ca.battlesetup(t1, 1.9*tv.test_team(t2), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
def mordor_stage5(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 1, "RingWraithCaptain"), 10, "MordorOrcCaptain"), 50, "MordorOrcBow"), 3, "NazgulMounted"), 15, "MountainTroll"), 800, "MordorOrcSword"), 40, "MordorOrcWarg")
    return ca.battlesetup(t1, 1.8*tv.test_team(t2), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])

def rivendell_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 7, "HighElfSpear"), 5, "HighElfBow")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["HighElf"])
def rivendell_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 20, "HighElfSwords"), 13, "HighElfBow"), 7, "HighElfCavalry")
    return ca.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=["HighElf"])
def rivendell_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 20, "HighElfBow"), 1, "HighElfCaptain"), 50, "HighElfSwords"), 10, "HighElfCavalry")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["HighElf"])
def rivendell_stage4(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 35, "HighElfBow"), 4, "HighElfCaptain"), 100, "HighElfSwords"), 20, "HighElfCavalry"), 25, "HighElfSpear")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["HighElf"])

def mirkwood_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 5, "WoodElfBow"), 5, "WoodElfSwords")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["WoodElf"])
def mirkwood_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 15, "WoodElfSwords"), 20, "WoodElfBow")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["WoodElf"])
def mirkwood_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 45, "WoodElfBow"), 2, "WoodElfCaptain"), 50, "WoodElfSwords")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["WoodElf"])

def harad_stage1(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 5, "HaradrimSword"), 5, "HaradrimSpear")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["Haradrim"])
def harad_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 15, "HaradrimSpear"), 5, "HaradrimSword"), 5, "HaradrimBow")
    return ca.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=["Haradrim"])
def harad_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(set(), 50, "HaradrimSpear"), 15, "HaradrimBow"), 1, "HaradrimCaptain")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["Haradrim"])
def harad_stage4(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 150, "HaradrimSpear"), 3, "HaradrimCaptain"), 30, "HaradrimBow"), 2, "HaradrimMumikil")
    return ca.battlesetup(t1, 0.88*tv.test_team(t2), t2, 0, forbiden=["Haradrim"])

def misty_mountains_stage1(t1):
    t2 = ca.teamadd(set(), 10, "GoblinSword")
    return ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, forbiden=["Goblin"])
def misty_mountains_stage2(t1):
    t2 = ca.teamadd(ca.teamadd(set(), 25, "GoblinSword"), 5, "GoblinBow")
    return ca.battlesetup(t1, 1.33*tv.test_team(t2), t2, 0, forbiden=["Goblin"])
def misty_mountains_stage3(t1):
    t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 2, "CaveTroll"), 2, "GoblinCaptain"), 10, "GoblinBow"), 100, "GoblinSword")
    return ca.battlesetup(t1, tv.test_team(t2), t2, 0, forbiden=["Goblin"])


def Dagarlad(side, t1):
    input("You will be fighting at the battle of Dagarlad, where elendil and gilgalad defeted Salron forces and Isildur took the ring of power.")
    if side % 2 == 0:
        input("You will fight against the forces of Salron.")
        t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 50, "UrukHaiSpear"), 1, "RingWraithCaptain"), 10, "MordorOrcCaptain"), 50, "MordorOrcBow"), 5, "NazgulMounted"), 20, "MountainTroll"), 800, "MordorOrcSword"), 40, "MordorOrcWarg")
        t1, t2 = ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=["Dunedain", "Gondorian", "HighElf", "Numenorean", "MountainDwarf", "Ent", "Rohirim", "WoodElf", "VolcanoDwarf"])
        if t2:
            input("You have failed, and been defeted by Salron.")
        if t1:
            input("You have sucseded and though isildor took the ring, we know it plays out well in the end.")
    else:
        input("You will be fighting against the great allience of elves and men, along with gilgaled and elendil.")
        t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 20, "NumenoreanCavalry"), 50, "HighElfBow"), 3, "HighElfCaptain"), 120, "HighElfSwords"), 50, "WoodElfBow"), 120, "NumenoreanSpear"), 3, "NumenoreanCaptain"), 350, "GondorianSpear"), 5, "GondorianCaptain")
        t1, t2 = ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=["MordorOrc", "UrukHai", "Goblin", "Troll", "BlackNumenorean", "Haradrim", "Ringwraith"])
        if t2:
            input("You have failed and the good guys won!")
        if t1:
            input("You have defeted the good guys and now may rule middle earth in bloody peace.")

def Helms_Deep(side, t1):
    input("You will fight in the battle of Helms Deep wicth determind the fate of the wizard soruman and the ridders of Rohan.")
    if side % 2 == 0:
        input(""You will make an army for the Rohirrim, and because you might need it you will be able to call on elves to help you, like in the movie, you will also have mountain dwarves (for gimli), and numenorean (for Aragorn)."")
        t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 350, "UrukHaiSpear"), 10, "UrukHaiCaptain"), 50, "UrukHaiCrossbow"), 200, "UrukHaiSword"), 20, "UrukHaiWarg"), 10, "HillTroll")
        t1, t2 = ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=["Rohirim", "Numenorean", "MountainDwarf", "HighElf", "WoodElf", "Ent"])
        if t2:
            input("You have failed. the rohirrim were crushed, and then later on in the battle of the pelenor fields, gondor even with aragorn was defeted by the lack of rohan flank attacks.")
        if t1:
            input("You have succeded and betten soruman, and rohan will now be able to gather their forces and march to the aid of gondor.")
    else:
        input("You will fight against the rohirrim. You will have the Uruk Hai on your side, along with Trolls, Goblins, and Harad (for the dunlanders)")
        t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 3, "MountainDwarfCaptain"), 3, "NumenoreanCaptain"), 450, "Rohirrim"), 6, "RohirrimCaptain"), 8, Ent), 120, "HighElfSwords"), 20, "HighElfBow"), 3, "WoodElfCaptain")
        t1, t2 = ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim"])
        if t2:
            input("You have failed, Rohan will be able to fight at the aid of gondor.")
        if t1:
            input("You have succeded, and have stoped rohan from progressing in the war of the ring.")

def Pelenor_Fields(side, t1):
    input("You will fight in the battle of Pelenor Fields wicth determind the fate of gondor and rohan.")
    if side % 2 == 0:
        "input(""You will make an army for gondor, with access to gondorians, dunidian, rohan, numenoreans, ents, and numenoreans (for Aragorn)"")"
        t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 5, "HaradrimCaptain"), 1, "RingWraithCaptain"), 9, "Nazgul"), 600, "MordorOrcSword"), 10, "MordorOrcCaptain"), 40, "MordorOrcBow"), 20, "MountainTroll"), 5, "HaradrimMumikil"), 400, "HaradrimSword")
        t1, t2 = ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=["Rohirim", "Numenorean", "Gondorian", "Dunedain", "Ent"])
        if t2:
            input("You have failed. the gondor was defeted along with rohan. Salron has won and now rules middle earth.")
        if t1:
            input("You have succeded and Salron's forces have been defeted, like the book.")
    else:
        input("You will fight against the gondor, rohan, the dunidain, and the fellowship of the ring.")
        t2 = ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(ca.teamadd(set(), 3, "WoodElfCaptain"), 2, "DunedainCaptain"), 40, "DunedainSword"), 3, "MountainDwarfCaptain"), 3, "NumenoreanCaptain"), 350, "Rohirrim"), 5, "RohirrimCaptain"), 4, "GondorianCaptain"), 50, "GondorianBow"), 550, "GondorianSword")
        t1, t2 = ca.battlesetup(t1, 1.66*tv.test_team(t2), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim", "BlackNumenorean", "MordorOrc", "Ringwraith"])
        if t2:
            input("You have failed, gondor has defeted barad-dur, and Salron has lost.")
        if t1:
            input("You have succeded, godor and rohan at once, you now have almost free reign at most of the world.")