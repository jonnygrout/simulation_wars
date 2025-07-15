import random
import crea_asbly as ca
import TestValue as tv

def roundval(team, adg):
    val = round(adg*tv.test_team(team))
    return round(val, -1*(len(str(val))-2))


def erebor_stage1(t1):
    t2 = ca.teamadd(set(), {"MountainDwarfAxe":3, "MountainDwarfShield":5})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])

def erebor_stage2(t1):
    t2 = ca.teamadd(set(), {"MountainDwarfAxe": 15, "MountainDwarfCrossbow": 5, "VolcanoDwarfBroadsword": 20})
    return ca.battlesetup(t1, 1.33 * tv.test_team(t2), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])

def erebor_stage3(t1):
    t2 = ca.teamadd(set(), {"MountainDwarfChariot": 5, "MountainDwarfAxe": 40, "MountainDwarfCrossbow": 10})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])

def erebor_stage4(t1):
    t2 = ca.teamadd(set(), {"MountainDwarfChariot": 15, "MountainDwarfAxe": 100, "MountainDwarfCaptain": 4, "MountainDwarfCrossbow": 10, "VolcanoDwarfCaptain": 3})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])



def numenor_stage1(t1):
    t2 = ca.teamadd(set(), {"NumenoreanBow": 4, "NumenoreanSpear": 7, "NumenoreanSword": 10})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Numenorean"])

def numenor_stage2(t1):
    t2 = ca.teamadd(set(), {"NumenoreanBow": 15, "NumenoreanCavalry": 15, "NumenoreanSword": 30})
    return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Numenorean"])

def numenor_stage3(t1):
    t2 = ca.teamadd(set(), {"NumenoreanCaptain": 2, "NumenoreanBow": 20, "NumenoreanCavalry": 20, "NumenoreanSpear": 100})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Numenorean"])

def numenor_stage4(t1):
    t2 = ca.teamadd(set(), {"NumenoreanCaptain": 5, "NumenoreanBow": 30, "NumenoreanCavalry": 35, "NumenoreanSpear": 300})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Numenorean"])




def gondor_stage1(t1):
    t2 = ca.teamadd(set(), {"GondorianBow": 4, "GondorianSpear": 7, "GondorianSword": 10})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Gondorian"])

def gondor_stage2(t1):
    t2 = ca.teamadd(set(), {"GondorianBow": 20, "GondorianSpear": 50})
    return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Gondorian"])

def gondor_stage3(t1):
    t2 = ca.teamadd(set(), {"GondorianBow": 20, "GondorianCaptain": 2, "GondorianSword": 120})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Gondorian"])

def gondor_stage4(t1):
    t2 = ca.teamadd(set(), {"GondorianCaptain": 5, "GondorianBow": 40, "GondorianSpear": 50, "GondorianSword": 200})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Gondorian"])



def rohan_stage1(t1):
    t2 = ca.teamadd(set(), {"Rohirrim": 15})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Rohirims", "Ents"])

def rohan_stage2(t1):
    t2 = ca.teamadd(set(), {"Rohirrim": 30, "RohirrimCaptain": 1})
    return ca.battlesetup(t1, roundval(t2, 0.22), t2, 0, forbiden=["Rohirims", "Ents"])

def rohan_stage3(t1):
    t2 = ca.teamadd(set(), {"Rohirrim": 100, "RohirrimCaptain": 3, "Ent": 1})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Rohirims", "Ents"])



def isengaurd_stage1(t1):
    t2 = ca.teamadd(set(), {"UrukHaiSpear": 5, "UrukHaiSword": 8})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["UrukHai"])

def isengaurd_stage2(t1):
    t2 = ca.teamadd(set(), {"UrukHaiSpear": 20, "UrukHaiCrossbow": 5, "UrukHaiWarg": 2})
    return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["UrukHai"])

def isengaurd_stage3(t1):
    t2 = ca.teamadd(set(), {"UrukHaiSword": 80, "UrukHaiCaptain": 1, "UrukHaiCrossbow": 20})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["UrukHai"])

def isengaurd_stage4(t1):
    t2 = ca.teamadd(set(), {"UrukHaiCaptain": 5, "UrukHaiWarg": 20, "UrukHaiCrossbow": 50, "UrukHaiSpear": 200})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["UrukHai"])



def mordor_stage1(t1):
    t2 = ca.teamadd(set(), {"MordorOrcSword": 15, "MordorOrcSpear": 5})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])

