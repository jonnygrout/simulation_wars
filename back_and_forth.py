from simwars.campaign.player_team import PlayerTeam
from simwars.model.crea_asbly import battlesetup
from simwars.paths import DATA_DIR
from simwars.model.nations import nation_buffs
from simwars.ui.team_ui import get_faction_color
from math import floor
import simwars.campaign.locations as loc
import random
import json
from rich.panel import Panel
from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.widgets import Static, RichLog
from simwars.campaign.rewards import reward_xp
import sys
from simwars.campaign.campaign_functions import personal_shrine, recruitment, shrine, gamble, rest_stop, shop, merchant, training, scout, powerful_aligned_units
from simwars.model.crea_asbly import build_perc_team
from simwars.model.team_functions import tribes_tension
from simwars.model.real_creatures import nation_troops
import simwars.sounds.sound_manager as sm

def leader_powers(team:PlayerTeam):
    leader = team.hero.key
    if leader in ["Witch-King", "Ar-Pharazon"]:
        team.control_multiplier += 0.3

side_bonus_dict = [personal_shrine, recruitment, shrine, gamble, rest_stop, shop, merchant, training, scout]
with open(DATA_DIR / "factions/generic_faction_perc.json") as cre_file:
    perc_dict = json.load(cre_file)
nations = [
    "Goblin town",
    "Harad",
    "the Wild-lands",
    "Mirkwood",
    "Isengard",
    "Rohan",
    "the Wild North"
    "Gondor",
    "Khazad-dum",
    "the Dark-lands",
    "Numenor",
    "Gondolin",
    "Mordor"
]

class GameState:
    tile_map: list[list[Tile]]
    current: PlayerTeam
    moved: set
    log: list
    def __init__(self, tile_map, team1, team2, team3):
        self.tile_map = tile_map
        self.team1, self.team2 = team1, team2
        self.middle_team = team3
        self.current = team1
        self.moved = set()      # armies that have moved this turn
        self.log = []           # messages to show on the next launch
        self.won = None
        self.buying_time = 0

    def tile_of(self, army):
        return next((t for r in self.tile_map for t in r if t.army is army), None)

    def all_moved(self) -> bool:
        return all(a in self.moved for a in self.current.sub_armies if self.tile_of(a))

with open(DATA_DIR / "terrains.json") as cre_file:
    terrains = json.load(cre_file)

with open(DATA_DIR / "gamestages.json") as f:
    gamestages = json.load(f)

army_catagories = {
    (0, 60): 1, # Affects 1 square radius (itself)
    (61, 300): 2,
    (301, 1000): 3,
    (1001, 10000000000): 4
}

class Tile:
    army:PlayerTeam = None
    function = None
    terrain = None
    owner:PlayerTeam = None
    not_owner:PlayerTeam = None
    index:tuple[int, int] = None
    fortress = None
    text:str = None
    start_of:PlayerTeam = None
    turned_perc:float
    turned: dict[PlayerTeam: float]
    def __init__(self):
        self.turned = {}
        if random.random() < 0.2:
            self.function = True

    def load(self):
        for team, value in self.turned.items():
            if self.owner in self.turned:
                if value > max(100, self.turned[self.owner]):
                    self.not_owner = self.owner
                    self.owner = team
                if value > 150:
                    self.turned[team] = 130 + ((value-130)/3)
            else:
                if value > 100:
                    self.owner = team
                    self.not_owner = next(arm for arm in self.turned if arm != team)
        for team in self.turned:
            if self.army not in team.sub_armies:
                self.turned[team] *= 0.8

    @property
    def turned_perc(self):
        if self.not_owner:
            en_am = self.turned[self.not_owner]
            fr_am = max(self.turned[self.owner], 100)
            perc = round(en_am/fr_am, 1)
        else:
            am = max(self.turned.values())
            perc = round(am/100, 1)
        return perc

    def get_distance_from(self, dest_index):
        return sum([abs(self.index[ind]-dest_index[ind]) for ind in range(2)])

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
    if team.hero.key in ["Eorl", "Fingolfin"]:
        if team.hero.key == "Fingolfin" and len(units) == 1:
            sub_army.move_limit = 2
        else:
            sub_army.move_limit = 2
    if team.hero.key in ["Thranduil"]:
        sub_army.ambushing = 2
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
    sm.shorter_audio = True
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
# audio_level = 1
# tile_number = 7
team1 = PlayerTeam("test", False, set_army=False, give_ring=False)
team1.tier_access[team1.nation_2] += 3
if not team1.name:
    team1.name = "Player 1"
input("\nPlayer 2, make your army! First you will select one commander.")
team2 = PlayerTeam("test", False, set_army=False, give_ring=False)
team2.tier_access[team2.nation_2] += 3
if not team2.name:
    team2.name = "Player 2"
