from collections import Counter
import random
from simwars.model.monster import Monster
from dataclasses import dataclass
from simwars.paths import DATA_DIR
import json

with open(DATA_DIR / "army_formations.json") as cre_file:
    ARMY_BONUSES = json.load(cre_file)
with open(DATA_DIR / "faction_formations.json") as cre_file:
    faction_formations = json.load(cre_file)

for name, info in faction_formations.items():
    ARMY_BONUSES[name] = info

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
    preview: list[Monster] | None = None

def available_formations(remaining: set[Monster]):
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
    return search(requirements, remaining, [], ARMY_BONUSES[formation_name].get("faction_requirements", {}))

def search(requirements, available_units, chosen, faction_requirements):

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

    if isinstance(faction_requirements, dict):
        allowed_factions = faction_requirements.get(tag)
    else:
        allowed_factions = faction_requirements

    if isinstance(allowed_factions, str):
        allowed_factions = {allowed_factions}
    elif allowed_factions is None:
        allowed_factions = set()
    else:
        allowed_factions = set(allowed_factions)

    candidates = sorted(
        (
            u for u in available_units
            if tag in u.tags
            and (
                not allowed_factions
                or u.inherits in allowed_factions
                or u.top_inherits in allowed_factions
            )
        ),
        key=lambda u: len(u.tags),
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
                faction_requirements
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
        tags_list = [tag for tag in unit.tags]
        tags_list.append("all")
        if any(tag in bonus.get("targets", ["all"]) for tag in tags_list):
            for stat, value in bonus["effects"].items():

                if random.random() < bonus["effect frequency"]:
                    setattr(unit, stat, getattr(unit, stat) + value)
                    unit.stat_changes["block"][stat] += value

            for ability, level in bonus["abilities"].items():

                if random.random() < bonus["ability frequency"]:
                    unit.add_ability(ability, level)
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
