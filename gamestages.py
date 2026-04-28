import random
import crea_asbly as ca
import TestValue as tv

def roundval(team, adg):
    val = round(adg*tv.test_team(team))
    return round(val, min(-1*(len(str(val))-3), -1))

def text_assemble(country:str, fights:list, text:list):
    for x in fights:
        erase = random.randint(1, 15)
        if erase != 1:
            erase = 0
        hide = random.sample(list(x), erase)
        tad = ""
        for y in x:
            if y in hide:
                tad += f"{x[y]} mysterious others, "
            else:
                tad += f"{x[y]} {ca.crename(y)}, "
        tad = tad[:-2]
        tad += "."
        text.append(f"Great job, now fight {tad}")
    text.append(f"Wonderful, you have conquered {country}.")



def Khazad_dum(team=None, rewards=None):
    def khazad_dum_stage1(t1):
        t2 = ca.teamadd(set(), khazad_dum_fights[0])
        rewards.append(roundval(t2, 0.5))
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])
    def khazad_dum_stage2(t1):
        t2 = ca.teamadd(set(), khazad_dum_fights[1])
        return ca.battlesetup(t1, 1.33 * tv.test_team(t2), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])
    def khazad_dum_stage3(t1):
        t2 = ca.teamadd(set(), khazad_dum_fights[2])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])
    def khazad_dum_stage4(t1):
        t2 = ca.teamadd(set(), khazad_dum_fights[3])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["MountainDwarf", "VolcanoDwarf"])
    
    khazad_dum_fights = [{"MountainDwarfAxe":3,  "MountainDwarfShield":5}, 
                        {"MountainDwarfAxe": 15, "MountainDwarfCrossbow": 5, "VolcanoDwarfBroadsword": 20}, 
                        {"MountainDwarfChariot": 5, "MountainDwarfAxe": 40, "MountainDwarfCrossbow": 10}, 
                        {"MountainDwarfChariot": 15, "MountainDwarfAxe": 100, "MountainDwarfCaptain": 4, "MountainDwarfCrossbow": 10, "VolcanoDwarfCaptain": 3}]
    khazad_dum_stages = [khazad_dum_stage1, khazad_dum_stage2, khazad_dum_stage3, khazad_dum_stage4]
    rewards = []
    khazad_dum_text = []

    text_assemble("Khazad-dum", khazad_dum_fights, khazad_dum_text)
    for x in range(len(khazad_dum_stages)):
        input(khazad_dum_text[x])
        team, t2 = khazad_dum_stages[x](team, rewards)
        while t2:
            input("You have failed, try again.")
            team, t2 = khazad_dum_stages[x](team, rewards)
    input(khazad_dum_text[x])
    return team


