import json
import math
import random
from simwars.model.nations import EVIL
from simwars.paths import DATA_DIR

with open(DATA_DIR / "terrains.json") as f:
    terrains = json.load(f)

terrain_suitability = {
    "BlackBeast": ["Rough", "Mountain", "Desert"],

    "BlackNumenorean": ["Rough", "OpenPlains"],

    "Dunedain": ["Forest", "Rough", "RollingHills"],

    "Edain": ["OpenPlains", "RollingHills", "Forest"],

    "Eldar": ["Forest", "RollingHills"],

    "Ents": ["Forest", "DenseForest"],

    "Eorlingas": ["OpenPlains", "RollingHills"],

    "Goblin": ["Cave", "Mountain", "Rough"],

    "Gondorian": ["OpenPlains", "RollingHills"],

    "HighElf": ["Mountain", "Forest", "RollingHills"],

    "Hobbits": ["Forest", "RollingHills"],

    "Meteors": ["Volcanic"],

    "MordorOrc": ["Rough", "Volcanic", "Mountain"],

    "MountainDwarf": ["Mountain", "Cave", "Rough"],

    "Numenorean": ["OpenPlains", "RollingHills", "Mountain"],

    "Ringwraith": ["Rough", "Swamp", "OpenPlains"],

    "Southrons": ["Desert", "OpenPlains"],

    "Troll": ["Mountain", "Rough", "Cave"],

    "UrukHai": ["Rough", "OpenPlains", "Mountain"],

    "BelegostDwarf": ["Volcanic", "Mountain", "Cave"],

    "WildBeasts": ["Forest", "Rough", "Mountain"],

    "Wizard": ["Forest", "Mountain"],

    "WoodElf": ["DenseForest", "Forest", "RollingHills"],
}



def terrain_applier(team, terrain):
    mul_dict = terrains.get(terrain, {})
    for unit in team:
        for tag, mul in mul_dict.items():
            if tag in unit.tags:
                act_mul = round(math.sqrt(mul), 2)
                unit.power *= act_mul
                unit.stat_mul_changes["terrain"]["power"] *= act_mul
                unit.accuracy *= act_mul
                unit.stat_mul_changes["terrain"]["accuracy"] *= act_mul
        if terrain in terrain_suitability.get(unit.inherits, []):
            unit.power *= 1.1
            unit.stat_mul_changes["terrain"]["power"] *= 1.1
            unit.accuracy *= 1.1
            unit.stat_mul_changes["terrain"]["accuracy"] *= 1.1

def regular(team, player_team=True):
    army = team if not player_team else team.units
    return army

def base_location(team, chokepoint=0, not_units=False, player_team=True):
    if player_team:
        team.chokepoint = chokepoint
        team.surprised = False
        team.location_changes = {"chokepoint": chokepoint}
    army = team if not player_team else team.units
    if not_units:
        return None
    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.8
            unit.stat_mul_changes["location"]["power"] *= 0.8
        if unit.ranged:
            unit.power *= 1.2
            unit.stat_mul_changes["location"]["power"] *= 1.2
        if unit.ranged:
            unit.accuracy *= 1.15
            unit.stat_mul_changes["location"]["accuracy"] *= 1.15
        if random.random() < 0.5:
            unit.add_ability("deflect", 1)
            unit.ability_changes["location"]["deflect"] += 1
        if random.random() < 0.08:
            unit.add_ability("formation_break", 1)
            unit.ability_changes["location"]["formation_break"] += 1

def buff_unit(team, type):
    for unit in team:
        if unit.inherits in type or unit.top_inherits in type:
            if random.random() < 0.4:
                add = random.randint(1, 2)
                unit.armor += add
                unit.stat_changes["location"]["armor"] += add
            if random.random() < 0.3:
                add = random.randint(1, 2)
                unit.power += add
                unit.stat_changes["location"]["power"] += add
            if random.random() < 0.3:
                add = random.randint(1, 2)
                unit.accuracy += add
                unit.stat_changes["location"]["accuracy"] += add
            if random.random() < 0.3:
                add = random.randint(1, 4)
                unit.health += add
                unit.stat_changes["location"]["health"] += add

