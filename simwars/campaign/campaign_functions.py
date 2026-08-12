from simwars.model.crea_asbly import teamadd, battlesetup, crereturn
from simwars.ui.team_ui import team_ui
import random
from simwars.campaign.gamestages import roundval
from simwars.rewards import reward_xp
# from simwars.campaign.player_team import PlayerTeam
from simwars.model.real_creatures import tier2, final_creatures_list, cre_dict
from simwars.campaign.items import item_list
from simwars.model.nations import NEUTRAL
import time

powerful_aligned_units = {'BlackBeast': ['Balrog', 'DragonOfTheNorth'], 'BlackNumenorean': ['BlackGuard', 'BlackNumenoreanChampion'], 'Dunedain': ['Aragorn', 'DunedainChampion'], 'Edain': ['Turin', 'Hurin'], 'Eldar': ['Fingolfin', 'Elrond'], 'Ents': ['Fangorn', 'Ent'], 'Eorlingas': ['Helm', 'Eorl'], 'Goblin': ['GoblinBow', 'GoblinCaptain'], 'Gondorian': ['Boromir', 'Trebuchet'], 'HighElf': ['Gil-galad', 'HighElfChampion'], 'Hobbits': ['Bandobras', 'TookBow'], 'Meteors': ['Meteor'], 'MordorOrc': ['Gothmog', 'Grond'], 'MountainDwarf': ['Durin', 'Thorin'], 'Numenorean': ['Elendil', 'NumenoreanChampion'], 'Ringwraith': ['Witch-King', 'NazgulMounted'], 'Southrons': ['HaradrimMumakil', 'EasterlingKataphrakt'], 'Troll': ['TrollKing', 'OlogHai'], 'UrukHai': ['IsengardBallista', 'UrukHaiWarg'], 'VolcanoDwarf': ['VolcanoDwarfChampion', 'DwarvenFlamecaster'], 'WildBeasts': ['Beorn', 'GreatEagle'], 'Wizard': ['Gandalf', 'Saruman'], 'WoodElf': ['Thranduil', 'Legolas']}
buffs_dict = {"Buff Armor": 1000, "Sharpen Weapons": 1000}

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

    while remaining_enemy:
        input("You have failed, try again.")
        result = stage_func(team.units)
        team.units, remaining_enemy, team.gold, _trash = result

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
        item = random.choice([x for x in possible_items if x not in team.team_items])
        input(f"You will recive {item}")
        names = {x.name for x in team.units if not x.item}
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
    bonuses = {"Buff Armor": lambda x: setattr(x, "max_armor", x.max_armor + 1), "Sharpen Weapons": lambda x: setattr(x, "max_power", x.max_power + 1)}
    spend_gold = round(team.gold/2)
    if spend_gold > 100:
        team.gold -= spend_gold
        spend_gold = round(spend_gold*2)
        team.units, spend_gold = team_ui(spend_gold, forbidden_units=[x for x in final_creatures_list if x not in team.allowed_units], current_team=team.units, nation=team.nation, audio_level=team.audio_level)
    if team.gold >= 1000:
        buy = input(f"Would you like to pay for one of the following (enter the name of the bonus)? {buffs_dict} ")
        if buy in buffs_dict:
            for x in team.units:
                if random.random() < 0.3:
                    bonuses[buy](x)
                    bonuses[buy](x)
            team.gold = max(team.gold-1000, 0)



def training(team):
    """
    Spend gold to grant XP.
    No battle.
    """
    print("You now have the chance to pay for the training of your units.")
    options = {x.display_name for x in team.units}
    while True:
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
        xp_per_units = round((amount/len(units))/4)
        number_of_units = len([x for x in team.units if x.name == units[0].name])
        for unit in units:
            unit.gain_xp(xp_per_units, number_of_units)
        print(f"Each unit with that name gained {xp_per_units} xp.")
        team.gold -= amount




def rescue(player):
    """
    Small battle.

    Reward:
    - Unique hero
    - Elite troop
    - Permanent ally
    """


def forge(player):
    """
    Upgrade equipment.
    Improve relics.
    Reroll relic stats.
    """


def shrine(team):
    """
    Choose one blessing.

    +Attack
    +Armor
    +Healing
    +Gold gain
    """

    print("You discover an ancient shrine.")

    blessings = {
        "attack": ("Guide your warriors' weapons.", lambda u: setattr(u, "power", u.max_accuracy + 1)),
        "armor": ("Bless your warriors with protection.", lambda u: setattr(u, "armor", u.max_armor + 1)),
        "healing": ("Restore your army to full health.", None),
        "fortune": ("Receive an offering of gold.", None),
    }

    while True:
        print("\nAvailable blessings:")
        for name, (desc, _) in blessings.items():
            print(f" - {name}: {desc}")

        choice = input("Choose a blessing: ").lower()

        if choice not in blessings:
            print("Please choose a valid blessing.")
            continue

        break

    if choice == "healing":
        team.heal_army(True)
        print("Your army is completely healed.")

    elif choice == "fortune":
        reward = random.randint(500, 2000)
        if random.random() < 0.1:
            reward *= 15
        team.gold += reward
        print(f"The shrine grants you {reward} gold.")

    else:
        _, effect = blessings[choice]
        for unit in team.units:
            effect(unit)
        print(f"All of your units receive the {choice} blessing.")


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
            print("Enter a number.")
            continue

        if 0 <= amount <= team.gold:
            break

    if amount == 0:
        return

    team.gold -= amount
    gamble_list = ["wheel", "fight", "cards"]
    gamble_print = {
        "wheel": "Spin the Wheel",
        "fight": "Bet on a Fight",
        "cards": "Pick a Card",
    }

    random.shuffle(gamble_list)

    print("--Type of Gamble--")

    spins = random.randint(10, 20)

    for i in range(spins):
        time.sleep(0.05 + i * 0.04)
        gamble_type = gamble_list[i % len(gamble_list)]
        print(gamble_print[gamble_type])

    if gamble_type == "wheel":
        if random.random() < 0.4:
            print(f"You lose {amount} gold.")
            return

        print("Lady Luck smiles upon you!")

        reward = random.choice(["gold", "gold", "gold", "unit", "gold", "relic"])

        if reward == "gold":
            winnings = amount * random.randint(2, 4)
            team.gold += winnings
            print(f"You win {winnings} gold!")

        elif reward == "unit":
            ava = team.nation if team.nation else NEUTRAL

            av = [
                unit
                for faction in ava
                for unit in powerful_aligned_units.get(faction, "WildBeasts")
            ]
            unit = random.choice(av)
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
        value_target = random.randint(1000, 2000)
        try:
            combatant1 = random.choice([x for x in final_creatures_list if abs(cre_dict[x]["value"]-value_target)<200])
            combatant2 = random.choice([x for x in final_creatures_list if abs(cre_dict[x]["value"]-value_target)<200])
        except Exception:
            combatant1, combatant2 = "HaradrimSerpentGuard", "HaradrimSerpentGuard"
        combatant1 = crereturn(combatant1)
        combatant2 = crereturn(combatant2)
        player_choice = input(f"Would you like to bet on 1: a {combatant1.name} or 2: a {combatant2.name}? ")
        try:
            player_choice = int(player_choice)
        except Exception:
            player_choice = 1
            print(f"{combatant1.name} has been chosen for you.")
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



def scout(player):
    """
    Reveal future nodes.
    Reduce next battle difficulty.
    Chance to avoid ambush.
    """
