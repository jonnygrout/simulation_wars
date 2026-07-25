import random

title_priority = {"": 0, "Dragon-Slayer": 2}

def on_kill_titles(attacker, killed, a_team, k_team, battle):
    if "dragon" in killed.name.lower() and title_priority[killed.title] < title_priority["Dragon-Slayer"]:
        attacker.title = "Dragon-Slayer"
        attacker.display_name += " Dragon-Slayer"
        attacker.add_ability("dragon-slayer", value=max(round(attacker.level/2), 1))
        attacker.power *= 1.2
        attacker.max_power *= 1.2
        attacker.health *= 1.3
        attacker.max_health *= 1.3
    return None