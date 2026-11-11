from collections import Counter
import random
from simwars.model.monster import Monster
from dataclasses import dataclass
from simwars.paths import DATA_DIR
import json
from collections import defaultdict


with open(DATA_DIR / "army_formations.json") as cre_file:
    ARMY_BONUSES = json.load(cre_file)
with open(DATA_DIR / "factions/faction_formations.json") as cre_file:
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
    "charge cavalry",
    "ranged cavalry",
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

    # Build the tag index ONCE
    tag_index = defaultdict(set)

    for unit in remaining:
        for tag in unit.tags:
            tag_index[tag].add(unit)

    for name in ARMY_BONUSES:

        temp_remaining = set(remaining)

        formation = FormationChoice(name=name)

        while True:

            formation_units = build_formation(
                temp_remaining,
                name,
                tag_index
            )

            if formation_units is None:
                break

            formation.max_blocks += 1

            if formation.preview is None:
                formation.preview = formation_units

            temp_remaining.difference_update(formation_units)

        if formation.max_blocks:
            available.append(formation)

    return available



def build_formation(remaining: set[Monster], formation_name: str, tag_index=None):
    """
    Find one valid formation using bipartite matching.

    Each unit can fulfil only ONE requirement.
    Units with multiple tags can fulfil whichever requirement
    needs them most.
    """

    bonus = ARMY_BONUSES[formation_name]
    requirements = bonus["requirements"]
    faction_requirements = bonus.get("faction_requirements", {})

    units = list(remaining)

    # --------------------------------
    # Build candidate lists only once
    # --------------------------------

    candidates = {}

    for tag, needed in requirements.items():

        if isinstance(faction_requirements, dict):
            allowed = faction_requirements.get(tag)
        else:
            allowed = faction_requirements

        if isinstance(allowed, str):
            allowed = {allowed}
        else:
            allowed = set(allowed or ())

        pool = tag_index[tag] & remaining if tag_index is not None else units

        valid = [
            unit for unit in pool
            if (
                not allowed
                or unit.inherits in allowed
                or unit.top_inherits in allowed
            )
        ]

        if len(valid) < needed:
            return None

        candidates[tag] = valid

    # --------------------------------
    # Expand requirements into slots
    # --------------------------------

    slots = [
        tag
        for tag, needed in requirements.items()
        for _ in range(needed)
    ]

    # Hardest requirements first
    slots.sort(key=lambda tag: len(candidates[tag]))

    # --------------------------------
    # Bipartite matching
    # --------------------------------

    matched = {}

    def assign(slot, seen):

        tag = slots[slot]

        for unit in candidates[tag]:

            if unit in seen:
                continue

            seen.add(unit)

            previous = matched.get(unit)

            if previous is None or assign(previous, seen):

                matched[unit] = slot
                return True

        return False

    for slot in range(len(slots)):

        if not assign(slot, set()):
            return None

    return list(matched)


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

def can_finish(requirements, available_units, faction_requirements):

    for tag, needed in requirements:

        if isinstance(faction_requirements, dict):
            allowed = faction_requirements.get(tag)
        else:
            allowed = faction_requirements

        if isinstance(allowed, str):
            allowed = {allowed}
        elif allowed is None:
            allowed = set()
        else:
            allowed = set(allowed)

        count = 0

        for u in available_units:
            if tag not in u.tags:
                continue

            if allowed and (
                u.inherits not in allowed
                and u.top_inherits not in allowed
            ):
                continue

            count += 1

        if count < needed:
            return False

    return True