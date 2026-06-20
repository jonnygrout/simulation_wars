# /// script
# requires-python = ">=3.9"
# dependencies = ["textual"]
# ///

from textual import on
from textual.app import App
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import (
    Footer,
    Header,
    Tree,
    Input,
    DataTable,
    Digits,
    Label,
    RichLog,
    Select,
)
from simwars.model.real_creatures import cre_dict, inherit
from simwars.model.monster import Monster
from rich.text import Text
from collections import Counter
import random

def smart_round(x):
    return int(x) if x.is_integer() else x

def team_ui(
    tot_value: int, tier2: list, current_team=None, nation="None", only_purchased=False, new_try=True
) -> tuple[set[Monster], int]:


    def get_faction_color(cre_key):
        tier2 = get_tier2(cre_key)

        # 🎨 Muted palette (not neon, not harsh)
        mapping = {
            "Edain": "#8381b8",  # light grey
            "Eldar": "#79a09c",  # light grey
            "HighElf": "#99baba",  # soft teal
            "WoodElf": "#869386",  # muted green
            "Goblin": "#97a373",  # dirty green
            "MordorOrc": "#9e8a8a",  # muted red
            "UrukHai": "#876c6c",  # darker red
            "MountainDwarf": "#bfb395",  # dull gold
            "VolcanoDwarf": "#9e8677",  # burnt orange
            "Gondorian": "#a9aeba",  # soft blue
            "Numenorean": "#848ca1",  # deeper blue
            "Dunedain": "#8fa5ba",  # pale steel blue
            "BlackNumenorean": "#636a7a",
            "Eorlingas": "#bdb99d",  # faded yellow
            "Troll": "#aaa3bf",  # muted purple
            "Ents": "#919c91",  # earthy green
            "Southrons": "#bdb1a0",  # sand tone
            "RingWraith": "#919191",  # grey
            "Wizard": "#93a3ad",
            "BlackBeast": "#855454",
            "Hobbits": "#72d673"
        }

        return mapping.get(tier2, "#aaaaaa")  # fallback neutral

    def teamadd(team: set, cre_num: dict, full_dict=cre_dict):
        for x in cre_num:
            for _y in range(cre_num[x]):
                team.add(Monster.from_dict(inherit(x, full_dict)))
        if len([1 for z in team if z.name == "Mumakil"]) >= 2:
            team.add(Monster.from_dict(inherit("Mumakil_baby", full_dict)))
        return team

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

    def crereturn(cre: str):
        if cre in cre_dict:
            monster = Monster.from_dict(inherit(cre, cre_dict))
            monster.key = cre
            monster.display_name = cre_dict[cre].get("display_name", cre_dict[cre]["name"])
            return monster
        else:
            monster = Monster.from_dict(inherit("HighElf", cre_dict))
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

        # -------------------
        # ADDING
        # -------------------
        if num > 0:

            for _ in range(num):

                if val + cur <= tot:
                    team[cre] += 1
                    cur += val
                else:
                    break

        # -------------------
        # REMOVING
        # -------------------
        elif num < 0:

            remove_amount = min(abs(num), team[cre])

            team[cre] -= remove_amount
            cur -= remove_amount * val

            if team[cre] <= 0:
                del team[cre]

        return cur

    def format_abilities(abilities):
        if not abilities:
            return "None"

        parts = [f"{ability} {smart_round(level)}" for ability, level in abilities.items()]

        # group into chunks of 2
        lines = [", ".join(parts[i : i + 2]) for i in range(0, len(parts), 2)]

        return "\n".join(lines)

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

        def max_able(self, max=None):
            cre = self.selected_shop_unit

            value = round(cre_dict[cre]["value"], -1)

            remaining = self.tot_val - self.cur_val

            if value <= 0:
                return

            buy = min((remaining // value), max if max else 9000000)
            return buy

        def get_units(self, key):
            return [u for u in self.all_units if u.key == key]

        def stats(self, title, kind="shop"):
            if title == "Troops":
                return "No Stats"

            # -------------------------
            # SHOP VIEW (template data)
            # -------------------------
            if kind == "shop":
                try:
                    m = Monster.from_dict(cre_dict[title])
                    m.display_name = cre_dict[title].get("display_name", m.name)
                except KeyError:
                    return "No Stats"

                abilities = format_abilities(getattr(m, "abilities", {}))

                return f"""Name: {m.display_name}
Value: {m.value}
Health: {m.health}
Armor: {m.armor}
Damage: {m.power}
Accuracy: {m.accuracy}
Attacks: {m.attacks} {("\nWeak To: " + ", ".join(m.weak_to)) if m.weak_to else ""} {("\nResistant To: " + ", ".join(m.resist)) if m.resist else ""} {("\nTags: " + ", ".join(m.tags)) if m.tags else ""}
Ranged: {m.ranged}
Damage Type: {m.damage_type}

Abilities: {abilities}
"""

            # -------------------------
            # OWNED VIEW (instances)
            # -------------------------
            units = self.get_units(title)
            if not units:
                return "No Stats"

            # format displayed abilities
            ability_data = Counter()
            level_sum = {}

            for u in units:
                raw = getattr(u, "abilities", {}) or {}
                for ability, level in raw.items():
                    ability_data[ability] += 1
                    level_sum[ability] = level_sum.get(ability, 0) + smart_round(level)

            ability_lines = []

            for ability in ability_data:
                avg_level = level_sum[ability] / ability_data[ability]
                ability_lines.append(
                    f"{ability} (Units: {ability_data[ability]}, Lv: {avg_level:.1f})"
                )

            abilities = "\n".join(ability_lines) if ability_lines else "None"
            sample = units[0]
            return f"""Name: {sample.display_name}
{"Former Name: " + sample.base_name if sample.name != sample.base_name else ""}
Value: {sample.value}
Health: {sample.health}
Armor: {sample.armor}
Damage: {sample.power}
Accuracy: {sample.accuracy}
Attacks: {sample.attacks} {("\nWeak To: " + ", ".join(sample.weak_to)) if sample.weak_to else ""} {("\nResistant To: " + ", ".join(sample.resist)) if sample.resist else ""} {("\nTags: " + ", ".join(sample.tags)) if sample.tags else ""}
Ranged: {sample.ranged}
Damage Type: {sample.damage_type}

Level: {sample.level}
Kills: {sample.kills}

Abilities: {abilities}
"""

        CSS_PATH = "team.tcss"
        selected = "None"
        selected_node = None
        team = team_to_counts(current_team) if current_team else {}
        oteam = team.copy()
        tot_val = 0
        cur_val = 0
        tot = Digits(value=str(tot_val), name="Total Value", id="tot")
        cur = Digits(value=str(cur_val), name="Current Value", id="cur")
        rem = Digits(value=str(tot_val - cur_val), name="Remaining Value", id="rem")
        BINDINGS = (
            ("r", "attack", "Ready to Continue"),
            ("f", "toggle_search", "Search"),
            ("1", "buy_one", "Buy 1"),
            ("2", "buy_ten", "Buy 10"),
            ("3", "buy_hundred", "Buy 100"),
            ("4", "buy_max", "Buy Max"),
            ("-", "remove_all", "Remove All"))

        def on_key(self, event):
            if event.key == "enter":
                event.stop()

        def __init__(
            self,
            tot_value,
            driver_class=None,
            css_path=None,
            watch_css=False,
            ansi_color=False,
            current_team=None,
        ):
            self.current_team_set = current_team if current_team else set()
            self.tot_val = tot_value
            self.buy_mode = False
            self.search_open = False
            self.all_units = list(current_team) if current_team else []
            self.selected_shop_unit = None
            self.base_team = team_to_counts(current_team) if current_team else {}
            # ensure all units have key/display_name set
            for u in self.all_units:
                if not hasattr(u, "key") or not u.key:
                    try:
                        u.key = next(k for k in cre_dict if cre_dict[k]["name"] == u.base_name)
                    except StopIteration:
                        u.key = None
                        print(f"Warning: Could not find key for unit with name '{u.base_name}'")
                if not hasattr(u, "display_name"):
                    u.display_name = cre_dict[u.key].get("display_name", u.name)
            self.purchased_team = {}

            # gold spent THIS TURN only
            self.cur_val = 0

            self.grouped_units = group_by_display_name(self.all_units)

            # UI values
            self.tot = Digits(value=str(tot_value), id="tot")
            self.cur = Digits(value="0", id="cur")
            self.rem = Digits(value=str(tot_value), id="rem")

            super().__init__(driver_class, css_path, watch_css, ansi_color)

        def action_remove_all(self):
            # must have a selected shop unit
            if not self.buy_mode or not self.selected_shop_unit:
                return
            inp = self.query_one("#buy_input", Input)
            # autofill the input box
            have = int(self.purchased_team.get(self.selected_shop_unit, 0))
            # auto-submit:
            self.sub(Input.Submitted(input=inp, value=-1*have, validation_result=None))

        def action_buy_one(self):
            # must have a selected shop unit
            if not self.buy_mode or not self.selected_shop_unit:
                return
            inp = self.query_one("#buy_input", Input)
            # autofill the input box
            inp.value = str(self.max_able(max=1))
            # auto-submit:
            self.sub(Input.Submitted(input=inp, value=inp.value, validation_result=None))

        def action_buy_ten(self):
            # must have a selected shop unit
            if not self.buy_mode or not self.selected_shop_unit:
                return
            inp = self.query_one("#buy_input", Input)
            # autofill the input box
            inp.value = str(self.max_able(max=10))
            # auto-submit:
            self.sub(Input.Submitted(input=inp, value=inp.value, validation_result=None))

        def action_buy_hundred(self):
            # must have a selected shop unit
            if not self.buy_mode or not self.selected_shop_unit:
                return
            inp = self.query_one("#buy_input", Input)
            # autofill the input box
            inp.value = str(self.max_able(max=100))
            # auto-submit:
            self.sub(Input.Submitted(input=inp, value=inp.value, validation_result=None))

        def action_buy_max(self):

            # must have a selected shop unit
            if not self.buy_mode or not self.selected_shop_unit:
                return

            cre = self.selected_shop_unit

            value = round(cre_dict[cre]["value"], -1)

            remaining = self.tot_val - self.cur_val

            if value <= 0:
                return

            max_units = remaining // value

            inp = self.query_one("#buy_input", Input)

            # autofill the input box
            inp.value = str(max_units)

            # optionally auto-submit:
            self.sub(Input.Submitted(input=inp, value=str(max_units), validation_result=None))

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

                # new dict format support
                if isinstance(raw, dict):
                    for ability, level in raw.items():
                        ability = str(ability)

                        if ability not in ability_data:
                            ability_data[ability] = {"count": 0, "total_level": 0}

                        ability_data[ability]["count"] += 1
                        ability_data[ability]["total_level"] += smart_round(level)

            # -----------------------------------
            # Build ability text
            # -----------------------------------

            if ability_data:
                ability_lines = []

                # sort by most common
                sorted_abilities = sorted(
                    ability_data.items(), key=lambda x: (-x[1]["count"], x[0])
                )

                for ability, data in sorted_abilities:
                    avg_level = data["total_level"] / data["count"]

                    ability_lines.append(f"{ability} (Units: {data['count']}, Lv: {avg_level:.1f})")

                abilities_str = "\n".join(ability_lines)

            else:
                abilities_str = "None"

            regular = next(iter(x for x in cre_dict if cre_dict[x]["name"] == units[0].base_name))
            def differance(att:str, reg:str=regular):
                reg = cre_dict.get(reg)
                if att in reg:
                    more =  avg(att) - reg.get(att)
                    perc_gained = round(more / reg.get(att) * 100, 1)
                    perc_gained = "+"+str(perc_gained)+"%" if perc_gained >= 0 else str(perc_gained)+"%"
                    return perc_gained

            return f"""Name: {units[0].display_name}
Count: {count}
{f"Former Name: {units[0].base_name}" if units[0].base_name != units[0].name else ""}
{"Avg " if count > 1 else ""}Health: {avg("health"):.1f} {differance("health") if regular else ""}
{"Avg " if count > 1 else ""}Armor: {avg("armor"):.1f} {differance("armor") if regular else ""}
{"Avg " if count > 1 else ""}Damage: {avg("power"):.1f} {differance("power") if regular else ""}
{"Avg " if count > 1 else ""}Accuracy: {avg("accuracy"):.1f} {differance("accuracy") if regular else ""}
{"Avg " if count > 1 else ""}Attacks: {avg("attacks"):.1f} {differance("attacks") if regular else ""} {("\nWeak To:" + ", ".join(units[0].weak_to)) if units[0].weak_to else ""} {("\nResistant To:" + ", ".join(units[0].resist)) if units[0].resist else ""} {("\nTags: " + ", ".join(units[0].tags)) if units[0].tags else ""}
Ranged: {units[0].ranged}
Damage Type: {units[0].damage_type} {"\nItems: "+", ".join(sorted({x.item for x in units if x.item})) if any(x.item for x in units if x.item) else ""}
{"Avg " if count > 1 else ""}Kills: {avg("kills"):.1f}
{"Avg " if count > 1 else ""}Level: {avg("level"):.1f}

    Abilities:
    {abilities_str}
        """

        def on_unmount(self):
            if not hasattr(self, "_result"):
                self._result = (self.purchased_team, self.tot_val - self.cur_val)

        def on_shutdown(self):
            if not hasattr(self, "_result"):
                self._result = (self.purchased_team, self.tot_val - self.cur_val)

        @on(Input.Changed, "#search_input")
        def search_changed(self, event: Input.Changed):
            self.run_search()

        @on(Input.Submitted, "#search_input")
        def search_submit(self, event: Input.Submitted):
            self.run_search()

        def on_mount(self):
            table = self.query_one(DataTable)

            grouped = group_by_display_name(self.all_units)

            for name, units in grouped.items():
                # 🔥 store type + name so we know what was clicked
                table.add_row(f"{name}", f"x{len(units)}", key=f"owned_group::{name}")

        def compose(self):
            yield Header()
            yield Footer()
            with Horizontal():
                with Vertical():
                    Troops = Tree("Troops", id="Troops")
                    nation_race = []
                    for x in tier2:
                        color = get_faction_color(x)

                        # 🔹 Tier 2 header (bold + tinted)
                        race = Troops.root.add(Text(x, style=f"bold {color}"))
                        race.data = ("tier2", x)
                        if x == nation or cre_dict[x].get("aainherits") == nation:
                            nation_race.append(race)

                        # 🔹 All children of that tier
                        for y in [w for w in cre_dict if cre_dict[w]["aainherits"] == x]:
                            unit_color = get_faction_color(y)

                            display = cre_dict[y].get("display_name", cre_dict[y]["name"])

                            remaining = self.tot_val - self.cur_val

                            affordable = is_affordable(y, remaining)

                            style = unit_color if affordable else f"{unit_color} dim"

                            warrior = race.add_leaf(Text(display, style=style))

                            warrior.data = ("shop", y)

                    yield Troops
                    Troops.root.expand()  # 🔥 auto-open "Troops"
                    if nation_race:
                        for r in nation_race:
                            r.expand_all()  # 🔥 auto-open favored nation

                    yield Input(
                        type="integer",
                        placeholder="enter to add/remove",
                        id="buy_input",
                    )
                with Vertical():
                    yield RichLog(id="stats_panel", markup=True, wrap=True, auto_scroll=False)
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
                    te = DataTable(id="army_table")
                    te.cursor_type = "row"
                    te.add_column("Troop")
                    te.add_column("Number")
                    grouped = group_by_display_name(self.all_units)
                    for name, units in grouped.items():
                        te.add_row(name, f"x{len(units)}", key=(f"owned_group::{name}"))
                    yield te
            with Container(id="search_panel", classes="hidden"):
                yield Select(
                    [
                        ("Value", "value"),
                        ("Armor", "armor"),
                        ("Attacks", "attacks"),
                        ("Power", "power"),
                        ("Accuracy", "accuracy"),
                        ("Health", "health"),
                    ],
                    prompt="Choose stat",
                    id="search_stat",
                )
                yield Input(placeholder="Enter number...", id="search_input")
                results = DataTable(id="search_results")
                results.add_column("Creature")
                results.add_column("Stat")
                yield results

        def action_toggle_search(self):

            panel = self.query_one("#search_panel")

            self.search_open = not self.search_open

            if self.search_open:
                panel.remove_class("hidden")
            else:
                panel.add_class("hidden")

        def run_search(self):

            stat_widget = self.query_one("#search_stat", Select)
            input_widget = self.query_one("#search_input", Input)
            table = self.query_one("#search_results", DataTable)

            stat = stat_widget.value

            if not stat:
                return

            try:
                target = float(input_widget.value)
            except ValueError:
                return

            matches = []

            for key, data in cre_dict.items():
                if not data.get("final", False):
                    continue

                value = data.get(stat, 0)
                    # special rule for VALUE

                if stat == "value":
                    value = round(value, -1)
                    if value > target:
                        continue

                diff = abs(value - target)

                matches.append((diff, key, value))

            matches.sort(key=lambda x: x[0])

            best = matches[:5]

            table.clear()

            for _, key, value in best:
                display = cre_dict[key].get("display_name", cre_dict[key]["name"])

                table.add_row(display, str(value))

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

        def add_unit(self, key):
            m = Monster.from_dict(inherit(key, cre_dict))
            m.key = key
            if not m.key:
                raise ValueError(f"Unit created without valid key: {m}")
            m.display_name = cre_dict[key].get("display_name", cre_dict[key]["name"])
            self.all_units.append(m)

        def action_attack(self):
            self._result = (self.purchased_team, self.tot_val - self.cur_val)
            self.exit(self._result)

        # @on(DataTable.RowSelected, "#search_results")

        @on(Select.Changed, "#search_stat")
        def search_stat_changed(self):
            self.run_search()

        @on(DataTable.RowSelected)
        def table_select(self, event: DataTable.RowSelected):
            if not event.row_key:
                return
            row_key = event.row_key.value

            if not row_key:
                return

            kind, value = row_key.split("::", 1)

            if kind != "owned_group":
                return

            # rebuild full team again (same logic)
            grouped = group_by_display_name(self.all_units)
            units = grouped.get(value, [])

            panel = self.query_one("#stats_panel", RichLog)
            panel.clear()
            panel.write(self.group_stats(units))
            self.call_after_refresh(panel.scroll_home, animate=False)

            # 🔥 disable buying when selecting owned
            self.buy_mode = False
            self.selected_shop_unit = None

        @on(Input.Submitted, "#buy_input")
        def sub(self, message: Input.Submitted):
            message.stop()
            message.prevent_default()

            # 🔥 ONLY allow buying in shop mode
            if not self.buy_mode or not self.selected_shop_unit:
                message.stop()
                return

            cre = self.selected_shop_unit
            inp = self.query_one("#buy_input", Input)

            try:
                submitted = int(message.value)
            except ValueError:
                submitted = 0

            inp.clear()
            teamtable = self.query_one("#army_table", DataTable)

            # 🔥 ALWAYS use cre (never self.selected anymore)

            before = self.purchased_team.get(cre, 0)

            self.cur_val = add_cretures(
                cre, submitted, self.tot_val, self.cur_val, self.purchased_team
            )

            actual_added = self.purchased_team.get(cre, 0) - before

            if actual_added != submitted:
                self.notify(
                    f"Only bought {actual_added} (not enough gold)",
                    title="Not Enough Money",
                    timeout=8,
                    severity="warning",
                )

            # 🔥 rebuild right-side table
            teamtable.clear(columns=False)

            for _ in range(actual_added):
                self.add_unit(cre)

            if actual_added < 0:

                removed = 0

                for unit in self.all_units[:]:

                    if unit.key == cre:
                        self.all_units.remove(unit)
                        removed += 1

                        if removed >= abs(actual_added):
                            break

            grouped = group_by_display_name(self.all_units)

            for name, units in grouped.items():
                teamtable.add_row(name, f"x{len(units)}", key=(f"owned_group::{name}"))

            self.cur.update(str(self.cur_val))
            self.rem.update(str(self.tot_val - self.cur_val))
            self.refresh_shop_colors()

            if self.selected_node:
                self.query_one(Tree).move_cursor(self.selected_node)

        @on(Tree.NodeHighlighted, "#Troops")
        def high(self, message: Tree.NodeHighlighted):
            self.selected_node = message.node
            data = message.node.data
            panel = self.query_one("#stats_panel", RichLog)

            if not data:
                self.buy_mode = False
                self.selected_shop_unit = None
                return

            kind, value = data

            if kind == "shop":
                self.buy_mode = True
                self.selected_shop_unit = value
                panel.clear()
                panel.write(self.stats(value, kind="shop"))
                self.call_after_refresh(panel.scroll_home, animate=False)
                inp = self.query_one("#buy_input", Input)
                inp.clear()

            elif kind == "owned_group":
                self.buy_mode = False
                self.selected_shop_unit = None
                grouped = group_by_display_name(self.all_units)
                units = grouped.get(value, [])
                panel.clear()
                panel.write(self.group_stats(units))
                self.call_after_refresh(panel.scroll_home, animate=False)

            elif kind == "tier2":
                # ✅ SAFE: clicking faction header
                self.buy_mode = False
                self.selected_shop_unit = None
                panel.clear()
                panel.write(f"[b]{value}[/b]\n\nSelect a unit below.")
                self.call_after_refresh(panel.scroll_home, animate=False)

            else:
                self.buy_mode = False
                self.selected_shop_unit = None

            if kind != "shop":
                self.query_one("#buy_input", Input).clear()

    if not new_try:

        hi = Team_Pick(tot_value=tot_value, current_team=current_team)
        result = hi.run()

        if result is None:
            # fallback so game doesn't crash
            return current_team if current_team else set(), tot_value

        purchased_dict, remaining_gold = result

        # convert purchased into Monster set
        new_units = teamadd(set(), purchased_dict, cre_dict)

        # FINAL army = old + new
        final_team = set(current_team) if current_team else set()
        final_team.update(new_units)
        if only_purchased:
            return new_units, remaining_gold

        return final_team, remaining_gold
    
    else:
        possible = {}
        keys = {}
        havnt = {x: v for x, v in cre_dict.items() if cre_dict[x]["final"] == True and x != "Monster"}
        possible_types = random.choices([x for x in cre_dict if cre_dict[x]["final"] is True], k=3)
        for unit in possible_types:
            temp_val = random.randint(round(tot_value*0.7), round(tot_value*1.3))
            number = 0
            final_unit = unit
            while number == 0 and havnt:
                number = temp_val//havnt[final_unit]["value"]
                if number == 0:
                    del havnt[final_unit]
                else:
                    break
                final_unit = random.choice([x for x in havnt if havnt[x]["final"] is True])


            if not havnt:
                print("The game ran out of choices for you. This means you are official broke.")

            possible[final_unit] = number
        print(f"What unit choice would you like:")
        for number, (unit, count) in enumerate(possible.items()):
            print(f"{number+1}: {count} {havnt[unit]["name"]}s")
            keys[number+1] = unit
        while havnt:
            try:
                choice = int(input("> "))
                if choice not in [1, 2, 3]:
                    raise ValueError("Invalid input")
                break
            except ValueError:
                print("Please enter 1, 2, or 3.")
        choice = keys[int(choice)]
        new_units = teamadd(set(), {choice: possible[choice]}, cre_dict)
        best = max(
    possible.items(),
    key=lambda item: item[1] * cre_dict[item[0]]["value"]
)
        input(f"The best option was {best[1]} {cre_dict[best[0]]["name"]}s")
        
        final_team = set(current_team) if current_team else set()
        final_team.update(new_units)

        see = input("Would you like to see your army (y/n)? ")
        if see == "y":
            hi = Team_Pick(tot_value=0, current_team=final_team)
            result = hi.run()

        if only_purchased:
            return new_units, 0

        return final_team, 0