def mordor_stage2(t1):
    t2 = ca.teamadd(set(), {"MordorOrcCaptain": 1, "MordorOrcSword": 50, "MordorOrcBow": 5})
    return ca.battlesetup(t1, roundval(t2, 0.44), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])

def mordor_stage3(t1):
    t2 = ca.teamadd(set(), {"MordorOrcCaptain": 3, "MordorOrcBow": 15, "MordorOrcSword": 150, "MordorOrcWarg": 20})
    return ca.battlesetup(t1, roundval(t2, 0.22), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])

def mordor_stage4(t1):
    t2 = ca.teamadd(set(), {"MordorOrcCaptain": 5, "MordorOrcBow": 30, "MordorOrcSword": 300, "MountainTroll": 5})
    return ca.battlesetup(t1, roundval(t2, 0.9), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])

def mordor_stage5(t1):
    t2 = ca.teamadd(set(), {"RingWraithCaptain": 1, "MordorOrcCaptain": 10, "MordorOrcBow": 50, "NazgulMounted": 3, "MountainTroll": 15, "MordorOrcSword": 800, "MordorOrcWarg": 40})
    return ca.battlesetup(t1, roundval(t2, 0.8), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])



def rivendell_stage1(t1):
    t2 = ca.teamadd(set(), {"HighElfSpear": 7, "HighElfBow": 5})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["HighElf"])

def rivendell_stage2(t1):
    t2 = ca.teamadd(set(), {"HighElfSwords": 20, "HighElfBow": 13, "HighElfCavalry": 7})
    return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["HighElf"])

def rivendell_stage3(t1):
    t2 = ca.teamadd(set(), {"HighElfBow": 20, "HighElfCaptain": 1, "HighElfSwords": 50, "HighElfCavalry": 10})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["HighElf"])

def rivendell_stage4(t1):
    t2 = ca.teamadd(set(), {"HighElfBow": 35, "HighElfCaptain": 4, "HighElfSwords": 100, "HighElfCavalry": 20, "HighElfSpear": 25})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["HighElf"])



def mirkwood_stage1(t1):
    t2 = ca.teamadd(set(), {"WoodElfBow": 5, "WoodElfSwords": 5})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["WoodElf"])

def mirkwood_stage2(t1):
    t2 = ca.teamadd(set(), {"WoodElfSwords": 15, "WoodElfBow": 20})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["WoodElf"])

def mirkwood_stage3(t1):
    t2 = ca.teamadd(set(), {"WoodElfBow": 45, "WoodElfCaptain": 2, "WoodElfSwords": 50})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["WoodElf"])



def harad_stage1(t1):
    t2 = ca.teamadd(set(), {"HaradrimSword": 5, "HaradrimSpear": 5})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Haradrim"])

def harad_stage2(t1):
    t2 = ca.teamadd(set(), {"HaradrimSpear": 15, "HaradrimSword": 5, "HaradrimBow": 5})
    return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Haradrim"])

def harad_stage3(t1):
    t2 = ca.teamadd(set(), {"HaradrimSpear": 50, "HaradrimBow": 15, "HaradrimCaptain": 1})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Haradrim"])

def harad_stage4(t1):
    t2 = ca.teamadd(set(), {"HaradrimSpear": 150, "HaradrimCaptain": 3, "HaradrimBow": 30, "HaradrimMumikil": 2})
    return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Haradrim"])



def misty_mountains_stage1(t1):
    t2 = ca.teamadd(set(), {"GoblinSword": 10})
    return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Goblin"])

def misty_mountains_stage2(t1):
    t2 = ca.teamadd(set(), {"GoblinSword": 25, "GoblinBow": 5})
    return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Goblin"])

def misty_mountains_stage3(t1):
    t2 = ca.teamadd(set(), {"CaveTroll": 2, "GoblinCaptain": 2, "GoblinBow": 10, "GoblinSword": 100})
    return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Goblin"])




