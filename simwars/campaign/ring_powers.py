import random
import simwars.model.crea_asbly as ca

enhanced = False

def ring_powers(team, stage, gold):
    global enhanced
    if enhanced:
        unenhance(team)
    powers = [enhance, strengthen, greed, weaken, dwindle, allure, sicken, corrupt]
    ring_power = random.randint(round(min(max(stage*1.1-2, 0), len(powers)-2)), round(min(stage*1.1+2, len(powers)-1)))
    power = powers[ring_power]
    enhanced = True if power == enhance else False
    gold = round(gold)
    gold = power(team, gold)
    return gold

def enhance(team, gold):
    for x in team:
        if "fear" in x.temp_abilities:
            x.temp_abilities["fear"] += 1
        else:
            x.temp_abilities["fear"] = 1
    input("Your army has the power of fear with you from the One Ring.")
    return gold

def strengthen(team, gold):
    for x in team:
        x.power += round(x.power * 0.18)
    input("Your army feels the strength of the power of the Ring.")
    return gold

def greed(team, gold):
    gold = 0
    team.remove(random.choice(list(team)))
    input("One of your army has decided to steal all your money from the corruption of the Ring.")
    return gold

def weaken(team, gold):
    for x in team:
        x.power -= 1
    input("The Ring resists your conquering and your warriors' stikes seem slower.")
    return gold

def dwindle(team, gold):
    for x in team:
        x.armor -= 1
    input("The Ring reduces your armies ability to defend itself.")
    return gold

def allure(team, gold):
    for x in team:
        x.accuracy -= 1
    input("Your army is distracted by the allure of the ring, and not able to focus on the fightning.")
    return gold

def sicken(team, gold):
    for x in team:
        x.health -= round(x.health*0.25)
    input("The pressence of the Ring is weakening your army, one by one.")
    return gold

def corrupt(team, gold):
    sort_team = sorted(team, key=lambda u: u.level * 120 * u.value / 150 + u.value, reverse=True)
    corrupt_level = random.randint(round(len(sort_team)*0.75), len(sort_team)) - 1
    corrupted = sort_team[corrupt_level]
    input(f"The Ring has fuly corrupted {corrupted.display_name} and he has turned against you.")
    team.remove(corrupted)
    c_team = set()
    c_team.add(corrupted)
    ca.battlesetup(team, 0, c_team, 0, plot=True, stat=True, xp=2, narration=True)
    return gold


def unenhance(team):
    for x in team:
        if "fear" in x.temp_abilities:
            x.temp_abilities["fear"] -= 1
            if x.temp_abilities["fear"] == 0:
                del x.temp_abilities["fear"]
