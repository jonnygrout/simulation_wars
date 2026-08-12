import simwars.data.abilities_powerfulness as app
import random
import simwars.model.ability_progression as ap
from simwars.paths import DATA_DIR
import json
import copy
import unicodedata
from simwars.ui.abilities_ui import AbilityPicker

def remove_accents(text):
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))

LEVEL_UP_DEFAULTS = {}
HEROES = [
    "Húrin Thalion Lord of Dor-lómin",
    "Túrin Turambar Lord of Dor-Cúarthol",
    "Tuor Lord of the House of the Wing",
    "Beleg Strongbow",
    "King Fingolfin of the Noldor",
    "Glorfindel Golden-Flower",
    "Gil-galad",
    "Durin the Deathless",
    "Eorl the Young",
    "Helm Hammerhand",
    "Thorin Oakenshield",
    "Witch-King of Angmar",
    "Aragorn Telcontar",
    "Legolas Greenleaf",
    "King Thranduil of Mirkwood",
    "Fangorn",
    "Grond",
    "Rog Lord of the House of the Hammer",
    "Ecthelion Lord of the House of the Fountain",
    "Duilin Lord of the House of the Swallow",
    "Dáin Ironfoot",
    "Ar-Pharazôn the Golden",
    "Elendil the Tall",
    "Gothmog Lieutenant of Morgul",
    "Shelob Ungoliant-spawn",
    "Beorn Skinchanger",
    "Azog the Defiler"
]
with open(DATA_DIR / "names.json") as cre_file:
    names = json.load(cre_file)
with open(DATA_DIR / "sirnames.json") as cre_file:
    sirnames = json.load(cre_file)
with open(DATA_DIR / "titles.json") as cre_file:
    titles = json.load(cre_file)

def level_melee_unit(unit, print_text=True):
    level_dict = {"tough": 0, "crowd_control": 0, "damaging": 0}
    level_function_dict = {
        "tough": level_tough_melee,
        "crowd_control": level_crowd_control_melee,
        "damaging": level_damaging_melee,
    }
    level_dict["crowd_control"] += sum(
        [unit.base_abilities[x] for x in unit.base_abilities if x in ap.crowd_control_abilities]
    )
    level_dict["tough"] += sum(
        [unit.base_abilities[x] for x in unit.base_abilities if x in ap.tough_abilities]
    )
    level_dict["damaging"] += sum(
        [unit.base_abilities[x] for x in unit.base_abilities if x in ap.damaging_abilities]
    )
    level_dict["crowd_control"] += len([x for x in ap.crowd_control_factions if x == unit.inherits])
    level_dict["tough"] += len([x for x in ap.tough_factions if x == unit.inherits])
    level_dict["damaging"] += len([x for x in ap.damaging_factions if x == unit.inherits])
    best_path = max(level_dict, key=level_dict.get)
    best_path = level_function_dict[best_path]
    best_path(unit, print_text)


def level_ranged_unit(unit, print_text=True):
    level_dict = {"assassin": 0, "crowd_control": 0, "damaging": 0}
    level_function_dict = {
        "damaging": level_damaging_ranged,
        "assassin": level_assassin_ranged,
        "crowd_control": level_crowd_control_ranged,
    }
    level_dict["crowd_control"] += sum(
        [unit.base_abilities[x] for x in unit.base_abilities if x in ap.crowd_control_abilities]
    )
    level_dict["assassin"] += sum(
        [unit.base_abilities[x] for x in unit.base_abilities if x in ap.assassin_abilities]
    )
    level_dict["damaging"] += sum(
        [unit.base_abilities[x] for x in unit.base_abilities if x in ap.damaging_abilities]
    )
    level_dict["crowd_control"] += 2 * len(
        [x for x in ap.crowd_control_factions if x == unit.inherits]
    )
    level_dict["assassin"] += 2 * len([x for x in ap.assassin_factions if x == unit.inherits])
    level_dict["damaging"] += 2 * len([x for x in ap.damaging_factions if x == unit.inherits])
    best_path = max(level_dict, key=level_dict.get)
    best_path = level_function_dict[best_path]
    best_path(unit, print_text)


