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
    
class Goblin(Monster):
    health = 7
    armor = 11
    accuracy = 2
    power = 3
    name = "Goblin"
    
class Troll(Monster):
    health = 20
    armor = 14
    accuracy = 4
    power = 15
    name = "Troll"
    damage_type = "smash"

class Knight(Monster):
    health = 15
    armor = 16
    accuracy = 8
    power = 8
    name = "Helmed Horror"

class Man(Monster):
    health = 10
    armor = 13
    accuracy = 3
    power = 7
    name = "Man"

class Custom(Monster):
    def __init__(self, shealth, sarmor, saccuracy, spower, sattacks, sname, sranged, sdam_type, sresist, sweak):
        self.health = shealth
        self.armor = sarmor
        self.accuracy = saccuracy
        self.power = spower
        self.attacks = sattacks
        self.name = sname
        self.ranged = sranged
        self.kills = 0
        self.damage_type = sdam_type
        self.resist = sresist
        self.weak_to = sweak
















