def missing_synergies(unit_abilities, synergies) -> list[list[str]]:
    """
    Returns synergies where the unit has EXACTLY ONE
    of the required abilities.
    """

    try:
        owned = set(unit_abilities.keys())
    except AttributeError:
        owned = set(unit_abilities)

    result = []

    for synergy in synergies:
        abilities = list(synergy)

        matches = sum(
            1 for ability in abilities
            if ability in owned
        )

        if matches == 1:
            result.append(abilities)

    return result

ABILITY_SYNERGIES = {
    # -----------------------------
    # BURST DAMAGE
    # -----------------------------
    frozenset(("headhunter", "execute", "assassinate")): {
        "assassination_mastery_bonus": 0.25,
    },
    frozenset(("crit", "execute")): {
        "crit_multiplier_bonus": 0.15
    },
    frozenset(("double_strike", "crit")): {"extra_attack_chance_bonus": 0.1},
    frozenset(("headhunter", "assassinate")): {"priority_damage_bonus": 0.1},
    frozenset(("hunter", "execute")): {"execute_threshold_bonus": 0.1},
    frozenset(("pierce", "crit")): {"armor_ignore_bonus": 1.5},
    frozenset(("assassinate", "crit")): {
        "assassin_crit_bonus": 0.25,
    },
    frozenset(("assassinate", "execute")): {
        "execution_bonus": 0.1,
    },
    frozenset(("duelist", "charge")): {
        "opening_burst_bonus": 0.2,
    },
    frozenset(("shock-charge", "charge")): {
            "charging_bonus": 2,
        },
    frozenset(("berserk", "charge")): {
        "momentum_bonus": 1,
    },
    frozenset(("revenge", "unyielding")): {
        "last_stand_bonus": 2,
    },
    # -----------------------------
    # CROWD CONTROL
    # -----------------------------
    frozenset(("charge", "berserk", "revenge")): {
        "rage_momentum_bonus": 0.2,
    },
    frozenset(("dread", "fear", "terror")): {
        "ultra_fear": 0.2,
    },
    frozenset(("stun", "fear")): {"control_chance_bonus": 0.08},
    frozenset(("terror", "dread")): {"mass_control_bonus": 0.2},
    frozenset(("slow", "cripple")): {"debuff_stack_bonus": 1},
    frozenset(("banner", "warcry")): {
        "command_bonus": 0.6,
    },
    frozenset(("heal_army", "warcry")): {
        "inspire_bonus": 2,
    },
    frozenset(("banner", "shieldwall")): {
        "formation_defense_bonus": 0.7,
    },
    frozenset(("banner", "fortify")): {
        "discipline_bonus": 0.7,
    },
    frozenset(("fear", "dread")): {
        "terror_duration_bonus": 0.7,
    },
    frozenset(("formation_break", "terror")): {
        "rout_bonus": 1.5,
    },
    frozenset(("explode", "terror")): {
        "death_terror_bonus": 2,
    },
    frozenset(("splash", "chain_attack")): {
        "cascade_bonus": 0.08,
    },
    # -----------------------------
    # TANK / FRONTLINE
    # -----------------------------
    frozenset(("block", "fortify", "shieldwall")): {
        "immovable_bonus": 0.15,
    },
    frozenset(("unyielding", "regenerate", "reincarnate")): {
        "undying_bonus": 0.25,
    },
    frozenset(("block", "shieldwall")): {"block_bonus": 0.1},
    frozenset(("unyielding", "regenerate")): {"survival_heal_bonus": 1.5},
    frozenset(("thorns", "revenge")): {"revenge_power_bonus": 1},
    frozenset(("shieldwall", "warcry")): {"frontline_buff_bonus": 1},
    frozenset(("fortify", "shieldwall")): {
        "fortification_bonus": 1,
    },
    frozenset(("fortify", "block")): {
        "fortified_block_bonus": 0.08,
    },
    frozenset(("deflect", "shieldwall")): {
        "anti_ranged_bonus": 0.12,
    },
    frozenset(("reincarnate", "regenerate")): {
        "rebirth_health_bonus": 3,
    },
    # -----------------------------
    # CLEAVE / AOE
    # -----------------------------
    frozenset(("cleave", "splash")): {"cleave_targets_bonus": 2},
    frozenset(("cleave", "berserk")): {"berserk_attack_bonus": 1},
    frozenset(("explode", "splash")): {"explosion_radius_bonus": 3},
    frozenset(("formation_break", "fear")): {"formation_panic_bonus": 2},
    # -----------------------------
    # SUSTAIN / SNOWBALL
    # -----------------------------
    frozenset(("formation_break", "shieldwall", "warcry", "banner")): {
                "warlord": 0.1,
            },
    frozenset(("heal_army", "formation_break", "shieldwall", "warcry", "banner")): {
            "master_warlord": 0.15,
        },
    frozenset(("lifesteal", "crit")): {"lifesteal_multiplier_bonus": 0.1},
    frozenset(("lifesteal", "berserk")): {"berserk_heal_bonus": 1},
    frozenset(("soul_harvest", "regenerate")): {"kill_heal_bonus": 1},
    frozenset(("revenge", "berserk")): {"rage_scaling_bonus": 0.5},
    frozenset(("heal_army", "heal_elite")): {"healing_power_bonus": 1.5},
    # -----------------------------
    # ELITE / DUELIST
    # -----------------------------
    frozenset(("armor_break", "cripple", "slow")): {
            "master_debuff": 1.5,
        },
    frozenset(("duelist", "focus", "headhunter")): {
        "master_duelist_bonus": 0.2,
    },
    frozenset(("duelist", "headhunter")): {"elite_damage_bonus": 0.15},
    frozenset(("duelist", "focus")): {"duelist_accuracy_bonus": 1.5},
    frozenset(("hunter", "headhunter")): {"wounded_target_bonus": 0.1},
    # -----------------------------
    # DISRUPTION
    # -----------------------------
    frozenset(("formation_break", "chain_attack")): {"chain_target_bonus": 1},
    frozenset(("chain_attack", "double_strike")): {"combo_attack_bonus": 0.1},
    frozenset(("armor_break", "pierce")): {"armor_shred_bonus": 2},
}