def namer(unit, print_text=True):
    global HEROES
    base_name = remove_accents(unit.base_name)
    if "Oliphaunt" in unit.name:
        unit.name = oliphaunt_advancement(unit)
        
    prefix = {
        4: "Veteran ",
        8: "Elite ",
        12: "Master ",
        16: "Epic ",
        20: "Legendary ",
        24: "Ancient ",
        28: "Mythic ",
    }

    if unit.level in prefix:
        unit.display_name = prefix[unit.level] + unit.name
        if any(title in unit.display_name for title in prefix.values()):
            unit.display_name = unit.display_name.replace(
                next(title for title in prefix.values() if title in unit.display_name), prefix[unit.level])

    if unit.is_hero is True:
        #Heros get custom names
        if unit.level == 20:
            old = unit.name
            unit.name = input(f"What do you want {unit.display_name} to be called? ")
            unit.display_name = unit.display_name.replace(
            next(title for title in prefix.values() if title in unit.display_name), prefix[unit.level]).replace(old, unit.name)
        if unit.level == 24:
            old = unit.name
            unit.name = unit.name + " "+input(f"What do you want {unit.display_name}'s sirname to be? ")
            unit.display_name = unit.display_name.replace(
            next(title for title in prefix.values() if title in unit.display_name), prefix[unit.level]).replace(old, unit.name)
        if unit.level == 28:
            unit.display_name = unit.display_name.replace(
            next(title for title in prefix.values() if title in unit.display_name), prefix[unit.level]) + " "+ input(f"What do you want {unit.display_name}'s title to be? ")

        return

    elif unit.level == 20 and unit.name not in HEROES:
        old = unit.name
        unit.name = random.choice(names.get(remove_accents(unit.inherits), names["GENERIC_NAMES"]))
        unit.display_name = unit.display_name.replace(
                    next(title for title in prefix.values() if title in unit.display_name), prefix[unit.level]).replace(old, unit.name)
        if print_text:
            print(f"{unit.base_name} has become {unit.display_name}")

    if unit.level == 24 and unit.name not in HEROES:
        old = unit.name
        unit.name = unit.name + " " + random.choice(sirnames.get(base_name, sirnames["GENERIC_SURNAMES"]))
        unit.display_name = unit.display_name.replace(
            next(title for title in prefix.values() if title in unit.display_name), prefix[unit.level]).replace(old, unit.name)

    if unit.level == 28:
        unit.display_name = unit.display_name.replace(
                    next(title for title in prefix.values() if title in unit.display_name), prefix[unit.level]) + " " + random.choice(titles.get(base_name, titles["GENERIC_TITLES"]))

    if unit.level == 35:
        unit.display_name += " " + random.choice(titles.get(base_name, titles["GENERIC_TITLES"]))
        


def oliphaunt_advancement(oli):
    oli.is_hero = True
    if oli.level == 3:
        oli.name = "Young Oliphaunt"
    if oli.level == 7:
        oli.name = "Adolecent Oliphaunt"
    if oli.level == 11:
        oli.name = "Adult Oliphaunt"
    if oli.level == 15:
        oli.name = "Elder Oliphaunt"
    if oli.level == 19:
        oli.name = "Ancient Oliphaunt"
    if oli.level == 22:
        oli.name = "Transcendent Oliphaunt"
    return oli.name


def hero_powers(hero) -> bool:
    hero_abilities = ["focus", "disengage", "duelist", "reincarnate", "warcry"]
    for x in hero_abilities:
        if x not in hero.base_abilities:
            hero.add_ability(x)
            return True
    return False


def level_up(unit, num_unit: int, print_text=True):
    global LEVEL_UP_DEFAULTS
    unit.level += 1

    if unit.is_hero:
        unit.xp_multiplier *= 1.08

    # 🔥 ability unlocks (RARE but impactful)
    oli = "Oliphaunt" in unit.name
    ability_gain_levels = unit.level % 3 if oli else unit.level % 4
    if ability_gain_levels == 0:
        if unit.is_hero is True:
            hero_powers(unit)
        with open(DATA_DIR / "faction_abilities.json") as cre_file:
            cant = json.load(cre_file)
        cant_pick = cant.get(unit.inherits, [])
        pickable_abilities = copy.copy(app.ability_values)
        for x in app.ability_values:
            if x in cant_pick and x not in unit._abilities:
                del pickable_abilities[x]
        ability_level = round(max(random.randint(0, 4) + unit.level * 3 + unit.value / 100, 7))
        ability_prices = {
            ability: round(value + 3 * (unit.base_abilities.get(ability, 0)), 1)
            for ability, value in pickable_abilities.items()
        }
        nono = []
        for x in ability_prices:
            if unit.base_abilities.get(x, 0) >= 5 or (x in ["splash", "cleave"] and unit.base_abilities.get(x, 0) >= 3):
                nono.append(x)
        for x in nono:
            ability_prices.pop(x)
        can_choose = "focus"
        if unit.value < 200 and num_unit < 3 and not print_text:
            # Auto choose of the highest level
            maxv = 0
            for x in ability_prices:
                if ability_level >= ability_prices[x] > maxv:
                    can_choose = x
            if can_choose in unit.abilities:
                unit.add_ability(can_choose, 1)
            else:
                unit.add_ability("crit", 1)
        elif print_text:
            # custom choose
            print(f"{unit.display_name} currently has {unit._abilities}")
            key = (unit.base_name, unit.level)

            # -----------------------------
            # Existing default
            # -----------------------------
            if key in LEVEL_UP_DEFAULTS:
                ad_abi = LEVEL_UP_DEFAULTS[key]

                print(f"Using saved upgrade: {ad_abi}")

                for x in ad_abi:
                    unit.add_ability(x)

            # -----------------------------
            # Manual choose
            # -----------------------------
            else:
                ad_abi = AbilityPicker(
                    new_ability_values=ability_prices,
                    ability_level=ability_level,
                    unit=unit
                )
                ad_abi.run()

                if ad_abi.make_default:
                    LEVEL_UP_DEFAULTS[key] = ad_abi.abilities

                for x in ad_abi.abilities:
                    unit.add_ability(x)


    # 🔥 scaling (tweak later)
    if unit.ranged is False:
        level_melee_unit(unit, print_text)
    else:
        level_ranged_unit(unit, print_text)
    if unit.unique_abilities and unit.level % random.randint(1, 2) == 0:
        for ability, level in unit.unique_abilities.items():
            unit.unique_abilities[ability] += 1
    namer(unit, print_text)
    unit.max_armor = unit.armor
    unit.max_accuracy = unit.accuracy
    unit.max_power = unit.power
    unit.max_attacks = unit.attacks