def fortress(team, player_team=True):
    base_location(team, 20, player_team=player_team)
    if player_team:
        team.tension_multiplier *= 0.8

def minas_tirith(team, player_team=True) -> tuple[set, int]:
    chokepoint = 15
    base_location(team, chokepoint, player_team=player_team)

    if player_team:
        team.tension_multiplier *= 0.7
        team.heal_ratio += 0.15
        team.location_changes = {"chokepoint": 15, "tension_multiplier": 0.7, "heal_ratio": 0.15}
    army = team if not player_team else team.units
    buff_unit(army, ["Westron Man", "Wizard"])
    for unit in army:
        if random.random() < 0.08:
            unit.add_ability("inspire", 1)
            unit.ability_changes["location"]["inspire"] += 1
    return army, chokepoint

def helms_deep(team, player_team=True) -> tuple[set, int]:
    chokepoint = 0
    if player_team:
        team.chokepoint = chokepoint
        team.surprised = False
        team.location_changes = {"chokepoint": 20}
    army = team if not player_team else team.units
    buff_unit(army, ["Eorlingas"])
    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.9
            unit.stat_mul_changes["location"]["power"] *= 0.9
        if unit.ranged:
            unit.power *= 1.2
            unit.stat_mul_changes["location"]["power"] *= 1.2
        if random.random() < 0.35:
            unit.add_ability("deflect", 1)
            unit.ability_changes["location"]["deflect"] += 1
        if random.random() < 0.08:
            unit.add_ability("formation_break", 1)
            unit.ability_changes["location"]["formation_break"] += 1
        if random.random() < 0.08:
            unit.add_ability("warcry", 1)
            unit.ability_changes["location"]["warcry"] += 1
    return army, chokepoint


