import random

title_priority = {"": 0, "Dragon-Slayer": 2, "The Flaming": 1,  "The Assassin": 1, "Lightning Striker": 1.5, "Arrowstorm": 1, "The Survivor": 0.8}

def on_kill_titles(attacker, killed, a_team, k_team, battle):
    if "dragon" in killed.name.lower() and title_priority[killed.title] < title_priority["Dragon-Slayer"]:
        attacker.title = "Dragon-Slayer"
        attacker.display_name += " Dragon-Slayer"
        attacker.add_ability("dragon-slayer", value=max(round(attacker.level/2), 1))
        attacker.power *= 1.2
        attacker.max_power *= 1.2
        attacker.health *= 1.3
        attacker.max_health *= 1.3

    if "Trebuchet" in attacker.name and "burn" in killed.abilities and title_priority[killed.title] < title_priority["The Flaming"]:
        attacker.title = "The Flaming"
        attacker.display_name += " The Flaming"
        attacker.add_ability("splash")
        attacker.add_ability("burn", value=max(round(attacker.level/2), 1), ignore_max=True)
        attacker.add_ability("formation_break", value=max(round(attacker.level/2), 1), ignore_max=True)
        attacker.power *= 1.2
        attacker.max_power *= 1.2

def on_round_end_titles(unit, a_team, k_team, battle):
    if unit.has_attacked >= 10 and title_priority[unit.title] < title_priority["Lightning Striker"] and not unit.ranged:
        unit.title = "Lightning Striker"
        unit.display_name += " Lightning Striker"
        unit.add_ability("chain_attack", value=max(round(unit.level/2), 1), ignore_max=True)
        unit.accuracy *= 1.2
        unit.max_accuracy *= 1.2

    if unit.ranged and unit.has_attacked >= 7 and title_priority[unit.title] < title_priority["Arrowstorm"]:
        unit.title = "Arrowstorm"
        unit.display_name += " Arrowstorm"
        unit.add_ability("double_strike", value=max(round(unit.level/2), 1), ignore_max=True)
        unit.attacks += 1
        unit.max_attacks += 1

def on_battle_end_titles(unit, a_team, k_team, battle):
    if unit.assassinated > 20 and title_priority[unit.title] < title_priority["The Assassin"]:
        unit.title = "The Assassin"
        unit.display_name += " The Assassin"
        unit.add_ability("assassinate", value=max(round(unit.level/2), 1), ignore_max=True)
        unit.accuracy *= 1.2
        unit.max_accuracy *= 1.2

    if (unit.health > 0
        and unit.health <= unit.max_health * 0.05
        and title_priority[unit.title] < title_priority["The Survivor"]):
        unit.title = "The Survivor"
        unit.display_name += " The Survivor"
        unit.add_ability("dodge", value=max(round(unit.level / 4), 1))
        unit.add_ability("unyielding", value=max(round(unit.level / 4), 1))
        unit.health *= 1.2
        unit.max_health *= 1.2