def Numenor(team=None):
    def numenor_stage1(t1):
        t2 = ca.teamadd(set(), numenor_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Numenorean"])
    def numenor_stage2(t1):
        t2 = ca.teamadd(set(), numenor_fights[1])
        return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Numenorean"])
    def numenor_stage3(t1):
        t2 = ca.teamadd(set(), numenor_fights[2])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Numenorean"])
    def numenor_stage4(t1):
        t2 = ca.teamadd(set(), numenor_fights[3])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Numenorean"])

    numenor_fights = [{"NumenoreanBow": 4, "NumenoreanSpear": 7, "NumenoreanSword": 10}, 
                      {"NumenoreanBow": 15, "NumenoreanCavalry": 15, "NumenoreanSword": 30}, 
                      {"NumenoreanCaptain": 2, "NumenoreanBow": 20, "NumenoreanCavalry": 20, "NumenoreanSpear": 100}, 
                      {"NumenoreanCaptain": 5, "NumenoreanBow": 30, "NumenoreanCavalry": 35, "NumenoreanSpear": 300}]
    numenor_stages = [numenor_stage1, numenor_stage2, numenor_stage3, numenor_stage4]
    numenor_text = [""]

    text_assemble("Numenor", numenor_fights, numenor_text)
    for x in range(len(numenor_stages)):
        input(numenor_text[x])
        team, t2 = numenor_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = numenor_stages[x](team)
    input(numenor_text[x])
    return team


def Gondor(team=None):
    def gondor_stage1(t1):
        t2 = ca.teamadd(set(), gondor_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Gondorian"])
    def gondor_stage2(t1):
        t2 = ca.teamadd(set(), gondor_fights[1])
        return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Gondorian"])
    def gondor_stage3(t1):
        t2 = ca.teamadd(set(), gondor_fights[2])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Gondorian"])
    def gondor_stage4(t1):
        t2 = ca.teamadd(set(), gondor_fights[3])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Gondorian"])

    gondor_fights = [{"GondorianBow": 4, "GondorianSpear": 7, "GondorianSword": 10}, 
                     {"GondorianBow": 20, "GondorianSpear": 50}, 
                     {"GondorianBow": 20, "GondorianCaptain": 2, "GondorianSword": 120}, 
                     {"GondorianCaptain": 5, "GondorianBow": 40, "GondorianSpear": 50, "GondorianSword": 200}]
    gondor_stages = [gondor_stage1, gondor_stage2, gondor_stage3, gondor_stage4]
    gondor_text = [""]

    text_assemble("Gondor", gondor_fights, gondor_text)
    for x in range(len(gondor_stages)):
        input(gondor_text[x])
        team, t2 = gondor_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = gondor_stages[x](team)
    input(gondor_text[x])
    return team


def Rohan(team=None):
    def rohan_stage1(t1):
        t2 = ca.teamadd(set(), rohan_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Rohirrims", "Ents"])
    def rohan_stage2(t1):
        t2 = ca.teamadd(set(), rohan_fights[1])
        return ca.battlesetup(t1, roundval(t2, 0.22), t2, 0, forbiden=["Rohirrims", "Ents"])
    def rohan_stage3(t1):
        t2 = ca.teamadd(set(), rohan_fights[2])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Rohirrims", "Ents"])

    rohan_fights = [{"Rohirrim": 15}, 
                    {"Rohirrim": 30, "RohirrimCaptain": 1}, 
                    {"Rohirrim": 100, "RohirrimCaptain": 3, "Ent": 1}]
    rohan_stages = [rohan_stage1, rohan_stage2, rohan_stage3]
    rohan_text = [""]

    text_assemble("Rohan", rohan_fights, rohan_text)
    for x in range(len(rohan_stages)):
        input(rohan_text[x])
        team, t2 = rohan_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = rohan_stages[x](team)
    input(rohan_text[x])
    return team


def Isengaurd(team=None):
    def isengaurd_stage1(t1):
        t2 = ca.teamadd(set(), isengaurd_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["UrukHai"])
    def isengaurd_stage2(t1):
        t2 = ca.teamadd(set(), isengaurd_fights[1])
        return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["UrukHai"])
    def isengaurd_stage3(t1):
        t2 = ca.teamadd(set(), isengaurd_fights[2])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["UrukHai"])
    def isengaurd_stage4(t1):
        t2 = ca.teamadd(set(), isengaurd_fights[3])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["UrukHai"])

    isengaurd_fights = [{"UrukHaiSpear": 5, "UrukHaiSword": 8}, 
                        {"UrukHaiSpear": 20, "UrukHaiCrossbow": 5, "UrukHaiWarg": 2}, 
                        {"UrukHaiSword": 80, "UrukHaiCaptain": 1, "UrukHaiCrossbow": 20}, 
                        {"UrukHaiCaptain": 5, "UrukHaiWarg": 20, "UrukHaiCrossbow": 50, "UrukHaiSpear": 200}]
    isengaurd_stages = [isengaurd_stage1, isengaurd_stage2, isengaurd_stage3, isengaurd_stage4]
    isengaurd_text = [""]

    text_assemble("Isengaurd", isengaurd_fights, isengaurd_text)
    for x in range(len(isengaurd_stages)):
        input(isengaurd_text[x])
        team, t2 = isengaurd_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = isengaurd_stages[x](team)
    input(isengaurd_text[x])
    return team


