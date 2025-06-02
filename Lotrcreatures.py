class Monster:
    health = 10
    armor = 10
    accuracy = 0
    power = 5
    attacks = 1
    kills = 0
    name = "Monster"
    ranged = False
    damage_type = "slash"
    resist = []
    weak_to = []
    def __repr__(self):
        return self.name

class Elf(Monster):
    health = 13
    armor = 13
    power = 3
    attacks = 2
    accuracy = 6
    name = "Elf"
#>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

class HighElf(Elf):
    armor = 15
    power = 5
    name = "High Elf"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class HighElfSwords(HighElf):
    health = 15
    attacks = 3
    name = "High Elven Dual Swordsman"

class HighElfSpear(HighElf):
    power = 7
    armor = 15
    name = "High Elven Spearman"
    damage_type = "stab"

class HighElfBow(HighElf):
    ranged = True
    health = 10
    accuracy = 8
    name = "High Elven Bowman"
    damage_type = "stab"

class HighElfCavalry(HighElf):
    health = 17
    power = 8
    name = "High Elven Cavalry"
#------------------------------

class WoodElf(Elf):
    ranged = True
    accuracy = 8
    name = "Wood Elf"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class WoodElfSwords(WoodElf):
    ranged = False
    attacks = 3
    name = "Wood Elven Dual Swordsman"

class WoodElfBow(WoodElf):
    accuracy = 15
    name = "Wood Elven Bowman"
    damage_type = "stab"


#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!


class Dwarf(Monster):
    health = 15
    armor = 14
    accuracy = 4
    power = 7
    name = "Dwarf"
#>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

class MountainDwarf(Dwarf):
    health = 20
    armor = 16
    power = 9
    name = "Mountain Dwarf"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class MountainDwarfAxe(MountainDwarf):
    power = 12
    name = "Mountain Dwarf Axeman"

class MountainDwarfDreadnaught(MountainDwarf):
    health = 25
    armor = 18
    power = 7
    damage_type = "smash"
    name = "Mountain Dwarf Dreadnaught"

class MountainDwarfChariot(MountainDwarf):
    health = 35
    power = 12
    name = "Mountain Dwarf Chariot"

class MountainDwarfCrossbow(MountainDwarf):
    health = 15
    accuracy = 6
    ranged = True
    name = "Mountain Dwarf Crossbowman"
    damage_type = "stab"
#---------------------------------

class VolcanoDwarf(Dwarf):
    power = 9
    resist = ["fire"]
    accuracy = 5
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class VolcanoDwarfBroadsword(VolcanoDwarf):
    power = 12
    name = "Volcano Dwarf Broadsword"
    damage_type = "fire"
#-------------------------------



class Orc(Monster):
    armor = 11
    accuracy = 3
    name = "Orc"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class MordorOrc(Orc):
    armor = 13
    name = "Mordor Orc"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class MordorOrcSword(MordorOrc):
    power = 6
    name = "Mordor Orc Swordsman"

class MordorOrcSpear(MordorOrc):
    power = 7
    health = 13
    name = "Mordor Orc Spearman"
    damage_type = "stab"

class MordorOrcBow(MordorOrc):
    accuracy = 5
    ranged = True
    health = 8
    name = "Mordor Orc Bowman"
    damage_type = "stab"

class MordorOrcWarg(MordorOrc):
    health = 16
    power = 8
    accuracy = 5
    name = "Mordor Warg Ridder"
#------------------------------

class UrukHai(Orc):
    health = 13
    armor = 14
    accuracy = 5
    power = 7
    name = "Uruk Hai"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class UrukHaiSword(UrukHai):
    name = "Uruk Hai Swordsman"

class UrukHaiSpear(UrukHai):
    health = 15
    power = 8
    damage_type = "stab"
    name = "Uruk Hai Spearman"

class UrukHaiCrossbow(UrukHai):
    armor = 12
    ranged = True
    damage_type = "stab"
    name = "Uruk Hai Crossbowman"

class UrukHaiWarg(UrukHai):
    health = 18
    power = 12
    name = "Uruk Hai Warg Ridder"
#-------------------------------

