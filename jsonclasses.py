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

class Monster:
    def __init__(self, data):
        self.inherits = data["aainherits"]
        self.name = data["name"]
        self.value = data["value"]
        self.armor = data["armor"]
        self.health = data["health"]
        self.max_health = data["health"]
        self.accuracy = data["accuracy"]
        self.power = data["power"]
        self.attacks = data["attacks"]
        self.ranged = data["ranged"]
        self.attack_counter = data["attack_counter"]
        self.attacked = data["attacked"]
        self.champion = data["champion"]
        self.damage_type = data["damage_type"]
        self.final = data["final"]
        self.kills = data["kills"]
        self.resist = data["resist"]
        self.speed = 0
        self.weak_to = data["weak_to"]
        self.xp = 0
        self.level = 1
        self.is_hero = False
        self.display_name = self.name
        self.abilities = []
        self.ability = data["ability"]
        if self.ability:
            self.abilities.append(self.ability)
        self.stunned = False

    def __repr__(self):
        return self.display_name if self.display_name else self.name

    def gain_xp(self, amount):
        self.xp += amount

        # simple leveling curve
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            self.level_up()

    def xp_to_next(self):
        return 5*(self.level**2) + 40*self.level + 65 + (self.value/10)

    def level_up(self):
        self.level += 1

        import random

def level_up(self, unit):
    unit.level += 1

    # 🔥 ability unlocks (RARE but impactful)
    while True:
        if unit.level in [4, 8, 12]:
            new_ability = random.choice([
                "lifesteal",
                "cleave",
                "stun",
                "crit"
            ])

        if new_ability not in unit.abilities:
            unit.abilities.append(new_ability)
            print(f"{getattr(unit,'display_name',unit.name)} gained {new_ability.upper()}!")
            break


    # 🔥 scaling (tweak later)
    if self.ranged == False:
        self.max_health += max(round(self.max_health * 0.3), 2)
        self.health = self.max_health
        self.power += max(round(self.power * 0.2), 1)
        if self.level % 2 == 0:
            self.armor += 1
        if self.level % 2 == 1:
            self.accuracy += 1
    else:
        self.accuracy = max(round(self.accuracy * 1.2), 1)
        self.power += 1
        if self.level % 2 == 0:
            self.health += 1
            self.max_health += 1
    if self.level % 4 == 0:
        self.attacks += 1
    if self.level == 4:
        self.display_name = "Veteran " + self.name
    if self.level == 8:
        self.display_name = "Elite " + self.name

    print(f"{self.name} leveled up to {self.level}!")
    
all_creatures = ["HighElfCaptain", "HighElfSwords", "HighElfSpear", "HighElfBow", "HighElfCavalry", "WoodElfCaptain", "WoodElfSwords", "WoodElfBow", "MountainDwarfCaptain", "MountainDwarfAxe", "MountainDwarfShield", "MountainDwarfChariot",
                 "MountainDwarfCrossbow", "VolcanoDwarfCaptain", "VolcanoDwarfBroadsword", "MordorOrcCaptain", "MordorOrcSword", "MordorOrcSpear", "MordorOrcBow", "MordorOrcWarg", "UrukHaiCaptain", "UrukHaiSword", "UrukHaiSpear", "UrukHaiCrossbow",
                 "UrukHaiWarg", "GoblinCaptain", "GoblinSword", "GoblinBow", "GondorianCaptain", "GondorianSword", "GondorianSpear", "GondorianBow", "NumenoreanCaptain", "NumenoreanSword", "NumenoreanSpear", "NumenoreanBow", "NumenoreanCavalry",
                 "RohirrimCaptain", "Rohirrim", "TrollCaptain", "MountainTroll", "HillTroll", "CaveTroll", "BlackNumenoreanCaptain", "BlackNumenoreanSword", "BlackNumenoreanBow", "EntCaptain", "Ent", "HaradrimCaptain", "HaradrimSword", "HaradrimSpear",
                "HaradrimBow", "HaradrimMumakil","RingWraithCaptain", "Nazgul", "NazgulMounted", "DunedainCaptain", "DunedainSword", "DunedainBow"]