import Creatures.Lotrparentcreatures as Lotrm

class HighElfCaptain(Lotrm.HighElf):
    health = 22
    accuracy = 10
    power = 7
    attacks = 3
    name = "High Elf Captain"
    value = 360
    

class HighElfSwords(Lotrm.HighElf):
    health = 15
    attacks = 3
    name = "High Elf Dual Swordsman"
    value = 250
    

class HighElfSpear(Lotrm.HighElf):
    power = 7
    name = "High Elf Spearman"
    value = 200
    damage_type = "stab"
    

class HighElfBow(Lotrm.HighElf):
    ranged = True
    health = 10
    accuracy = 8
    name = "High Elf Archer"
    value = 290
    damage_type = "stab"
    

class HighElfCavalry(Lotrm.HighElf):
    health = 17
    power = 8
    name = "High Elf Cavalry"
    value = 250
    

# ---------------------------
class WoodElfCaptain(Lotrm.WoodElf):
    health = 15
    armor = 13
    accuracy = 15
    power = 7
    attacks = 3
    name = "Wood Elf Captain"
    value = 390
    

class WoodElfSwords(Lotrm.WoodElf):
    ranged = False
    attacks = 3
    name = "Wood Elf Dual Swordsman"
    value = 200
    

class WoodElfBow(Lotrm.WoodElf):
    accuracy = 15
    name = "Wood Elf Archer"
    value = 300
    damage_type = "stab"
    
#------------------------------
class MountainDwarfCaptain(Lotrm.MountainDwarf):
    health = 28
    armor = 20
    accuracy = 6
    power = 12
    name = "Mountain Dwarf Captain"
    value = 670
    

class MountainDwarfAxe(Lotrm.MountainDwarf):
    power = 12
    name = "Mountain Dwarf Axeman"
    value = 270
    

class MountainDwarfDreadnaught(Lotrm.MountainDwarf):
    health = 25
    power = 7
    damage_type = "smash"
    name = "Mountain Dwarf Dreadnaught"
    value = 220
    

class MountainDwarfChariot(Lotrm.MountainDwarf):
    health = 35
    power = 12
    name = "Mountain Dwarf Chariot"
    value = 420
    

class MountainDwarfCrossbow(Lotrm.MountainDwarf):
    health = 15
    accuracy = 6
    ranged = True
    name = "Mountain Dwarf Crossbowman"
    value = 280
    damage_type = "stab"
    

#---------------------------------
class VolcanoDwarfCaptain(Lotrm.VolcanoDwarf):
    health = 24
    armor = 18
    accuracy = 5
    power = 9
    attacks = 2
    name = "Volcano Dwarf Captain"
    value = 580
    damage_type = "fire"
    

class VolcanoDwarfBroadsword(Lotrm.VolcanoDwarf):
    power = 12
    name = "Volcano Dwarf Berserker"
    value = 220
    damage_type = "fire"
    
#-------------------------------
class MordorOrcCaptain(Lotrm.MordorOrc):
    health = 18
    armor = 15
    accuracy = 8
    power = 10
    name = "Mordor Orc Captain"
    value = 250
    

class MordorOrcSword(Lotrm.MordorOrc):
    power = 6
    name = "Mordor Orc Swordman"
    value = 100
    

class MordorOrcSpear(Lotrm.MordorOrc):
    power = 7
    health = 13
    name = "Mordor Orc Spearman"
    value = 120
    damage_type = "stab"
    

class MordorOrcBow(Lotrm.MordorOrc):
    accuracy = 5
    ranged = True
    health = 8
    name = "Mordor Orc Archer"
    value = 220
    damage_type = "stab"
    

class MordorOrcWarg(Lotrm.MordorOrc):
    health = 16
    power = 8
    accuracy = 5
    name = "Mordor Orc Warg Ridder"
    value = 160
    

# ---------------------------
class UrukHaiCaptain(Lotrm.UrukHai):
    health = 18
    armor = 17
    accuracy = 7
    power = 6
    attacks = 2
    name = "Uruk Hai Captain"
    value = 400
    