for team in [team1, team2]:
    team.time = time
    team.audio_level = audio_level
    leader_powers(team)
print("")
team3 = PlayerTeam("generic")
team3.name = "Neutral Team"
team3.make_hero(0, random.choice([cre for list in powerful_aligned_units.values() for cre in list]))
team3.align(True)
team3.nation = team3.hero.top_inherits
team3.nation_2 = team3.hero.inherits
nation_buffs(team3.nation)
tile_map = []
half_way = floor(tile_number / 2)
try:
    half_nation = next(nation for nation, cres in nation_troops.items() if team3.nation_2 in cres)
except StopIteration as e:
    print(team3.nation_2)
used_forts = []
# row number should be about 5
row_number = 1
for row in range(row_number):
    tile_row = []
    for x in range(tile_number):
        tile = Tile()
        tile.index = (row, x)
        tile.owner = team1 if x < half_way else team2 if x > half_way else team3
        tile.not_owner = team2 if x < half_way else team1 if x > half_way else team3
        if tile.owner:
            tile.terrain = random.choice(loc.terrain_suitability.get(tile.owner.nation, list(terrains)))
            tile.turned[tile.owner] = 100
            tile.turned[tile.not_owner] = 0

        if row == round((row_number-1)/2):

            if x == 0:
                tile.army = create_sub_army(team1, team1.units)
                loc.terrain_applier(tile.army.units, tile.terrain)
                tile.start_of = team1
                tile.fortress = random.choice(loc.creature_fortresses.get(team1.nation_2, [loc.fortress]))
                tile.fortress(tile.army)
                used_forts.append(tile.fortress)
            elif x == tile_number - 1:
                tile.army = create_sub_army(team2, team2.units)
                loc.terrain_applier(tile.army.units, tile.terrain)
                tile.start_of = team2
                tile.fortress = random.choice(loc.creature_fortresses.get(team2.nation_2, [loc.fortress]))
                tile.fortress(tile.army)
                used_forts.append(tile.fortress)
            if x == half_way:
                tile.fortress = random.choice(loc.creature_fortresses.get(team3.nation_2, [loc.fortress]))
                tile.army = create_sub_army(team3, build_perc_team(random.randint(40000, 100000), perc_dict[half_nation], "HaradrimSword", True))
        else:
            if x == half_way and random.random() < 0.7:
                tile.army = create_sub_army(team3, build_perc_team(random.randint(4000, 10000), perc_dict[half_nation], "HaradrimSword", True))
        tile_row.append(tile)
    tile_map.append(tile_row)



def generate_money(state, team):
    owned_tiles = 0
    for row in state.tile_map:
        for tile in row:
            if tile.owner is team:
                owned_tiles += 1
                if tile.fortress:
                    owned_tiles += 2
    bonus_money = owned_tiles * 250
    multi = 1.3 if team.hero.key in ["Durin", "Thorin"] else 1
    team.gold += round(bonus_money*multi)

def end_turn(state:GameState):
    state.buying_time = floor(state.buying_time)
    if state.won:
        print(f"{state.current.name} Won!!")
        sys.exit()
    for s_army in state.current.sub_armies:
        state.current.gold += s_army.gold
        s_army.gold = 0
        state.current.units.update(s_army.units)
        s_army.moved = 0
        s_army.since_fortress += 1
    state.moved = set()
    state.current = state.team2 if state.current is state.team1 else state.team1
    calculate_control(state, tile_map)
    for row in state.tile_map:
        for tile in row:
            tile.load()
    generate_money(state, state.current)
    state.buying_time += 1
    state.log.append(f"[bold]{state.current.name}'s turn.[/bold]")

def tile_battle(state, tile_1, tile_2):
    '''tile_1 is the invading tile, tile_2 is the defending tile'''
    state.log.append(f"[bold]Battle at tile {tile_2.index}![/bold]")
    army = tile_1.army
    src_reward = (roundval(tile_2.army.units, 0.5), reward_xp(tile_1.army.units, tile_2.army.units, 1, return_number=True))
    dest_reward = (roundval(tile_1.army.units, 0.5), reward_xp(tile_2.army.units, tile_1.army.units, 1, return_number=True))

    tile_1.army.units, tile_2.army.units = battlesetup(tile_1.army.units, 0, tile_2.army.units, 0, sleep=tile_2.army.time, xp=1.8, narration=True, extended_stats=True
                , team1_ambushed=tile_2.army.ambushing, chokepoint=tile_2.army.chokepoint, army_bonuses=True, team2_ambushed=tile_1.army.ambushing
                ,random_stuff=False, team1_name=tile_1.army.name, team2_name=tile_2.army.name, titles=True, audio_level=tile_2.army.audio_level)

    if not tile_2.army.units: # Invading army wins
        tile_1.army = None
        tile_2.army = army
        for unit in army.units:
            if unit.health > 0:
                unit.gain_xp(src_reward[1], len([x for x in army.units if x.name == unit.base_name]))
        army.reward(src_reward[0])
        return tile_1
    else: # Defending army wins
        tile_1.army = None
        for unit in tile_2.army.units:
            if unit.health > 0:
                unit.gain_xp(dest_reward[1], len([x for x in tile_2.army.units if x.name == unit.base_name]))
        tile_2.army.reward(dest_reward[0])
        return tile_2



