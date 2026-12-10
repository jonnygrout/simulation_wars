from simwars.model.monster import Monster
from simwars.paths import DATA_DIR
import json
from simwars.model.nations import GOOD, EVIL
import random

commanding_abilities = ["banner", "shieldwall", "warcry", "heal_army"]


def team_recover() -> set[Monster]:
    try:
        with open(DATA_DIR / "saved_team.json") as f:
            team_data = json.load(f)
        team = set()
        for unit_data in team_data:
            team.add(Monster.from_dict(unit_data, unit_data["id"], player_controlled=0))
        return team
    except FileNotFoundError:
        print("No saved team found. Starting with an empty team.")
        return set()

def tribes_tension(units, tension_multiplier, yes_print=True, extra_add=0) -> set[Monster]:
    if not units:
        return None
    tension_level = 0
    tier2s = {x.inherits for x in units}
    tension_level += len(tier2s)
    tension_level += extra_add
    tension_level *= 1.8 if any(True for x in tier2s if x in GOOD) and any(True for x in tier2s if x in EVIL) else 1
    tension_level *= 1 + 0.15*(len({x.top_inherits for x in units})-1)
    tension_level *= tension_multiplier
    tension_level = random.uniform(round(tension_level*0.8), round(tension_level*1.2))
    command = 0
    x_command = 0
    for x in units:
        if sum(x._abilities.get(y, 0) for y in x._abilities if y in commanding_abilities) >= 1 or "captain" in x.name.lower():
            x_command += sum(x._abilities.get(y, 0) for y in commanding_abilities)
        command += round(x_command/3, 1)
    if command:
        tension_level = round(tension_level/command, 1)
    if len(units) < 15:
        tension_level = tension_level*0.8
    if len(units) == 1:
        tension_level = 0.7
    tension_level = max(round(tension_level, 1), 0)
    hurt = [] if tension_level <= 1 else random.sample(list(units), min(round(tension_level-0.5), len(units)))
    offended = [] if round(tension_level/3.5) <= 1 else random.sample(list(units), min(round(tension_level/3.5)-1, len(units)))
    for x in hurt:
        x.health = round(x.health*0.7)
        if x.health <= 0:
            units.remove(x)
    for x in offended:
        if x.is_hero:
            offended.remove(x)
        else:
            units.remove(x)
    if yes_print:
        if tension_level >= 1:
            input(f"Your army's tension level is {tension_level}. You can decrease it by having fewer numbers of groups in your army (rohirrim, gondorians, mordor orcs,...), having more commanding leaders, resting your army, and making sure your armies ethics align.")
        if hurt:
            input(f"{hurt} were hurt in fights between groups.")
        if offended:
            input(f"{offended} left your army because of the fights between groups.")

formation_explanations = {"flanking": "Both armies are forced to engage with more units, leading to a quicker battle.", "testudo": "Units become resistant to ranged attack, slightly smaller front lines.",
                          "wedge": "Units do more damage, slightly smaller front lines", "square": "Units get an armor boost, and both armies are forced to engage with less units, leading to a longer battle."}

def flanking(team):
    print("Your army will now engage with the enemy more.")
    return 1.3

def testudo(team):
    print("Your army now will be resistant to ranged attack.")
    for x in team:
        if x.ranged is False:
            x.add_ability("deflect", 1)
            x.ability_changes["formation"]["deflect"] += 1
    return 0.95

def wedge(team):
    print("Your army will have increased power")
    for x in team:
        if x.ranged is False and random.random() < 0.5:
            x.stat_changes["formation"]["power"] += 1
            x.power += 1
    return 0.95

def square(team):
    print("Your army is more armored, and will engage with the enemy less.")
    for x in team:
        if random.random() < 0.6:
            x.stat_changes["formation"]["armor"] += 1
            x.armor += 1
    return 0.75

def regular(team):
    return 1

formation_dict = {
    "1": flanking,
    "2": testudo,
    "3": wedge,
    "4": square
}
