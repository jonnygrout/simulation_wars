from simwars.model.crea_asbly import teamadd, battlesetup, crereturn, make_number
from simwars.paths import DATA_DIR
from simwars.ui.team_ui import team_ui
import random
from simwars.campaign.gamestages import roundval
from simwars.campaign.rewards import reward_xp
# from simwars.campaign.player_team import PlayerTeam
from simwars.model.real_creatures import final_creatures_list, cre_dict
from simwars.campaign.items import item_list
from simwars.model.nations import NEUTRAL
import time
from simwars.campaign import team_benefits as benefits
from simwars.model.monster import give_titles
from simwars.model.nations import ajust_nation_values
import json

terrain_tags = {"lightinfantry": 0, "mediuminfantry": 0, "heavyinfantry": 0, "lightranged": 0, "mediumranged": 0,
                    "heavyranged": 0, "siege": 0, "lightcavalry": 0, "heavycavalry": 0, "beasts": 0}
battle_tips = ["spearmen and pikemed are especially effective against cavalry.", "archers and crossbowmen are especially effective against spear and pike men.",
               "cavalry is especially effective against archers and crossbowmen.", "axemen are especially effective against spearmen and swordsmen.",
               "seige weapons are especially effective against fortifications.", "Gh\u00e2n-buri-Gh\u00e2n is really really awesome.", "it is the Mumakil's mating season."]

with open(DATA_DIR / "gamestages.json") as cre_file:
    gamestages = json.load(cre_file)
with open(DATA_DIR / "terrains.json") as cre_file:
    terrains = json.load(cre_file)
with open(DATA_DIR / "factions/faction_formations.json") as cre_file:
    faction_formations = json.load(cre_file)

def spinning_choice(choices, choice_names=None, spin_multiplier=1, sleep_multiplier=1):
    random.shuffle(choices)
    if not choice_names:
        choice_names = {x: x for x in choices}

    spins = round(spin_multiplier * random.randint(8, 18))

    for i in range(spins):
        time.sleep(spin_multiplier * (0.05 + i * 0.04))
        type = choices[i % len(choices)]
        print(choice_names[type]+"          ", end="\r")

    return type

powerful_aligned_units = {'BlackBeast': ['Balrog', 'DragonOfTheNorth'], 'BlackNumenorean': ['BlackGuard', 'BlackNumenoreanChampion'], 'Dunedain': ['Aragorn', 'DunedainChampion'], 'Edain': ['Turin', 'Hurin'], 'Eldar': ['Fingolfin', 'Elrond'], 'Ents': ['Fangorn', 'Ent'], 'Eorlingas': ['Helm', 'Eorl'], 'Goblin': ['Azog', 'GoblinCaptain'], 'Gondorian': ['Boromir', 'Trebuchet'], 'HighElf': ['Gil-galad', 'HighElfChampion'], 'Hobbits': ['Bandobras', 'TookBow'], 'Meteors': ['Meteor'], 'MordorOrc': ['Gothmog', 'Grond'], 'MountainDwarf': ['Durin', 'Thorin'], 'Numenorean': ['Elendil', 'NumenoreanChampion'], 'Ringwraith': ['Witch-King', 'NazgulMounted'], 'Southrons': ['HaradrimMumakil', 'EasterlingKataphrakt'], 'Troll': ['TrollKing', 'OlogHai'], 'UrukHai': ['IsengardBallista', 'UrukHaiWarg'], 'BelegostDwarf': ['BelegostDwarfChampion', 'DwarvenFlamecaster'], 'WildBeasts': ['Beorn', 'GreatEagle'], 'Wizard': ['Gandalf', 'Saruman'], 'WoodElf': ['Thranduil', 'Legolas']}
buffs_dict = {"Buff Armor": 1000, "Sharpen Weapons": 1000, "Healing": 300}

