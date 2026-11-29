from simwars.campaign.player_team import PlayerTeam
from simwars.model.crea_asbly import battlesetup, teamadd
from simwars.paths import DATA_DIR
from simwars.sounds import sound_manager
from simwars.ui.team_ui import team_ui, get_faction_color
from math import floor
from simwars.model.real_creatures import cre_dict
import simwars.campaign.locations as loc
import random
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel


with open(DATA_DIR / "terrains.json") as cre_file:
    terrains = json.load(cre_file)

with open(DATA_DIR / "gamestages.json") as f:
    gamestages = json.load(f)

class Tile:
    army = None
    function = None
    terrain = None
    owner = None
    index = None
    fortress = None
    text = None

def create_sub_army(team, units):
    sub_army = PlayerTeam("generic")
    sub_army.units = units
    sub_army.hero = team.hero
    sub_army.name = team.name
    sub_army.time = team.time
    sub_army.audio_level = team.audio_level
    return sub_army

input("Welcome to the Back and Forth Campaign! In this campaign, you will be moving back and forth between two regions, fighting for control. Press Enter to continue...")
tile_number = input("How many tiles do you want in this campaign? (Default is 5, must be odd and over 3) ")
try:
    tile_number = int(tile_number)
    if tile_number % 2 == 0:
        print("You entered an even number, so 1 has been added to make it odd.")
        tile_number += 1
    if tile_number < 3:
        print("You entered a number less than 3, so 3 has been chosen.")
        tile_number = 3
except Exception:
    tile_number = 5
# Combined settings
audio = input("How much audio do you want in this game(1,2,3)? ")
try:
    audio_level = int(audio)-1
except Exception:
    audio_level = 2
if audio_level >= 2:
    sound_manager.shorter_audio = True
time = input("How fast do you want battles to go? 1: fast, 2: medium, 3: slow ")
if time == "":
    time = 2
try:
    time = float(time)
except Exception:
    time = 2
    print("You did not enter a valid option, medium has been chosen.")
time = time / 2
# Team creation
input("\nPlayer 1, make your army! First you will select one commander.")
team1 = PlayerTeam("2_player", False, set_army=False, give_ring=False)
input("\nPlayer 2, make your army! First you will select one commander.")
team2 = PlayerTeam("2_player", False, set_army=False, give_ring=False)
for team in [team1, team2]:
    team.time = time
    team.audio_level = audio_level

print("")
tile_map = []
half_way = floor(tile_number / 2)
used_forts = []
console = Console()
grid = Table.grid(expand=True, padding=(0, 1))
grid.add_column(ratio=2)
for x in range(tile_number):
    tile = Tile()
    tile.index = x
    tile.owner = team1 if x < half_way else team2 if x > half_way else None
    if tile.owner:
        tile.terrain = random.choice(loc.terrain_suitability.get(tile.owner.nation, list(terrains)))
    else:
        tile.terrain = random.choice(list(terrains))
    
    if x == 0:
        grid.add_column(ratio=2)
        tile.army = create_sub_army(team1, team1.units)
        tile.fortress = random.choice(loc.creature_fortresses.get(team1.nation_2, [loc.fortress]))
        used_forts.append(tile.fortress)
    elif x == tile_number - 1:
        grid.add_column(ratio=2)
        tile.army = create_sub_army(team2, team2.units)
        tile.fortress = random.choice(loc.creature_fortresses.get(team2.nation_2, [loc.fortress]))
        used_forts.append(tile.fortress)
    if x == half_way:
        grid.add_column(ratio=2)
        while tile.fortress in used_forts or tile.fortress is None:
            tile.fortress = random.choice(loc.all_forts)
    else:
        grid.add_column(ratio=2)
    tile_map.append(tile)
grid.add_column(ratio=2)


def update_text():
    grid.rows.clear()
    panels = [Panel(f"Tile {tile.index+1}\nTerrain: {tile.terrain}\nFortress: {tile.fortress.__name__ if tile.fortress else 'None'}\nArmy: {bool(tile.army)}\n{tile.text if tile.text else ''}", title=f"Tile {tile.index+1}", border_style="#ffffff" if not tile.owner else get_faction_color(tile.owner.nation_2, True, 2)) for tile in tile_map]
    panels.insert(0, Panel(f"Player 1: {team1.name}\nNation: {team1.nation}\nCommander: {team1.hero.name}\nUnits: {len(team1.units)}", title="Player 1", border_style=get_faction_color(team1.nation_2, True, 2)))
    panels.append(Panel(f"Player 2: {team2.name}\nNation: {team2.nation}\nCommander: {team2.hero.name}\nUnits: {len(team2.units)}", title="Player 2", border_style=get_faction_color(team2.nation_2, True, 2)))
    grid.add_row(*panels)
    console.print(grid)

update_text()