def calculate_control(state:GameState, tile_map:list[list[Tile]]):
    for row in tile_map:
        for tile in row:
            if tile.army and tile.not_owner:
                control_power = tile.army.control_power
                army_owner = next(sup_army for sup_army in [state.team1, state.team2, state.middle_team] if tile.army in sup_army.sub_armies)
                if army_owner == state.middle_team:
                    continue
                for catagory in army_catagories:
                    if catagory[0] <= control_power <= catagory[1]:
                        range_of_effect = army_catagories[catagory]
                tile_ranges = {tile2: tile.get_distance_from(tile2.index) for row in tile_map for tile2 in row}
                for c_tile, dist in tile_ranges.items(): # Dist is the distance from the center tile
                    if dist < range_of_effect:
                        control = control_power
                        if tile.fortress:
                            control *= 2
                        control = control*0.5**dist
                        if tile.army not in state.middle_team.sub_armies:
                            if army_owner in c_tile.turned:
                                c_tile.turned[army_owner] += control
                            else:
                                c_tile.turned[army_owner] = control



def resolve_move(state:GameState, army, dest_index):
    if army is None:
        state.log.append("[yellow]Click one of your armies first.[/yellow]")
        return

    # Current tile
    src = state.tile_of(army)
    # If they are trying to move off the board
    if not 0 <= dest_index[0] < len(state.tile_map) or not 0 <= dest_index[1] < len(state.tile_map[dest_index[0]]):
        state.log.append("[yellow]Can't move off the board.[/yellow]")
        return

    # Destenation tile
    dest = state.tile_map[dest_index[0]][dest_index[1]]

    # Combining armies (you already have an army on destenation tile)
    if dest.army in state.current.sub_armies:
        state.log.append("[yellow]You have combined two of your armies.[/yellow]")
        move_to_tile(state, army, dest)
        dest.army.units.update(army.units)
        army.units = set()
        src.army = None
        state.current.sub_armies.remove(army)
        state.moved.add(dest.army)
        return

    if dest.start_of not in [None, state.current]: # If the destination is the player's fortress
        despr = next(team for team in [state.team1, state.team2] if team != state.current)
        despr.gold += 1000
        units_pur = despr.spend_gold(return_units=True)
        if dest.army:
            dest.army.units.update(units_pur)
        else:
            new_army = create_sub_army(despr, units_pur)
            dest.army = new_army
        winner = tile_battle(state, src, dest)
        if winner == src:
            state.won = state.current

    # Other person's army is there - fight
    elif dest.army:
        winner = tile_battle(state, src, dest)
        if winner == dest:
            return
    else: # Nobody is there - you move in
        src.army = None
        dest.army = army

    move_to_tile(state, army, dest)

def move_to_tile(state:GameState, army:PlayerTeam, tile:Tile):
    '''tile should be destination tile'''
    # Applying/deleting bonuses
    if army.hero.key in ["Azaghal", "Glaurung"] and random.random() < 0.3:
        tile.terrain = "Volcanic"
    for unit in army.units:
        unit.delete_bonus_change("terrain")
        unit.delete_bonus_change("location")
    if tile.fortress:
        units_pur = state.current.spend_gold(spend_limit=round(state.current.gold / 5), return_units=True)
        army.units.update(units_pur)
        tile.fortress(army)
        team.since_fortress = 0
    if tile.function:
        army.random_event(better_ones=random.random()<0.5, not_relic=True)
    loc.terrain_applier(army.units, tile.terrain)
    army.moved += 1
    if army.moved >= army.move_limit:
        state.moved.add(army)
    state.log.append(f"Army moved to tile {tile.index}.")


def player_panel(team, title):
    body = (
        f"{team.name}\n"
        f"Nation: {team.nation}\n"
        f"Commander: {team.hero.name}\n"
        f"Units: {len(team.units)}"
    )
    return Panel(body, title=title, border_style=get_faction_color(team.nation_2, True, 2))

from textual.binding import Binding
from textual.containers import Vertical
from textual.widgets import Footer


class TileWidget(Static):
    """A clickable box that represents one tile."""

    def __init__(self, tile, **kwargs):
        super().__init__(**kwargs)
        self.tile = tile

    def on_click(self) -> None:
        self.app.select_tile(self.tile)


