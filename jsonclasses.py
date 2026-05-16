import json 
import random
import abilities_powerfulness as ap
from itertools import combinations
from collections import defaultdict


ABILITY_SYNERGIES = {

    # -----------------------------
    # BURST DAMAGE
    # -----------------------------

    frozenset(("crit", "execute")): {
        "crit_multiplier_bonus": 0.15,
        "execute_threshold_bonus": 0.05
    },

    frozenset(("double_strike", "crit")): {
        "extra_attack_chance_bonus": 0.1
    },

    frozenset(("headhunter", "assasinate")): {
        "priority_damage_bonus": 0.15
    },

    frozenset(("hunter", "execute")): {
        "execute_threshold_bonus": 0.1
    },

    frozenset(("pierce", "crit")): {
        "armor_ignore_bonus": 1.5
    },

    # -----------------------------
    # CROWD CONTROL
    # -----------------------------

    frozenset(("stun", "fear")): {
        "control_chance_bonus": 0.08
    },

    frozenset(("terror", "dread")): {
        "mass_control_bonus": 0.8
    },

    frozenset(("slow", "cripple")): {
        "debuff_stack_bonus": 1
    },

    # -----------------------------
    # TANK / FRONTLINE
    # -----------------------------

    frozenset(("block", "shieldwall")): {
        "block_bonus": 0.1
    },

    frozenset(("unyielding", "regenerate")): {
        "survival_heal_bonus": 1.5
    },

    frozenset(("thorns", "revenge")): {
        "revenge_power_bonus": 1
    },

    frozenset(("shieldwall", "warcry")): {
        "frontline_buff_bonus": 1
    },

    # -----------------------------
    # CLEAVE / AOE
    # -----------------------------

    frozenset(("cleave", "splash")): {
        "cleave_targets_bonus": 2
    },

    frozenset(("cleave", "berserk")): {
        "berserk_attack_bonus": 1
    },

    frozenset(("explode", "splash")): {
        "explosion_radius_bonus": 3
    },

    frozenset(("formation_break", "fear")): {
        "formation_panic_bonus": 2
    },

    # -----------------------------
    # SUSTAIN / SNOWBALL
    # -----------------------------

    frozenset(("lifesteal", "crit")): {
        "lifesteal_multiplier_bonus": 0.1
    },

    frozenset(("lifesteal", "berserk")): {
        "berserk_heal_bonus": 1
    },

    frozenset(("soul_harvest", "regenerate")): {
        "kill_heal_bonus": 1
    },

    frozenset(("revenge", "berserk")): {
        "rage_scaling_bonus": 0.5
    },

    # -----------------------------
    # ELITE / DUELIST
    # -----------------------------

    frozenset(("duelist", "headhunter")): {
        "elite_damage_bonus": 0.2
    },

    frozenset(("duelist", "focus")): {
        "duelist_accuracy_bonus": 2
    },

    frozenset(("hunter", "headhunter")): {
        "wounded_target_bonus": 0.15
    },

    # -----------------------------
    # DISRUPTION
    # -----------------------------

    frozenset(("formation_break", "chain_attack")): {
        "chain_target_bonus": 1
    },

    frozenset(("chain_attack", "double_strike")): {
        "combo_attack_bonus": 1
    },

    frozenset(("armor_break", "pierce")): {
        "armor_shred_bonus": 2
    },
}


bonus_keys = (
    "crit_multiplier_bonus",
    "execute_threshold_bonus",
    "cleave_targets_bonus",
    "lifesteal_multiplier_bonus",
    "control_chance_bonus",
    "debuff_stack_bonus",
    "extra_attack_chance_bonus",

    "priority_damage_bonus",
    "armor_ignore_bonus",
    "mass_control_bonus",
    "block_bonus",
    "survival_heal_bonus",
    "revenge_power_bonus",
    "frontline_buff_bonus",
    "berserk_attack_bonus",
    "explosion_radius_bonus",
    "formation_panic_bonus",
    "berserk_heal_bonus",
    "kill_heal_bonus",
    "rage_scaling_bonus",
    "elite_damage_bonus",
    "duelist_accuracy_bonus",
    "wounded_target_bonus",
    "chain_target_bonus",
    "combo_attack_bonus",
    "armor_shred_bonus",
)

def get_synergy_bonus(unit):
    bonuses = defaultdict(int)

    abilities = unit.abilities

    for pair in combinations(abilities, 2):
        effect = ABILITY_SYNERGIES.get(frozenset(pair))

        if effect:
            for k, v in effect.items():
                bonuses[k] += v

    return bonuses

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
    "charge": "Deal more damage every couple rounds.",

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
    "deflect": "Decreases ranged's ability to hit.",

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

low_power = ["assasinate", "disengage", "focus", "headhunter", "duelist",
    "chain_attack", "armor_break", "cripple", "revenge", "terror",
    "stun", "double_strike", "pierce", "execute", "crit", "dread", "charge"]

medium_power = ["soul_harvest", "thorns", "berserk", "block", "fear",
    "lifesteal", "shieldwall", "slow", "unyielding", "hunter", "deflect"]

high_power = ["cleave", "reincarnate", "explode", "splash"]

extreme_power = ["regenerate", "formation_break", "warcry"]

