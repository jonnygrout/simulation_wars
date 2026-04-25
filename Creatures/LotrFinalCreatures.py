import Creatures.Lotrparentcreatures as Lotrm

class HighElfCaptain(Lotrm.HighElf):
    health = 48
    accuracy = 11
    power = 9
    attacks = 3
    name = "High Elf Captain"
    value = 1550
    

class HighElfSwords(Lotrm.HighElf):
    name = "High Elf Dual Swordsman"
    value = 440
    

class HighElfSpear(Lotrm.HighElf):
    power = 8
    accuracy = 9
    name = "High Elf Spearman"
    value = 540
    damage_type = "stab"
    

class HighElfBow(Lotrm.HighElf):
    armor = 13
    ranged = True
    health = 10
    name = "High Elf Archer"
    value = 770
    damage_type = "stab"
    

class HighElfCavalry(Lotrm.HighElf):
    armor = 14
    health = 28
    power = 10
    name = "High Elf Cavalry"
    value = 810
    

# ---------------------------
class WoodElfCaptain(Lotrm.WoodElf):
    health = 18
    accuracy = 15
    power = 7
    attacks = 3
    name = "Wood Elf Captain"
    value = 3120
    

class WoodElfSwords(Lotrm.WoodElf):
    armor = 14
    ranged = False
    name = "Wood Elf Dual Swordsman"
    value = 320
    

class WoodElfBow(Lotrm.WoodElf):
    armor = 12
    health = 10
    name = "Wood Elf Archer"
    value = 300
    damage_type = "stab"
    
#------------------------------
class MountainDwarfCaptain(Lotrm.MountainDwarf):
    health = 50
    armor = 18
    accuracy = 10
    power = 12
    name = "Mountain Dwarf Captain"
    value = 2510
    

class MountainDwarfAxe(Lotrm.MountainDwarf):
    power = 10
    name = "Mountain Dwarf Axeman"
    value = 570
    

class MountainDwarfShield(Lotrm.MountainDwarf):
    health = 22
    armor = 17
    power = 5
    damage_type = "smash"
    name = "Mountain Dwarf Shieldman"
    value = 440
    

class MountainDwarfChariot(Lotrm.MountainDwarf):
    health = 48
    power = 14
    armor = 15
    name = "Mountain Dwarf Chariot"
    value = 1550
    

class MountainDwarfCrossbow(Lotrm.MountainDwarf):
    health = 10
    armor = 14
    power = 6
    ranged = True
    name = "Mountain Dwarf Crossbowman"
    value = 210
    damage_type = "stab"
    

#---------------------------------
class VolcanoDwarfCaptain(Lotrm.VolcanoDwarf):
    health = 30
    armor = 15
    accuracy = 9
    power = 15
    attacks = 2
    name = "Volcano Dwarf Captain"
    value = 1250
    damage_type = "fire"
    

class VolcanoDwarfBroadsword(Lotrm.VolcanoDwarf):
    name = "Volcano Dwarf Berserker"
    value = 400
    damage_type = "fire"
    
#-------------------------------
class MordorOrcCaptain(Lotrm.MordorOrc):
    health = 18
    armor = 15
    accuracy = 8
    power = 8
    name = "Mordor Orc Captain"
    value = 500
    

class MordorOrcSword(Lotrm.MordorOrc):
    name = "Mordor Orc Swordsman"
    value = 100
    

class MordorOrcSpear(Lotrm.MordorOrc):
    health = 8
    accuracy = 5
    name = "Mordor Orc Spearman"
    value = 130
    damage_type = "stab"
    

class MordorOrcBow(Lotrm.MordorOrc):
    armor = 11
    accuracy = 0
    ranged = True
    health = 5
    power = 5
    name = "Mordor Orc Archer"
    value = 90
    damage_type = "stab"
    

class MordorOrcWarg(Lotrm.MordorOrc):
    armor = 12
    health = 24
    power = 12
    accuracy = 9
    name = "Mordor Orc Warg Rider"
    value = 770
    

# ---------------------------
class UrukHaiCaptain(Lotrm.UrukHai):
    health = 24
    armor = 16
    accuracy = 9
    power = 6
    attacks = 2
    name = "Uruk Hai Captain"
    value = 590
    