def battle(stage_func, fight_dict, team):
    """
    - Generate an enemy army.
    - Run the battle.
    - Gain gold.
    - Gain normal XP.
    - Increase tension.
    """

    # build enemy
    enemy_team = teamadd(set(), fight_dict)
    reward = roundval(enemy_team, 0.2-((team.difficulty-1)/30))
    amount = reward_xp(team.units, enemy_team, 1-((team.difficulty-1)/10), return_number=True)

    if team.surprised and len(team.units) >= 3:
        input("You were taken by surprise while resting, and your army was disorganized, some charging, others hanging back.")

        first_wave = set(random.sample(list(team.units), round(len(team.units)/3.5)))
        second_wave = {x for x in team.units if x not in first_wave}
        first_wave, remaining_enemy, team.gold, _trash = stage_func(first_wave)
        if remaining_enemy:
            input("The rest of your warriors then charge, eager to avenge their fellows.")
            second_wave, remaining_enemy, team.gold, _trash = battlesetup(
                second_wave,
                round(team.gold),
                remaining_enemy,
                0,
                allowed=team.allowed_units,
                xp=1,
                narration=True,
                nation=team.nation,
                want_gold=True,
                extended_stats=True,
                team1_formation_bonus=team.formation,
                total_team_army_bonus=True)


        team.units = first_wave | second_wave

    else:
        # run battle
        team.units, remaining_enemy, team.gold, _trash = stage_func(team.units)

    if remaining_enemy:
        input("You have failed, try again.")
        team.gold = round(team.team_value/2)
        result = stage_func(team.units)
        team.units, remaining_enemy, team.gold, _trash = result

    if remaining_enemy:
        input("You lost.")


    # reward


    team.reward(reward, team.forbidden, spend=False)
    for unit in team.units:
        if unit.health > 0:
            unit.gain_xp(amount, len([x for x in team.units if x.name == unit.base_name]))


def shop(team):
    """
    - Recruit new units.
    - Upgrade existing units.
    - Buy consumables.
    """
    invest = input(f"How much money would you like to invest? (number 1-{team.gold}) ")
    try:
        invest = int(invest)
    except Exception:
        print("Wrong number")
        invest = 0
    invest = min(invest, team.gold)
    team.invested += round(invest)
    team.gold -= invest
    team.gold = round(team.gold)
    team.spend_gold(invested=True)



def relic(team, possible_items):
    if possible_items:
        if not [x for x in possible_items if x not in team.team_items]:
            return
        item = random.choice([x for x in possible_items if x not in team.team_items])
        input(f"You will recive {item}")
        names = {x.name for x in team.units if not x.item}
        unit = False
        while names:
            unit = input(f"Who do you want to recive the item: {", ".join(sorted(names))}? ")
            try:
                unit = next(iter(sorted([x for x in team.units if x.name == unit], key=lambda x: x.level)))
                break
            except StopIteration:
                print("Please type in a valid unit.")
        if unit:
            team.add_item(item, unit)


def boss(team, boss_unit):
    """
    - Fight a legendary enemy.
    - Enemy has elite followers.
    - Large XP bonus.
    - Rare relic possible.
    - Large gold reward.
    """
    team.units, boss_unit, team.gold, _trash = battlesetup(
            team.units,
            0,
            boss_unit,
            0,
            allowed=team.allowed_units,
            xp=2,
            narration=True,
            nation=team.nation,
            want_gold=True,
            extended_stats=True,
            team1_formation_bonus=team.formation,
            total_team_army_bonus=True)

    if team.units:

        # reward
        reward = roundval(boss_unit, 0.2-((team.difficulty-1)/30))

        team.reward(reward, team.forbidden, spend=False)

        reward_xp(team.units, boss_unit, 1-((team.difficulty-1)/10))


def rest_stop(team):
    """
    - Heal all units.
    - Remove injuries/debuffs.
    - Lower tension.
    - No gold or XP.
    """
    print(f"{team.name} find a peaceful rest stop and recover and relax.")
    team.heal_army(True)
    team.tension_multiplier *= 0.4


def event(player):
    """
    Random story event.

    Example:
    - Lose gold to help refugees.
    - Gain a volunteer.
    - Ambushed.
    - Find supplies.
    """


