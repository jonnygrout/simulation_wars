import random

def heal(team):
    team.heal_army(True)
    print("The shrine completely restores your army.")

def partial_heal(team):
    team.heal_army(False)
    print("The shrine restores the strength of your wounded warriors.")

def reduce_tension(team, amount):
    team.tension_multiplier *= amount
    print("Your warriors feel a profound sense of peace.")

def gain_gold(team, low, high):
    reward = random.randint(low, high)
    team.gold += reward
    print(f"The shrine grants you {reward:,} gold.")

def buff_power(team, amount):
    for unit in team.units:
        unit.max_power += amount
        unit.power += amount

    print(f"Every warrior gains +{amount} Power.")

def buff_armor(team, amount):
    for unit in team.units:
        unit.max_armor += amount
        unit.armor += amount

    print(f"Every warrior gains +{amount} Armor.")

def buff_accuracy(team, amount):
    for unit in team.units:
        unit.max_accuracy += amount
        unit.accuracy += amount

    print(f"Every warrior gains +{amount} Accuracy.")

def buff_heroes(team, power, armor):
    heroes = [
        unit for unit in team.units
        if "hero" in unit.tags
    ]

    if not heroes:
        print("The shrine's power finds no heroes to empower.")
        return

    for hero in heroes:
        hero.max_power += power
        hero.power += power
        hero.max_armor += armor
        hero.armor += armor
        hero.xp_multiplier += 0.1

    print(
        f"{len(heroes)} hero(es) are empowered: "
        f"+{power} Power and +{armor} Armor."
    )

def restore_heroes(team):
    heroes = [
        unit for unit in team.units
        if "hero" in unit.tags
    ]

    for hero in heroes:
        hero.health = hero.max_health

    print(f"{len(heroes)} hero(es) are completely restored.")

def buff_xp(team, amount):
    for unit in team.units:
        unit.xp_multiplier += amount

    print(f"Every warrior gains +{amount*100:.0f}% XP gain.")
