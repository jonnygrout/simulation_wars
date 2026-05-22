def missing_synergies(unit_abilities, synergies):
    """
    Returns synergies where the unit has EXACTLY ONE
    of the required abilities.

    """

    owned = set(unit_abilities.keys())

    result = []

    for synergy in synergies:
        abilities = list(synergy)

        # count how many abilities the unit has
        matches = sum(1 for ability in abilities if ability in owned)

        # exactly one ability present
        if matches == 1:
            result.append(abilities)

    return result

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

    frozenset(("headhunter", "assassinate")): {
        "priority_damage_bonus": 0.1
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
        "mass_control_bonus": 0.3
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
        "combo_attack_bonus": 0.1
    },

    frozenset(("armor_break", "pierce")): {
        "armor_shred_bonus": 2
    },
}