# -----------------------------
# MELEE PATHS
# -----------------------------


def level_crowd_control_melee(unit, print_t):
    # Focuses on raw power and health
    unit.max_health += min(max(round(unit.max_health * 0.1), 2), 10)
    unit.health = unit.max_health

    unit.power += min(max(round(unit.power * 0.08), 1), 5)

    if unit.level % 3 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 24)

    if unit.level % 7 == 0:
        unit.attacks += 1

    if unit.level % 5 == 1:
        unit.accuracy += 1

    if print_t:
        print(f"{unit.display_name} leveled up to {unit.level}! (crowd control)")


def level_tough_melee(unit, print_t):
    # Focuses on armor and health
    unit.max_health += min(max(round(unit.max_health * 0.13), 2), 10)
    unit.health = unit.max_health

    unit.power += min(max(round(unit.power * 0.04), 1), 3)

    if unit.level % 2 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 26)

    if unit.level % 7 == 0:
        unit.attacks += 1

    if unit.level % 5 == 0:
        unit.accuracy += 1
    if print_t:
        print(f"{unit.display_name} leveled up to {unit.level}! (tough)")


def level_damaging_melee(unit, print_t):
    # Focuses on accuracy and attacks
    unit.max_health += min(max(round(unit.max_health * 0.05), 1), 7)
    unit.health = unit.max_health

    unit.power += min(max(round(unit.power * 0.08), 1), 5)

    if unit.level % 2 == 1:
        unit.accuracy += 1

    if unit.level % 4 == 0:
        unit.attacks += 1

    if unit.level % 5 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 24)
    if print_t:
        print(f"{unit.display_name} leveled up to {unit.level}! (damaging)")


# -----------------------------
# RANGED PATHS
# -----------------------------


def level_crowd_control_ranged(unit, print_t):
    # Focuses on damage and attacks
    unit.power += min(max(round(unit.power * 0.08), 1), 5)

    if unit.level % 5 == 0:
        unit.attacks += 1

    unit.accuracy += min(max(round(unit.accuracy * 0.04), 1), 2)

    if unit.level % 4 == 0:
        unit.max_health += max(round(unit.max_health * 0.06), 1)
        unit.health = unit.max_health

    if unit.level % 6 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 22)
    if print_t:
        print(f"{unit.display_name} leveled up to {unit.level}! (crowd control)")


def level_damaging_ranged(unit, print_t):
    # Focuses on accuracy and attacks
    unit.accuracy += min(max(round(unit.accuracy * 0.09), 1), 2)

    if unit.level % 4 == 0:
        unit.attacks += 1

    if unit.level % 3 == 0:
        unit.power += 1

    if unit.level % 5 == 0:
        unit.max_health += max(round(unit.max_health * 0.05), 1)
        unit.health = unit.max_health

    if unit.level % 6 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 20)
    if print_t:
        print(f"{unit.display_name} leveled up to {unit.level}! (damaging)")


def level_assassin_ranged(unit, print_t):
    # Focuses on damage and accuracy
    unit.accuracy += min(max(round(unit.accuracy * 0.1), 1), 3)

    unit.power += min(max(round(unit.power * 0.1), 1), 3)

    if unit.level % 8 == 0:
        unit.attacks += 1

    if unit.level % 5 == 0:
        unit.max_health += max(round(unit.max_health * 0.03), 1)
        unit.health = unit.max_health

    if unit.level % 6 == 0:
        unit.armor += 1
        unit.armor = min(unit.armor, 20)
    if print_t:
        print(f"{unit.display_name} leveled up to {unit.level}! (assassin)")