def tile_panel(tile:Tile, selected=False, moved=False):
    try:
        army_color = get_faction_color(next(teamm.nation_2 for teamm in [team1, team2] if tile.army in teamm.sub_armies), True, 2)
    except StopIteration:
        army_color = "bold red"

    FORT = "[bold yellow]♜[/]"
    ARMY = f"[{army_color}]✕[/]"
    HERO = "[bold cyan]★[/]"
    MOVED = "[green]✓[/]"
    FUNCTION = "[bold red]★[/]"
    icons = []
    if tile.fortress:
        icons.append(FORT)
    if tile.army:
        icons.append(ARMY)
        if tile.army.hero in tile.army.units:
            icons.append(HERO)
    if moved:
        icons.append(MOVED)
    if tile.function:
        icons.append(FUNCTION)
    body = (
        f"{tile.terrain}\n"
        f"Turned: {tile.turned_perc if tile.turned_perc == "?" else tile.turned_perc*100}%"
        f"{"\n"+"".join(icons) if icons else ""}"
        f"{"\n" if tile.text else ''}{tile.text or ''}"
    )
    default = "#EAC41C" if selected else "#ffffff"

    if tile.not_owner and not selected:
        border = get_faction_color(tile.owner.nation_2, True, 0)
    else:
        border = default
    return Panel(body, title=f"Tile {tile.index}", border_style=border)


class BoardApp(App):
    CSS = """
#outer { height: auto; }
#p1, #p2 { width: 10; height: auto; }
#board_col { width: 1fr; height: auto; }
#board_col > Horizontal { height: auto; }
TileWidget { width: 1fr; height: auto; }
"""

    BINDINGS = [
        Binding("a", "move((0, -1))", "Move left", priority=True),
        Binding("d", "move((0, 1))", "Move right", priority=True),
        Binding("w", "move((-1, 0))", "Move up", priority=True),
        Binding("s", "move((1, 0))", "Move down", priority=True),
        Binding("e", "end_turn", "End turn"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, state):
        super().__init__()
        self.state = state
        self.selected_army = None

    def compose(self) -> ComposeResult:
        with Horizontal(id="outer"):
            yield Static(id="p1")
            with Vertical(id="board_col"):
                for num, row in enumerate(self.state.tile_map):
                    with Horizontal(id=f"board{num}"):
                        for tile in row:
                            yield TileWidget(tile, id=f"tile{tile.index[0]}-{tile.index[1]}")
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
        return next((t for r in self.state.tile_map for t in r if t.army is army), None)

    def refresh_board(self) -> None:
        self.query_one("#p1", Static).update(player_panel(self.state.team1, self.state.team1.name))
        self.query_one("#p2", Static).update(player_panel(self.state.team2, self.state.team2.name))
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
        self.log_msg(f"Selected army on tile {tile.index}. Use left/right/up/down to move it.")
        self.refresh_board()

    # ---------- moving ----------
    def action_move(self, direction: tuple[int, int]) -> None:
        army = self.selected_army
        if army is None:
            return
        src = next(t for r in self.state.tile_map for t in r if t.army is army)
        dest_index = (src.index[0] + direction[0], src.index[1] + direction[1])
        self.exit(("move", army, dest_index))    # board closes here


    def all_moved(self) -> bool:
        return all(a in self.state.moved for a in self.state.current.sub_armies if self.tile_of(a))

    # ---------- turn handling ----------
    def action_end_turn(self) -> None:
        self.exit(("end_turn", None))    # board closes here


state = GameState(tile_map, team1, team2, team3)

while True:
    for team in [team1, team2]:
        if state.buying_time % 5 == 4:
            start_tile = next(tile for row in state.tile_map for tile in row if tile.start_of == team)
            input(f"{team.name}, you get to recruit more units!")
            units_pur = team.spend_gold(return_units=True)
            if units_pur:
                new_army = create_sub_army(team, units_pur)
                if start_tile.fortress:
                    start_tile.fortress(new_army)
                loc.terrain_applier(new_army.units, start_tile.terrain)

            if start_tile.army:
                start_tile.army.units.update(new_army.units)
                team.sub_armies.remove(new_army)
            else:
                start_tile.army = new_army

        for sub_army in team.sub_armies:
            tribes_tension(sub_army.units, sub_army.tension_multiplier+sub_army.since_fortress*0.1, sub_army.since_fortress*0.1)

    action = BoardApp(state).run()      # returns when the player does something

    if action is None or action[0] == "quit":
        break
    elif action[0] == "end_turn":

        end_turn(state)
    elif action[0] == "move":
        _, army, dest_index = action
        state.buying_time += 0.01
        resolve_move(state, army, dest_index)   # plain code
        if state.all_moved():
            state.log.append("All armies have moved.")
            end_turn(state)
