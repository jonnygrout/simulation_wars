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
    value = 100
    def __repr__(self):
        return self.name

class Elf(Monster):
    health = 13
    armor = 13
    attacks = 2
    power = 4
    accuracy = 6
    name = "Elf"


class HighElf(Elf):
    armor = 15
    power = 5
    name = "High Elf"


class WoodElf(Elf):
    ranged = True
    accuracy = 8
    name = "Wood Elf"


class Dwarf(Monster):
    health = 15
    armor = 14
    accuracy = 4
    power = 7
    name = "Dwarf"


class MountainDwarf(Dwarf):
    health = 20
    armor = 16
    power = 9
    name = "Mountain Dwarf"


class VolcanoDwarf(Dwarf):
    power = 9
    resist = ["fire"]
    accuracy = 5
    name = "Volcano Dwarf"
    damage_type = "fire"


class Orc(Monster):
    armor = 11
    accuracy = 3
    name = "Orc"


class MordorOrc(Orc): 
    armor = 13
    name = "Mordor Orc"


class UrukHai(Orc):
    health = 13
    armor = 14
    accuracy = 5
    power = 7
    name = "Uruk Hai"


class Goblin(Orc):
    health = 6
    power = 4
    name = "Goblin"


class Gondorian(Monster):
    armor = 13
    accuracy = 4
    name = "Gondorian"


class Numenorean(Monster):
    health = 13
    armor = 13
    power = 6
    accuracy = 6
    name = "Numenorean"


class Rohirim(Monster):
    health = 15
    armor = 13
    accuracy = 5
    power = 7
    name = "Rohirim"


class Troll(Monster):
    health = 30
    armor = 12
    accuracy = 2
    power = 15
    damage_type = "smash"
    name = "Troll"


class BlackNumenorean(Monster):
    health = 13
    armor = 14
    accuracy = 5
    power = 6
    name = "Black Numenorean"


class Ent(Monster):
    health = 40
    armor = 14
    accuracy = 5
    power = 18
    damage_type = "smash"
    name = "Ent"
    weak_to = ["fire"]


class Haradrim(Monster):
    health = 13
    armor = 12
    accuracy = 3
    power = 6
    name = "Haradrim"


class Ringwraith(Monster):
    health = 15
    armor = 14
    accuracy = 15
    power = 10
    attacks = 2
    damage_type = "necrotic"
    resist = ["smash", "stab", "slash"]
    weak_to = ["fire"]
    name = "Ringhwraith"


class Dunedain(Monster):
    health = 15
    armor = 13
    accuracy = 7
    power = 8
    attacks = 2
    ranged = True
    name = "Dunedain"