def merchant(team):
    """
    Smaller shop.
    Sells relics, potions, buffs.
    """
    bonuses = {"Buff Armor": lambda x: setattr(x, "max_armor", x.max_armor + 1), "Sharpen Weapons": lambda x: setattr(x, "max_power", x.max_power + 1), "Healing": lambda x: setattr(x, "health", min(x.health+2, x.max_health))}
    spend_gold = round(team.gold/2)
    if spend_gold > 100:
        team.gold -= spend_gold
        spend_gold = round(spend_gold*2)
        team.units, spend_gold = team_ui(spend_gold, forbidden_units=[x for x in final_creatures_list if x not in team.allowed_units], current_team=team.units, nation=team.nation, audio_level=team.audio_level, new_try=True)
    if team.gold >= 1000:
        buy = input(f"Would you like to pay for one of the following (enter the name of the bonus)? {buffs_dict} ")
        if buy in buffs_dict:
            for x in team.units:
                if random.random() < 0.3:
                    bonuses[buy](x)
                    bonuses[buy](x)
            team.gold = max(team.gold-1000, 0)



def fire_units(team):
    print("You now have the chance fire some of your units.")
    options = {x.name for x in team.units}
    while True:
        cre = input("Which group would you fire some of? " \
        f"Choices: {options}" \
        " Choose one, you can select others later: ")
        if cre in ["none", ""]:
            break
        amount = input(f"How many of these units would you like to fire (max:{len(x for x in team.units if x.name == cre)})? ")
        try:
            amount = int(amount)
            amount = min(amount, len(x for x in team.units if x.name == cre))
        except ValueError:
            amount = 0
            continue
        units = [x for x in team.units if x.name == cre]
        if units == []:
            print("You did not enter a valid unit. Try again.")
            continue
        power_list = sorted(team.units, key=lambda x: x.level_value)
        fired_units = power_list[:amount]
        print(f"You fired {amount} {cre}s")
        team.units.difference_update(power_list)



def training(team):
    """
    Spend gold to grant XP.
    No battle.
    """
    print("You now have the chance to pay for the training of your units.")
    options = {x.display_name for x in team.units}
    while True:
        if team.gold == 0:
            break
        cre = input("Which group would you like to spend money to train (or none)? " \
        f"Choices: {options}" \
        " Choose one, you can select others later: ")
        if cre in ["none", ""]:
            break
        amount = input(f"How much money would you like to spend training that group (max:{team.gold})? ")
        try:
            amount = int(amount)
            amount = min(amount, team.gold)
        except ValueError:
            print("You tried to break my program with your last input, so I am removing all your gold.")
            team.gold = 0
            continue
        units = [x for x in team.units if x.display_name == cre]
        if units == []:
            print("You did not enter a valid unit. Try again.")
            continue
        xp_per_units = round((amount/len(units))/5)
        number_of_units = len([x for x in team.units if x.name == units[0].name])
        for unit in units:
            unit.gain_xp(xp_per_units, number_of_units)
        print(f"Each unit with that name gained {xp_per_units} xp.")
        team.gold -= amount




