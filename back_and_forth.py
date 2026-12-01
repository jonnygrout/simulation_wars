from simwars.campaign.player_team import PlayerTeam
from simwars.model.crea_asbly import battlesetup, teamadd
from simwars.paths import DATA_DIR
from simwars.sounds import sound_manager
from simwars.ui.team_ui import team_ui, get_faction_color
from math import floor
from simwars.model.real_creatures import cre_dict
import simwars.campaign.locations as loc
from textual import work
import random
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.widgets import Static, Input, RichLog
from simwars.campaign.rewards import reward_xp
import sys

class GameState:
    def __init__(self, tile_map, team1, team2):
        self.tile_map = tile_map
        self.team1, self.team2 = team1, team2
        self.current = team1
        self.moved = set()      # armies that have moved this turn
        self.log = []           # messages to show on the next launch
        self.won = None
        self.buying_time = 0
    
    def tile_of(self, army):
        return next((t for t in self.tile_map if t.army is army), None)

    def all_moved(self) -> bool:
        return all(a in self.moved for a in self.current.sub_armies if self.tile_of(a))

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
    start_of = None
    def load(self):
        if self.army:
            if self.fortress:
                self.fortress(self.army)
            loc.terrain_applier(self.army.units, self.terrain)

def roundval(team, mult):
    def test_team(team: set) -> int:
        tval = 0
        for x in team:
            tval += x.value
        return tval
    val = round(mult * test_team(team))

    if val < 100:
        return round(val)

    if val < 1000:
        return round(val, -1)

    if val < 10000:
        return round(val, -2)

    return round(val, -3)

def create_sub_army(team, units):
    sub_army = PlayerTeam("generic")
    sub_army.units = units
    team.sub_armies.append(sub_army)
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
# time = 1
# audio_level = 0
# tile_number = 5
team1 = PlayerTeam("2_player", False, set_army=False, give_ring=False)
if not team1.name:
    team1.name = "Player 1"
input("\nPlayer 2, make your army! First you will select one commander.")
team2 = PlayerTeam("2_player", False, set_army=False, give_ring=False)
if not team2.name:
    team2.name = "Player 2"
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
        loc.terrain_applier(tile.army.units, tile.terrain)
        tile.start_of = team1
        tile.fortress = random.choice(loc.creature_fortresses.get(team1.nation_2, [loc.fortress]))
        tile.fortress(tile.army)
        used_forts.append(tile.fortress)
    elif x == tile_number - 1:
        grid.add_column(ratio=2)
        tile.army = create_sub_army(team2, team2.units)
        loc.terrain_applier(tile.army.units, tile.terrain)
        tile.start_of = team2
        tile.fortress = random.choice(loc.creature_fortresses.get(team2.nation_2, [loc.fortress]))
        tile.fortress(tile.army)
        used_forts.append(tile.fortress)
    if x == half_way:
        grid.add_column(ratio=2)
        while tile.fortress in used_forts or tile.fortress is None:
            tile.fortress = random.choice(loc.all_forts)
    else:
        grid.add_column(ratio=2)
    tile_map.append(tile)
grid.add_column(ratio=2)


def generate_money(state, team):
    owned_tiles = 0
    for tile in state.tile_map:
        if tile.owner is team:
            owned_tiles += 1
            if tile.fortress:
                owned_tiles += 1
    bonus_money = owned_tiles * 200
    team.gold += bonus_money

def end_turn(state):
    if state.won:
        print(f"{state.current.name} Won!!")
        sys.exit()
    for s_army in state.current.sub_armies:
        state.current.gold += s_army.gold
        s_army.gold = 0
    state.moved = set()
    state.current = state.team2 if state.current is state.team1 else state.team1

    for tile in state.tile_map:
        tile.load()
    generate_money(state, state.current)
    state.buying_time += 1
    state.log.append(f"[bold]{state.current.name}'s turn.[/bold]")