def Mordor(team=None):
    def mordor_stage1(t1):
        t2 = ca.teamadd(set(), mordor_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
    def mordor_stage2(t1):
        t2 = ca.teamadd(set(), mordor_fights[1])
        return ca.battlesetup(t1, roundval(t2, 0.44), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
    def mordor_stage3(t1):
        t2 = ca.teamadd(set(), mordor_fights[2])
        return ca.battlesetup(t1, roundval(t2, 0.22), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
    def mordor_stage4(t1):
        t2 = ca.teamadd(set(), mordor_fights[3])
        return ca.battlesetup(t1, roundval(t2, 0.9), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])
    def mordor_stage5(t1):
        t2 = ca.teamadd(set(), mordor_fights[4])
        return ca.battlesetup(t1, roundval(t2, 0.8), t2, 0, forbiden=["MordorOrc", "Troll", "Ringwraith"])

    mordor_fights = [{"MordorOrcSword": 15, "MordorOrcSpear": 5}, 
                     {"MordorOrcCaptain": 1, "MordorOrcSword": 50, "MordorOrcBow": 5}, 
                     {"MordorOrcCaptain": 3, "MordorOrcBow": 15, "MordorOrcSword": 150, "MordorOrcWarg": 20}, 
                     {"MordorOrcCaptain": 5, "MordorOrcBow": 30, "MordorOrcSword": 300, "MountainTroll": 5}, 
                     {"RingWraithCaptain": 1, "MordorOrcCaptain": 10, "MordorOrcBow": 50, "NazgulMounted": 3, "MountainTroll": 15, "MordorOrcSword": 800, "MordorOrcWarg": 40}]
    mordor_stages = [mordor_stage1, mordor_stage2, mordor_stage3, mordor_stage4, mordor_stage5]
    mordor_text = [""]

    text_assemble("Mordor", mordor_fights, mordor_text)
    for x in range(len(mordor_stages)):
        input(mordor_text[x])
        team, t2 = mordor_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = mordor_stages[x](team)
    input(mordor_text[x])
    return team


def Gondolin(team=None):
    def gondolin_stage1(t1):
        t2 = ca.teamadd(set(), gondolin_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["HighElf"])
    def gondolin_stage2(t1):
        t2 = ca.teamadd(set(), gondolin_fights[1])
        return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["HighElf"])
    def gondolin_stage3(t1):
        t2 = ca.teamadd(set(), gondolin_fights[2])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["HighElf"])
    def gondolin_stage4(t1):
        t2 = ca.teamadd(set(), gondolin_fights[3])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["HighElf"])

    gondolin_fights = [{"HighElfSpear": 7, "HighElfBow": 5}, 
                       {"HighElfSwords": 20, "HighElfBow": 13, "HighElfCavalry": 7}, 
                       {"HighElfBow": 20, "HighElfCaptain": 1, "HighElfSwords": 50, "HighElfCavalry": 10}, 
                       {"HighElfBow": 35, "HighElfCaptain": 4, "HighElfSwords": 100, "HighElfCavalry": 20, "HighElfSpear": 25}]
    gondolin_stages = [gondolin_stage1, gondolin_stage2, gondolin_stage3, gondolin_stage4]
    gondolin_text = [""]

    text_assemble("Gondolin", gondolin_fights, gondolin_text)
    for x in range(len(gondolin_stages)):
        input(gondolin_text[x])
        team, t2 = gondolin_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = gondolin_stages[x](team)
    input(gondolin_text[x])
    return team


def Mirkwood(team=None):
    def mirkwood_stage1(t1):
        t2 = ca.teamadd(set(), mirkwood_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["WoodElf"])
    def mirkwood_stage2(t1):
        t2 = ca.teamadd(set(), mirkwood_fights[1])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["WoodElf"])
    def mirkwood_stage3(t1):
        t2 = ca.teamadd(set(), mirkwood_fights[2])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["WoodElf"])

    mirkwood_fights = [{"WoodElfBow": 5, "WoodElfSwords": 5}, 
                       {"WoodElfSwords": 15, "WoodElfBow": 20}, 
                       {"WoodElfBow": 45, "WoodElfCaptain": 2, "WoodElfSwords": 50}]
    mirkwood_stages = [mirkwood_stage1, mirkwood_stage2, mirkwood_stage3]
    mirkwood_text = [""]

    text_assemble("Mirkwood", mirkwood_fights, mirkwood_text)
    for x in range(len(mirkwood_stages)):
        input(mirkwood_text[x])
        team, t2 = mirkwood_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = mirkwood_stages[x](team)
    input(mirkwood_text[x])
    return team