def rescue(player):
    """
    Rescue a powerful warrior who has been captured.

    The rescued unit is selected from powerful_aligned_units based
    on the player's nation/alignment.

    The player must win a small battle to rescue them.

    Reward:
    - Powerful hero or elite troop
    - Permanent addition to the army
    """

    print("\n" + "=" * 60)
    print("                    RESCUE")
    print("=" * 60)

    # ---------------------------------------------------------
    # Find possible allies based on the player's alignment
    # ---------------------------------------------------------

    allowed_factions = player.nation if player.nation else NEUTRAL

    possible_allies = []

    for faction in allowed_factions:
        possible_allies.extend(
            powerful_aligned_units.get(faction, [])
        )

    # Remove duplicates while preserving the list.
    possible_allies = list(dict.fromkeys(possible_allies))

    # If the player's nation has no special powerful units,
    # fall back to all available powerful units.
    if not possible_allies:
        for faction_units in powerful_aligned_units.values():
            possible_allies.extend(faction_units)

        possible_allies = list(dict.fromkeys(possible_allies))

    if not possible_allies:
        print("There is nobody you can rescue.")
        return

    # Don't offer someone already in the army.
    existing_names = {unit.name for unit in player.units}

    possible_allies = [
        name for name in possible_allies
        if name not in existing_names
    ]

    if not possible_allies:
        print("There are no suitable allies left to rescue.")
        return

    rescued_name = random.choice(possible_allies)
    rescued = crereturn(rescued_name)

    # ---------------------------------------------------------
    # Build the rescue encounter
    # ---------------------------------------------------------

    print(
        f"\nYour scouts discover that {rescued.name} "
        "has been captured by the enemy."
    )

    print(
        '"Free me, and I will fight beside you."'
    )

    input("\nPress Enter to attempt the rescue...")

    # Create a small enemy force.
    #
    # The enemy is based around the value of the creature being
    # rescued, rather than being completely random.
    target_value = cre_dict[rescued_name]["value"]

    candidates = [
        name for name in final_creatures_list
        if abs(cre_dict[name]["value"] - target_value * 0.6) < target_value * 0.25
    ]

    if not candidates:
        candidates = [
            name for name in final_creatures_list
            if name not in possible_allies
        ]

    enemy_name = random.choice(candidates)
    crereturn(enemy_name)

    # A rescue battle should be dangerous, but much smaller than
    # a normal campaign battle.
    enemy_count = random.randint(1, 3)

    enemy_team = {
        crereturn(enemy_name)
        for _ in range(enemy_count)
    }

    print(
        f"\n{rescued.name} is being guarded by "
        f"{enemy_count} enemy warrior(s)."
    )

    input("Press Enter to begin the rescue battle...")

    # ---------------------------------------------------------
    # Battle
    # ---------------------------------------------------------

    player.units, remaining_enemy = battlesetup(
        player.units,
        0,
        enemy_team,
        0,
        allowed=player.allowed_units,
        xp=1.5,
        narration=True,
        nation=player.nation,
        extended_stats=True,
        team1_formation_bonus=player.formation,
        total_team_army_bonus=True,
    )

    # ---------------------------------------------------------
    # Rescue successful
    # ---------------------------------------------------------

    if not remaining_enemy:
        print("\n" + "=" * 60)
        print("                    RESCUE SUCCESSFUL")
        print("=" * 60)

        print(
            f"\n{rescued.name} has been freed!"
        )

        print(
            '"You have my sword. I shall stand with your army."'
        )

        # Make the rescued warrior a permanent member of the army.
        player.units.add(rescued)

        print(
            f"\n{rescued.name} has permanently joined your army."
        )

        # Small bonus reward.
        reward = round(target_value * 0.05)
        player.gold += reward

        if reward:
            print(f"You also receive {reward:,} gold.")

    # ---------------------------------------------------------
    # Rescue failed
    # ---------------------------------------------------------

    else:
        print("\n" + "=" * 60)
        print("                    RESCUE FAILED")
        print("=" * 60)

        print(
            f"\nThe enemy escapes with {rescued.name} "
            "before you can reach them."
        )

        # Small consolation reward for surviving the encounter.
        reward = round(target_value * 0.01)
        player.gold += reward

        if reward:
            print(f"You recover {reward:,} gold from the battlefield.")


def forge(player):
    """
    Upgrade equipment.
    Improve relics.
    Reroll relic stats.
    """

def recruitment(team):
    input("Many warriors in your home region have heard of your deeds and want to join at little cost.")
    multiplier = round(random.uniform(0.6, 0.95), 2)
    ajust_nation_values(team.nation, multiplier)
    team.spend_gold(allowed=[team.nation], invested=True)
    ajust_nation_values(team.nation, 1/multiplier)

