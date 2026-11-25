import random
import simwars.model.crea_asbly as ca
from simwars.sounds.sound_manager import play_item

ITEM_PREFIXES = {
    "The One Ring": "one_ring",
    "Nenya": "nenya",
    "Anduril": "anduril",
    "The Banner of Elendil": "banner_of_elendil",
    "The Dragon-helm of Dor-lomin": "dragon_helm",
    "Glamdring": "glamdring",
    "The Axe of Durin": "axe_of_durin",
    "The Morgul Blade": "morgul_blade",
    "Horn of the Mark": "horn_of_the_mark",
    "White Tree Sapling": "white_tree",
    "Black Serpent Standard": "black_serpent_standard",
    "Gurthang": "gurthang",
    "Dwarven Ring": "dwarven_ring",
    "Lorien Cloak": "lorien_cloak",
    "Shadowfax": "shadowfax",
    "Staff of Saruman": "staff_of_saruman",
    "Ring of Power": "ring_of_power",
    "Palantír": "palantir",
    "Bow of Galadriel": "bow_of_galadriel"
}
region_items = {
    "Goblin town": [
        "Glamdring",
        "The One Ring",
        "Dwarven Ring"
    ],

    "Harad": [
        "Black Serpent Standard",
        "Gurthang",
        "Ring of Power",
        "Palantír"
    ],

    "Mirkwood": [
        "Nenya",
        "The One Ring",
        "Lorien Cloak",
        "Bow of Galadriel"
    ],

    "Isengard": [
        "Horn of the Mark",  # captured from Rohan
        "The Morgul Blade",   # servants of Sauron frequently allied with Saruman
        "Staff of Saruman",
        "Shadowfax"
    ],

    "Rohan": [
        "Horn of the Mark",
        "The Dragon-helm of Dor-lomin",
        "Shadowfax",
        "Staff of Saruman",
    ],

    "Gondor": [
        "Anduril",
        "The Banner of Elendil",
        "White Tree Sapling",
        "The Morgul Blade",
        "Shadowfax",
        "Staff of Saruman",
        "Gurthang",
        "Ring of Power",
        "Palantír"
    ],

    "Khazad-dum": [
        "The Axe of Durin",
        "Glamdring",
        "Dwarven Ring",
        "Palantír"
    ],

    "Numenor": [
        "Anduril",
        "The Banner of Elendil",
        "White Tree Sapling",
        "Nenya",
        "Gurthang",
        "Ring of Power",
        "Palantír"
    ],

    "Gondolin": [
        "Glamdring",
        "The Dragon-helm of Dor-lomin",
        "Nenya",
        "Gurthang",
        "Lorien Cloak",
        "Palantír"
    ],

    "Mordor": [
        "The One Ring",
        "The Morgul Blade",
        "Staff of Saruman",
        "Ring of Power"
    ],
}

item_list = [x for x in ITEM_PREFIXES]

# buff_user and buff_army are called at the time you get the item, buff_army is also called at the start of each stage, along with other_powers



def morgul_blade_buff_user(user):
    play_item("morgul_blade")
    user.add_ability("cripple", 2)
    user.add_ability("armor_break", 2),
    user.add_ability("slow", 2)
    user.add_ability("assassinate", 1)

def morgul_blade_buff_army(team):
    return None

def morgul_blade_other_powers(team, stage):
    user = next((u for u in team.units if u.item == "The Morgul Blade"), None)
    if user:
        user.health = max(1, user.health - 3)



def ring_of_power_buff_user(user):
    play_item("ring_of_power")
    user.add_ability("lifesteal", 1.5)
    user.add_ability("dread", 1.5),
    user.add_ability("thorns", 2)
    user.add_ability("reincarnate", 1)
    user.resist.extend(["smash","stab","slash","necrotic"])
    user.weak_to.append("fire")

def ring_of_power_buff_army(team):
    team.keep_elite_ratio = 1
    team.keep_chaff_ratio -= 0.05
    team.tension_multiplier *= 1.2

def ring_of_power_other_powers(team, stage):
    user = next((u for u in team.units if u.item == "Ring of Power"), None)
    if user:
        user.armor = max(5, user.armor - 2)



def staff_of_saruman_buff_user(user):
    play_item("staff_of_saruman")
    user.max_power *= 1.05
    user.add_ability("Saruman_voice_of_saruman", 2)

def staff_of_saruman_buff_army(team):
    for unit in team.units:
        if random.random() < 0.3:
            unit.add_ability("fear", 1)
            unit.ability_changes["Staff of Saruman"]["fear"] += 1

