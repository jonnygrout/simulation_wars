from collections import Counter, defaultdict
import random
from simwars.model.monster import Monster
from dataclasses import dataclass
from typing import Optional
from textual.app import App

ARMY_BONUSES = {
    "honor_gaurd": {
        "requirements": {
            "hero": 1,
            "elite": 15,
        },
        "targets": ["hero", "elite"],
        "effects": {
            "health": 2,
            "accuracy": 1
        },
        "abilities": {
            "formation_break": 1,
            "disengage": 1,
        },
        "effect frequency": 0.5,
        "ability frequency": 0.3,
    },
    "heroic_charge": {
        "requirements": {
            "hero": 1,
            "heavy cavalry": 15,
        },
        "targets": ["heavy cavalry"],
        "effects": {
            "power": 2,
        },
        "abilities": {
            "charge": 1,
            "fear": 1,
        },
        "effect frequency": 0.3,
        "ability frequency": 0.15,
    },
    "vanguard": {
        "requirements": {
            "elite": 15,
            "commander": 3,
        },
        "targets": ["elite"],
        "effects": {
            "power": 2,
        },
        "abilities": {
            "focus": 1,
        },
        "effect frequency": 0.35,
        "ability frequency": 0.35,
    },
    "pike_and_shot": {
        "requirements": {
            "pikeman": 15,
            "crossbowman": 10,
        },
        "targets": ["pikeman", "crossbowman"],
        "effects": {
            "accuracy": 1,
            "power": 1.5
        },
        "abilities": {
            "armor_pierce": 1,
        },
        "effect frequency": 0.3,
        "ability frequency": 0.15,
    },
    "very_heavy_infantry_phalanx": {
        "requirements": {
            "pikeman": 20,
            "shieldbearer": 15,
        },
        "targets": ["pikeman", "shieldbearer"],
        "effects": {
            "armor": 1,
            "power": 1
        },
        "abilities": {
            "block": 1,
        },
        "effect frequency": 0.3,
        "ability frequency": 0.15
    },
    "siege_train": {
        "requirements": {
            "siege": 1,
            "shieldbearer": 10,
        },
        "targets": ["siege"],
        "effects": {
            "accuracy": 1,
            "power": 1,
        },
        "abilities": {"deflect": 1.5},
        "effect frequency": 0.8,
        "ability frequency": 0.8,
    },
    "heavy_infantry_phalanx": {
        "requirements": {
            "spearman": 15,
            "shieldbearer": 10,
        },
        "targets": ["spearman", "shieldbearer"],
        "effects": {
            "armor": 1,
        },
        "abilities": {
            "block": 1,
        },
        "effect frequency": 0.3,
        "ability frequency": 0.1
    },
    "shield_wall": {
        "requirements": {
            "shieldbearer": 10,
            "swordsman": 15,
        },
        "targets": ["shieldbearer", "swordsman"],
        "effects": {
            "armor": 1.3,
        },
        "abilities": {
            "block": 1,
        },
        "effect frequency": 0.2,
        "ability frequency": 0.08,
    },
    "double_envelopment": {
        "requirements": {
            "light cavalry": 20,
        },
        "targets": ["light cavalry"],
        "effects": {
            "accuracy": 2,
        },
        "abilities": {
            "hunter": 1,
        },
        "effect frequency": 0.3,
        "ability frequency": 0.15,
    },
    "cavalry_reserve": {
        "requirements": {
            "heavy cavalry": 15,
            "light cavalry": 10,
        },
        "targets": ["heavy cavalry", "light cavalry"],
        "effects": {
            "power": 1,
            "accuracy": 1,
        },
        "abilities": {
            "charge": 1,
        },
        "effect frequency": 0.25,
        "ability frequency": 0.15,
    },
    "missile_screen": {
        "requirements": {
            "archer": 15,
            "spearman": 10,
        },
        "targets": ["archer"],
        "effects": {
            "accuracy": 1,
        },
        "abilities": {"double_strike": 1},
        "effect frequency": 0.15,
        "ability frequency": 0.05,
    },
    "axe_wedge": {
        "requirements": {
            "axeman": 15,
            "commander": 2,
        },
        "targets": ["axeman"],
        "effects": {
            "power": 2,
            "accuracy": 1,
        },
        "abilities": {
            "formation_break": 1,
        },
        "effect frequency": 0.25,
        "ability frequency": 0.1,
    },
    "shieldbreaker_line": {
        "requirements": {
            "axeman": 15,
            "spearman": 10,
        },
        "targets": ["axeman", "spearman"],
        "effects": {
            "power": 1,
            "armor": 1,
        },
        "abilities": {
            "armor_break": 1,
        },
        "effect frequency": 0.25,
        "ability frequency": 0.12,
    },
    "ironbreakers": {
        "requirements": {
            "axeman": 15,
            "shieldbearer": 15,
            "elite": 5,
        },
        "targets": ["axeman", "shieldbearer", "elite"],
        "effects": {
            "armor": 2,
            "power": 1,
        },
        "abilities": {
            "block": 1,
            "formation_break": 1,
        },
        "effect frequency": 0.3,
        "ability frequency": 0.15,
    },
    "battle_line": {
        "requirements": {
            "spearman": 10,
            "swordsman": 15,
        },
        "targets": ["spearman", "swordsman"],
        "effects": {
            "armor": 1,
            "accuracy": 1,
        },
        "abilities": {},
        "effect frequency": 0.18,
        "ability frequency": 0,
    },
    "beast_stampede": {
        "requirements": {
            "beast": 15,
        },
        "targets": ["beast"],
        "effects": {
            "power": 2,
        },
        "abilities": {
            "charge": 1,
        },
        "effect frequency": 0.15,
        "ability frequency": 0.15,
    },
    "spear_block": {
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
        "effect frequency": 0.2,
        "ability frequency": 0.05
    },
    "sword_block": {
        "requirements": {
            "swordman": 20,
        },
        "targets": ["swordman"],
        "effects": {
            "health": 1,
        },
        "abilities": {},
        "effect frequency": 0.1,
        "ability frequency": 0
    },
    "pike_block": {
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
        "effect frequency": 0.2,
        "ability frequency": 0.05
    },
    "archer_block": {
        "requirements": {
            "archer": 20,
        },
        "targets": ["archer"],
        "effects": {
            "attacks": 1,
        },
        "abilities": {
            "dread": 1,
        },
        "effect frequency": 0.05,
        "ability frequency": 0.08
    },
    "crossbowman_block": {
        "requirements": {
            "crossbowman": 20,
        },
        "targets": ["crossbowman"],
        "effects": {
            "power": 1,
        },
        "abilities": {
            "armor_pierce": 1,
        },
        "effect frequency": 0.3,
        "ability frequency": 0.2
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
        "effect frequency": 0.2,
        "ability frequency": 0.2
    },
    "axe_block": {
        "requirements": {
            "axeman": 15,
        },
        "targets": ["axeman"],
        "effects": {
            "power": 1,
        },
        "abilities": {
            "armor_break": 1,
        },
        "effect frequency": 0.2,
        "ability frequency": 0.1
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


last_id = 0
        # Battlefield roles
#  = x.power/6 * x.attacks * x.accuracy/4 * sum([x.abilities[a] for a in x.abilities if a in ap.damaging_abilities]) * sum([x.abilities[a] for a in x.abilities if a in ap.crowd_control_abilities])

def tag_counts(units):
    counts = Counter()
    for unit in units:
        counts.update(unit.tags)
    return counts


@dataclass
class FormationChoice:
    name: str
    max_blocks: int = 0
    preview: Optional[list["Monster"]] = None

def available_formations(remaining: set["Monster"]):
    available = []

    for name in ARMY_BONUSES:

        temp_remaining = set(remaining)

        formation = FormationChoice(
            name=name,
            max_blocks=0,
            preview=None
        )

        while True:
            formation_units = build_formation(temp_remaining, name)

            if formation_units is None:
                break

            formation.max_blocks += 1

            if formation.preview is None:
                formation.preview = formation_units

            temp_remaining -= set(formation_units)

        if formation.max_blocks > 0:
            available.append(formation)

    return available


def build_formation(remaining: set[Monster], formation_name: str):
    """
    Returns a list of units forming ONE formation, or None if impossible.
    Uses backtracking so units with multiple tags are assigned optimally.
    """

    requirements = list(ARMY_BONUSES[formation_name]["requirements"].items())

    # Work on the hardest requirements first (fewest candidates).
    requirements.sort(
        key=lambda req: sum(req[0] in u.tags for u in remaining)
    )

    remaining = list(remaining)
    return search(requirements, remaining, [])

def search(requirements, available_units, chosen):

    # Finished every requirement
    if not requirements:
        return chosen

    # Solve the hardest requirement first.
    # Priority = smallest (available - needed)
    requirements = sorted(
        requirements,
        key=lambda req: (
            sum(req[0] in u.tags for u in available_units) - req[1],
            sum(req[0] in u.tags for u in available_units),
        )
    )

    tag, needed = requirements[0]
    remaining_requirements = requirements[1:]

    candidates = sorted(
    (u for u in available_units if tag in u.tags),
    key=lambda u: len(u.tags)
)

    if len(candidates) < needed:
        return None

    def choose(start, picked):

        if len(picked) == needed:

            new_available = [
                u for u in available_units
                if u not in picked
            ]

            result = search(
                remaining_requirements,
                new_available,
                chosen + picked,
            )

            if result is not None:
                return result

            return None

        for i in range(start, len(candidates)):

            result = choose(i + 1, picked + [candidates[i]])

            if result is not None:
                return result

        return None

    return choose(0, [])


def apply_formation(formation, formation_name):
    global last_id
    id = last_id + 1
    bonus = ARMY_BONUSES[formation_name]

    for unit in formation:

        unit.in_block = True
        unit.formation_id = (formation_name, id)

        for stat, value in bonus["effects"].items():

            if random.random() < bonus["effect frequency"]:
                setattr(unit, stat, getattr(unit, stat) + value)
                unit.stat_changes["block"][stat] += value

        for ability, level in bonus["abilities"].items():

            if random.random() < bonus["ability frequency"]:
                unit.add_ability(ability, level, temporary=True)
                unit.ability_changes["block"][ability] += level

def choose_formations(army, checking_all=False):

    remaining = {x for x in army if not x.in_block} if not checking_all else set(army)

    choose = False

    while True:

        # ✅ CACHE ONCE PER LOOP
        choices = available_formations(remaining)

        if not choices:
            break

        counts = tag_counts(remaining)

        print("\nRemaining units:")

        used_tags = sorted({
            tag
            for f in choices
            for tag in ARMY_BONUSES[f.name]["requirements"]
        })

        print(
            ", ".join(
                f"{tag}: {counts[tag]}"
                for tag in used_tags
            )
        )

        if not choose:
            choose = input(
                "Would you like to rearrange your current army's formations (y/n)? "
            ) == "y"

            if not choose:
                break

        # reset block state
        for x in army:
            x.in_block = False
            x.formation_id = (None, None)
            x.delete_bonus_change("block")

        print("\nAvailable formations:\n")

        for i, formation in enumerate(choices, 1):

            name = formation.name
            max_blocks = formation.max_blocks

            reqs = ", ".join(
                f"{amount} {tag}"
                for tag, amount in ARMY_BONUSES[name]["requirements"].items()
            )

            print(
                f"{i}. {name.replace('_',' ').title()} "
                f"(x{max_blocks}) [{reqs}]"
            )

        print("0. Done")

        try:
            choice = int(input("> "))
        except ValueError:
            print("please enter a number.")
            continue

        if not (0 <= choice <= len(choices)):
            print(f"please enter a whole number 0-{len(choices)}.")
            continue

        if choice == 0:
            break

        formation_choice = choices[choice - 1]

        name = formation_choice.name
        max_blocks = formation_choice.max_blocks

        ask = max_blocks > 1

        while ask:
            try:
                amount = int(
                    input(f"How many {name.replace('_',' ')} formations? (1-{max_blocks}) ")
                )

                if 1 <= amount <= max_blocks:
                    break

            except ValueError:
                print("STOP TRYING TO BREAK MY GAME!!")

        if not ask:
            amount = 1

        for _ in range(amount):

            formation = build_formation(remaining, name)

            apply_formation(formation, name)

            remaining -= set(formation)

        print(f"Created {amount} {name.replace('_',' ')} formation(s).")