def personal_shrine(team):
    if not team.units:
        return None
    rarity = random.choices(["COMMON", "RARE", "EPIC"], weights=[0.7, 0.2, 0.1])[0]
    value_threshold = {"COMMON": 0.3, "RARE": 0.5, "EPIC": 0.9}[rarity]
    sor_team = sorted(team.units, key=lambda x: x.level_value, reverse=True)
    place = min(max(0, round((len(sor_team)-1) * value_threshold)), len(sor_team)-1)
    creature = sor_team[place]
    print(f"You discover a {rarity.lower()} shrine dedicated to {creature.name}.")
    for _x in range(random.randint(1, 3)):
        give_titles(creature, chance_multiplier=7)
    creature.xp_multiplier += 0.3
    creature.health, creature.max_health = creature.max_health*1.3, creature.max_health*1.3

def shrine(team):
    """
    Discover an ancient shrine and choose one of several blessings.

    Shrine rarity is influenced by campaign progression:
        Common - most likely early and throughout the campaign
        Rare   - increasingly likely in later regions
        Epic   - very rare early, but substantially more likely late

    Possible blessings:
        - Heal army
        - Reduce tension
        - Gain gold
        - Buff all units
        - Buff heroes
        - Improve stats
        - Restore injured units
        - Gain other temporary/permanent advantages
    """

    region = max(1, min(team.region_number, 10))

    # Rarity weights change with campaign progression.
    #
    # Region 1:
    #   Common 80%, Rare 18%, Epic 2%
    #
    # Region 10:
    #   Common 45%, Rare 40%, Epic 15%
    rarity_roll = random.random()

    epic_chance = 0.02 + (region - 1) * 0.0144
    rare_chance = 0.18 + (region - 1) * 0.0244

    if rarity_roll < epic_chance:
        rarity = "EPIC"
    elif rarity_roll < epic_chance + rare_chance:
        rarity = "RARE"
    else:
        rarity = "COMMON"

    print("\n" + "=" * 50)
    print(f"            {rarity} SHRINE")
    print("=" * 50)

    if rarity == "COMMON":
        print("You discover an ancient shrine.")
    elif rarity == "RARE":
        print("You discover a radiant ancient shrine.")
        print("Its stones glow with an unnatural light.")
    else:
        print("You discover a legendary shrine.")
        print("Power unlike anything you have felt emanates from it.")


    # ---------------------------------------------------------
    # COMMON
    # ---------------------------------------------------------

    common_blessings = {
        "healing": (
            "Restore your entire army to full health.",
            lambda: benefits.heal(team)
        ),

        "peace": (
            "The shrine calms your warriors and greatly reduces tension.",
            lambda: benefits.reduce_tension(team, 0.4)
        ),

        "fortune": (
            "Receive an offering of gold.",
            lambda: benefits.gain_gold(team, 500, 2000)
        ),

        "weapons": (
            "Guide your warriors' weapons.",
            lambda: benefits.buff_power(team, 1)
        ),

        "protection": (
            "Bless your warriors with protection.",
            lambda: benefits.buff_armor(team, 1)
        ),

        "accuracy": (
            "Sharpen the eyes and instincts of your warriors.",
            lambda: benefits.buff_accuracy(team, 1)
        ),
    }

    # ---------------------------------------------------------
    # RARE
    # ---------------------------------------------------------

    rare_blessings = {
        "greater healing": (
            "Restore your army and mend many lingering wounds.",
            lambda: benefits.heal(team)
        ),

        "serenity": (
            "A supernatural calm settles over your army.",
            lambda: benefits.reduce_tension(team, 0.25)
        ),

        "treasure": (
            "The shrine reveals a hidden offering.",
            lambda: benefits.gain_gold(team, 2000, 6000)
        ),

        "warrior's blessing": (
            "Empower every warrior with the strength of the shrine.",
            lambda: benefits.buff_power(team, 2)
        ),

        "guardian's blessing": (
            "The shrine surrounds your army with protective power.",
            lambda: benefits.buff_armor(team, 2)
        ),

        "hero's blessing": (
            "The shrine's power is drawn toward the greatest warriors among you.",
            lambda: benefits.buff_heroes(team, 3, 2)
        ),

        "restoration": (
            "The shrine restores the strength of your wounded warriors.",
            lambda: benefits.partial_heal(team)
        ),
    }

    # ---------------------------------------------------------
    # EPIC
    # ---------------------------------------------------------

    epic_blessings = {
        "divine healing": (
            "The shrine releases an overwhelming wave of healing.",
            lambda: benefits.heal(team)
        ),

        "tranquility": (
            "All fear and exhaustion seem to vanish from your army.",
            lambda: benefits.reduce_tension(team, 0.1)
        ),

        "ancient treasure": (
            "An ancient offering is revealed beneath the shrine.",
            lambda: benefits.gain_gold(team, 5000, 15000)
        ),

        "blessing of strength": (
            "The shrine permanently strengthens every warrior.",
            lambda: benefits.buff_power(team, 4)
        ),

        "blessing of guardianship": (
            "The shrine permanently strengthens every warrior's defenses.",
            lambda: benefits.buff_armor(team, 4)
        ),

        "blessing of the heroes": (
            "The shrine recognizes the greatest warriors in your army.",
            lambda: benefits.buff_heroes(team, 8, 5)
        ),

        "heroes restored": (
            "The shrine's ancient power completely restores your heroes.",
            lambda: benefits.restore_heroes(team)
        ),

        "warrior's ascension": (
            "The shrine greatly empowers the champions of your army.",
            lambda: benefits.buff_heroes(team, 5, 5)
        ),

        "blessing of experience": (
            "The shrine grants every warrior greater experience gain.",
            lambda: benefits.buff_xp(team, 0.5)
        ),
    }

    # Pick the appropriate blessing pool.
    if rarity == "COMMON":
        ava_blessings = random.choices(list(common_blessings.items()), k=3)
        blessings = common_blessings
    elif rarity == "RARE":
        ava_blessings = random.choices(list(rare_blessings.items()), k=3)
        blessings = rare_blessings
    else:
        ava_blessings = random.choices(list(epic_blessings.items()), k=3)
        blessings = epic_blessings

    # ---------------------------------------------------------
    # CHOICE
    # ---------------------------------------------------------

    while True:
        print("\nAvailable blessings:")

        for name, (description, _) in ava_blessings:
            print(f" - {name.title()}: {description}")

        choice = input("\nChoose a blessing: ").lower().strip()

        if choice not in [name for name, _ in ava_blessings]:
            print("Please choose a valid blessing.")
            continue

        break

    print(f"\nYou choose the {choice.title()} blessing.")
    print()

    _, effect = blessings[choice]
    effect()

    print("=" * 50)


