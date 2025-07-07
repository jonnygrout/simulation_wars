import random

class Monster:
    health = 10
    armor = 10
    accuracy = 0
    power = 6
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
    def __init__(self):
        self.health = random.randint(self.health-round(self.health/5), self.health+round(self.health/5))

class Elf(Monster):
    health = 18
    armor = 13
    attacks = 2
    power = 5
    accuracy = 8
    name = "Elves"


class HighElf(Elf):
    armor = 15
    power = 7
    name = "High Elves"


class WoodElf(Elf):
    ranged = True
    accuracy = 9
    name = "Wood Elves"


class Dwarf(Monster):
    health = 15
    armor = 14
    accuracy = 6
    power = 8
    name = "Dwarves"


class MountainDwarf(Dwarf):
    health = 18
    armor = 16
    name = "Mountain Dwarves"


class VolcanoDwarf(Dwarf):
    power = 10
    resist = ["fire"]
    name = "Volcano Dwarves"
    damage_type = "fire"


class Orc(Monster):
    health = 7
    armor = 11
    accuracy = 3
    name = "Orcs"


class MordorOrc(Orc): 
    armor = 13
    name = "Mordor Orcs"


class UrukHai(Orc):
    health = 9
    armor = 14
    accuracy = 5
    power = 7
    name = "Uruk Hai"


class Goblin(Orc):
    armor = 8
    health = 4
    power = 3
    accuracy = 0
    name = "Goblins"


class Gondorian(Monster):
    health = 8
    armor = 14
    accuracy = 5
    power = 6
    name = "Gondorians"


class Numenorean(Monster):
    health = 22
    armor = 15
    power = 9
    accuracy = 10
    attacks = 2
    name = "Numenoreans"


class Rohirim(Monster):
    health = 12
    armor = 13
    accuracy = 6
    power = 9
    name = "Rohirim"


class Troll(Monster):
    health = 45
    armor = 11
    accuracy = 8
    power = 12
    attacks = 2
    damage_type = "smash"
    name = "Trolls"


class BlackNumenorean(Monster):
    health = 20
    armor = 14
    accuracy = 11
    power = 12
    attacks = 2
    name = "Black Numenoreans"


class Ent(Monster):
    health = 50
    armor = 12
    accuracy = 10
    power = 14
    attacks = 3
    damage_type = "smash"
    name = "Ents"
    weak_to = ["fire"]


class Haradrim(Monster):
    health = 8
    armor = 12
    accuracy = 6
    power = 7
    name = "Haradrim"


class Ringwraith(Monster):
    health = 28
    armor = 17
    accuracy = 13
    power = 10
    attacks = 2
    damage_type = "necrotic"
    resist = ["smash", "stab", "slash"]
    name = "Ringhwraiths"


class Dunedain(Monster):
    health = 13
    armor = 13
    accuracy = 9
    power = 7
    attacks = 2
    ranged = True
    name = "Dunedain"