def Harad(team=None):
    def harad_stage1(t1):
        t2 = ca.teamadd(set(), harad_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Haradrim"])
    def harad_stage2(t1):
        t2 = ca.teamadd(set(), harad_fights[1])
        return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Haradrim"])
    def harad_stage3(t1):
        t2 = ca.teamadd(set(), harad_fights[2])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Haradrim"])
    def harad_stage4(t1):
        t2 = ca.teamadd(set(), harad_fights[3])
        return ca.battlesetup(t1, roundval(t2, 0.88), t2, 0, forbiden=["Haradrim"])

    harad_fights = [{"HaradrimSword": 5, "HaradrimSpear": 5}, 
                    {"HaradrimSpear": 15, "HaradrimSword": 5, "HaradrimBow": 5}, 
                    {"HaradrimSpear": 50, "HaradrimBow": 15, "HaradrimCaptain": 1}, 
                    {"HaradrimSpear": 150, "HaradrimCaptain": 3, "HaradrimBow": 30, "HaradrimMumakil": 2}]
    harad_stages = [harad_stage1, harad_stage2, harad_stage3, harad_stage4]
    harad_text = [""]

    text_assemble("Harad", harad_fights, harad_text)
    for x in range(len(harad_stages)):
        input(harad_text[x])
        team, t2 = harad_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = harad_stages[x](team)
    input(harad_text[x])
    return team


def Goblin_Town(team=None):
    def goblin_town_stage1(t1):
        t2 = ca.teamadd(set(), goblin_town_fights[0])
        return ca.battlesetup(t1, roundval(t2, 1.66), t2, 0, forbiden=["Goblin"])
    def goblin_town_stage2(t1):
        t2 = ca.teamadd(set(), goblin_town_fights[1])
        return ca.battlesetup(t1, roundval(t2, 1.33), t2, 0, forbiden=["Goblin"])
    def goblin_town_stage3(t1):
        t2 = ca.teamadd(set(), goblin_town_fights[2])
        return ca.battlesetup(t1, roundval(t2, 1), t2, 0, forbiden=["Goblin"])

    goblin_town_fights = [{"GoblinSword": 10}, 
                          {"GoblinSword": 25, "GoblinBow": 5}, 
                          {"CaveTroll": 2, "GoblinCaptain": 2, "GoblinBow": 10, "GoblinSword": 100}]
    goblin_town_stages = [goblin_town_stage1, goblin_town_stage2, goblin_town_stage3]
    goblin_town_text = [""]

    text_assemble("Goblin town", goblin_town_fights, goblin_town_text)
    for x in range(len(goblin_town_stages)):
        input(goblin_town_text[x])
        team, t2 = goblin_town_stages[x](team)
        while t2:
            input("You have failed, try again.")
            team, t2 = goblin_town_stages[x](team)
    input(goblin_town_text[x+1])
    return team


def Dagarlad(side, team=None):
    input("You will be fighting at the battle of Dagarlad, where elendil and gilgalad defeted Salron forces and Isildur took the ring of power.")
    if side == 0:
        input("You will fight against the forces of Salron.")
        t2 = ca.teamadd(set(), {"UrukHaiSpear": 500, "RingWraithCaptain": 1, "MordorOrcCaptain": 100, "MordorOrcBow": 500, "NazgulMounted": 9, "MountainTroll": 200, "MordorOrcSword": 10000, "MordorOrcWarg": 400})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.22), t2, 0, allowed=["Dunedain", "Gondorian", "HighElf", "Numenorean", "MountainDwarf", "Ents", "Rohirrims", "WoodElf", "VolcanoDwarf"])
        if t2:
            input("You have failed, and been defeted by Salron.")
        if team:
            input("You have sucseded and though isildor took the ring, we know it plays out well in the end.")
    else:
        input("You will be fighting against the great allience of elves and men, along with gilgaled and elendil.")
        t2 = ca.teamadd(set(), {"NumenoreanCavalry": 40, "HighElfBow": 100, "HighElfCaptain": 10, "HighElfSwords": 1000, "WoodElfBow": 200, "NumenoreanSpear": 500, "NumenoreanCaptain": 10, "GondorianSpear": 5000, "GondorianCaptain": 50})
        team, t2 = ca.battlesetup(team, roundval(t2, 0.9), t2, 0, allowed=["MordorOrc", "UrukHai", "Goblin", "Troll", "BlackNumenorean", "Haradrim", "Ringwraith"])
        if t2:
            input("You have failed and the good guys won!")
        if team:
            input("You have defeted the good guys and now may rule middle earth in bloody peace.")



