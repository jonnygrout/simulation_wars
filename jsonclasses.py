import json 
import random

ABILITY_INFO = {

    # -------------------------
    # BURST DAMAGE
    # -------------------------
    "crit": "High burst chance to multiply damage.",
    "execute": "Deals finishing damage to low-health targets.",
    "double_strike": "Chance to gain extra attack actions.",
    "headhunter": "Deals bonus damage to highest-value enemy.",
    "assasinate": "May instantly target highest-value enemy.",
    "pierce": "Partially ignores enemy armor.",
    "hunter": "Deals more damage to wounded enemies.",

    # -------------------------
    # CONTROL / DEBUFFS
    # -------------------------
    "stun": "Chance to prevent enemy action.",
    "fear": "Chance to stun attacker and reduce damage.",
    "terror": "On death, stuns nearby enemies.",
    "dread": "On kill, mass-stuns enemy team.",
    "slow": "Reduces enemy accuracy.",
    "cripple": "Reduces enemy power.",
    "armor_break": "Reduces enemy armor.",
    "warcry": "Buffs nearby allies and removes stun.",

    # -------------------------
    # TANK / DEFENSE
    # -------------------------
    "shieldwall": "Boosts armor of nearby allies.",
    "unyielding": "May survive fatal blow with 1 HP.",
    "regenerate": "Heals over time.",
    "thorns": "Reflects damage to attackers.",

    # -------------------------
    # SUSTAIN / SNOWBALL
    # -------------------------
    "lifesteal": "Heals based on damage dealt.",
    "berserk": "May gain extra attacks when damaged.",
    "revenge": "Gains power when hit.",
    "soul_harvest": "Heals on kill.",
    "reincarnate": "Revives once at reduced health.",

    # -------------------------
    # AOE / CLEAVE
    # -------------------------
    "cleave": "Hits multiple enemies in a chain.",
    "splash": "Deals partial damage to nearby enemies.",
    "explode": "On death, damages nearby enemies.",
    "formation_break": "Randomly removes enemy units from larger formation.",

    # -------------------------
    # MOBILITY / TEMPO
    # -------------------------
    "chain_attack": "Chance to grant extra attack actions on kill.",
    "disengage": "Leaves frontline when low health.",

    # -------------------------
    # SPECIAL / ELITE
    # -------------------------
    "duelist": "Stronger when fighting small groups.",
    "focus": "Immune to stun.",
    "block": "Chance of reducing damage when hit.",
}

with open("creatures.json", "r") as cre_file:
    cre_dict = json.load(cre_file)

# Semi-permenent abilites (like armor_break or slow) are less imidiately damaging, but more annoying to face
# Value improvments(per 50 value): L1: crit:3.9, armor_break:1.6, slow:4.1, cripple:2.2
# block:5.1, stun:2.8 (more powerful against 'bosses'), execute:2.9, thorns: 9.6, berserk: 4.7, 
# fear:4.6, double_strike: 3.7, splash: 24.7, regenerate: 24.1, lifesteal: 1 (better for higher levels), cleave: 14.2,
# pierce:8, hunter:9.3, soul_harvest:4.7, reincarnate:16, chain_attack:8.2, terror:4.3, explode:38.3, assasinate:-0.6,
# dread:3.7, duelist:0, headhunter:12.5, unyielding:9.2, shieldwall:14.2, revenge:2.4, formation_break:10.9
# 0-4
L1_abilities = ["crit", "armor_break", "execute", "cripple", "stun", "double_strike", "focus", "terror", "assasinate", "terror", "duelist", "revenge"]
# 4.1-9
L2_abilities = ["block", "slow", "fear", "berserk", "disengage", "soul_harvest", "pierce", "chain_attack", "explode", "dread"]
# 9.1-17
L3_abilities = ["thorns", "cleave", "lifesteal", "reincarnate", "hunter", "head_hunter", "unyielding", "shieldwall", "formation_break"]
# 17+
L4_abilities = ["splash", "regenerate", "warcry"]

if __name__ == "__main__":
    print(L1_abilities+L2_abilities+L3_abilities+L4_abilities)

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

