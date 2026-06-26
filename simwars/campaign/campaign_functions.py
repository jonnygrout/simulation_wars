from simwars.model.crea_asbly import teamadd, battlesetup
from simwars.ui.formation_ui import set_formations_ui
from simwars.ui.team_ui import team_ui
import random
from simwars.campaign.gamestages import roundval
from simwars.rewards import reward_xp
from simwars.campaign.player_team import PlayerTeam
from simwars.model.real_creatures import tier2

def battle(stage_func, fight_dict, team:PlayerTeam, forbidden=None):
    """
    - Generate an enemy army.
    - Run the battle.
    - Gain gold.
    - Gain normal XP.
    - Increase tension.
    """
    if forbidden is None:
        forbidden = []

    # build enemy
    enemy_team = teamadd(set(), fight_dict)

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
                forbidden=forbidden,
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
    reward = roundval(enemy_team, 0.2-((team.difficulty-1)/30))

    team.reward(reward, forbidden, spend=False)

    reward_xp(team.units, enemy_team, 1-((team.difficulty-1)/10))



def shop(team:PlayerTeam, forbidden):
    """
    - Recruit new units.
    - Upgrade existing units.
    - Buy consumables.
    """
    team.spend_gold([x for x in tier2 if x not in forbidden])

    pass


def relic(team:PlayerTeam, region_number, possible_items):
    if random.random() < 0.1+region_number/10 and possible_items:
            item = random.choice([x for x in possible_items if x not in team.team_items])
            input(f"You will recive {item}")
            names = {x.name for x in team.units}
            while True:
                unit = input(f"Who do you want to recive the item: {", ".join(sorted(names))}? ")
                try:
                    unit = next(iter(x for x in team.units if x.name == unit and not x.item))
                    break
                except StopIteration:
                    print("Please type in a valid unit.")
            team.add_item(item, unit)


def boss(player, boss_unit):
    """
    - Fight a legendary enemy.
    - Enemy has elite followers.
    - Large XP bonus.
    - Rare relic possible.
    - Large gold reward.
    """
    pass


def rest_stop(player):
    """
    - Heal all units.
    - Remove injuries/debuffs.
    - Lower tension.
    - No gold or XP.
    """
    pass


def event(player):
    """
    Random story event.

    Example:
    - Lose gold to help refugees.
    - Gain a volunteer.
    - Ambushed.
    - Find supplies.
    """


def merchant(player):
    """
    Smaller shop.
    Sells relics, potions, buffs.
    """


def training(player):
    """
    Spend gold to grant XP.
    No battle.
    """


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


def shrine(player):
    """
    Choose one blessing.

    +Attack
    +Armor
    +Healing
    +Gold gain
    """


def gamble(player):
    """
    Risk gold for larger rewards.

    50%:
        Lose gold

    50%:
        Gain relic, elite unit, or treasure.
    """


def scout(player):
    """
    Reveal future nodes.
    Reduce next battle difficulty.
    Chance to avoid ambush.
    """