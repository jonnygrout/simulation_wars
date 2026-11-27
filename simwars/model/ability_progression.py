from simwars.data.synergies import ABILITY_SYNERGIES
from collections import defaultdict
from itertools import combinations

bonus_keys = (
    "armor_ignore_bonus",
    "armor_shred_bonus",
    "berserk_attack_bonus",
    "berserk_heal_bonus",
    "block_bonus",
    "chain_target_bonus",
    "cleave_targets_bonus",
    "combo_attack_bonus",
    "control_chance_bonus",
    "crit_multiplier_bonus",
    "debuff_stack_bonus",
    "duelist_accuracy_bonus",
    "elite_damage_bonus",
    "execute_threshold_bonus",
    "explosion_radius_bonus",
    "extra_attack_chance_bonus",
    "formation_panic_bonus",
    "frontline_buff_bonus",
    "kill_heal_bonus",
    "lifesteal_multiplier_bonus",
    "mass_control_bonus",
    "priority_damage_bonus",
    "rage_scaling_bonus",
    "revenge_power_bonus",
    "survival_heal_bonus",
    "wounded_target_bonus",
    "anti_ranged_bonus",
    "assassin_crit_bonus",
    "cascade_bonus",
    "command_bonus",
    "death_terror_bonus",
    "discipline_bonus",
    "execution_bonus",
    "formation_defense_bonus",
    "fortification_bonus",
    "fortified_block_bonus",
    "healing_power_bonus",
    "inspire_bonus",
    "last_stand_bonus",
    "momentum_bonus",
    "opening_burst_bonus",
    "rebirth_health_bonus",
    "rout_bonus",
    "terror_duration_bonus",
)
bonus_keys = [key for inner_dict in ABILITY_SYNERGIES.values() for key in inner_dict.keys()]


crowd_control_abilities = [
    "terror",
    "dread",
    "cleave",
    "explode",
    "splash",
    "formation_break",
]
tough_abilities = [
    "disengage",
    "soul_harvest",
    "thorns",
    "block",
    "fear",
    "lifesteal",
    "shieldwall",
    "unyielding",
    "reincarnate",
    "regenerate",
    "fortify",
]
damaging_abilities = [
    "duelist",
    "chain_attack",
    "revenge",
    "double_strike",
    "pierce",
    "crit",
    "berserk",
    "hunter",
    "warcry",
]
assassin_abilities = ["assassinate", "headhunter", "soul_harvest", "disengage"]
crowd_control_factions = ["Ringwraith", "Troll", "Ents"]
tough_factions = ["Gondorian", "MountainDwarf", "UrukHai"]
damaging_factions = ["BlackNumenorean", "Eldar", "HighElf", "BelegostDwarf", "WoodElf"]
assassin_factions = ["BlackNumenorean", "WoodElf", "Dunedain", "Ringwraith"]


def get_synergy_bonus(unit):
    bonuses = defaultdict(int)

    abilities = unit._abilities

    # Check every possible combination of 2 or more abilities.
    for synergy_size in range(2, len(abilities) + 1):
        for combination in combinations(abilities, synergy_size):

            effect = ABILITY_SYNERGIES.get(frozenset(combination))

            if effect:
                for key, value in effect.items():
                    bonuses[key] += value

    return bonuses
