from pathlib import Path
from simwars.paths import DATA_DIR
from simwars.data.synergies import ABILITY_SYNERGIES
from collections import defaultdict
from itertools import combinations

low_power = ["assassinate", "disengage", "focus", "headhunter", "duelist",
    "chain_attack", "armor_break", "cripple", "revenge", "terror",
    "stun", "double_strike", "pierce", "execute", "crit", "dread", "charge"]

medium_power = ["soul_harvest", "thorns", "berserk", "block", "fear",
    "lifesteal", "shieldwall", "slow", "unyielding", "hunter", "deflect"]

high_power = ["cleave", "reincarnate", "explode", "splash"]

extreme_power = ["regenerate", "formation_break", "warcry"]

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

crowd_control_abilities = ["terror", "dread", "cleave", "explode", "splash", "formation_break"]
tough_abilities = ["disengage", "soul_harvest", "thorns", "block", "fear", "lifesteal", "shieldwall", "unyielding", "reincarnate", "regenerate", "fortify"]
damaging_abilities = ["duelist", "chain_attack", "revenge", "double_strike", "pierce", "crit", "berserk", "hunter", "warcry"]
assassin_abilities = ["assassinate", "headhunter", "soul_harvest", "disengage"]
crowd_control_factions = ["Ringwraith", "Troll", "Ents"]
tough_factions = ["Gondorian", "MountainDwarf", "UrukHai"]
damaging_factions = ["BlackNumenorean", "Eldar", "HighElf", "VolcanoDwarf", "WoodElf"]
assassin_factions = ["BlackNumenorean", "WoodElf", "Dunedain", "Ringwraith"]

def get_synergy_bonus(unit):
    bonuses = defaultdict(int)

    abilities = unit.abilities

    for pair in combinations(abilities, 2):
        effect = ABILITY_SYNERGIES.get(frozenset(pair))

        if effect:
            for k, v in effect.items():
                bonuses[k] += v

    return bonuses


def hero_powers(hero):
    hero_abilities = ["focus", "disengage", "duelist", "reincarnate", "warcry"]
    for x in hero_abilities:
        if x not in hero.abilities:
            hero.abilities[x] = 1
            hero.synergies = get_synergy_bonus(hero)
            return True
    return False