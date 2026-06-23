import random
import simwars.model.crea_asbly as ca

trigger_one_ring = True
item_list = ["The One Ring", "Nenya", "Anduril", "The Banner of Elendil", "The Dragon-helm of Dor-lomin", "Glamdring", "The Axe of Durin", "The Morgul Blade", "Horn of the Mark", "White Tree Sapling", "Black Serpent Standard"]


def morgul_blade_buff_user(user):
    user.add_ability("cripple", 2)
    user.add_ability("armor_break", 2),
    user.add_ability("slow", 2)
    user.add_ability("assassinate", 1)

def morgul_blade_buff_army(team):
    return None

def morgul_blade_other_powers(team, stage):
    user = next((u for u in team.units if u.item == "The Morgul Blade"), None)
    if user:
        user.health = max(1, user.health - 1)



def horn_of_the_mark_buff_user(user):
    user.add_ability("warcry", 2)

def horn_of_the_mark_buff_army(team):
    for unit in team.units:
        if "heavy cavalry" in unit.tags:
            unit.ability_changes["Horn of the Mark"]["charge"] += 1
            unit.add_ability("charge", 1.5)

def horn_of_the_mark_other_powers(team, stage):
    team.keep_chaff_ratio += 0.05



def white_tree_buff_user(user):
    user.add_ability("heal_army", 1.5)

def white_tree_buff_army(team):
    team.keep_elite_ratio += 0.05
    team.keep_chaff_ratio += 0.1

def white_tree_other_powers(team, stage):
    for unit in team.units:
        unit.health = min(unit.max_health, unit.health + 2)



def axe_of_durin_buff_user(user):
    user.max_power *= 1.15
    user.add_ability("cleave", 1)

def axe_of_durin_buff_army(team):
    for unit in team.units:
        if "Dwarf" in unit.tags:
            unit.stat_changes["The Axe of Durin"]["power"] += 2
            unit.power += 2
            unit.stat_changes["The Axe of Durin"]["armor"] += 1
            unit.armor += 1
            unit.add_ability("revenge", 1, temporary=True)

def axe_of_durin_other_powers(team, stage):
    return None



def black_serpent_standard_buff_user(user):
    user.add_ability("dread", 2)
    user.add_ability("banner", 1)
    user.max_power *= 1.1

def black_serpent_standard_buff_army(team):
    for unit in team.units:
        unit.power += 1
        unit.stat_changes["Black Serpent Standard"]["power"] += 1
        unit.add_ability("fear", 1, temporary=True)

def black_serpent_standard_other_powers(team, stage):
    team.tension_multiplier *= 1.15


def dragon_helm_buff_user(user):
    user.max_armor *= 1.20
    user.max_health *= 1.15
    user.add_ability("unyielding", 1)
    user.add_ability("block", 1)
    user.add_ability("fear", 1.5)

def dragon_helm_buff_army(team):
    abilifier(team.units, "focus", 0.5)

def dragon_helm_other_powers(team, stage):
    for unit in team.units:
        if unit.ranged is False:
            unit.stat_changes["The Dragon-helm of Dor-lomin"]["armor"] += 1
            unit.armor += 1



def glamdring_buff_user(user):
    user.max_accuracy *= 1.15
    user.max_power *= 1.15
    user.add_ability("cleave", 1)
    user.add_ability("fear", 1)

def glamdring_buff_army(team):
    return None

def glamdring_other_powers(team, stage):
    for unit in team.units:
        if "Orc" in unit.tags or "Goblin" in unit.tags:
            unit.stat_changes["Glamdring"]["accuracy"] += 1
            unit.accuracy += 1



def banner_of_elendil_buff_user(user):
    user.add_ability("banner", 2)
    user.add_ability("warcry", 1)
    user.add_ability("inspire", 3)

def banner_of_elendil_buff_army(team):
    if team.surprised:
        team.surprised = random.random() < 0.2

    for unit in team.units:
        unit.stat_changes["The Banner of Elendil"]["accuracy"] += 1
        unit.accuracy += 1

def banner_of_elendil_other_powers(team, stage):
    team.tension_multiplier *= 0.9



def anduril_buff_user(user):
    user.max_accuracy *= 1.10
    user.max_power *= 1.20
    user.add_ability("banner", 1)
    user.add_ability("duelist", 1)

def anduril_buff_army(team):
    for unit in team.units:
        if unit.top_inherits == "Westron Man":
            unit.stat_changes["Anduril"]["accuracy"] += 1
            unit.accuracy += 1
            unit.stat_changes["Anduril"]["power"] += 1
            unit.power += 1

def anduril_other_powers(team, stage):
    team.keep_elite_ratio = min(1, team.keep_elite_ratio + 0.05)



def one_ring_buff_user(user):
    user.max_accuracy *= 1.1
    user.max_armor *= 1.15
    user.max_attacks = round(user.max_attacks*1.2)
    user.max_power *= 1.2
    user.max_health *= 1.2
    user.accuracy = user.max_accuracy
    user.armor = user.max_armor
    user.attacks = user.max_attacks
    user.power = user.max_power
    user.health = user.max_health

