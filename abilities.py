import random

def apply_on_hit(attacker, target, damage, enemy_team):
    total_damage = damage

    # 🩸 LIFESTEAL
    if "lifesteal" in attacker.abilities:
        mul = 0.2
        if attacker.inherits == "Ringwraith":
            mul = 0.4
        heal = int(damage * mul)
        attacker.health += heal
        attacker.health = min(attacker.max_health, attacker.health)

    # ⚔️ CLEAVE (hits another enemy)
    if "cleave" in attacker.abilities and enemy_team:
        extra = random.choice(list(enemy_team))
        splash = int(damage * 0.5)
        extra.health -= splash

    # ⚡ STUN
    if "stun" in attacker.abilities:
        if random.random() < 0.2:
            target.stunned = True

    #Crit
    if "crit" in attacker.abilities:
        if random.random() < 0.25:
            damage *= 2

    return total_damage


def apply_on_turn_start(unit):
    if hasattr(unit, "stunned") and unit.stunned:
        unit.stunned = False
        return True   # skip turn
    return False