class Goblin(Orc):
    health = 6
    power = 4
    name = "Goblin"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class GoblinSword(Goblin):
    name = "Goblin Swordsman"

class GoblinBow(Goblin):
    ranged = True
    health = 4
    name = "Goblin Bowman"
    damage_type = "stab"
#-------------------------------


class Gondorian(Monster):
    armor = 13
    accuracy = 4
    name = "Gondorian"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class GondorianSword(Gondorian):
    name = "Gondorian Swordsman"

class GondorianSpear(Gondorian):
    armor = 14
    accuracy = 5
    power = 6
    name = "Gondorian Spearman"
    damage_type = "stab"

class GondorianBow(Gondorian):
    accuracy = 7
    ranged = True
    damage_type = "stab"
    name = "Gondorian Archer"
#-------------------------------


class Numenorean(Monster):
    health = 13
    armor = 13
    power = 6
    accuracy = 6
    name = "Numenorean"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class NumenoreanSword(Numenorean):
    name = "Numenorean Swordsman"

class NumenoreanSpear(Numenorean):
    power = 7
    accuracy = 7
    armor = 14
    damage_type = "stab"
    name = "Numenorean Spearman"

class NumenoreanBow(Numenorean):
    accuracy = 8
    ranged = True
    damage_type = "stab"
    name = "Numenorean Bowman"

class NumenoreanCavalry(Numenorean):
    health = 16
    power = 8
    name = "Numenorean Cavalry"
#--------------------------------

class Rohirim(Monster):
    health = 15
    armor = 13
    accuracy = 5
    power = 7
    name = "Rohirim"
#--------------------------------

class Troll(Monster):
    health = 30
    armor = 12
    accuracy = 2
    power = 15
    damage_type = "smash"
    name = "Troll"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class MountainTroll(Troll):
    accuracy = 4
    armor = 15
    power = 17
    name = "Mountain Troll"

class HillTroll(Troll):
    health = 36
    name = "Hill Troll"

class CaveTroll(Troll):
    accuracy = 4
    armor = 15
    name = "Cave Troll"
#--------------------------------


class BlackNumenorean(Monster):
    health = 13
    armor = 14
    accuracy = 5
    power = 6
    name = "Angmarian"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class BlackNumenoreanSword(BlackNumenorean):
    name = "Black Numenorean Swordman"

class BlackNumenoreanBow(BlackNumenorean):
    accuracy = 8
    name = "Black Numenorean Bowman"
#---------------------------------

class Ent(Monster):
    health = 40
    armor = 14
    accuracy = 5
    power = 18
    damage_type = "smash"
    name = "Ent"
    weak_to = ["fire"]
#----------------------------------

class Haradrim(Monster):
    health = 13
    armor = 12
    accuracy = 3
    power = 6
    name = "Haradrim"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class HaradrimSword(Haradrim):
    name = "Haradrim Swordman"

class HaradrimSpear(Haradrim):
    power = 7
    accuracy = 4
    name = "Haradrim Spearman"
    damage_type = "stab"

class HaradrimBow(Haradrim):
    accuracy = 5
    ranged = True
    damage_type = "stab"

class HaradrimMumikil(Haradrim):
    health = 45
    armor = 13
    accuracy = 4
    power = 8
    attacks = 4
    damage_type = "smash"
    resist = ["slash"]
    name = "Mumikil"
#---------------------------------


class Ringwraith(Monster):
    health = 15
    armor = 14
    accuracy = 15
    power = 10
    attacks = 2
    damage_type = "necrotic"
    resist = ["smash", "stab", "slash"]
    weak_to = ["fire"]
    name = "Righwraith"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class Nazgul(Ringwraith):
    name = "Nazgul"

class NazgulMounted(Ringwraith):
    health = 25
    power = 15
    name = "Mounted Nazgul"
#----------------------------------


class Dunedain(Monster):
    health = 15
    armor = 13
    accuracy = 7
    power = 8
    attacks = 2
    ranged = True
    name = "Ranger of the North"
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class RangerSword(Dunedain):
    ranged = False
    armor = 15
    health = 17
    name = "Ranger Swordman"

class RangerBow(Dunedain):
    name = "Ranger Bowman"