class UrukHaiSword(Lotrm.UrukHai):
    name = "Uruk Hai Swordman"
    value = 140
    

class UrukHaiSpear(Lotrm.UrukHai):
    health = 15
    power = 8
    damage_type = "stab"
    name = "Uruk Hai Spearman"
    value = 160
    

class UrukHaiCrossbow(Lotrm.UrukHai):
    armor = 12
    ranged = True
    damage_type = "stab"
    name = "Uruk Hai Crossbowman"
    value = 240
    

class UrukHaiWarg(Lotrm.UrukHai):
    health = 18
    power = 12
    name = "Uruk Hai Warg Ridder"
    value = 220
    

# ----------------------------
class GoblinCaptain(Lotrm.Goblin):
    health = 13
    armor = 13
    accuracy = 5
    power = 7
    name = "Goblin Leader"
    value = 130
    

class GoblinSword(Lotrm.Goblin):
    name = "Goblin Swordman"
    value = 70
    

class GoblinBow(Lotrm.Goblin):
    ranged = True
    health = 4
    name = "Goblin Archer"
    value = 150
    damage_type = "stab"
    

#-------------------------------
class GondorianCaptain(Lotrm.Gondorian):
    health = 18
    armor = 15
    accuracy = 8
    power = 8
    attacks = 2
    name = "Gondorian Captain"
    value = 320
    

class GondorianSword(Lotrm.Gondorian):
    name = "Gondorian Swordman"
    value = 100
    

class GondorianSpear(Lotrm.Gondorian):
    armor = 14
    accuracy = 5
    power = 6
    name = "Gondorian Spearman"
    value = 120
    damage_type = "stab"
    

class GondorianBow(Lotrm.Gondorian):
    accuracy = 7
    ranged = True
    damage_type = "stab"
    name = "Gondorian Archer"
    value = 240
    

# ----------------------------
class NumenoreanCaptain(Lotrm.Numenorean):
    health = 28
    armor = 15
    accuracy = 12
    power = 12
    attacks = 3
    name = "Numonorean Captain"
    value = 570
    

class NumenoreanSword(Lotrm.Numenorean):
    name = "Numenorean Swordman"
    value = 260
    

class NumenoreanSpear(Lotrm.Numenorean):
    power = 10
    accuracy = 10
    health = 18
    damage_type = "stab"
    name = "Numenorean Spearman"
    value = 310
    

class NumenoreanBow(Lotrm.Numenorean):
    accuracy = 8
    ranged = True
    damage_type = "stab"
    name = "Numenorean Archer"
    value = 310
    

class NumenoreanCavalry(Lotrm.Numenorean):
    health = 20
    power = 13
    name = "Numenorean Cavalry"
    value = 370
    

# -----------------------------
class RohirrimCaptain(Lotrm.Rohirim):
    health = 20
    armor = 16
    accuracy = 8
    power = 7
    attacks = 2
    name = "Rohirrim Captain"
    value = 360
    

class Rohirrim(Lotrm.Rohirim):
    name = "Rohirrim Cavalry"
    value = 140
    

# -----------------------------
class TrollCaptain(Lotrm.Troll):
    health = 55
    armor = 15
    accuracy = 8
    power = 12
    attacks = 2
    name = "Troll King"
    value = 760
    

class MountainTroll(Lotrm.Troll):
    accuracy = 4
    armor = 15
    power = 17
    name = "Mountain Troll"
    value = 780
    

class HillTroll(Lotrm.Troll):
    health = 36
    name = "Hill Troll"
    value = 330
    

class CaveTroll(Lotrm.Troll):
    accuracy = 4
    armor = 15
    name = "Cave Troll"
    value = 350
    

# -----------------------------
class BlackNumenoreanCaptain(Lotrm.BlackNumenorean):
    health = 22
    armor = 18
    accuracy = 10
    power = 11
    attacks = 3
    name = "Black Numonorean Captain"
    value = 630
    

