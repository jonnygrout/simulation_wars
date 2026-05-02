import json
import random

with open("creatures.json", "r") as cre_file:
    cre_dict = json.load(cre_file)

L1_abilities = ["crit", "armor_break", "slow", "cripple", "block"]
L2_abilities = ["stun", "execute", "thorns", "berserk"]
L3_abilities = ["fear", "double_strike", "splash", "regenerate"]
L4_abilities = ["lifesteal", "cleave"]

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

def build_full_cre_dict(raw_dict):
    full = {}

    for key in raw_dict:
        merged = inherit(key, raw_dict)

        # 🔥 ensure required defaults exist
        merged.setdefault("health", 0)
        merged.setdefault("armor", 0)
        merged.setdefault("accuracy", 0)
        merged.setdefault("power", 0)
        merged.setdefault("attacks", 1)
        merged.setdefault("value", 0)
        merged.setdefault("ability", None)
        merged.setdefault("name", key)

        full[key] = merged

    return full


cre_dict = build_full_cre_dict(cre_dict)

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
        self.xp = data["xp"]
        self.level = data["level"]
        for x in range(self.level-1):
            level_up(self)
        self.is_hero = False
        self.display_name = self.name
        self.abilities = []
        self.ability = data["ability"]
        if self.ability:
            for x in self.ability:
                self.abilities.append(x)
        self.stunned = False
        self.armor_total = self.armor
        self.accuracy_total = self.accuracy
        self.power_total = self.power
        self.first = False

    def __repr__(self):
        return self.display_name if self.display_name else self.name

    def gain_xp(self, amount):
        self.xp += amount

        # simple leveling curve
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            level_up(self)

    def xp_to_next(self):
        return 10*(self.level**2) + 40*self.level + 65 + (self.value/5)

def level_up(unit):
    unit.level += 1

    # 🔥 ability unlocks (RARE but impactful)
    if unit.level in [4, 8, 12, 16, 20]:

        pool = [
            "crit",
            "execute",
            "double_strike",
            "cleave",
            "splash",
            "armor_break",
            "cripple",
            "slow",
            "stun",
            "fear",
            "lifesteal",
            "regenerate",
            "block",
            "thorns",
            "berserk",
        ]

        possible = [a for a in pool if a not in unit.abilities]

        if possible:
            ability_level = random.randint(0, 100) + unit.level*4 + unit.value/100
            ability_list_level = {0: L1_abilities, 60: L2_abilities, 95: L3_abilities, 110: L4_abilities}
            can_choose = []
            if unit.value < 400 and unit.level < 10:
                #Auto choose of the highest level
                for x in ability_list_level:
                    if ability_level >= x:
                        can_choose = ability_list_level[x]
                unit.abilities.append(random.choice(can_choose))
            else:
                #custom choose
                for x in ability_list_level:
                    if ability_level >= x:
                        can_choose += ability_list_level[x]
                can_choose = [x for x in can_choose if x in possible]
                while True and can_choose:
                    ability = input(f"What ability do you want {unit.display_name} to gain. \nHere are the options: {can_choose} ")
                    if ability in can_choose:
                        unit.abilities.append(ability)
                        break
            
        


    # 🔥 scaling (tweak later)
    if unit.ranged == False:
        unit.max_health += max(round(unit.max_health * 0.2), 2)
        unit.health = unit.max_health
        unit.power += max(round(unit.power * 0.15), 1)
        if unit.level % 2 == 0:
            unit.armor += 1
            if unit.armor > 26:
                unit.armor = 26
        if unit.level % 2 == 1:
            unit.accuracy += 1
    else:
        unit.accuracy = max(round(unit.accuracy * 1.2), 1)
        unit.power += 1
        if unit.level % 2 == 0:
            unit.health += max(round(unit.max_health * 0.1), 2)
            unit.max_health = unit.health
    if unit.level % 4 == 0:
        unit.attacks += 1
    if unit.level == 4:
        unit.display_name = "Veteran " + unit.name
    if unit.level == 8:
        unit.display_name = "Elite " + unit.name
    if unit.level == 12:
        unit.display_name = "Legendary " + unit.name
    unit.armor_total = unit.armor
    unit.accuracy_total = unit.accuracy
    unit.power_total = unit.power

    print(f"{unit.name} leveled up to {unit.level}!")
    
all_creatures = ["HighElfCaptain", "HighElfSwords", "HighElfSpear", "HighElfBow", "HighElfCavalry", "WoodElfCaptain", "WoodElfSwords", "WoodElfBow", "MountainDwarfCaptain", "MountainDwarfAxe", "MountainDwarfShield", "MountainDwarfChariot",
                 "MountainDwarfCrossbow", "VolcanoDwarfCaptain", "VolcanoDwarfBroadsword", "MordorOrcCaptain", "MordorOrcSword", "MordorOrcSpear", "MordorOrcBow", "MordorOrcWarg", "UrukHaiCaptain", "UrukHaiSword", "UrukHaiSpear", "UrukHaiCrossbow",
                 "UrukHaiWarg", "GoblinCaptain", "GoblinSword", "GoblinBow", "GondorianCaptain", "GondorianCitadelGaurd", "GondorianSword", "GondorianSpear", "GondorianBow", "NumenoreanCaptain", "NumenoreanSword", "NumenoreanSpear", "NumenoreanBow", "NumenoreanCavalry",
                 "RohirrimCaptain", "Rohirrim", "TrollCaptain", "MountainTroll", "HillTroll", "CaveTroll", "BlackNumenoreanCaptain", "BlackNumenoreanSword", "BlackNumenoreanBow", "EntCaptain", "Ent", "HaradrimCaptain", "HaradrimSword", "HaradrimSpear",
                "HaradrimBow", "HaradrimMumakil","RingWraithCaptain", "Nazgul", "NazgulMounted", "DunedainCaptain", "DunedainSword", "DunedainBow"]