def orthanc(team, player_team=True) -> tuple[set, int]:
    chokepoint = 15
    base_location(team, chokepoint, player_team=player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Uruk Hai", "Troll", "BlackBeast"])

    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.8
            unit.stat_mul_changes["location"]["power"] *= 0.8
        if unit.ranged:
            unit.power *= 1.15
            unit.stat_mul_changes["location"]["power"] *= 1.15
            unit.accuracy *= 1.1
            unit.stat_mul_changes["location"]["accuracy"] *= 1.1
        if random.random() < 0.05:
            unit.add_ability("explode", 1.5)
            unit.ability_changes["location"]["explode"] += 1.5
    return army, chokepoint


def barad_dur(team, player_team=True) -> tuple[set, int]:
    chokepoint = 15
    base_location(team, chokepoint, True, player_team)
    army = team if not player_team else team.units
    buff_unit(army, EVIL)

    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.8
            unit.stat_mul_changes["location"]["power"] *= 0.8
        if unit.ranged:
            unit.power *= 1.15
            unit.stat_mul_changes["location"]["power"] *= 1.15
            unit.accuracy *= 1.1
            unit.stat_mul_changes["location"]["accuracy"] *= 1.1
        if random.random() < 0.05:
            unit.add_ability("assassinate", 1)
            unit.ability_changes["location"]["assassinate"] += 1
        if random.random() < 0.05:
            unit.add_ability("fear", 1)
            unit.ability_changes["location"]["fear"] += 1
    return army, chokepoint


def dol_goldur(team, player_team=True) -> tuple[set, int]:
    chokepoint = 25
    base_location(team, chokepoint, True, player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Ringwraith", "Orc"])

    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.9
            unit.stat_mul_changes["location"]["power"] *= 0.9
        if unit.ranged:
            unit.power *= 1.15
            unit.stat_mul_changes["location"]["power"] *= 1.15
        if random.random() < 0.05:
            unit.add_ability("fear", 1)
            unit.ability_changes["location"]["fear"] += 1
    return army, chokepoint


def kazad_dum(team, player_team=True) -> tuple[set, int]:
    chokepoint = 10
    base_location(team, chokepoint, False, player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Dwarf"])
    if player_team:
        team.gold *= 1.3
        team.invested *= 1.5
    for unit in army:
        if random.random() < 0.35:
            unit.add_ability("block", 0.6)
            unit.ability_changes["location"]["block"] += 0.6
    return army, chokepoint


def rivendel(team, player_team=True) -> tuple[set, int]:
    chokepoint = 25
    base_location(team, chokepoint, player_team=player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Elf"])
    return army, chokepoint

def gondolin(team, player_team=True) -> tuple[set, int]:
    chokepoint = 15
    base_location(team, chokepoint, player_team=player_team)

    if player_team:
        team.tension_multiplier *= 0.5
        team.heal_ratio += 0.25
        team.location_changes = {"chokepoint": 20, "tension_multiplier": 0.5, "heal_ratio": 0.25}

    army = team if not player_team else team.units
    buff_unit(army, ["Elf", "Edain"])

    for unit in army:
        if random.random() < 0.1:
            unit.add_ability("inspire", 1)
            unit.ability_changes["location"]["inspire"] += 1
        if random.random() < 0.2:
            unit.add_ability("banner", 1)
            unit.ability_changes["location"]["banner"] += 1
        if random.random() < 0.6:
            unit.add_ability("deflect", 1.5)
            unit.ability_changes["location"]["deflect"] += 1
        if random.random() < 0.6:
            unit.accuracy *= 1.5
            unit.stat_mul_changes["location"]["accuracy"] *= 1.5
        if random.random() < 0.5:
            unit.armor *= 1.5
            unit.stat_mul_changes["location"]["armor"] *= 1.5
        if random.random() < 0.08:
            unit.attacks += 1
            unit.stat_changes["location"]["attacks"] += 1

    return army, chokepoint

def black_gate(team, player_team=True) -> tuple[set, int]:
    chokepoint = 30
    base_location(team, chokepoint, True, player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Ringwraith", "Orc"])

    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.9
            unit.stat_mul_changes["location"]["power"] *= 0.9
        if unit.ranged:
            unit.power *= 1.15
            unit.stat_mul_changes["location"]["power"] *= 1.15
        if random.random() < 0.05:
            unit.add_ability("fear", 1)
            unit.ability_changes["location"]["fear"] += 1
    return army, chokepoint

all_forts = [fortress, minas_tirith, helms_deep, orthanc, barad_dur, dol_goldur, kazad_dum, rivendel, gondolin, black_gate]

location_dict = {
    "Isengard": orthanc,
    "Gondor": minas_tirith,
    "Khazad-dum": kazad_dum,
    "Gondolin": gondolin,
    "Mordor": barad_dur,
    "None": fortress,
}

creature_fortresses = {
    "BlackBeast": [barad_dur, dol_goldur, black_gate],
    "BlackNumenorean": [barad_dur, minas_tirith, black_gate],
    "Dunedain": [minas_tirith],
    "Edain": [minas_tirith, gondolin],
    "Eldar": [rivendel, gondolin, dol_goldur],
    "Ents": [fortress],
    "Eorlingas": [helms_deep],
    "Goblin": [fortress, dol_goldur, orthanc],
    "Gondorian": [minas_tirith],
    "HighElf": [rivendel, gondolin],
    "Hobbits": [fortress],
    "Meteors": [fortress],
    "MordorOrc": [barad_dur, dol_goldur, black_gate, orthanc],
    "MountainDwarf": [kazad_dum],
    "Numenorean": [minas_tirith],
    "Ringwraith": [barad_dur, dol_goldur, black_gate],
    "Southrons": [black_gate],
    "Troll": [dol_goldur, orthanc, barad_dur],
    "UrukHai": [orthanc, barad_dur, black_gate],
    "BelegostDwarf": [kazad_dum],
    "WildBeasts": [fortress],
    "Wizard": [orthanc, rivendel],
    "WoodElf": [rivendel, fortress],
}

stronghold_dict = {
    "Isengard": "Orthanc",
    "Gondor": "Minas Tirith",
    "Khazad-dum": "Kazad-Dum",
    "Gondolin": "Gondolin",
    "Mordor": "Barad-Dur"
}
