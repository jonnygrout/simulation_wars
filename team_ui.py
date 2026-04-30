# /// script
# requires-python = ">=3.9"
# dependencies = ["textual"]
# ///

from textual import on
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Tree, Input, DataTable, Digits, Label, Static
from jsonclasses import cre_dict, Monster, inherit

def team_ui(tot_value: int, teir2: list, current_team=None):

    def team_to_counts(team_set):
        counts = {}
        for unit in team_set:
            key = getattr(unit, "key", None)

            if key:
                counts[key] = counts.get(key, 0) + 1
            else:
                # fallback (shouldn't happen after fix)
                for k in cre_dict:
                    if cre_dict[k]["name"] == unit.name:
                        counts[k] = counts.get(k, 0) + 1
                        break
        return counts
    
    def teamadd(team:set, cre_num:dict):
        for x in cre_num:
            for y in range(cre_num[x]):
                monster = Monster(inherit(x, cre_dict))
                monster.key = x
                monster.display_name = cre_dict[x].get("display_name", cre_dict[x]["name"])
                team.add(monster)
        return team

    def crereturn(cre:str):
        if cre in cre_dict:
            monster = Monster(inherit(cre, cre_dict))
            monster.key = cre
            monster.display_name = cre_dict[cre].get("display_name", cre_dict[cre]["name"])
            return monster
        else:
            monster = Monster(inherit("HighElf", cre_dict))
            monster.key = "HighElf"
            return monster

    def add_cretures(cre, num, tot, cur, team):
        team.setdefault(cre, 0)
        for x in range(num):
            if cre_dict[cre]["value"] + cur <= tot:
                team[cre] += 1
                cur += cre_dict[cre]["value"]
            else:
                break
        return cur

    def remove_cretures(cre, team, cur):
        cur -= team[cre] * cre_dict[cre]["value"]
        del team[cre]
        return cur

    def group_by_display_name(team_set):
        groups = {}
        for unit in team_set:
            name = getattr(unit, "display_name", None) or unit.name
            groups.setdefault(name, []).append(unit)
        return groups

    class Team_Pick(App):
        def get_full_team(self):
            result = self.base_team.copy()
            for k, v in self.purchased_team.items():
                result[k] = result.get(k, 0) + v
            return result
        
        def get_real_unit(self, key):
            # 1. Try existing army
            for unit in getattr(self, "current_team_set", []):
                if getattr(unit, "key", None) == key:
                    return unit

            # 2. Try purchased (build a temporary correct one)
            if key in cre_dict:
                monster = Monster(inherit(key, cre_dict))
                monster.key = key
                return monster

            return None
    
        def stats(self, title):
            if title == "Troops":
                return "No Stats"
            cre = self.get_real_unit(title)
            abilities = ", ".join(str(a) for a in getattr(cre, "abilities", []) or []) or "None"
            stats = f"""
[b]Name:[/b] {cre.display_name}
[b]Value:[/b] {cre.value}
[b]Armor:[/b] {cre.armor}
[b]Health:[/b] {cre.health}
[b]Accuracy:[/b] {cre.accuracy}
[b]Damage:[/b] {cre.power}
[b]Attacks:[/b] {cre.attacks}
[b]Level:[/b] {cre.level}
[b]Abilities:[/b] {abilities}
"""
            return stats

        CSS_PATH = "team.tcss"
        BINDINGS = [("r", "attack", "Ready to Attack")]
        selected = "None"
        selected_node = None
        team = team_to_counts(current_team) if current_team else {}        
        oteam = team
        tot_val = 0
        cur_val = 0
        tot = Digits(value=str(tot_val), name="Total Value", id="tot")
        cur = Digits(value=str(cur_val), name="Current Value", id="cur")
        rem = Digits(value=str(tot_val-cur_val), name="Remaining Value", id="rem")
        base_team = {}
        purchased_team = {}

        

        def __init__(self, tot_value, driver_class=None, css_path=None, watch_css=False, ansi_color=False, current_team=None):
            self.current_team_set = current_team if current_team else set()
            self.tot_val = tot_value

            # EXISTING army
            self.base_team = team_to_counts(current_team) if current_team else {}

            # NEW purchases this turn
            self.purchased_team = {}

            # gold spent THIS TURN only
            self.cur_val = 0

            self.grouped_units = group_by_display_name(self.current_team_set)

            # UI values
            self.tot = Digits(value=str(tot_value), id="tot")
            self.cur = Digits(value="0", id="cur")
            self.rem = Digits(value=str(tot_value), id="rem")

            super().__init__(driver_class, css_path, watch_css, ansi_color)

        def group_stats(self, units):
            if not units:
                return "No Units"

            count = len(units)

            def avg(attr):
                return sum(getattr(u, attr, 0) for u in units) / count

            abilities = set()
            for u in units:
                raw = getattr(u, "abilities", []) or []

                for a in raw:
                    if isinstance(a, list):
                        abilities.update(str(x) for x in a)
                    else:
                        abilities.add(str(a))

            abilities_str = ", ".join(sorted(abilities)) or "None"

            return f"""Name: {units[0].display_name}
        Count: {count}

        Avg Health: {avg("health"):.1f}
        Avg Armor: {avg("armor"):.1f}
        Avg Damage: {avg("power"):.1f}
        Avg Accuracy: {avg("accuracy"):.1f}
        Avg Attacks: {avg("attacks"):.1f}
        Avg Level: {avg("level"):.1f}

        Abilities: {abilities_str}
        """

        def on_unmount(self):
            if not hasattr(self, "_result"):
                self._result = (self.purchased_team, self.tot_val - self.cur_val)

        def on_shutdown(self):
            if not hasattr(self, "_result"):
                self._result = (self.purchased_team, self.tot_val - self.cur_val)

        def on_mount(self):
            table = self.query_one(DataTable)

            grouped = group_by_display_name(self.current_team_set)

            for name, units in grouped.items():
                # 🔥 store type + name so we know what was clicked
                table.add_row(f"{name}", f"x{len(units)}", key=("owned_group", name))

        def compose(self):
            yield Header()
            yield Footer()
            with Horizontal():
                with Vertical():
                    Troops = Tree("Troops", id="Troops")

                    for x in teir2:
                        race = Troops.root.add(x)
                        for y in [w for w in cre_dict if cre_dict[w]["aainherits"] == x]:
                            warrior = race.add_leaf(y)
                            warrior.data = ("shop", y)

                    Troops.action_toggle_node()
                    yield Troops
                    yield Input(type="integer", placeholder="enter to add/remove")
                with Vertical():
                    yield Static("", id="stats_panel")
                    with Horizontal(id="values"):
                        with Vertical():
                            yield Label("Total Value")
                            yield self.tot
                        with Vertical():
                            yield Label("Team Value")
                            yield self.cur
                    yield Label("Remaining Value")
                    yield self.rem
                with Vertical():
                    te = DataTable()
                    te.cursor_type = "row"
                    te.add_column("Troop")
                    te.add_column("Number")
                    yield te

        def on_key(self, event):
            if event.key == "enter":
                event.stop()

        def action_attack(self):
            self._result = (self.purchased_team, self.tot_val - self.cur_val)
            self.exit(self._result)

        @on(DataTable.RowSelected)
        def table_select(self, event: DataTable.RowSelected):
            if not event.row_key:
                return
            row_key = event.row_key.value

            if not row_key:
                return

            kind, value = row_key

            if kind != "owned_group":
                return

            # rebuild full team again (same logic)
            full_team = list(self.current_team_set)

            for k, v in self.purchased_team.items():
                for _ in range(v):
                    m = Monster(inherit(k, cre_dict))
                    m.key = k
                    m.display_name = cre_dict[k].get("display_name", cre_dict[k]["name"])
                    full_team.append(m)

            grouped = group_by_display_name(full_team)
            units = grouped.get(value, [])

            panel = self.query_one("#stats_panel", Static)
            panel.update(self.group_stats(units))

            # 🔥 disable buying when selecting owned
            self.selected = None

        @on(Input.Submitted)
        def sub(self, message: Input.Submitted):
            message.stop()
            message.prevent_default()   # 🔥 THIS is the missing piece
            if not self.selected or self.selected not in cre_dict:
                return
            inp = self.query_one(Input)
            try:
                submited = int(message.value)
            except ValueError:
                submited = 0
            inp.clear()
            teamtable = self.query_one(DataTable)
            if self.selected in self.purchased_team:
                self.cur_val = remove_cretures(self.selected, self.purchased_team, self.cur_val)
                self.cur_val = add_cretures(self.selected, submited, self.tot_val, self.cur_val, self.purchased_team)
            else:
                self.purchased_team[self.selected] = 0
                self.cur_val = add_cretures(self.selected, submited, self.tot_val, self.cur_val, self.purchased_team)
            if self.selected in self.purchased_team and self.purchased_team[self.selected] < 0:
                del self.purchased_team[self.selected]
                return
            if self.purchased_team[self.selected] != submited:
                self.notify(f"The creatures were to expensive, and we only managed to buy {self.purchased_team[self.selected]} of them, buy less expensive troops, remove other creatures, or be satisfied with your team.", title="Not Enough Money", timeout=12, severity="warning")
            teamtable.clear(columns=False)

            teamtable.clear(columns=False)

            # rebuild full team as actual units
            full_team = list(self.current_team_set)

            # add purchased units temporarily
            for k, v in self.purchased_team.items():
                for _ in range(v):
                    m = Monster(inherit(k, cre_dict))
                    m.key = k
                    m.display_name = cre_dict[k].get("display_name", cre_dict[k]["name"])
                    full_team.append(m)

            grouped = group_by_display_name(full_team)

            for name, units in grouped.items():
                teamtable.add_row(f"{name}", f"x{len(units)}", key=("owned_group", name))
            self.cur.update(str(self.cur_val))
            self.rem.update(str(self.tot_val-self.cur_val))
            self.query_one(Tree).move_cursor(self.selected_node)

        @on(Tree.NodeHighlighted, "#Troops")
        def high(self, message: Tree.NodeHighlighted):
            self.selected_node = message.node
            data = message.node.data

            if not data:
                self.selected = None   # 🔥 IMPORTANT
                return

            kind, value = data

            panel = self.query_one("#stats_panel", Static)

            if kind == "owned_group":
                units = self.grouped_units.get(value, [])
                disp = self.group_stats(units)
                self.selected = None   # 🔥 cannot buy owned groups

            elif kind == "shop":
                disp = self.stats(value)
                self.selected = value   # 🔥 THIS FIXES BUYING

            else:
                self.selected = None
                return

            panel.update(disp)

            # Input handling
            inp = self.query_one(Input)
            inp.clear()

            if kind == "shop" and value in self.purchased_team:
                inp.insert(str(self.purchased_team[value]), 0)


    hi = Team_Pick(tot_value=tot_value, current_team=current_team)
    result = hi.run()

    if result is None:
        # fallback so game doesn't crash
        return current_team if current_team else set(), tot_value

    purchased_dict, remaining_gold = result

    # convert purchased into Monster set
    new_units = teamadd(set(), purchased_dict)

    # FINAL army = old + new
    final_team = set(current_team) if current_team else set()
    final_team |= new_units

    return final_team, remaining_gold