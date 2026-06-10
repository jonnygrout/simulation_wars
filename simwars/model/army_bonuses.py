from collections import Counter, defaultdict
import simwars.model.ability_progression as ap
import random

def ability_adder(unit, ability, value):
    if ability in unit.temp_abilities:
        unit.temp_abilities[ability] += value
    else:
        unit.temp_abilities[ability] = value

# army_bonuses.py

ARMY_BONUSES = {
    "spear block": {
        "requirements": {
            "spearman": 20,
        },
        "targets": ["spearman"],
        "effects": {
            "armor": 1,
        },
        "abilities": {
            "shieldwall": 1,
        },
        "effect frequency": 0.25,
        "ability frequency": 0.05
    },
    "pike block": {
        "requirements": {
            "pikeman": 20,
        },
        "targets": ["pikeman"],
        "effects": {
            "armor": 1,
            "power": 1
        },
        "abilities": {
            "shieldwall": 1,
        },
        "effect frequency": 0.25,
        "ability frequency": 0.05
    },
    "archer_volley": {
        "requirements": {
            "archer": 25,
        },
        "targets": ["archer"],
        "effects": {
            "attacks": 1,
        },
        "abilities": {
            "dread": 1,
        },
        "effect frequency": 0.15,
        "ability frequency": 0.1
    },
    "crossbowman_volley": {
        "requirements": {
            "crossbowman": 25,
        },
        "targets": ["crossbowman"],
        "effects": {
            "power": 1,
        },
        "abilities": {
            "armor_pierce": 1,
        },
        "effect frequency": 0.4,
        "ability frequency": 0.2
    },
    "heavy_infantry_phalanx": {
        "requirements": {
            "spearman": 10,
            "shieldbearer": 5,
        },
        "targets": ["spearman", "shieldbearer"],
        "effects": {
            "armor": 1,
        },
        "abilities": {
            "block": 1,
        },
        "effect frequency": 0.4,
        "ability frequency": 0.1
    },
    "cavalry_wing": {
        "requirements": {
            "heavy cavalry": 15,
        },
        "targets": ["heavy cavalry"],
        "effects": {
            "power": 1,
        },
        "abilities": {
            "charge": 1,
        },
        "effect frequency": 0.25,
        "ability frequency": 0.3
    },
}

UNIT_TAGS = [
    # Core troop types
    "spearman",
    "swordsman",
    "axeman",
    "pikeman",
    "archer",
    "crossbowman",
    "heavy cavalry",
    "light cavalry",
    "beast",

    # Battlefield roles
    "tank",
    "assassin",
    "duelist",
    "cleaver",
    "support",
    "leader",
    "disruptor",

    # Combat style
    "melee",
    "ranged",
    "shock",
    "elite",
    "swarm",

    # Formation roles
    "frontline",
    "bodyguard",

    # Damage specialties
    "anti_armor",
    "anti_cavalry",
    "anti_monster",
    "anti_infantry",
    "anti_ranged",
]


        
        # Battlefield roles
#  = x.power/6 * x.attacks * x.accuracy/4 * sum([x.abilities[a] for a in x.abilities if a in ap.damaging_abilities]) * sum([x.abilities[a] for a in x.abilities if a in ap.crowd_control_abilities])


def apply_army_bonuses(army):
    tag_counts = Counter()
    for unit in army:
        tag_counts.update(unit.tags)

    for bonus_name, bonus in ARMY_BONUSES.items():

        # --- check global requirement ---
        if not all(tag_counts.get(req, 0) >= count for req, count in bonus["requirements"].items()):
            continue

        input(f"You got the {bonus_name} army boost")

        # --- pool units by tag ---
        pools = defaultdict(list)

        for unit in army:
            for tag in bonus["targets"]:
                if tag in unit.tags:
                    pools[tag].append(unit)

        # --- track used units ---
        used_units = set()

        # --- compute number of full formations ---
        num_formations = float("inf")

        for req_tag, req_count in bonus["requirements"].items():
            available = [u for u in pools[req_tag] if u not in used_units]
            num_formations = min(num_formations, len(available) // req_count)

        if num_formations == float("inf") or num_formations <= 0:
            continue

        # --- build formations ---
        for _ in range(num_formations):

            formation = []

            # --- pull required units per tag ---
            for req_tag, req_count in bonus["requirements"].items():

                available = [
                    u for u in pools[req_tag]
                    if u not in used_units
                ]

                selected = available[:req_count]

                formation.extend(selected)

                for u in selected:
                    used_units.add(u)

            # --- apply effects to formation ---
            for unit in formation:

                # deterministic effects
                for stat, value in bonus["effects"].items():
                    setattr(unit, stat, getattr(unit, stat) + value)

                # frequency-based ability/stats
                for stat, value in bonus["effects"].items():
                    if random.random() < bonus["effect frequency"]:
                        setattr(unit, stat, getattr(unit, stat) + value)

                for ability, level in bonus["abilities"].items():
                    if random.random() < bonus["ability frequency"]:
                        ability_adder(unit, ability, level)