def Oliphaunt_advancement(oli):
    oli.is_hero = True
    if oli.level == 3:
        oli.name = "Young Oliphaunt"
    if oli.level == 6:
        oli.name = "Adolecent Oliphaunt"
    if oli.level == 9:
        oli.name = "Adult Oliphaunt"
    if oli.level == 12:
        oli.name = "Elder Oliphaunt"
    if oli.level == 15:
        oli.name = "Ancient Oliphaunt"
    if oli.level == 18:
        oli.name = "Transcendent Oliphaunt"

def hero_powers(hero):
    hero_abilities = ["focus", "disengage", "duelist", "reincarnate", "warcry"]
    for x in hero_abilities:
        if x not in hero.abilities:
            hero.abilities[x] = 1
            return True
    return False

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
        self.raw_value = data["value"]
        self.value = round(data["value"], -1)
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
        self.resist = data["resist"].copy()
        self.speed = 0
        self.weak_to = data["weak_to"].copy()
        self.xp = data["xp"]
        self.level = data["level"]
        for x in range(self.level-1):
            level_up(self)
        self.is_hero = False
        self.display_name = self.name
        self.abilities = data["abilities"].copy()
        self.stunned = False
        self.armor_total = self.armor
        self.accuracy_total = self.accuracy
        self.power_total = self.power
        self.chained = False
        self.first = False
        self.reincarnated = False
        self.stunned_duration = 0
        self.base_name = self.name

    def __repr__(self):
        return self.display_name if self.display_name else self.name

    def gain_xp(self, amount):
        self.xp += amount

        # simple leveling curve
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            level_up(self)

    def xp_to_next(self):
        return 13*(self.level**2) + 40*self.level + 65 + (self.value/5)

def level_up(unit):
    unit.level += 1

    # 🔥 ability unlocks (RARE but impactful)
    if unit.level in [4, 8, 12, 16, 20, 24, 28, 32, 36] if "Oliphaunt" not in unit.name else [2, 5, 8, 11, 14, 17, 20, 23, 26]:
        if unit.is_hero == True:
            hero_powers(unit)
        pool = L1_abilities+L2_abilities+L3_abilities+L4_abilities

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
                unit.abilities[random.choice(can_choose)] = 1
            else:
                #custom choose
                for x in ability_list_level:
                    if ability_level >= x:
                        can_choose += ability_list_level[x]
                can_choose = [x for x in can_choose if x in possible]
                while True and can_choose:
                    print(f"{unit.display_name} has these abilities: {unit.abilities}")
                    while True:
                        ability = input(f"What ability do you want {unit.display_name} to gain. \nHere are the options: {can_choose} ")
                        if ability == "?":
                            for x in can_choose:
                                print(f"{x}: {ABILITY_INFO[x]}")
                        else:
                            break
                    if ability in can_choose:
                        unit.abilities[ability] = 1
                        break
            
        


    # 🔥 scaling (tweak later)
    if unit.ranged == False:
        unit.max_health += max(round(unit.max_health * 0.17), 2)
        unit.health = unit.max_health
        unit.power += max(round(unit.power * 0.15), 1)
        if unit.level % 2 == 0:
            unit.armor += 1
            if unit.armor > 24:
                unit.armor = 24
        if unit.level % 2 == 1:
            unit.accuracy += 1
    else:
        unit.accuracy = max(round(unit.accuracy * 1.2), 1)
        unit.power += 1
        if unit.level % 2 == 0:
            unit.health += max(round(unit.max_health * 0.1), 2)
            unit.max_health = unit.health
    if "Oliphaunt" in unit.name:
        unit.name = Oliphaunt_advancement(unit)
    if unit.level % 4 == 0:
        unit.attacks += 1
    if unit.level == 4:
        unit.display_name = "Veteran " + unit.name
    if unit.level == 8:
        unit.display_name = "Epic " + unit.name
    if unit.level == 12:
        unit.display_name = "Elite " + unit.name
    if unit.level == 16:
        unit.display_name = "Legendary " + input(f"What do you want your {unit.display_name} to be called? ")
    unit.armor_total = unit.armor
    unit.accuracy_total = unit.accuracy
    unit.power_total = unit.power

    print(f"{unit.display_name} leveled up to {unit.level}!")

all_creatures = [x for x in cre_dict if cre_dict[x]["final"] == True]