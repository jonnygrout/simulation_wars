from simwars.model.crea_asbly import teamadd, battlesetup
from simwars.ui.formation_ui import set_formations_ui
from simwars.ui.team_ui import team_ui

# make different types of things, battles, rewards, rest stops, shops, ...

# Fight an enemy army.
# Main source of gold and XP.
def battle(player, enemy):
    """
    - Generate an enemy army.
    - Run the battle.
    - Gain gold.
    - Gain normal XP.
    - Increase tension.
    """
    pass


# Spend gold.
# Main source of new units and permanent army upgrades.
def shop(player):
    """
    - Recruit new units.
    - Upgrade existing units.
    - Buy consumables.
    - Refresh shop inventory.
    """
    pass


# Equip a powerful artifact.
# Small reward with long-term impact.
def relic(player):
    """
    - Generate 2-4 random relics.
    - Player chooses one.
    - Equip to a hero/unit.
    - Increase tension slightly.
    """
    pass


# Extremely difficult encounter.
# High risk, huge reward.
def boss(player, boss_unit):
    """
    - Fight a legendary enemy.
    - Enemy has elite followers.
    - Large XP bonus.
    - Rare relic possible.
    - Large gold reward.
    """
    pass


# Recover the army.
# Trade progression for safety.
def rest_stop(player):
    """
    - Heal all units.
    - Remove injuries/debuffs.
    - Lower tension.
    - Small morale bonus.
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