def resolve_move(state, army, dest_index):
    if army is None:
        state.log.append("[yellow]Click one of your armies first.[/yellow]")
        return

    src = state.tile_of(army)
    if not 0 <= dest_index < len(state.tile_map):
        state.log.append("[yellow]Can't move off the board.[/yellow]")
        return

    dest = state.tile_map[dest_index]

    if dest.army in state.current.sub_armies:
        state.log.append("[yellow]You have combined two of your armies.[/yellow]")
        for unit in army.units:
            unit.delete_bonus_change("terrain")
            unit.delete_bonus_change("location")
        if dest.fortress:
            units_pur = state.current.spend_gold(spend_limit=round(state.current.gold / 3), return_units=True)
            army.units.update(units_pur)
            dest.fortress(army)
        loc.terrain_applier(army.units, dest.terrain)
        dest.army.units.update(army.units)
        army.units = set()
        src.army = None
        state.moved.add(dest.army)
        return

    if dest.army:
        state.log.append(f"[bold]Battle at tile {dest.index + 1}![/bold]")
        src_reward = (roundval(dest.army.units, 0.5), reward_xp(team.units, dest.army.units, 1, return_number=True))
        dest_reward = (roundval(src.army.units, 0.5), reward_xp(team.units, src.army.units, 1, return_number=True))

        src.army.units, dest.army.units = battlesetup(src.army.units, 0, dest.army.units, 0, sleep=dest.army.time, xp=1.8, narration=True, extended_stats=True
                    , team1_ambushed=dest.army.ambushing, chokepoint=dest.army.chokepoint, army_bonuses=True, team2_ambushed=src.army.ambushing
                    ,random_stuff=False, team1_name=src.army.name, team2_name=dest.army.name, titles=True, audio_level=dest.army.audio_level)
        
        if not dest.army.units:
            src.army = None
            dest.army = army
            for unit in army.units:
                if unit.health > 0:
                    unit.gain_xp(src_reward[1], len([x for x in army.units if x.name == unit.base_name]))
            army.reward(src_reward[0])
        else:
            src.army = None
            for unit in dest.army.units:
                if unit.health > 0:
                    unit.gain_xp(dest_reward[1], len([x for x in dest.army.units if x.name == unit.base_name]))
            dest.army.reward(dest_reward[0])
    else:
        src.army = None
        dest.army = army

    for unit in army.units:
        unit.delete_bonus_change("terrain")
        unit.delete_bonus_change("location")
    if dest.fortress:
        units_pur = state.current.spend_gold(spend_limit=round(state.current.gold / 3), return_units=True)
        army.units.update(units_pur)
        dest.fortress(army)
    loc.terrain_applier(army.units, dest.terrain)
    dest.owner = state.current
    state.moved.add(army)
    state.log.append(f"Army moved to tile {dest.index + 1}.")
    if dest.start_of not in [None, state.current]:
        state.won = state.current





def player_panel(team, title):
    body = (
        f"{team.name}\n"
        f"Nation: {team.nation}\n"
        f"Commander: {team.hero.name}\n"
        f"Units: {len(team.units)}"
    )
    return Panel(body, title=title, border_style=get_faction_color(team.nation_2, True, 2))

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal
from textual.widgets import Static, RichLog, Footer
from rich.panel import Panel
from concurrent.futures import ThreadPoolExecutor


class TileWidget(Static):
    """A clickable box that represents one tile."""

    def __init__(self, tile, **kwargs):
        super().__init__(**kwargs)
        self.tile = tile

    def on_click(self) -> None:
        self.app.select_tile(self.tile)


def tile_panel(tile, selected=False, moved=False):
    fort = tile.fortress.__name__ if tile.fortress else "None"
    body = (
        f"Terrain: {tile.terrain}\n"
        f"Fortress: {fort}\n"
        f"Army: {bool(tile.army)}"
        f"{' (moved)' if moved else ''}\n"
        f"{tile.text or ''}"
    )
    if tile.owner:
        border = get_faction_color(tile.owner.nation_2, True, 0)
    elif selected:
        border = get_faction_color(tile.owner.nation_2, True, 2)
    else:
        border = "#ffffff"
    return Panel(body, title=f"Tile {tile.index + 1}", border_style=border)