def gamble(team):
    """
    Risk gold for larger rewards.

    50%:
        Lose gold

    50%:
        Gain relic, elite unit, or treasure.
    """

    if team.gold <= 0:
        print("You have no gold to gamble.")
        return

    while True:
        amount = input(f"How much gold would you like to gamble? (0-{team.gold}, or 'none'): ")

        if amount.lower() == "none":
            return

        try:
            amount = int(amount)
        except ValueError:
            if amount == "":
                return
            print("Enter a number.")
            continue

        if amount > team.gold:
            amount = team.gold

        if 0 <= amount <= team.gold:
            break

    if amount == 0:
        return

    team.gold -= amount

    print("--Type of Gamble--")

    gamble_type = spinning_choice(["wheel", "fight", "cards"], {"wheel": "Spin the Wheel", "fight": "Bet on a Fight", "cards": "Pick a Card"})



    if gamble_type == "wheel":
        success = spinning_choice(["win", "lose", "win", "lose", "win"], spin_multiplier=0.7, sleep_multiplier=1)

        if success == "lose":
            print(f"You lose {amount} gold.")
            return

        else:
            print("Reward!")

            reward = spinning_choice(["gold", "gold", "unit", "relic"])

            if reward == "gold":
                winnings = amount * random.randint(2, 5)
                team.gold += winnings
                print(f"You win {winnings} gold!")

            elif reward == "unit":
                ava = team.nation_2
                ava = powerful_aligned_units.get(ava, ['Beorn', 'GreatEagle'])
                unit = random.choice(ava)
                team.units.add(crereturn(unit))
                print(f"You recruit a {unit}!")

            else:  # relic
                available = [x for x in item_list if x not in team.team_items]

                if available:
                    item = random.choice(available)
                    print(f"You win the relic: {item}")

                    names = sorted({u.name for u in team.units if not u.item})

                    if names:
                        while True:
                            choice = input(
                                f"Who should receive it? ({', '.join(names)}): "
                            )

                            try:
                                unit = next(iter(sorted([u for u in team.units if u.name == choice], key=lambda x: x.level)))
                                break
                            except StopIteration:
                                print("Please enter a valid unit.")

                        team.add_item(item, unit)
                else:
                    winnings = amount * 4
                    team.gold += winnings
                    print(f"No relics remained, so you receive {winnings} gold instead.")

    if gamble_type == "fight":
        value_target = random.randint(300, 3000)
        try:
            combatant1 = random.choice([x for x in final_creatures_list if abs(cre_dict[x]["value"]-value_target)<value_target/10])
            combatant2 = random.choice([x for x in final_creatures_list if abs(cre_dict[x]["value"]-value_target)<value_target/10])
        except Exception:
            combatant1, combatant2 = "HaradrimSerpentGuard", "HaradrimSerpentGuard"
        combatant1 = crereturn(combatant1)
        combatant2 = crereturn(combatant2)
        while True:
            player_choice = input(f"Would you like to bet on 1: a {combatant1.name} or 2: a {combatant2.name} (or 3: spend 200 gold to research the combatants)? ")
            try:
                player_choice = int(player_choice)
            except Exception:
                player_choice = 1
                print(f"{combatant1.name} has been chosen for you.")
            if player_choice == 3 and team.gold >= 200:
                team.gold -= 200
                for combatant in [combatant1, combatant2]:
                    print(combatant.name)
                    print(f"Health: {combatant.health}, Armor: {combatant.armor}, Damage: {combatant.power}, Accuracy: {combatant.accuracy}\nTotal ability levels: {sum(combatant.abilities.values())}")
                    continue
            break
        team1, team2 = battlesetup({combatant1}, 0, {combatant2}, 0, sleep=0.2, narration=True, extended_stats=True)
        if (team1 and player_choice == 1) or (team2 and player_choice == 2):
            print("You won the bet, congratulations.")
            recive = amount*random.randint(3, 5)
            print(f"You will recive {recive} gold!")
            team.gold += recive
        else:
            print("You lost the bet and your money, sorry.")

    if gamble_type == "cards":
        card_amounts = [0, 2, 3]
        print("There are three cards, one will lose your money, one will double your money, one will triple your money.")
        while True:
            random.shuffle(card_amounts)
            print("The cards have been shuffled.")
            card_choice = input("Would you like to choose card 1, 2, or 3? ")
            try:
                card_choice=int(card_choice)
            except Exception:
                card_choice = 1
                print("Card 1 has been chosen for you.")
            gain_mul = card_amounts[card_choice-1]
            if gain_mul == 0:
                gain = 0
                print("You chose the wrong card and lost the money you gambled.")
                break
            else:
                gain = amount*gain_mul
                more = input(f"Your gambling money was multiplied by {gain_mul}, would you like to continue and gamble this as well (y/n)? ")
                if more.lower() == "n":
                    break
        team.gold += gain
        print(f"You gained {gain-amount} money gambling today")



