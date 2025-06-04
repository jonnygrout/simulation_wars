import Lotrcreatures as Lotrm

class HighElfCaptain(Lotrm.HighElf):
    health = 18
    armor = 15
    accuracy = 10
    power = 7
    attacks = 3
    name = "High Elf Captain"
    value = 380

class HighElfSwords(Lotrm.HighElf):
    health = 15
    attacks = 3
    name = "High Elven Dual Swordsman"
    value = 270

class HighElfSpear(Lotrm.HighElf):
    power = 7
    armor = 15
    name = "High Elven Spearman"
    value = 220
    damage_type = "stab"

class HighElfBow(Lotrm.HighElf):
    ranged = True
    health = 10
    accuracy = 8
    name = "High Elven Bowman"
    value = 310
    damage_type = "stab"

class HighElfCavalry(Lotrm.HighElf):
    health = 17
    power = 8
    name = "High Elven Cavalry"
    value = 270
# ---------------------------

class WoodElfCaptain(Lotrm.WoodElf):
    health = 15
    armor = 13
    accuracy = 15
    power = 7
    attacks = 2
    name = "Wood Elf Captain"
    value = 300

class WoodElfSwords(Lotrm.WoodElf):
    ranged = False
    attacks = 3
    name = "Wood Elven Dual Swordsman"
    value = 220

class WoodElfBow(Lotrm.WoodElf):
    accuracy = 15
    name = "Wood Elven Bowman"
    value = 320
    damage_type = "stab"
#------------------------------

class MountainDwarfCaptain(Lotrm.MountainDwarf):
    health = 28
    armor = 20
    accuracy = 6
    power = 12
    name = "Mountain Dwarf Captain"
    value = 710

class MountainDwarfAxe(Lotrm.MountainDwarf):
    power = 12
    name = "Mountain Dwarf Axeman"
    value = 290

class MountainDwarfDreadnaught(Lotrm.MountainDwarf):
    health = 25
    power = 7
    damage_type = "smash"
    name = "Mountain Dwarf Dreadnaught"
    value = 240

class MountainDwarfChariot(Lotrm.MountainDwarf):
    health = 35
    power = 12
    name = "Mountain Dwarf Chariot"
    value = 450

class MountainDwarfCrossbow(Lotrm.MountainDwarf):
    health = 15
    accuracy = 6
    ranged = True
    name = "Mountain Dwarf Crossbowman"
    value = 300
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
    name = "Volcano Dwarf Broadsword"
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
    name = "Mordor Orc Swordsman"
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
    name = "Mordor Orc Bowman"
    value = 210
    damage_type = "stab"

class MordorOrcWarg(Lotrm.MordorOrc):
    health = 16
    power = 8
    accuracy = 5
    name = "Mordor Warg Ridder"
    value = 160
# ---------------------------

class UrukHaiCaptain(Lotrm.UrukHai):
    health = 18
    armor = 17
    accuracy = 7
    power = 6
    attacks = 2
    name = "Uruk Hai Captain"
    value = 250

class UrukHaiSword(Lotrm.UrukHai):
    name = "Uruk Hai Swordsman"
    value = 240

class UrukHaiSpear(Lotrm.UrukHai):
    health = 15
    power = 8
    damage_type = "stab"
    name = "Uruk Hai Spearman"
    value = 120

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
    value = 190
# ----------------------------

class GoblinCaptain(Lotrm.Goblin):
    health = 13
    armor = 13
    accuracy = 5
    power = 7
    name = "Goblin Captain"
    value = 1000

class GoblinSword(Lotrm.Goblin):
    name = "Goblin Swordsman"
    value = 230

class GoblinBow(Lotrm.Goblin):
    ranged = True
    health = 4
    name = "Goblin Bowman"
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
    value = 1000

class GondorianSword(Lotrm.Gondorian):
    name = "Gondorian Swordsman"
    value = 140

class GondorianSpear(Lotrm.Gondorian):
    armor = 14
    accuracy = 5
    power = 6
    name = "Gondorian Spearman"
    value = 140
    damage_type = "stab"

class GondorianBow(Lotrm.Gondorian):
    accuracy = 7
    ranged = True
    damage_type = "stab"
    name = "Gondorian Archer"
    value = 230
# ----------------------------

class NumonoreanCaptain(Lotrm.Numenorean):
    health = 22
    armor = 17
    accuracy = 10
    power = 11
    attacks = 3
    name = "Numonorean Captain"
    value = 1000

class NumenoreanSword(Lotrm.Numenorean):
    name = "Numenorean Swordsman"
    value = 220

class NumenoreanSpear(Lotrm.Numenorean):
    power = 7
    accuracy = 7
    armor = 14
    damage_type = "stab"
    name = "Numenorean Spearman"
    value = 100

class NumenoreanBow(Lotrm.Numenorean):
    accuracy = 8
    ranged = True
    damage_type = "stab"
    name = "Numenorean Bowman"
    value = 260