def staff_of_saruman_other_powers(team, stage):
    # Saruman's armies are highly organized and aggressively deployed.
    team.keep_elite_ratio = min(
        1,
        team.keep_elite_ratio + 0.03,
    )
    team.tension_multiplier -= 0.03



def shadowfax_buff_user(user):
    play_item("shadowfax")
    user.max_power *= 1.2
    user.max_accuracy *= 1.1
    user.max_health *= 1.2

    user.add_ability("charge", 3)
    user.add_ability("disengage", 1)
    user.add_ability("formation_break", 1)

def shadowfax_buff_army(team):
    for unit in team.units:
        if "charge cavalry" in unit.tags or "cavalry" in unit.tags:
            unit.stat_changes["shadowfax"]["accuracy"] += 1
            unit.accuracy += 1
            unit.stat_changes["shadowfax"]["power"] += 2
            unit.power += 1
    team.scouting_bonus += 0.15



def lorien_cloak_buff_user(user):
    play_item("lorien_cloak")
    user.add_ability("disengage", 2)
    user.add_ability("dodge", 2)
    user.max_accuracy += 2



def bow_of_galadriel_buff_user(user):
    play_item("bow_of_galadriel")
    user.ranged = True
    user.range = 5 if user.range == 0 else user.range+2
    user.accuracy += 2
    user.attacks += 1
    user.add_ability("Bard_black_arrow", 2, ignore_max=True)
    user.add_ability("pierce", 2),
    user.add_ability("double_strike", 2)



def gurthang_buff_user(user):
    play_item("gurthang")
    level = user.level
    if user.top_inherits == "Westron Man":
        level += 1.5
    user.add_ability("Turin_Blacksword", level)
    user.add_ability("execute", 2)
    user.add_ability("soul_harvest", 1.5)



def dwarven_ring_buff_user(user):
    play_item("dwarven_ring")
    user.max_armor *= 1.1
    user.max_power *= 1.1
    user.add_ability("revenge", 2)

def dwarven_ring_other_powers(team, stage):
    team.gold *= 1.5



def horn_of_the_mark_buff_user(user):
    play_item("horn_of_the_mark")
    user.add_ability("warcry", 2)

def horn_of_the_mark_buff_army(team):
    for unit in team.units:
        if "charge cavalry" in unit.tags:
            unit.ability_changes["Horn of the Mark"]["charge"] += 1.5
            unit.add_ability("charge", 1.5)

def horn_of_the_mark_other_powers(team, stage):
    team.keep_chaff_ratio += 0.03




def palantir_buff_user(user):
    play_item("palantir")
    user.add_ability("inspire", 2)

def palantir_buff_army(team):
    input("The Palantir has effectivly scouted for you. You get the benefits of scouting, but do not really lose the money.")
    gold = team.gold
    team.gold += 300
    team.random_event(specific_event="scout")
    team.gold = gold



def white_tree_buff_user(user):
    play_item("white_tree")
    user.add_ability("heal_army", 1.5)

def white_tree_buff_army(team):
    team.keep_elite_ratio += 0.05
    team.keep_chaff_ratio += 0.1

def white_tree_other_powers(team, stage):
    for unit in team.units:
        unit.health = min(unit.max_health, unit.health + 1)



def axe_of_durin_buff_user(user):
    play_item("axe_of_durin")
    user.max_power *= 1.15
    user.add_ability("cleave", 1)

def axe_of_durin_buff_army(team):
    for unit in team.units:
        if "Dwarf" in unit.tags:
            unit.stat_changes["The Axe of Durin"]["power"] += 2
            unit.power += 2
            unit.stat_changes["The Axe of Durin"]["armor"] += 1
            unit.armor += 1
            unit.add_ability("revenge", 1)
            unit.ability_changes["The Axe of Durin"]["revenge"] += 1



def black_serpent_standard_buff_user(user):
    play_item("black_serpent_standard")
    user.add_ability("dread", 2)
    user.add_ability("banner", 1)
    user.max_power *= 1.1

def black_serpent_standard_buff_army(team):
    for unit in team.units:
        unit.power += 1
        unit.stat_changes["Black Serpent Standard"]["power"] += 1
        unit.add_ability("fear", 1)
        unit.ability_changes["Black Serpent Standard"]["fear"] += 1

def black_serpent_standard_other_powers(team, stage):
    team.tension_multiplier += 0.05



def dragon_helm_buff_user(user):
    play_item("dragon_helm")
    user.max_armor *= 1.20
    user.max_health *= 1.15
    user.add_ability("unyielding", 1)
    user.add_ability("block", 1)
    user.add_ability("fear", 1.5)