class UrukHaiSword(Lotrm.UrukHai):
    name = "Uruk Hai Swordsman"
    value = 180
    

class UrukHaiSpear(Lotrm.UrukHai):
    power = 8
    accuracy = 6
    damage_type = "stab"
    name = "Uruk Hai Spearman"
    value = 230
    

class UrukHaiCrossbow(Lotrm.UrukHai):
    health = 6
    armor = 12
    accuracy = 3
    power = 5
    ranged = True
    damage_type = "stab"
    name = "Uruk Hai Crossbowman"
    value = 120
    

class UrukHaiWarg(Lotrm.UrukHai):
    health = 25
    power = 15
    armor = 13
    accuracy = 10
    name = "Uruk Hai Warg Rider"
    value = 1050
    

# ----------------------------
class GoblinCaptain(Lotrm.Goblin):
    health = 10
    armor = 12
    accuracy = 5
    power = 7
    name = "Goblin Leader"
    value = 160
    

class GoblinSword(Lotrm.Goblin):
    name = "Goblin Swordsman"
    value = 20
    

class GoblinBow(Lotrm.Goblin):
    ranged = True
    health = 2
    accuracy = -1
    name = "Goblin Archer"
    value = 60
    damage_type = "stab"
    

#-------------------------------
class GondorianCaptain(Lotrm.Gondorian):
    health = 30
    armor = 16
    accuracy = 9
    power = 8
    attacks = 2
    name = "Gondorian Captain"
    value = 900
    

class GondorianSword(Lotrm.Gondorian):
    name = "Gondorian Swordsman"
    value = 140
    

class GondorianSpear(Lotrm.Gondorian):
    accuracy = 6
    power = 8
    name = "Gondorian Spearman"
    value = 210
    damage_type = "stab"
    

class GondorianBow(Lotrm.Gondorian):
    armor = 12
    health = 5
    ranged = True
    damage_type = "stab"
    name = "Gondorian Archer"
    value = 130
    

# ----------------------------
class NumenoreanCaptain(Lotrm.Numenorean):
    health = 55
    armor = 17
    accuracy = 14
    power = 12
    attacks = 3
    name = "Numenorean Captain"
    value = 2900
    

class NumenoreanSword(Lotrm.Numenorean):
    name = "Numenorean Swordsman"
    value = 750
    

class NumenoreanSpear(Lotrm.Numenorean):
    power = 11
    accuracy = 11
    damage_type = "stab"
    name = "Numenorean Spearman"
    value = 890
    

class NumenoreanBow(Lotrm.Numenorean):
    health = 10
    armor = 13
    accuracy = 9
    power = 8
    ranged = True
    damage_type = "stab"
    name = "Numenorean Archer"
    value = 1200
    

class NumenoreanCavalry(Lotrm.Numenorean):
    health = 33
    power = 13
    accuracy = 12
    name = "Numenorean Cavalry"
    value = 1550
    

# -----------------------------
class RohirrimCaptain(Lotrm.Rohirim):
    health = 38
    armor = 16
    accuracy = 9
    attacks = 2
    name = "Rohirrim Captain"
    value = 1200
    

class Rohirrim(Lotrm.Rohirim):
    name = "Rohirrim Cavalry"
    value = 290
    

# -----------------------------
class TrollCaptain(Lotrm.Troll):
    health = 100
    armor = 13
    accuracy = 9
    power = 20
    attacks = 2
    name = "Troll King"
    value = 3900
    

class MountainTroll(Lotrm.Troll):
    accuracy = 9
    armor = 14
    power = 14
    name = "Mountain Troll"
    value = 1600
    

class HillTroll(Lotrm.Troll):
    health = 48
    armor = 10
    name = "Hill Troll"
    value = 1190
    

class CaveTroll(Lotrm.Troll):
    accuracy = 7
    armor = 15
    name = "Cave Troll"
    value = 1360
    

# -----------------------------
class BlackNumenoreanCaptain(Lotrm.BlackNumenorean):
    health = 48
    armor = 15
    accuracy = 13
    power = 14
    attacks = 3
    name = "Black Numenorean Captain"
    value = 2400
    

class BlackNumenoreanSword(Lotrm.BlackNumenorean):
    name = "Black Numenorean Swordsman"
    value = 850
    