class BoardApp(App):
    CSS = """
    #board { height: auto; }
    #board > Static { width: 1fr; height: auto; }
    #log { height: 8; }
    """

    BINDINGS = [
        Binding("left", "move(-1)", "Move left"),
        Binding("right", "move(1)", "Move right"),
        Binding("e", "end_turn", "End turn"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, state):
        super().__init__()
        self.state = state
        self.selected_army = None

    def compose(self) -> ComposeResult:
        with Horizontal(id="board"):
            yield Static(id="p1")
            for tile in self.state.tile_map:
                yield TileWidget(tile, id=f"tile{tile.index}")
            yield Static(id="p2")
        yield RichLog(id="log", markup=True)
        yield Footer()

    def on_mount(self) -> None:
        self.log_msg(f"[bold]{self.state.current.name}'s turn.[/bold] Click an army to select it.")
        self.refresh_board()

    # ---------- helpers ----------
    def log_msg(self, text: str) -> None:
        self.state.log.append(text)
        self.query_one(RichLog).write(text)

    def tile_of(self, army):
        return next((t for t in self.state.tile_map if t.army is army), None)

    def refresh_board(self) -> None:
        self.query_one("#p1", Static).update(player_panel(self.state.team1, "Player 1"))
        self.query_one("#p2", Static).update(player_panel(self.state.team2, "Player 2"))
        for widget in self.query(TileWidget):
            t = widget.tile
            widget.update(tile_panel(
                t,
                selected=bool(t.army) and t.army is self.selected_army,
                moved=bool(t.army) and t.army in self.state.moved,
            ))

    # ---------- selecting (called by TileWidget.on_click) ----------
    def select_tile(self, tile) -> None:
        if tile.army is None:
            self.log_msg("[yellow]No army on that tile.[/yellow]")
            return
        if tile.army not in self.state.current.sub_armies:
            self.log_msg("[yellow]That isn't your army.[/yellow]")
            return
        if tile.army in self.state.moved:
            self.log_msg("[yellow]That army has already moved this turn.[/yellow]")
            return
        self.selected_army = tile.army
        self.log_msg(f"Selected army on tile {tile.index + 1}. Use left/right to move it.")
        self.refresh_board()

    # ---------- moving ----------
    def action_move(self, direction: int) -> None:
        army = self.selected_army
        if army is None:
            return
        src = next(t for t in self.state.tile_map if t.army is army)
        dest_index = src.index + direction
        if 0 <= dest_index < len(self.state.tile_map):
            self.exit(("move", army, dest_index))    # board closes here
        

    def all_moved(self) -> bool:
        return all(a in self.state.moved for a in self.state.current.sub_armies if self.tile_of(a))

    # ---------- turn handling ----------
    def action_end_turn(self) -> None:
        self.exit(("end_turn", None))    # board closes here


state = GameState(tile_map, team1, team2)

while True:
    if state.buying_time % 5 == 0:
        for team in [team1, team2]:
            input(f"{team.name}, you get to recruit more units!")
            units_pur = team.spend_gold(return_units=True)
            new_army = create_sub_army(team, units_pur)
            start_tile = next(tile for tile in state.tile_map if tile.start_of == team)
            if start_tile.fortress:
                start_tile.fortress(new_army)
            loc.terrain_applier(new_army.units, start_tile.terrain)
            if start_tile.army:
                if start_tile.fortress:
                    start_tile.fortress(new_army)
            else:
                start_tile.army = new_army
                
    action = BoardApp(state).run()      # returns when the player does something

    if action is None or action[0] == "quit":
        break
    elif action[0] == "end_turn":
        end_turn(state)
    elif action[0] == "move":
        _, army, dest_index = action
        resolve_move(state, army, dest_index)   # plain code
        if state.all_moved():
            state.log.append("All armies have moved.")
            end_turn(state)