def one_ring_other_powers(team, stage):
    global trigger_one_ring
    team.tension_multiplier *= 1.1+stage/11
    if not trigger_one_ring:
        return None
    trigger_one_ring = not trigger_one_ring
    powers = [fearify, avenge, strengthen, greed, weaken, fearify, dwindle, greed, allure, sicken, corrupt]
    ring_power = random.randint(round(min(max(stage*1.2-2, 0), len(powers)-2)), round(min(stage*1.25+2, len(powers)-1)))
    power = powers[ring_power]
    team.gold = power(team.units, round(team.gold))

def one_ring_buff_army(army):
    return None

def avenge(team, gold, undo=False):
    if undo:
        abilifier(team, "revenge", -1)
        return None
    abilifier(team, "revenge", 1)
    input("Your army has the power of vengence with you from the One Ring.")
    return gold

def fearify(team, gold, undo=False):
    if undo:
        abilifier(team, "fear", -1)
        return None
    abilifier(team, "fear", 1)
    input("Your army has the power of fear with you from the One Ring.")
    return gold

def strengthen(team, gold):
    for x in team:
        x.stat_changes["The One Ring"]["power"] += round(x.power * 0.18)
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
        x.stat_changes["The One Ring"]["power"] -= 1
        x.power -= 1
    input("The Ring resists your conquering and your warriors' stikes seem slower.")
    return gold

def dwindle(team, gold):
    for x in team:
        change = random.randint(1, 2)
        x.stat_changes["The One Ring"]["armor"] -= change
        x.armor -= change
    input("The Ring reduces your armies ability to defend itself.")
    return gold

def allure(team, gold):
    for x in team:
        change = random.randint(1, 2)
        x.stat_changes["The One Ring"]["accuracy"] -= change
        x.accuracy -= change
    input("Your army is distracted by the allure of the ring, and not able to focus on the fightning.")
    return gold

def sicken(team, gold):
    for x in team:
        x.stat_changes["The One Ring"]["health"] -= round(x.health*0.25)
        x.health -= round(x.health*0.25)
    input("The pressence of the Ring is weakening your army and draining thier health.")
    return gold

def corrupt(team, gold):
    sort_team = sorted(team, key=lambda u: u.level * 100 * u.value / 180 + u.value, reverse=True)
    corrupt_level = random.randint(round(len(sort_team)*0.9), len(sort_team)-1) - 1
    corrupted = sort_team[corrupt_level]
    input(f"The Ring has fuly corrupted {corrupted.display_name} and he has turned against you.")
    team.remove(corrupted)
    c_team = set()
    c_team.add(corrupted)
    ca.battlesetup(team, 1, c_team, 0, plot=True, stat=True, xp=2, narration=True)
    return gold


def abilifier(team, ability, value):
    for x in team:
        x.add_ability(ability, value, temporary=True)
        x.ability_changes["The One Ring"][ability] += value

def nenya_buff_user(user):
    user.add_ability("regenerate", 1)
    user.add_ability("reincarnate", 2)
    user.add_ability("heal_army", 1)
    user.resist.append("necrotic")

def nenya_buff_army(team):
    team.keep_elite_ratio = 1
    team.keep_chaff_ratio = 0.7

def nenya_other_powers(team, stage):
    team.tension_multiplier *= 0.6


item_functions = {"Anduril": {
        "buff_user": anduril_buff_user,
        "buff_army": anduril_buff_army,
        "other_effects": anduril_other_powers,
    },
    "The Banner of Elendil": {
        "buff_user": banner_of_elendil_buff_user,
        "buff_army": banner_of_elendil_buff_army,
        "other_effects": banner_of_elendil_other_powers,
    },
    "Glamdring": {
        "buff_user": glamdring_buff_user,
        "buff_army": glamdring_buff_army,
        "other_effects": glamdring_other_powers,
    },
    "The Dragon-helm of Dor-lomin": {
        "buff_user": dragon_helm_buff_user,
        "buff_army": dragon_helm_buff_army,
        "other_effects": dragon_helm_other_powers,
    },
    "The One Ring": {
        "buff_user": one_ring_buff_user,
        "buff_army": one_ring_buff_army,
        "other_effects": one_ring_other_powers
    },
    "Nenya": {
        "buff_user": nenya_buff_user,
        "buff_army": nenya_buff_army,
        "other_effects": nenya_other_powers
    },
    "The Axe of Durin": {
        "buff_user": axe_of_durin_buff_user,
        "buff_army": axe_of_durin_buff_army,
        "other_effects": axe_of_durin_other_powers,
    },
    "The Morgul Blade": {
        "buff_user": morgul_blade_buff_user,
        "buff_army": morgul_blade_buff_army,
        "other_effects": morgul_blade_other_powers,
    },
    "Horn of the Mark": {
        "buff_user": horn_of_the_mark_buff_user,
        "buff_army": horn_of_the_mark_buff_army,
        "other_effects": horn_of_the_mark_other_powers,
    },
    "White Tree Sapling": {
        "buff_user": white_tree_buff_user,
        "buff_army": white_tree_buff_army,
        "other_effects": white_tree_other_powers,
    },
    "Black Serpent Standard": {
        "buff_user": black_serpent_standard_buff_user,
        "buff_army": black_serpent_standard_buff_army,
        "other_effects": black_serpent_standard_other_powers,
    }}