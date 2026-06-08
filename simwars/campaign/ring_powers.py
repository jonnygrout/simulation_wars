import random
import simwars.model.crea_asbly as ca
import time

enhanced = False

def state(text):
    input(text)

def ring_powers(team, stage, gold):
    global enhanced
    powers = [enhance, strengthen, greed, weaken, dwindle, allure, sicken, corrupt]
    ring_power = random.randint(round(max(stage*1.1-2, 0)), round(min(stage*1.1+2, len(powers))))
    power = powers[ring_power]
    if power == enhance:
        enhanced = True
    else:
        enhanced = False
    gold = int(round(gold))
    gold = power(team, gold)
    if enhanced == True:
        unenhance(team)
    return gold

def enhance(team, gold):
    for x in team:
        if "fear" in x.abilities:
            x.abilities["fear"] += 1
        else:
            x.abilities["fear"] = 1
    state("Your army has the power of fear with you from the One Ring.")
    return gold

def strengthen(team, gold):
    for x in team:
        x.power += round(x.power * 0.18)
    state("Your army feels the strength of the power of the Ring.")
    return gold

def greed(team, gold):
    gold = 0
    team.remove(random.choice(list(team)))
    state("One of your army has decided to steal all your money from the corruption of the Ring.")
    return gold

def weaken(team, gold):
    for x in team:
        x.power -= 1
    state("The Ring resists your conquering and your warriors' stikes seem slower.")
    return gold

def dwindle(team, gold):
    for x in team:
        x.armor -= 1
    state("The Ring reduces your armies ability to defend itself.")
    return gold

def allure(team, gold):
    for x in team:
        x.accuracy -= 1
    state("Your army is distracted by the allure of the ring, and not able to focus on the fightning.")
    return gold

def sicken(team, gold):
    for x in team:
        x.health -= round(x.health*0.25)
    state("The pressence of the Ring is weakening your army, one by one.")
    return gold

def corrupt(team, gold):
    sort_team = sorted(team, key=lambda u: u.level * 120 * u.value / 150 + u.value, reverse=True)
    corrupt_level = random.randint(len(sort_team)*0.75, len(sort_team)) - 1
    corrupted = sort_team[corrupt_level]
    state(f"The Ring has fuly corrupted {corrupted.display_name} and he has turned against you.")
    team.remove(corrupted)
    ca.battlesetup(team, 0, corrupted, 0, plot=True, stat=True, xp=2, narration=True)
    return gold


def unenhance(team):
    for x in team:
        if "fear" in x.abilities:
            x.abilities["fear"] -= 1
            if x.abilities["fear"] == 0:
                del x.abilities["fear"]