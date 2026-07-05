import random

GOOD = [
    "Dunedain",
    "Gondorian",
    "Rohirrim",
    "Eorlingas",
    "HighElf",
    "WoodElf",
    "Eldar",
    "Numenorean",
    "Hobbits",
    "Edain"
]
EVIL = [
    "BlackNumenorean",
    "Goblin",
    "Southrons",
    "MordorOrc",
    "Ringwraith",
    "Troll",
    "UrukHai",
    "BlackBeast"
]

def regular(team, player_team=True):
    army = team if not player_team else team.units
    return army

def base_location(team, chokepoint=0, not_units=False, player_team=True):
    if player_team:
        team.chokepoint = chokepoint
        team.surprised = False
    army = team if not player_team else team.units
    if not_units:
        return None
    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.8
            unit.stat_mul_changes["location"]["power"] += 0.8
        if unit.ranged:
            unit.power *= 1.25
            unit.stat_mul_changes["location"]["power"] += 1.25
        if unit.ranged:
            unit.accuracy *= 1.25
            unit.stat_mul_changes["location"]["accuracy"] += 1.25
        if random.random() < 0.4:
            unit.add_ability("deflect", 1)
            unit.ability_changes["location"]["deflect"] += 1
        if random.random() < 0.08:
            unit.add_ability("formation_break", 1)
            unit.ability_changes["location"]["formation_break"] += 1

def buff_unit(team, type):
    for unit in team:
        if unit.inherits in type or unit.top_inherits in type:
            if random.random() < 0.25:
                unit.armor += 1
                unit.stat_changes["location"]["armor"] += random.randint(1, 2)
            if random.random() < 0.25:
                unit.power += 1
                unit.stat_changes["location"]["power"] += random.randint(1, 2)
            if random.random() < 0.25:
                unit.accuracy += 1
                unit.stat_changes["location"]["accuracy"] += random.randint(1, 2)
            if random.random() < 0.25:
                unit.health += 1
                unit.stat_changes["location"]["health"] += random.randint(1, 4)


def minas_tirith(team, player_team=True):
    base_location(team, 20, player_team=player_team)
    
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
    return army

def helms_deep(team, player_team=True):
    
    if player_team:
        team.chokepoint = 25
        team.surprised = False
        team.location_changes = {"chokepoint": 25}
    army = team if not player_team else team.units
    buff_unit(army, ["Eorlingas"])
    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.9
            unit.stat_mul_changes["location"]["power"] += 0.9
        if unit.ranged:
            unit.power *= 1.25
            unit.stat_mul_changes["location"]["power"] += 1.25
        if random.random() < 0.2:
            unit.add_ability("deflect", 1)
            unit.ability_changes["location"]["deflect"] += 1
        if random.random() < 0.08:
            unit.add_ability("formation_break", 1)
            unit.ability_changes["location"]["formation_break"] += 1
        if random.random() < 0.08:
            unit.add_ability("warcry", 1)
            unit.ability_changes["location"]["warcry"] += 1
    return army


def orthanc(team, player_team=True):
    base_location(team, 15, True, player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Uruk Hai", "Troll", "BlackBeast"])

    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.8
            unit.stat_mul_changes["location"]["power"] += 0.8
        if unit.ranged:
            unit.power *= 1.3
            unit.stat_mul_changes["location"]["power"] += 1.3
            unit.accuracy *= 1.3
            unit.stat_mul_changes["location"]["accuracy"] += 1.3
        if random.random() < 0.05:
            unit.add_ability("explode", 1.5)
            unit.ability_changes["location"]["explode"] += 1.5
    return army


def barad_dur(team, player_team=True):
    base_location(team, 15, True, player_team)
    army = team if not player_team else team.units
    buff_unit(army, EVIL)

    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.8
            unit.stat_mul_changes["location"]["power"] += 0.8
        if unit.ranged:
            unit.power *= 1.3
            unit.stat_mul_changes["location"]["power"] += 1.3
            unit.accuracy *= 1.3
            unit.stat_mul_changes["location"]["accuracy"] += 1.3
        if random.random() < 0.05:
            unit.add_ability("assassinate", 1)
            unit.ability_changes["location"]["assassinate"] += 1
        if random.random() < 0.05:
            unit.add_ability("fear", 1)
            unit.ability_changes["location"]["fear"] += 1
    return army


def dol_goldur(team, player_team=True):
    base_location(team, 30, True, player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Ringwraith", "Orc"])

    for unit in army:
        if "cavalry" in unit.tags:
            unit.power *= 0.9
            unit.stat_mul_changes["location"]["power"] += 0.9
        if unit.ranged:
            unit.power *= 1.15
            unit.stat_mul_changes["location"]["power"] += 1.15
        if random.random() < 0.05:
            unit.add_ability("fear", 1)
            unit.ability_changes["location"]["fear"] += 1
    return army


def kazad_dum(team, player_team=True):
    base_location(team, 10, False, player_team)
    army = team if not player_team else team.units
    buff_unit(army, ["Dwarf"])
    if player_team:
        team.gold *= 1.3
    for unit in army:
        if random.random() < 0.35:
            unit.add_ability("block", 0.6)
            unit.ability_changes["location"]["block"] += 0.6
    return army


def rivendel(team, player_team=True):
    return None

def gondolin(team, player_team=True):
    base_location(team, 20, player_team=player_team)
    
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
        if random.random() < 0.1:
            unit.add_ability("banner", 1)
            unit.ability_changes["location"]["banner"] += 1
        if random.random() < 0.5:
            unit.add_ability("deflect", 1)
            unit.ability_changes["location"]["deflect"] += 1
        if random.random() < 0.5:
            unit.accuracy *= 1.5
            unit.stat_mul_changes["location"]["accuracy"] += 1.5
        if random.random() < 0.5:
            unit.armor *= 1.5
            unit.stat_mul_changes["location"]["armor"] += 1.5

    return army

def black_gate(team, player_team=True):
    return None