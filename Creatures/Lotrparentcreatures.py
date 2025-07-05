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
    speed = 0
    attacked = False
    attack_counter = 0
    champion = False
    def __repr__(self):
        return self.name

class Elf(Monster):
    health = 13
    armor = 13
    attacks = 2
    power = 4
    accuracy = 6
    name = "Elves"


class HighElf(Elf):
    armor = 15
    power = 5
    name = "High Elves"


class WoodElf(Elf):
    ranged = True
    accuracy = 8
    name = "Wood Elves"


class Dwarf(Monster):
    health = 15
    armor = 14
    accuracy = 4
    power = 7
    name = "Dwarves"


class MountainDwarf(Dwarf):
    health = 20
    armor = 16
    power = 9
    name = "Mountain Dwarves"


class VolcanoDwarf(Dwarf):
    power = 9
    resist = ["fire"]
    accuracy = 5
    name = "Volcano Dwarves"
    damage_type = "fire"


class Orc(Monster):
    armor = 11
    accuracy = 3
    name = "Orcs"


class MordorOrc(Orc): 
    armor = 13
    name = "Mordor Orcs"


class UrukHai(Orc):
    health = 13
    armor = 14
    accuracy = 5
    power = 7
    name = "Uruk Hai"


class Goblin(Orc):
    health = 6
    power = 4
    name = "Goblins"


class Gondorian(Monster):
    armor = 13
    accuracy = 4
    name = "Gondorians"


class Numenorean(Monster):
    health = 18
    armor = 14
    power = 8
    accuracy = 8
    attacks = 2
    name = "Numenoreans"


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
    name = "Trolls"


class BlackNumenorean(Monster):
    health = 18
    armor = 14
    accuracy = 7
    power = 10
    attacks = 2
    name = "Black Numenoreans"


class Ent(Monster):
    health = 40
    armor = 14
    accuracy = 5
    power = 18
    damage_type = "smash"
    name = "Ents"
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
    name = "Ringhwraiths"


class Dunedain(Monster):
    health = 15
    armor = 13
    accuracy = 7
    power = 8
    attacks = 2
    ranged = True
    name = "Dunedain"
