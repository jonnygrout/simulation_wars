import random

def apply_on_hit(attacker, target, damage, enemy_team, dead, is_cleave=False):

    # 🩸 LIFESTEAL
    if "lifesteal" in attacker.abilities:
        mul = 0.25
        if attacker.inherits == "Ringwraith":
            mul = 0.4
        heal = int(damage * mul)
        attacker.health += heal
        attacker.health = min(attacker.max_health, attacker.health)

    # ⚔️ CLEAVE (hits another enemy)
    if "cleave" in attacker.abilities and not is_cleave:
        dead = cleave_attack(attacker, enemy_team, dead)
        damage = 0

    # ⚡ STUN
    if "stun" in attacker.abilities:
        if random.random() < 0.2:
            target.stunned = True

    #Crit
    if "crit" in attacker.abilities:
        if random.random() < 0.25:
            damage *= 2

    return damage, dead


def apply_on_turn_start(unit):
    if hasattr(unit, "stunned") and unit.stunned:
        unit.stunned = False
        return True   # skip turn
    return False

def cleave_attack(attacker, targets, dead):
    if "cleave" in attacker.abilities:
        remaining_damage = attacker.power

        for target in targets:
            if remaining_damage <= 0:
                break
            hit_chance = random.randint(1, 15) + attacker.accuracy
            if hit_chance >= target.armor:
                dealt = min(target.health, remaining_damage)
                apply_on_hit(attacker, target, dealt, targets, dead, is_cleave=True)

                target.health -= dealt
                remaining_damage -= dealt

                if target.health <= 0:
                    attacker.kills += 1
                    dead.add(target)
            else:
                remaining_damage -= round(remaining_damage/5)
        return dead