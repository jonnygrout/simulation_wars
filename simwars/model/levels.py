import simwars.data.abilities_powerfulness as ap
from simwars.data.synergies import ABILITY_SYNERGIES
import random
from simwars.model.ability_progression import get_synergy_bonus, hero_powers
from simwars.ui.pick_abilities import pick_abilities
from simwars.paths import DATA_DIR
import json

LEVEL_UP_DEFAULTS = {}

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

def tier2_maker(cre_dict):
    tier2 = set()
    for x in cre_dict:
        if cre_dict[x]["final"] == True:
            if cre_dict[x]["aainherits"] != None:
                tier2.add(cre_dict[x]["aainherits"])
    tier2.remove("HaradrimMumakil")
    return sorted(tier2)

def hero_powers(hero):
    hero_abilities = ["focus", "disengage", "duelist", "reincarnate", "warcry"]
    for x in hero_abilities:
        if x not in hero.abilities:
            hero.abilities[x] = 1
            hero.synergies = get_synergy_bonus(hero)
            return True
    return False

def level_up(unit, num_unit):
    global LEVEL_UP_DEFAULTS
    unit.level += 1

    # 🔥 ability unlocks (RARE but impactful)
    if unit.level in [4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44] if "Oliphaunt" not in unit.name else [2, 5, 8, 11, 14, 17, 20, 23, 26]:
        if unit.is_hero == True:
            hero_powers(unit)
        pickable_abilities = ap.ability_values
        with open(DATA_DIR / "faction_abilities.json", "r") as cre_file:
            cant = json.load(cre_file)
        cant_pick = cant[unit.inherits]
        for x in pickable_abilities:
            if x in cant_pick and x not in unit.abilities:
                del pickable_abilities[x]
        ability_level = max(random.randint(0, 5) + unit.level*2 + unit.value/100, 8)
        ability_prices = {
        ability: round(value * 0.6*(unit.abilities.get(ability, 0)+1), 1)
        for ability, value in pickable_abilities.items()}
        can_choose = "focus"
        if unit.value < 200 and num_unit < 3:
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
                    ability_level,
                    unit.abilities
                )

                # -----------------------------
                # Ask to save if many exist
                # -----------------------------
                if num_unit >= 3:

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
        unit.max_health += max(round(unit.max_health * 0.1), 2)
        unit.health = unit.max_health
        unit.power += min(max(round(unit.power * 0.1), 1), 15)
        if unit.level % 2 == 0:
            unit.armor += 1
            if unit.armor > 24:
                unit.armor = 24
        if unit.level % 3 == 1:
            unit.accuracy += 1
    else:
        unit.accuracy = max(round(unit.accuracy * 1.1), 1)
        unit.power += 1
        if unit.level % 3 == 0:
            unit.health += max(round(unit.max_health * 0.08), 2)
            unit.max_health = unit.health
    if "Oliphaunt" in unit.name:
        unit.name = Oliphaunt_advancement(unit)
    if unit.level % 5 == 0:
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



# -----------------------------
# MELEE PATHS
# -----------------------------

def level_crowd_control_melee(unit):
    # Focuses on raw power and health
    unit.max_health += max(round(unit.max_health * 0.13), 4)
    unit.health = unit.max_health

    unit.power += min(max(round(unit.power * 0.12), 2), 16)

    if unit.level % 3 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 22)

    if unit.level % 5 == 0:
        unit.attacks += 1

    if unit.level % 4 == 1:
        unit.accuracy += 1


def level_tough_melee(unit):
    # Focuses on armor and health
    unit.max_health += max(round(unit.max_health * 0.16), 5)
    unit.health = unit.max_health

    unit.power += min(max(round(unit.power * 0.05), 1), 9)

    if unit.level % 2 == 0:
        unit.armor += 2
        unit.armor = min(unit.armor, 28)

    if unit.level % 5 == 0:
        unit.attacks += 1

    if unit.level % 4 == 0:
        unit.accuracy += 1


def level_damaging_melee(unit):
    # Focuses on accuracy and attacks
    unit.max_health += max(round(unit.max_health * 0.07), 2)
    unit.health = unit.max_health

    unit.power += min(max(round(unit.power * 0.11), 2), 14)

    if unit.level % 2 == 1:
        unit.accuracy += 1

    if unit.level % 3 == 0:
        unit.attacks += 1

    if unit.level % 5 == 0:
        unit.attacks += 1

    if unit.level % 4 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 20)


# -----------------------------
# RANGED PATHS
# -----------------------------

def level_crowd_control_ranged(unit):
    # Focuses on damage and attacks
    unit.power += 2

    if unit.level % 2 == 0:
        unit.attacks += 1

    unit.accuracy = max(round(unit.accuracy * 1.07), 1)

    if unit.level % 3 == 0:
        unit.max_health += max(round(unit.max_health * 0.04), 1)
        unit.health = unit.max_health

    if unit.level % 5 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 12)


def level_damaging_ranged(unit):
    # Focuses on accuracy and attacks
    unit.accuracy = max(round(unit.accuracy * 1.15), 1)

    if unit.level % 2 == 1:
        unit.attacks += 1

    unit.power += 1

    if unit.level % 4 == 0:
        unit.max_health += max(round(unit.max_health * 0.05), 1)
        unit.health = unit.max_health

    if unit.level % 5 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 10)


def level_assassin_ranged(unit):
    # Focuses on damage and accuracy
    unit.accuracy = max(round(unit.accuracy * 1.18), 1)

    unit.power += max(round(unit.power * 0.14), 2)

    if unit.level % 3 == 0:
        unit.accuracy += 1

    if unit.level % 5 == 0:
        unit.attacks += 1

    if unit.level % 4 == 0:
        unit.max_health += max(round(unit.max_health * 0.03), 1)
        unit.health = unit.max_health

    if unit.level % 6 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 8)