def Dagarlad(side, t1):
    input("You will be fighting at the battle of Dagarlad, where elendil and gilgalad defeted Salron forces and Isildur took the ring of power.")
    if side % 2 == 0:
        input("You will fight against the forces of Salron.")
        t2 = ca.teamadd(set(), {"UrukHaiSpear": 50, "RingWraithCaptain": 1, "MordorOrcCaptain": 10, "MordorOrcBow": 50, "NazgulMounted": 5, "MountainTroll": 20, "MordorOrcSword": 800, "MordorOrcWarg": 40})
        t1, t2 = ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, allowed=["Dunedain", "Gondorian", "HighElf", "Numenorean", "MountainDwarf", "Ents", "Rohirims", "WoodElf", "VolcanoDwarf"])
        if t2:
            input("You have failed, and been defeted by Salron.")
        if t1:
            input("You have sucseded and though isildor took the ring, we know it plays out well in the end.")
    else:
        input("You will be fighting against the great allience of elves and men, along with gilgaled and elendil.")
        t2 = ca.teamadd(set(), {"NumenoreanCavalry": 20, "HighElfBow": 50, "HighElfCaptain": 3, "HighElfSwords": 120, "WoodElfBow": 50, "NumenoreanSpear": 120, "NumenoreanCaptain": 3, "GondorianSpear": 350, "GondorianCaptain": 5})
        t1, t2 = ca.battlesetup(t1, roundval(t2, 0.9), t2, 0, allowed=["MordorOrc", "UrukHai", "Goblin", "Troll", "BlackNumenorean", "Haradrim", "Ringwraith"])
        if t2:
            input("You have failed and the good guys won!")
        if t1:
            input("You have defeted the good guys and now may rule middle earth in bloody peace.")

def Helms_Deep(side, t1):
    input("You will fight in the battle of Helms Deep wicth determind the fate of the wizard soruman and the ridders of Rohan.")
    if side % 2 == 0:
        input("You will make an army for the Rohirrim, and because you might need it you will be able to call on elves to help you, like in the movie, you will also have mountain dwarves (for gimli), and numenorean (for Aragorn).")
        t2 = ca.teamadd(set(), {"UrukHaiSpear": 350, "UrukHaiCaptain": 10, "UrukHaiCrossbow": 50, "UrukHaiSword": 200, "UrukHaiWarg": 20, "HillTroll": 10})
        t1, t2 = ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, allowed=["Rohirims", "Numenorean", "MountainDwarf", "HighElf", "WoodElf", "Ents"])
        if t2:
            input("You have failed. the rohirrim were crushed, and then later on in the battle of the pelenor fields, gondor even with aragorn was defeted by the lack of rohan flank attacks.")
        if t1:
            input("You have succeded and betten soruman, and rohan will now be able to gather their forces and march to the aid of gondor.")
    else:
        input("You will fight against the rohirrim. You will have the Uruk Hai on your side, along with Trolls, Goblins, and Harad (for the dunlanders)")
        t2 = ca.teamadd(set(), {"HighElfSwords": 120, "HighElfBow": 20, "WoodElfCaptain": 3})
        t1, t2 = ca.battlesetup(t1, roundval(t2, 1.2), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim"])
        if t2:
            input("You have failed, Rohan will be able to fight at the aid of gondor.")
        if t1:
            input("You have succeded, and have stoped rohan from progressing in the war of the ring.")

def Pelenor_Fields(side, t1):
    input("You will fight in the battle of Pelenor Fields wicth determind the fate of gondor and rohan.")
    if side % 2 == 0:
        "input(""You will make an army for gondor, with access to gondorians, dunidian, rohan, numenoreans, ents, and numenoreans (for Aragorn)"")"
        t2 = ca.teamadd(set(), {"HaradrimCaptain": 5, "RingWraithCaptain": 1, "Nazgul": 9, "MordorOrcSword": 600, "MordorOrcCaptain": 10, "MordorOrcBow": 40, "MountainTroll": 20, "HaradrimMumikil": 5, "HaradrimSword": 400})
        t1, t2 = ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, allowed=["Rohirims", "Numenorean", "Gondorian", "Dunedain", "Ents"])
        if t2:
            input("You have failed. the gondor was defeted along with rohan. Salron has won and now rules middle earth.")
        if t1:
            input("You have succeded and Salron's forces have been defeted, like the book.")
    else:
        input("You will fight against the gondor, rohan, the dunidain, and the fellowship of the ring.")
        t2 = ca.teamadd(set(), {"WoodElfCaptain": 3, "DunedainCaptain": 2, "DunedainSword": 40, "MountainDwarfCaptain": 3, "NumenoreanCaptain": 3, "Rohirrim": 350, "RohirrimCaptain": 5, "GondorianCaptain": 4, "GondorianBow": 50, "GondorianSword": 550})
        t1, t2 = ca.battlesetup(t1, roundval(t2, 0.9), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim", "BlackNumenorean", "MordorOrc", "Ringwraith"])
        if t2:
            input("You have failed, gondor has defeted barad-dur, and Salron has lost.")
        if t1:
            input("You have succeded, godor and rohan at once, you now have almost free reign at most of the world.")