class BlackNumenoreanSword(Lotrm.BlackNumenorean):
    name = "Black Numenorean Swordman"
    value = 320
    

class BlackNumenoreanBow(Lotrm.BlackNumenorean):
    accuracy = 8
    name = "Black Numenorean Archer"
    value = 280
    

# ------------------------------
class EntCaptain(Lotrm.Ent):
    health = 60
    armor = 17
    accuracy = 10
    power = 20
    attacks = 2
    name = "Ent Leader"
    value = 1200
    

class Ent(Lotrm.Ent):
    name = "Ent"
    value = 460
    

#----------------------------------
class HaradrimCaptain(Lotrm.Haradrim):
    health = 20
    armor = 15
    accuracy = 8
    power = 10
    attacks = 2
    name = "Haradrim Captain"
    value = 390
    

class HaradrimSword(Lotrm.Haradrim):
    name = "Haradrim Swordman"
    value = 110
    

class HaradrimSpear(Lotrm.Haradrim):
    power = 7
    accuracy = 4
    name = "Haradrim Spearman"
    value = 120
    damage_type = "stab"
    

class HaradrimBow(Lotrm.Haradrim):
    accuracy = 5
    ranged = True
    damage_type = "stab"
    name = "Haradrim Archer"
    value = 240
    

class HaradrimMumikil(Lotrm.Haradrim):
    health = 45
    armor = 13
    accuracy = 4
    power = 8
    attacks = 4
    damage_type = "smash"
    resist = ["slash"]
    name = "Mumikil"
    value = 1260
    

# ------------------------------
class RingWraithCaptain(Lotrm.Ringwraith):
    health = 25
    armor = 16
    accuracy = 17
    power = 15
    attacks = 3
    name = "Witch-King of Angmar"
    value = 1320
    

class Nazgul(Lotrm.Ringwraith):
    name = "Nazgul"
    value = 680
    

class NazgulMounted(Lotrm.Ringwraith):
    health = 25
    power = 15
    name = "Mounted Nazgul"
    value = 1600
    

# -------------------------------
class DunedainCaptain(Lotrm.Dunedain):
    health = 25
    armor = 15
    accuracy = 10
    power = 9
    attacks = 3
    ranged = True
    name = "Dunedain Captain"
    value = 520
    

class DunedainSword(Lotrm.Dunedain):
    ranged = False
    armor = 15
    health = 17
    name = "Dunedain Swordman"
    value = 280
    

class DunedainBow(Lotrm.Dunedain):
    name = "Dunedain Archer"
    value = 330
    

# -------------------------------

all_creatures = [HighElfCaptain, HighElfSwords, HighElfSpear, HighElfBow, HighElfCavalry, WoodElfCaptain, WoodElfSwords, WoodElfBow, MountainDwarfCaptain, MountainDwarfAxe, MountainDwarfDreadnaught, MountainDwarfChariot,
                 MountainDwarfCrossbow, VolcanoDwarfCaptain, VolcanoDwarfBroadsword, MordorOrcCaptain, MordorOrcSword, MordorOrcSpear, MordorOrcBow, MordorOrcWarg, UrukHaiCaptain, UrukHaiSword, UrukHaiSpear, UrukHaiCrossbow,
                 UrukHaiWarg, GoblinCaptain, GoblinSword, GoblinBow, GondorianCaptain, GondorianSword, GondorianSpear, GondorianBow, NumenoreanCaptain, NumenoreanSword, NumenoreanSpear, NumenoreanBow, NumenoreanCavalry,
                 RohirrimCaptain, Rohirrim, TrollCaptain, MountainTroll, HillTroll, CaveTroll, BlackNumenoreanCaptain, BlackNumenoreanSword, BlackNumenoreanBow, EntCaptain, Ent, HaradrimCaptain, HaradrimSword, HaradrimSpear, HaradrimBow, HaradrimMumikil,
                 RingWraithCaptain, Nazgul, NazgulMounted, DunedainCaptain, DunedainSword, DunedainBow]