class NumenoreanCavalry(Lotrm.Numenorean):
    health = 16
    power = 8
    name = "Numenorean Cavalry"
    value = 120
# -----------------------------

class RohirimCaptain(Lotrm.Monster):
    health = 20
    armor = 16
    accuracy = 8
    power = 7
    attacks = 2
    name = "Rohirim Captain"
    value = 1000

class Rohirim(Lotrm.Monster):
    health = 15
    armor = 13
    accuracy = 5
    power = 7
    name = "Rohirim"
    value = 180
# -----------------------------

class TrollCaptain(Lotrm.Troll):
    health = 55
    armor = 15
    accuracy = 8
    power = 12
    attacks = 2
    name = "Troll Captain"
    value = 1000

class MountainTroll(Lotrm.Troll):
    accuracy = 4
    armor = 15
    power = 17
    name = "Mountain Troll"
    value = 410

class HillTroll(Lotrm.Troll):
    health = 36
    name = "Hill Troll"
    value = 470

class CaveTroll(Lotrm.Troll):
    accuracy = 4
    armor = 15
    name = "Cave Troll"
    value = 570
# -----------------------------

class BlackNumonoreanCaptain(Lotrm.BlackNumenorean):
    health = 22
    armor = 18
    accuracy = 10
    power = 11
    attacks = 3
    name = "Black Numonorean Captain"
    value = 1000

class BlackNumenoreanSword(Lotrm.BlackNumenorean):
    name = "Black Numenorean Swordman"
    value = 240

class BlackNumenoreanBow(Lotrm.BlackNumenorean):
    accuracy = 8
    name = "Black Numenorean Bowman"
    value = 150
# ------------------------------

class EntCaptain(Lotrm.Monster):
    health = 60
    armor = 17
    accuracy = 10
    power = 20
    attacks = 2
    name = "Ent Captain"
    weak_to = ["fire"]
    value = 1000

class Ent(Lotrm.Monster):
    health = 40
    armor = 14
    accuracy = 5
    power = 18
    damage_type = "smash"
    name = "Ent"
    value = 350
    weak_to = ["fire"]
#----------------------------------

class HaradrimCaptain(Lotrm.Haradrim):
    health = 24
    armor = 15
    accuracy = 8
    power = 11
    attacks = 2
    name = "Haradrim Captain"
    value = 1000

class HaradrimSword(Lotrm.Haradrim):
    name = "Haradrim Swordman"
    value = 170

class HaradrimSpear(Lotrm.Haradrim):
    power = 7
    accuracy = 4
    name = "Haradrim Spearman"
    value = 100
    damage_type = "stab"

class HaradrimBow(Lotrm.Haradrim):
    accuracy = 5
    ranged = True
    damage_type = "stab"
    value = 230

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
    name = "Ringhwraith Captain"

class Nazgul(Lotrm.Ringwraith):
    name = "Nazgul"
    value = 2270

class NazgulMounted(Lotrm.Ringwraith):
    health = 25
    power = 15
    name = "Mounted Nazgul"
    value = 2180
# -------------------------------

class DunedianCaptain(Lotrm.Dunedain):
    health = 25
    armor = 15
    accuracy = 10
    power = 9
    attacks = 3
    ranged = True
    name = "Dunedain Capatain"
    value = 560

class RangerSword(Lotrm.Dunedain):
    ranged = False
    armor = 15
    health = 17
    name = "Ranger Swordman"
    value = 310

class RangerBow(Lotrm.Dunedain):
    name = "Ranger Bowman"
    value = 350
# -------------------------------

all_creatures = [HighElfCaptain, HighElfSwords, HighElfSpear, HighElfBow, HighElfCavalry, WoodElfCaptain, WoodElfSwords, WoodElfBow, MountainDwarfCaptain, MountainDwarfAxe, MountainDwarfDreadnaught, MountainDwarfChariot,
                 MountainDwarfCrossbow, VolcanoDwarfCaptain, VolcanoDwarfBroadsword, MordorOrcCaptain, MordorOrcSword, MordorOrcSpear, MordorOrcBow, MordorOrcWarg, UrukHaiCaptain, UrukHaiSword, UrukHaiSpear, UrukHaiCrossbow,
                 UrukHaiWarg, GoblinCaptain, GoblinSword, GoblinBow, GondorianCaptain, GondorianSword, GondorianSpear, GondorianBow, NumonoreanCaptain, NumenoreanSword, NumenoreanSpear, NumenoreanBow, NumenoreanCavalry,
                 RohirimCaptain, Rohirim, TrollCaptain, MountainTroll, HillTroll, CaveTroll, BlackNumonoreanCaptain, BlackNumenoreanSword, BlackNumenoreanBow, EntCaptain, Ent, HaradrimCaptain, HaradrimSword, HaradrimSpear, HaradrimBow, HaradrimMumikil,
                 RingWraithCaptain, Nazgul, NazgulMounted, DunedianCaptain, RangerSword, RangerBow]