def dragon_helm_buff_army(team):
    abilifier(team.units, "focus", 0.5, "The Dragon-helm of Dor-lomin")
    for unit in team.units:
        if unit.ranged is False:
            unit.stat_changes["The Dragon-helm of Dor-lomin"]["armor"] += 1
            unit.armor += 1
    team.ambushing += random.randint(0, 2)
    team.scouting_bonus += 0.15



def glamdring_buff_user(user):
    play_item("glamdring")
    user.max_accuracy *= 1.15
    user.max_power *= 1.15
    user.add_ability("cleave", 1)
    user.add_ability("fear", 1)
    user.add_ability("Gandalf_glamdring", random.randint(1, 3))

def glamdring_other_powers(team, stage):
    for unit in team.units:
        if unit.top_inherits in ["Elf", "Wizard"]:
            unit.stat_changes["Glamdring"]["accuracy"] += 1
            unit.accuracy += 1
            if random.random() < 0.2:
                unit.ability_changes["Glamdring"]["dread"] += 1
                unit.add_ability("dread")



def banner_of_elendil_buff_user(user):
    play_item("banner_of_elendil")
    user.add_ability("banner", 2)
    user.add_ability("warcry", 1)
    user.add_ability("inspire", 3)

def banner_of_elendil_buff_army(team):
    if team.surprised:
        team.surprised = random.random() < 0.2

    for unit in team.units:
        unit.stat_changes["The Banner of Elendil"]["accuracy"] += 1
        unit.accuracy += 1
    team.ambushing += random.randint(0, 1)

def banner_of_elendil_other_powers(team, stage):
    team.tension_multiplier *= 0.8



def anduril_buff_user(user):
    play_item("anduril")
    user.max_accuracy *= 1.10
    user.max_power *= 1.20
    user.add_ability("banner", 1)
    user.add_ability("duelist", 1)
    user.add_ability("Aragorn_Anduril", random.randint(1, 3))

def anduril_buff_army(team):
    for unit in team.units:
        if unit.top_inherits == "Westron Man":
            unit.stat_changes["Anduril"]["accuracy"] += 1
            unit.accuracy += 1
            unit.stat_changes["Anduril"]["power"] += 1
            unit.power += 1

def anduril_other_powers(team, stage):
    team.keep_elite_ratio = min(1, team.keep_elite_ratio + 0.05)



def nenya_buff_user(user):
    play_item("nenya")
    user.add_ability("regenerate", 1)
    user.add_ability("reincarnate", 2)
    user.add_ability("heal_army", 1)
    user.add_ability("inspire", 2)
    user.resist.append("necrotic")

def nenya_buff_army(team):
    team.keep_elite_ratio = 1
    team.keep_chaff_ratio = 0.7

def nenya_other_powers(team, stage):
    team.tension_multiplier *= 0.7



def one_ring_buff_user(user):
    play_item("one_ring")
    user.max_attacks = round(user.max_attacks*1.2)
    user.max_power *= 1.2
    user.max_health *= 1.1
    for ability in user.abilities.keys():
        user.add_ability(ability, 1, ignore_max=True)
    user.accuracy = user.max_accuracy
    user.armor = user.max_armor
    user.attacks = user.max_attacks
    user.power = user.max_power
    user.health = user.max_health

def one_ring_other_powers(team, stage):
    team.tension_multiplier *= 1.2+stage/10
    powers = [fearify, avenge, strengthen, greed, weaken, fearify, dwindle, greed, allure, sicken, corrupt]
    ring_power = random.randint(round(min(max(stage*1.2-2, 0), len(powers)-1)), round(min(stage*1.5+2, len(powers)-1)))
    power = powers[ring_power]
    team.gold = power(team.units, round(team.gold))



def avenge(team, gold, undo=False):
    if undo:
        abilifier(team, "revenge", -1)
        return None
    abilifier(team, "revenge", 1, temperary=True)
    input("Your army has the power of vengence with you from the One Ring.")
    return gold

def fearify(team, gold, undo=False):
    if undo:
        abilifier(team, "fear", -1)
        return None
    abilifier(team, "fear", 1, temperary=True)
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


def abilifier(team, ability, value, orgin="The One Ring", temperary=False):
    for x in team:
        x.add_ability(ability, value, temporary=temperary)
        if not temperary:
            x.ability_changes[orgin][ability] += value



def none_buff_user(user):
    pass
def none_buff_army(team):
    pass
def none_other_powers(team, stage):
    pass

item_functions = {
    item: {
        "buff_user": globals().get(f"{prefix}_buff_user", none_buff_user),
        "buff_army": globals().get(f"{prefix}_buff_army", none_buff_army),
        "other_powers": globals().get(f"{prefix}_other_powers", none_other_powers),
    }
    for item, prefix in ITEM_PREFIXES.items()
}
