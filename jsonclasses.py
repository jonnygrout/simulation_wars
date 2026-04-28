import json
import random

with open("creatures.json", "r") as cre_file:
    cre_dict = json.load(cre_file)

def inherit(creature, data):
    inher = []
    cre = data[creature]
    inher.append(cre)
    while True:
        if cre["aainherits"]:
            cre = data[cre["aainherits"]]
            inher.append(cre)
        else:
            break
    inher.reverse()
    cre = {}
    for x in inher:
            cre |= x
    return cre

class Monster():
    def __init__(self, dictc):
        if dictc["final"] is True:
            self.health = dictc["health"] + random.randint(round(-dictc["health"]/3.7), round(dictc["health"]/3.7))
        else:
            self.health = dictc["health"]
        self.armor = dictc["armor"]
        self.accuracy = dictc["accuracy"]
        self.power = dictc["power"]
        self.attacks = dictc["attacks"]
        self.kills = dictc["kills"]
        self.name = dictc["name"]
        self.ranged = dictc["ranged"]
        self.damage_type = dictc["damage_type"]
        self.resist = dictc["resist"]
        self.weak_to = dictc["weak_to"]
        self.value = dictc["value"]
        self.speed = dictc["speed"]
        self.attacked = dictc["attacked"]
        self.attack_counter = dictc["attack_counter"]
        self.max_health = dictc["health"]
        self.attack_speed = 1/self.attacks
        self.xp = 0
        self.level = round(self.value/3000, -1)
    def __repr__(self):
        return self.name
    
all_creatures = ["HighElfCaptain", "HighElfSwords", "HighElfSpear", "HighElfBow", "HighElfCavalry", "WoodElfCaptain", "WoodElfSwords", "WoodElfBow", "MountainDwarfCaptain", "MountainDwarfAxe", "MountainDwarfShield", "MountainDwarfChariot",
                 "MountainDwarfCrossbow", "VolcanoDwarfCaptain", "VolcanoDwarfBroadsword", "MordorOrcCaptain", "MordorOrcSword", "MordorOrcSpear", "MordorOrcBow", "MordorOrcWarg", "UrukHaiCaptain", "UrukHaiSword", "UrukHaiSpear", "UrukHaiCrossbow",
                 "UrukHaiWarg", "GoblinCaptain", "GoblinSword", "GoblinBow", "GondorianCaptain", "GondorianSword", "GondorianSpear", "GondorianBow", "NumenoreanCaptain", "NumenoreanSword", "NumenoreanSpear", "NumenoreanBow", "NumenoreanCavalry",
                 "RohirrimCaptain", "Rohirrim", "TrollCaptain", "MountainTroll", "HillTroll", "CaveTroll", "BlackNumenoreanCaptain", "BlackNumenoreanSword", "BlackNumenoreanBow", "EntCaptain", "Ent", "HaradrimCaptain", "HaradrimSword", "HaradrimSpear",
                "HaradrimBow", "HaradrimMumakil","RingWraithCaptain", "Nazgul", "NazgulMounted", "DunedainCaptain", "DunedainSword", "DunedainBow"]