def scout(team):
    """
    Reveal future nodes.
    Reduce next battle difficulty.
    Chance to avoid ambush.
    """
    scout_types = {"terrain": 600, "formation": 450, "fortress": 250, "weaknesses": 400, "enemy": 600}
    print(f"You have {team.gold} gold available to spend on scouting.")
    scout_choice = input(f"Would you like to scout the terrain, possible formations, enemy fortresses, enemy weaknesses, or enemy positions (costs: {scout_types})? ")
    if scout_choice in scout_types:
        if team.gold >= scout_types[scout_choice]:
            team.gold -= scout_types[scout_choice]
            print(f"You have scouted the {scout_choice}.")
            if scout_choice == "terrain":
                terrain_types = gamestages[team.region_name]["terrains"]
                terrain_type = max(terrain_types, key=terrain_types.get)
                input(f"The most common terrain type in this region is {terrain_type}.")
                for unit in team.units:
                    for tag in terrain_tags:
                        if tag in unit.tags:
                            terrain_tags[tag] += 1
                terr_bonus = max(terrain_tags, key=terrain_tags.get)
                input(f"{terrain_type} affects {terrain_tags[terr_bonus]} of your {terr_bonus}, making their capacity {terrains[terrain_type][terr_bonus]*100}%")

            elif scout_choice == "formation":
                display_number = random.randint(1, 3)
                team_factions = {x.inherits for x in team.units}
                display_number = min(display_number, len(team_factions))
                faction_numbers = {x: len([y for y in team.units if y.inherits == x]) for x in team_factions}
                sorted_factions = sorted(faction_numbers.keys(), key=lambda x: faction_numbers[x], reverse=True)
                sorted_formations = {faction_formations[x]["faction_requirements"]: (x, faction_formations[x]) for x in faction_formations if faction_formations[x]["faction_requirements"] in sorted_factions}
                for x in range(min(display_number, len(sorted_factions))):
                    formation_name, formation_info = sorted_formations.get(sorted_factions[x])
                    tag_requirements = [f"{number} {tag}s" for tag, number in formation_info["requirements"].items()]
                    input(f"You have scouted the {formation_name} formation\nFaction: {formation_info['faction_requirements']}")
                    input(f"To use this formation, you need {', '.join(tag_requirements)}")
                    input(f"Each of these units will have a {formation_info['effect frequency']*100}% chance to get {[', '.join(f'+{number} {att}' for att, number in formation_info["effects"].items())]}.")
                    input(f"Each of these units will have a {formation_info['ability frequency']*100}% chance to get {[', '.join(f'{abi} level {number}' for abi, number in formation_info['abilities'].items())]}.")

            elif scout_choice == "fortress":
                stronghold_dict = {"Isengard": "Orthanc", "Gondor": "Minas Tirith", "Khazad-dum": "Kazad-Dum", "Gondolin": "Gondolin", "Mordor": "Barad-Dur"}
                if team.region_name in stronghold_dict:
                    fortress = stronghold_dict[team.region_name]
                    input(f"At the end of this region, you will encounter the enemy fortress {fortress}.")

            elif scout_choice == "weaknesses":
                enemies = {enemy for stage in gamestages[team.region_name]["stages"] for enemy in stage}
                incom = True
                for enemy in enemies:
                    enemy_unit = crereturn(enemy)
                    if enemy_unit.weak_to:
                        input(f"You have discovered that the enemy {enemy_unit.name} is weak to {enemy_unit.weak_to} damage.")
                        incom = random.random() < 0.5
                if incom or random.random() < 0.5:
                    for x in range(random.randint(1, 3)):
                        input(f"You have discovered that {random.choice(battle_tips)}")


            elif scout_choice == "enemy":
                team.ambushing += random.randint(1, 2)
                input("You send many scouts out to find the enemy, and they will let you ambush the enemy in the next battle.")
        else:
            print("You do not have enough gold to scout that.")

def units_scout(team):
    if len(team.units) < 5:
        return None
    scout_number = make_number(input("How many scouting parties would you like to deploy? (0-3) "))
    if scout_number == 0 or len(team.units) < scout_number*2:
        return None
    group_num = make_number(input(f"How many units would you like in each group? (1-{round(len(team.units)/scout_number)}) "), round(len(team.units)/30), 1, round(len(team.units)/scout_number))
    for _number in range(scout_number):
        scout_group = set()
        choosable = list(team.units)
        random.shuffle(choosable)
        scout_group.update(random.sample(choosable, group_num))
        if any(unit.is_hero for unit in scout_group):
            scout_group.remove(next(x for x in scout_group if x.is_hero))
            random.shuffle(choosable)
            scout_group.update(random.sample(choosable, 1))
        team.scout_groups.append(scout_group)
        team.units.difference_update(scout_group)
    team.scouting_score = scout_number*(1 if group_num < 10 else 2)*0.1*team.scouting_bonus
