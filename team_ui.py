# /// script
# requires-python = ">=3.9"
# dependencies = ["textual"]
# ///

from textual import on
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Tree, Input, DataTable, Digits, Label, Static
from jsonclasses import cre_dict, Monster, inherit
from rich.text import Text
from collections import Counter


def team_ui(tot_value: int, teir2: list, current_team=None):

    def get_faction_color(cre_key):
        tier2 = get_tier2(cre_key)

        # 🎨 Muted palette (not neon, not harsh)
        mapping = {
            "HighElf": "#99baba",        # soft teal
            "WoodElf": "#869386",        # muted green
            "Goblin": "#97a373",         # dirty green

            "MordorOrc": "#9e8a8a",      # muted red
            "UrukHai": "#876c6c",        # darker red

            "MountainDwarf": "#bfb395",  # dull gold
            "VolcanoDwarf": "#9e8677",   # burnt orange

            "Gondorian": "#a9aeba",      # soft blue
            "Numenorean": "#848ca1",     # deeper blue
            "Dunedain": "#8fa5ba",       # pale steel blue

            "BlackNumenorean": "#636a7a",

            "Eorlingas": "#bdb99d",       # faded yellow

            "Troll": "#aaa3bf",          # muted purple
            "Ents": "#919c91",            # earthy green

            "Haradrim": "#bdb1a0",       # sand tone
            "RingWraith": "#919191",     # grey
        }

        return mapping.get(tier2, "#aaaaaa")  # fallback neutral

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

    def get_tier2(cre_key):
        cur = cre_dict.get(cre_key)
        while cur and cur.get("aainherits"):
            parent = cur["aainherits"]
            if parent not in cre_dict:
                return parent
            cur = cre_dict[parent]
        return cre_key

    def add_cretures(cre, num, tot, cur, team):
        team.setdefault(cre, 0)
        val = round(cre_dict[cre]["value"], -1)
        for x in range(num):
            if val + cur <= tot:
                team[cre] += 1
                cur += val
            else:
                break
        return cur

    def format_abilities(abilities):
        if not abilities:
            return "None"

        return ", ".join(
            f"{ability} {level}"
            for ability, level in abilities.items()
        )

    def remove_cretures(cre, team, cur):
        cur -= team[cre] * round(cre_dict[cre]["value"], -1)
        del team[cre]
        return cur

    def is_affordable(cre_key, remaining):
        return round(cre_dict[cre_key]["value"], -1) <= remaining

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
            # ONLY used for owned units
            for unit in getattr(self, "current_team_set", []):
                if getattr(unit, "key", None) == key:
                    return unit
    
        def stats(self, title, kind="shop"):
            if title == "Troops":
                return "No Stats"

            # -------------------------
            # SHOP VIEW (template data)
            # -------------------------
            if kind == "shop":
                try:
                    m = Monster(cre_dict[title])
                    m.display_name = cre_dict[title].get("display_name", m.name)
                except:
                    return "No Stats"

                abilities = format_abilities(getattr(m, "abilities", {}))

                return f"""Name: {m.display_name}
Value: {m.value}
Armor: {m.armor}
Health: {m.health}
Accuracy: {m.accuracy}
Damage: {m.power}
Attacks: {m.attacks}
Level: {m.level}
Abilities: {abilities}
"""

            # -------------------------
            # OWNED VIEW (instances)
            # -------------------------
            cre = self.get_real_unit(title)
            if not cre:
                return "No Stats"

            # count abilities across matching units
            ability_counts = Counter()

            for unit in self.creatures:
                if unit.name == cre.name:
                    for ability in getattr(unit, "abilities", {}):
                        ability_counts[ability] += 1

            # format displayed abilities
            if cre.abilities:
                abilities = ", ".join(
                    f"{ability} {level} ({ability_counts[ability]} units)"
                    for ability, level in cre.abilities.items()
                )
            else:
                abilities = "None"

            return f"""Name: {cre.display_name}
Value: {cre.value}
Armor: {cre.armor}
Health: {cre.health}
Accuracy: {cre.accuracy}
Damage: {cre.power}
Attacks: {cre.attacks}
Level: {cre.level}
Kills: {cre.kills}
Abilities: {abilities}
"""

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

        def on_key(self, event):
            if event.key == "enter":
                event.stop()

        def __init__(self, tot_value, driver_class=None, css_path=None, watch_css=False, ansi_color=False, current_team=None):
            self.current_team_set = current_team if current_team else set()
            self.tot_val = tot_value
            self.buy_mode = False
            self.selected_shop_unit = None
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

            # -----------------------------------
            # Ability collection
            # -----------------------------------

            # stores:
            # "fear": {"count": 7, "total_level": 11}
            ability_data = {}

            for u in units:
                raw = getattr(u, "abilities", {}) or {}

                # old list format support
                if isinstance(raw, list):
                    for ability in raw:
                        ability = str(ability)

                        if ability not in ability_data:
                            ability_data[ability] = {
                                "count": 0,
                                "total_level": 0
                            }

                        ability_data[ability]["count"] += 1
                        ability_data[ability]["total_level"] += 1

                # new dict format support
                elif isinstance(raw, dict):
                    for ability, level in raw.items():
                        ability = str(ability)

                        if ability not in ability_data:
                            ability_data[ability] = {
                                "count": 0,
                                "total_level": 0
                            }

                        ability_data[ability]["count"] += 1
                        ability_data[ability]["total_level"] += level

            # -----------------------------------
            # Build ability text
            # -----------------------------------

            if ability_data:
                ability_lines = []

                # sort by most common
                sorted_abilities = sorted(
                    ability_data.items(),
                    key=lambda x: (-x[1]["count"], x[0])
                )

                for ability, data in sorted_abilities:
                    avg_level = data["total_level"] / data["count"]

                    ability_lines.append(
                        f"{ability} "
                        f"(Units: {data['count']}/{count}, "
                        f"Avg Lv: {avg_level:.1f})"
                    )

                abilities_str = "\n".join(ability_lines)

            else:
                abilities_str = "None"

            return f"""Name: {units[0].display_name}
        Count: {count}

        Avg Health: {avg("health"):.1f}
        Avg Armor: {avg("armor"):.1f}
        Avg Damage: {avg("power"):.1f}
        Avg Accuracy: {avg("accuracy"):.1f}
        Avg Attacks: {avg("attacks"):.1f}
        Avg Kills: {avg("kills"):.1f}
        Avg Level: {avg("level"):.1f}

        Abilities:
        {abilities_str}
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
                        color = get_faction_color(x)

                        # 🔹 Tier 2 header (bold + tinted)
                        race = Troops.root.add(
                            Text(x, style=f"bold {color}")
                        )
                        race.data = ("tier2", x)

                        # 🔹 All children of that tier
                        for y in [w for w in cre_dict if cre_dict[w]["aainherits"] == x]:
                            unit_color = get_faction_color(y)

                            display = cre_dict[y].get("display_name", cre_dict[y]["name"])

                            remaining = self.tot_val - self.cur_val

                            affordable = is_affordable(y, remaining)

                            style = unit_color if affordable else f"{unit_color} dim"

                            warrior = race.add_leaf(
                                Text(display, style=style)
                            )

                            warrior.data = ("shop", y)
                    yield Troops
                    Troops.root.expand()  # 🔥 auto-open "Troops"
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

        def refresh_shop_colors(self):
            tree = self.query_one(Tree)
            remaining = self.tot_val - self.cur_val

            def visit(node):
                if node.data:
                    kind, value = node.data

                    if kind == "shop":
                        affordable = is_affordable(value, remaining)

                        color = get_faction_color(value)
                        display = cre_dict[value].get("display_name", cre_dict[value]["name"])

                        style = color if affordable else f"{color} dim"

                        node.set_label(Text(display, style=style))

                # 🔁 recurse into children
                for child in node.children:
                    visit(child)

            visit(tree.root)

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
            self.buy_mode = False
            self.selected_shop_unit = None

        @on(Input.Submitted)
        def sub(self, message: Input.Submitted):
            message.stop()
            message.prevent_default()

            # 🔥 ONLY allow buying in shop mode
            if not self.buy_mode or not self.selected_shop_unit:
                message.stop()
                return

            cre = self.selected_shop_unit
            inp = self.query_one(Input)

            try:
                submitted = int(message.value)
            except ValueError:
                submitted = 0

            inp.clear()
            teamtable = self.query_one(DataTable)

            # 🔥 ALWAYS use cre (never self.selected anymore)

            if cre in self.purchased_team:
                self.cur_val = remove_cretures(cre, self.purchased_team, self.cur_val)

            self.cur_val = add_cretures(cre, submitted, self.tot_val, self.cur_val, self.purchased_team)

            if cre in self.purchased_team and self.purchased_team[cre] < 0:
                del self.purchased_team[cre]
                return

            if cre in self.purchased_team and self.purchased_team[cre] != submitted:
                self.notify(
                    f"Only bought {self.purchased_team[cre]} (not enough gold)",
                    title="Not Enough Money",
                    timeout=8,
                    severity="warning"
                )

            # 🔥 rebuild right-side table
            teamtable.clear(columns=False)

            full_team = list(self.current_team_set)

            for k, v in self.purchased_team.items():
                for _ in range(v):
                    m = Monster(inherit(k, cre_dict))
                    m.key = k
                    m.display_name = cre_dict[k].get("display_name", cre_dict[k]["name"])
                    full_team.append(m)

            grouped = group_by_display_name(full_team)

            for name, units in grouped.items():
                teamtable.add_row(name, f"x{len(units)}", key=("owned_group", name))

            self.cur.update(str(self.cur_val))
            self.rem.update(str(self.tot_val - self.cur_val))
            self.refresh_shop_colors()

            if self.selected_node:
                self.query_one(Tree).move_cursor(self.selected_node)

        @on(Tree.NodeHighlighted, "#Troops")
        def high(self, message: Tree.NodeHighlighted):
            self.selected_node = message.node
            data = message.node.data
            panel = self.query_one("#stats_panel", Static)

            if not data:
                self.buy_mode = False
                self.selected_shop_unit = None
                return

            kind, value = data

            if kind == "shop":
                self.buy_mode = True
                self.selected_shop_unit = value
                panel.update(self.stats(value, kind="shop"))

            elif kind == "owned_group":
                self.buy_mode = False
                self.selected_shop_unit = None
                units = self.grouped_units.get(value, [])
                panel.update(self.group_stats(units))

            elif kind == "tier2":
                # ✅ SAFE: clicking faction header
                self.buy_mode = False
                self.selected_shop_unit = None
                panel.update(f"[b]{value}[/b]\n\nSelect a unit below.")

            else:
                self.buy_mode = False
                self.selected_shop_unit = None

            self.query_one(Input).clear()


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