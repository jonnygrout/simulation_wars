class goblin:
    health = 7
    armor = 11
    accuracy = 2
    power = 3
    attacks = 1
    kills = 0
    name = "Goblin"
    ranged = False
    ranged = False
    def __repr__(self):
        return "Goblin"
    
class troll:
    health = 20
    armor = 14
    accuracy = 4
    power = 15
    attacks = 1
    kills = 0
    name = "Troll"
    ranged = False
    def __repr__(self):
        return "Troll"
    
class helmed_horror:
    health = 15
    armor = 16
    accuracy = 8
    power = 8
    attacks = 1
    kills = 0
    name = "Helmed Horror"
    ranged = False
    def __repr__(self):
        return "Helmed Horror"

class man:
    health = 10
    armor = 13
    accuracy = 3
    power = 7
    attacks = 1
    kills = 0
    name = "Man"
    ranged = False
    def __repr__(self):
        return "Man"

class custom:
    def __init__(self, shealth, sarmor, saccuracy, spower, sattacks, sname, sranged):
        self.health = shealth
        self.armor = sarmor
        self.accuracy = saccuracy
        self.power = spower
        self.attacks = sattacks
        self.name = sname
        self.ranged = sranged
        self.kills = 0
    ranged = False
    def __repr__(self):
        return f"{self.name}"