class BlackNumenoreanBow(Lotrm.BlackNumenorean):
    ranged = True
    health = 10
    accuracy = 8
    armor = 11
    power = 10
    name = "Black Numenorean Archer"
    value = 1200
    

# ------------------------------
class EntCaptain(Lotrm.Ent):
    health = 70
    armor = 15
    accuracy = 12
    power = 18
    attacks = 4
    name = "Ent Leader"
    value = 3580
    

class Ent(Lotrm.Ent):
    name = "Ent"
    value = 1680
    

#----------------------------------
class HaradrimCaptain(Lotrm.Haradrim):
    health = 28
    armor = 15
    accuracy = 10
    power = 8
    attacks = 2
    name = "Haradrim Captain"
    value = 830


class HaradrimSword(Lotrm.Haradrim):
    name = "Haradrim Swordsman"
    value = 150
    

class HaradrimSpear(Lotrm.Haradrim):
    power = 8
    accuracy = 7
    name = "Haradrim Spearman"
    value = 190
    damage_type = "stab"
    

class HaradrimBow(Lotrm.Haradrim):
    health = 6
    armor = 10
    accuracy = 5
    ranged = True
    power = 6
    damage_type = "stab"
    name = "Haradrim Archer"
    value = 130
    

class HaradrimMumakil(Lotrm.Haradrim):
    health = 100
    armor = 14
    accuracy = 10
    power = 12
    attacks = 5
    damage_type = "smash"
    resist = ["slash", "smash"]
    name = "Mumakil"
    value = 9600
    

# ------------------------------
class RingWraithCaptain(Lotrm.Ringwraith):
    health = 63
    armor = 18
    accuracy = 17
    power = 17
    attacks = 3
    name = "Witch-King of Angmar"
    value = 13000
    

class Nazgul(Lotrm.Ringwraith):
    name = "Nazgul"
    value = 360
    

class NazgulMounted(Lotrm.Ringwraith):
    health = 42
    armor = 15
    power = 13
    accuracy = 14
    name = "Mounted Nazgul"
    value = 5850
    

# -------------------------------
class DunedainCaptain(Lotrm.Dunedain):
    health = 15
    armor = 13
    accuracy = 10
    power = 9
    ranged = True
    name = "Dunedain Captain"
    value = 2160
    

class DunedainSword(Lotrm.Dunedain):
    ranged = False
    armor = 15
    health = 17
    name = "Dunedain Swordsman"
    value = 500
    

class DunedainBow(Lotrm.Dunedain):
    health = 10
    name = "Dunedain Archer"
    power = 7
    value = 910
    

# -------------------------------

all_creatures = ["HighElfCaptain", "HighElfSwords", "HighElfSpear", "HighElfBow", "HighElfCavalry", "WoodElfCaptain", "WoodElfSwords", "WoodElfBow", "MountainDwarfCaptain", "MountainDwarfAxe", "MountainDwarfShield", "MountainDwarfChariot",
                 "MountainDwarfCrossbow", "VolcanoDwarfCaptain", "VolcanoDwarfBroadsword", "MordorOrcCaptain", "MordorOrcSword", "MordorOrcSpear", "MordorOrcBow", "MordorOrcWarg", "UrukHaiCaptain", "UrukHaiSword", "UrukHaiSpear", "UrukHaiCrossbow",
                 "UrukHaiWarg", "GoblinCaptain", "GoblinSword", "GoblinBow", "GondorianCaptain", "GondorianSword", "GondorianSpear", "GondorianBow", "NumenoreanCaptain", "NumenoreanSword", "NumenoreanSpear", "NumenoreanBow", "NumenoreanCavalry",
                 "RohirrimCaptain", "Rohirrim", "TrollCaptain", "MountainTroll", "HillTroll", "CaveTroll", "BlackNumenoreanCaptain", "BlackNumenoreanSword", "BlackNumenoreanBow", "EntCaptain", "Ent", "HaradrimCaptain", "HaradrimSword", "HaradrimSpear",
                "HaradrimBow", "HaradrimMumakil","RingWraithCaptain", "Nazgul", "NazgulMounted", "DunedainCaptain", "DunedainSword", "DunedainBow"]
