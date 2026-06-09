from simwars.model.monster import Monster
from simwars.paths import DATA_DIR
import json
from simwars.model.real_creatures import tier2, tier1
from simwars.model.nations import GOOD, EVIL
import random

commanding_abilities = ["banner", "shieldwall", "warcry"]

def team_recover() -> set[Monster]:
    try:
        with open(DATA_DIR / "saved_team.json") as f:
            team_data = json.load(f)
        team = set()
        for unit_data in team_data:
            team.add(Monster.from_dict(unit_data))
        return team
    except FileNotFoundError:
        print("No saved team found. Starting with an empty team.")
        return set()

def tribes_tension(team, tension_multiplier) -> set[Monster]:
    # make tier1s: elves get along better with eachother than dwarves,...
    # make allegences: good don't get along well with bad
    tension_level = 0
    tier2s = {x.inherits for x in team}
    tension_level += len(tier2s)
    tension_level = round(tension_level*1.5) if any(True for x in tier2s if x in GOOD) and any(True for x in tier2s if x in EVIL) else tension_level
    tension_level *= tension_multiplier
    tension_level = random.randint(round(tension_level*0.8), round(tension_level*1.2))
    command = 0
    for x in team:
        x_command = sum(x.abilities.get(y, 0) for y in commanding_abilities)
        if x_command >= 3:
            command += round(x_command/3, 2)
    tension_level -= command
    tension_level = max(round(tension_level), 0)
    hurt = [] if tension_level <= 0 else random.sample(list(team), tension_level)
    offended = [] if round(tension_level/3) <= 0 else random.sample(list(team), round(tension_level/3))
    for x in hurt:
        x.health = round(x.health*0.7)
        if x.health <= 0:
            team.remove(x)
    for x in offended:
        team.remove(x)
    if tension_level > 0:
        input(f"Your armies tension level is {tension_level}. You can decrease it by having fewer numbers of groups in your army (rohirrim, gondorians, mordor orcs,...), having more commanding leaders, resting your army, and making sure your armies ethics align.")
    if hurt:
        input(f"{hurt} were hurt in fights between groups.")
    if offended:
        input(f"{offended} left your army because of the fights between groups.")


def flanking(team):
    return 1.2

def testudo(team):
    for x in team:
        if x.ranged is False and random.random() < 0.93:
            if "deflect" in x.abilities:
                x.abilities["deflect"] += 1
            else:
                x.abilities["deflect"] = 1
    return 0.95

def wedge(team):
    for x in team:
        if x.ranged is False and random.random() < 0.9:
            x.power += 1
    return 0.95

def square(team):
    for x in team:
        if random.random() < 0.8:
            x.armor += 1
    return 0.8

def regular(team):
    return 1