if __name__ == "__main__":
    print(low_power+medium_power+high_power+extreme_power)

def pick_abilities(ability_values, ability_level):
    chosen = []
    remaining = ability_level

    while len(chosen) < 2:

        # show ONLY affordable + unpicked abilities
        available = {
            ability: value
            for ability, value in ability_values.items()
            if value <= remaining and ability not in chosen
        }

        print("\nAvailable abilities:")
        for ability, value in available.items():
            print(f"{ability:<20} cost: {value:>5}")

        print(f"\nRemaining points: {remaining}")

        choice = input("Pick an ability (or ? or no): ")

        # guide print
        if choice == "?":
            print(ABILITY_INFO)
            continue

        if choice == "no":
            return chosen

        # invalid choice
        if choice not in available:
            print("Invalid or unaffordable ability.")
            continue

        cost = ability_values[choice]

        chosen.append(choice)
        remaining -= cost
        remaining = round(remaining, 1)

        print(f"Selected {choice}. Remaining: {remaining}")

        if remaining <= 0:
            break

    return chosen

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
    return oli.name

def teir2_maker(cre_dict):
    teir2 = set()
    for x in cre_dict:
        if cre_dict[x]["final"] == True:
            if cre_dict[x]["aainherits"] != None:
                teir2.add(cre_dict[x]["aainherits"])
    teir2.remove("HaradrimMumakil")
    return sorted(teir2)

def hero_powers(hero):
    hero_abilities = ["focus", "disengage", "duelist", "reincarnate", "warcry"]
    for x in hero_abilities:
        if x not in hero.abilities:
            hero.abilities[x] = 1
            hero.synergies = get_synergy_bonus(hero)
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

LEVEL_UP_DEFAULTS = {}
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
        self.weak_to = data["weak_to"].copy()
        self.xp = data["xp"]
        self.level = data["level"]
        for x in range(self.level-1):
            level_up(self, 1)
        self.is_hero = False
        self.display_name = self.name
        self.abilities = data["abilities"].copy()
        self.stunned = False
        self.max_armor = self.armor
        self.max_accuracy = self.accuracy
        self.max_power = self.power
        self.chained = False
        self.first = False
        self.reincarnated = False
        self.stunned_duration = 0
        self.base_name = self.name
        self.synergies = get_synergy_bonus(self)

    def __repr__(self):
        return self.display_name if self.display_name else self.name

    def gain_xp(self, amount, num_unit):
        self.xp += amount

        # simple leveling curve
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            level_up(self, num_unit)

    def xp_to_next(self):
        return 15*(self.level**2) + 41*self.level + 65 + (self.value/5)

def level_up(unit, num_unit):
    global LEVEL_UP_DEFAULTS
    unit.level += 1

    # 🔥 ability unlocks (RARE but impactful)
    if unit.level in [4, 8, 12, 16, 20, 24, 28, 32, 36] if "Oliphaunt" not in unit.name else [2, 5, 8, 11, 14, 17, 20, 23, 26]:
        if unit.is_hero == True:
            hero_powers(unit)
        ability_level = max(random.randint(0, 10) + unit.level*2 + unit.value/100, 16)
        ability_prices = {
        ability: round(value * 0.6*(unit.abilities.get(ability, 0)+1), 1)
        for ability, value in ap.ability_values.items()}
        can_choose = "focus"
        if unit.value < 300 and unit.level < 8 and num_unit < 5:
            #Auto choose of the highest level
            maxv = 0
            for x in ability_prices:
                if ability_level >= ability_prices[x] > maxv:
                    can_choose = x
            if can_choose in unit.abilities:
                unit.abilities[can_choose] += 1
            else:
                unit.abilities[can_choose] = 1
                unit.synergies = get_synergy_bonus(unit)
        else:
            #custom choose
            print(f"{unit.display_name} currently has {unit.abilities}")
            key = (unit.base_name, unit.level)

            # -----------------------------
            # Existing default
            # -----------------------------
            if key in LEVEL_UP_DEFAULTS:

                ad_abi = LEVEL_UP_DEFAULTS[key]

                print(f"Using saved upgrade: {ad_abi}")

            # -----------------------------
            # Manual choose
            # -----------------------------
            else:
                ad_abi = pick_abilities(
                    ability_prices,
                    ability_level
                )

                # -----------------------------
                # Ask to save if many exist
                # -----------------------------
                if num_unit >= 5:

                    save = input(
                        f"Save {ad_abi} as default for "
                        f"{unit.base_name} level {unit.level}? (y/n): "
                    ).lower()

                    if save == "y":
                        LEVEL_UP_DEFAULTS[key] = ad_abi
            for x in ad_abi:
                if x in unit.abilities:
                    unit.abilities[x] += 1
                else:
                    unit.abilities[x] = 1
                    unit.synergies = get_synergy_bonus(unit)
            
        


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
    unit.max_armor = unit.armor
    unit.max_accuracy = unit.accuracy
    unit.max_power = unit.power

    print(f"{unit.display_name} leveled up to {unit.level}!")

all_creatures = [x for x in cre_dict if cre_dict[x]["final"] == True]
teir2 = teir2_maker(cre_dict)
if __name__ == "__main__":
     print(teir2)