#Battles
def Helms_Deep(side, team=None):
    input("You will fight in the battle of Helms Deep wicth determind the fate of the wizard soruman and the Riders of Rohan.")
    if side == 0:
        input("You will make an army for the Rohirrim, and because you might need it you will be able to call on elves to help you, like in the movie, you will also have mountain dwarves (for gimli), and numenorean (for Aragorn).")
        t2 = ca.teamadd(set(), {"UrukHaiSpear": 2000, "UrukHaiCaptain": 100, "UrukHaiCrossbow": 150, "UrukHaiSword": 2000, "UrukHaiWarg": 200, "HillTroll": 100})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.0), t2, 0, allowed=["Rohirrims", "Numenorean", "MountainDwarf", "HighElf", "WoodElf", "Ents"])
        if t2:
            input("You have failed. the rohirrim were crushed, and then later on in the battle of the pelenor fields, gondor even with aragorn was defeted by the lack of rohan flank attacks.")
        if team:
            input("You have succeded and betten soruman, and rohan will now be able to gather their forces and march to the aid of gondor.")
    else:
        input("You will fight against the rohirrim. You will have the Uruk Hai on your side, along with Trolls, Goblins, and Harad (for the dunlanders)")
        t2 = ca.teamadd(set(), {"Rohirrim":4500, "NumenoreanCaptain":6, "MountainDwarfCaptain":6, "HighElfSwords": 100, "HighElfBow": 20, "WoodElfCaptain": 6, "Ent": 50})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.0), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim"])
        if t2:
            input("You have failed, Rohan will be able to fight at the aid of gondor.")
        if team:
            input("You have succeded, and have stoped rohan from progressing in the war of the ring.")

def Pelenor_Fields(side, team=None):
    input("You will fight in the battle of Pelenor Fields wicth determind the fate of gondor and rohan.")
    if side == 0:
        "input(""You will make an army for gondor, with access to gondorians, dunidian, rohan, numenoreans, ents, and numenoreans (for Aragorn)"")"
        t2 = ca.teamadd(set(), {"HaradrimCaptain": 50, "RingWraithCaptain": 1, "Nazgul": 9, "MordorOrcSword": 7000, "MordorOrcCaptain": 100, "MordorOrcBow": 100, "MountainTroll": 75, "HaradrimMumakil": 20, "HaradrimSword": 4000, "BlackNumenoreanSword":100, "BlackNumenoreanCaptain":5})
        team, t2 = ca.battlesetup(team, roundval(t2, 1.2), t2, 0, allowed=["Rohirrims", "Numenorean", "Gondorian", "Dunedain", "Ents"])
        if t2:
            input("You have failed. the gondor was defeted along with rohan. Salron has won and now rules middle earth.")
        if team:
            input("You have succeded and Salron's forces have been defeted, like the book.")
    else:
        input("You will fight against the gondor, rohan, the dunidain, and the fellowship of the ring.")
        t2 = ca.teamadd(set(), {"WoodElfCaptain": 10, "DunedainCaptain": 10, "DunedainSword": 200, "MountainDwarfCaptain": 10, "NumenoreanCaptain": 20, "Rohirrim": 3500, "RohirrimCaptain": 35, "GondorianCaptain": 50, "GondorianBow": 100, "GondorianSword": 5000})
        team, t2 = ca.battlesetup(team, roundval(t2, 0.8), t2, 0, allowed=["UrukHai", "Troll", "Goblin", "Haradrim", "BlackNumenorean", "MordorOrc", "Ringwraith"])
        if t2:
            input("You have failed, gondor has defeted barad-dur, and Salron has lost.")
        if team:
            input("You have succeded, beat godor and rohan at once, you now have almost free reign at most of the world.")