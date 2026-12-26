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
    Button)
from simwars.model.real_creatures import cre_dict, inherit, tier2, tier2_descriptions, final_creatures_list, plural, ab_name, stat_maxes
from simwars.model.monster import Monster
from rich.text import Text
import random
import colorsys
import textwrap
from simwars.sounds.sound_manager import buy_unit, creature_keys
from textual.widgets import ProgressBar
from rich.progress_bar import ProgressBar
from simwars.data.abilities_powerfulness import ability_categories
from simwars.ui.unit_leaderboard_ui import ArmyHallOfFameScreen
from textual_widgets import VerticalSplitter




def emphasize(color, amount=0.15, saturation=0.2):
    r, g, b = hex_to_rgb(color)

    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)

    s = max(0.0, min(1.0, s * (1 + saturation * amount)))
    v = max(0.0, min(1.0, v * (1 + amount)))

    r, g, b = colorsys.hsv_to_rgb(h, s, v)

    return rgb_to_hex((
        int(r * 255),
        int(g * 255),
        int(b * 255),
    ))

def clamp(x):
    return max(0, min(255, int(x)))

def hex_to_rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*rgb)

def fade_to_gray(color, amount=0.35):
    r, g, b = hex_to_rgb(color)

    gray = (r + g + b) / 3

    r = clamp(r * (1 - amount) + gray * amount)
    g = clamp(g * (1 - amount) + gray * amount)
    b = clamp(b * (1 - amount) + gray * amount)

    return rgb_to_hex((r, g, b))

def smart_round(x):
    if isinstance(x, float):
        return int(x) if x.is_integer() else x
    return x

def checker(attribute, name, color="#ffffff"):
    if isinstance(attribute, (list, set, dict)):
        return Text(f"\n{name}: " + ", ".join(attribute), style=color) if attribute else ""
    else:
        return Text(f"\n{name}: " + str(attribute), style=color) if attribute else ""

from rich.table import Table
from textual.color import Gradient
from rich.progress_bar import ProgressBar as RichProgressBar

def make_progress_bar(color, completed, total=100):
    return RichProgressBar(
        total=total,
        completed=completed,
        width=35,
        style="#292929",
        complete_style=emphasize(color, amount=0.25, saturation=1.5),
        finished_style=emphasize(color, amount=0.4, saturation=2),
        pulse_style=emphasize(color, amount=0.3, saturation=2),
    )

def make_stat_bar(name, value, color, width=18, maximum=False, end_append=""):
    value = max(value, 0)
    maxi = maximum if maximum else stat_maxes[name.lower()]
    maxi = maxi**0.5
    dis_value = value**0.5

    bar = RichProgressBar(
        total=maxi,
        completed=min(dis_value, maxi),
        width=width,
        style=emphasize(color, amount=-0.6, saturation=-0.5),
        complete_style=emphasize(color, amount=0.25, saturation=1.5),
        finished_style=emphasize(color, amount=0.4, saturation=2),
        pulse_style=emphasize(color, amount=0.3, saturation=2),
    )

    result = Table.grid(padding=(0, 1))
    space_req = max(len(key)+1 for key in stat_maxes)
    result.add_column(width=space_req)
    result.add_column(width=width)
    result.add_column(justify="right")

    result.add_row(
        Text(name+"-"*(space_req-len(name)), style=emphasize(color, amount=0.2, saturation=1)),
        bar,
        Text(f"{round(value, 1):g} {end_append}", style=emphasize(color, amount=0.2, saturation=1))
    )

    return result

def get_faction_color(cre_key, tier2=False, tint=1):
        tier2 = cre_key if tier2 else get_tier2(cre_key)

        # 🎨 Muted palette (not neon, not harsh)
        FACTION_COLORS = {
            "WildBeasts": "#7F7052",         # earthy hide brown
            "Meteors": "#C46E3B",            # molten orange
            "Edain": "#767bb8",            # muted lavender-blue
            "Eldar": "#6f999f",            # muted sea blue
            "HighElf": "#8eb9b9",          # pale teal
            "WoodElf": "#779077",          # forest green
            "Goblin": "#9cab6f",           # moss green
            "MordorOrc": "#9c8282",        # dusty red
            "UrukHai": "#866767",          # dark maroon
            "MountainDwarf": "#b6a986",    # aged bronze
            "BelegostDwarf": "#967763",     # volcanic brown
            "Gondorian": "#a5aec4",        # steel blue
            "Numenorean": "#8893b1",       # royal blue
            "Dunedain": "#829db5",         # weathered blue
            "BlackNumenorean": "#5f6572",  # dark slate
            "Eorlingas": "#cdc89b",        # wheat gold
            "Troll": "#aaa3bf",            # muted violet
            "Ents": "#718b71",             # ancient oak green
            "Southrons": "#cbbaa2",        # desert sand
            "RingWraith": "#7A7979",       # ash gray
            "Wizard": "#98afbc",           # misty blue
            "BlackBeast": "#965B5B",       # dried blood red
            "Hobbits": "#72d673",          # fresh meadow green
            "HaradrimMumakil": "#bdb1a0",  # sun-bleached tan
            "Cosmere": "#932fc2"
        }
        FACTION_COLORS["Bombadil"] = random.choice(["#FFD700", "#FFEA00", "#00D2FF", "#FF3D00"])

        FADED_FACTION_COLORS = {
            k: emphasize(v, amount=0.1, saturation=0)
            for k, v in FACTION_COLORS.items()
        }

        FACTION_COLORS = {
            k: emphasize(v, amount=0.2, saturation=0.1)
            for k, v in FACTION_COLORS.items()
        }

        EMPHASIZED_FACTION_COLORS = {
            k: emphasize(v, amount=0.3, saturation=0.3)
            for k, v in FACTION_COLORS.items()
        }
        tint_dict = {0:FADED_FACTION_COLORS, 1:FACTION_COLORS, 2:EMPHASIZED_FACTION_COLORS}

        return tint_dict[tint].get(tier2, "#aaaaaa")  # fallback neutral

def get_tier2(cre_key):
    cur = cre_dict.get(cre_key)
    if cur and cur.get("aainherits"):
        parent = cur["aainherits"]
        if parent not in cre_dict:
            return parent
        cur = cre_dict[parent]
    return parent

def team_ui(
    tot_value: int, tier2: list=tier2, current_team=None, nation="None", only_purchased=False, new_try=True, forbidden_units=None, only_affordable=False, randomized_stats=True, give_titles=False, audio_level=0
) -> tuple[set[Monster], int]:
    if forbidden_units is None:
        forbidden_units = []



    def teamadd(team: set, cre_num: dict, full_dict=cre_dict, pc=1):
        for creature in cre_num:
            for _y in range(cre_num[creature]):
                team.add(Monster.from_dict(inherit(creature, full_dict), creature, player_controlled=pc))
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



    def add_cretures(cre, num, tot, cur, team, full_team):

        team.setdefault(cre, 0)

        val = round(cre_dict[cre]["value"], -1)

        # -------------------
        # ADDING
        # -------------------
        if num > 0:
            if audio_level > 0:
                if cre in creature_keys and not any(cre == unit.id for unit in full_team):
                    buy_unit(cre, short= audio_level < 2)
                elif cre_dict[cre]["aainherits"] in creature_keys and not any(cre == unit.id for unit in full_team):
                    buy_unit(cre_dict[cre]["aainherits"], short= audio_level < 2, teir2cre=True, first_faction_buy=not any(cre_dict[cre]["aainherits"] == unit.inherits for unit in full_team))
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

    def format_abilities(units):
        # rewrite groups to only show units: - if it is not all the units. Simplify.
        def get_category(ability):
            try:
                return next(catagory for catagory, matching in ability_categories.items() if ability in matching)
            except StopIteration:
                return "other"

        def colorer(ability, level, unit, dim=False):
            colors = {
                "offensive": "#F68181",
                "defensive": "#81B7EE",
                "affector": "#DD88DD",
                "control":"#84C888",
            }
            category = get_category(ability)
            color = colors.get(category, "#FFFFFF")
            if unit.key in ability:
                color = get_faction_color(unit.inherits, tier2=True)
            if level >= 3:
                color = emphasize(color, amount=0.3)
            if dim:
                color = emphasize(color, -0.15, -0.2)
            return color

        def sort_abilities(abili_level):
            categories = {"offensive": 4,"defensive": 3,"affector": 2,"control":1,"other":0}
            category = get_category(abili_level[0])
            points = categories[category]*100
            points += abili_level[1]
            return points


        if len(units) == 1:
            unit = units[0]
            abilities = unit.abilities
            if not abilities:
                return Text("None", style="dim")
            result = Text()
            parts = sorted(abilities.items(), key=sort_abilities, reverse=True)

            for i in range(0, len(parts), 2):
                line = Text()

                for j, (ability, level) in enumerate(parts[i:i + 2]):
                    if j > 0:
                        line.append(", ")

                    line.append(
                        f"{ability.replace(f"{unit.id}_", "").replace("_", " ").title()} {smart_round(level)}",
                        style=colorer(ability, level, unit)
                    )

                result.append(line)

                if i + 2 < len(parts):
                    result.append("\n")

            return result



        ability_data = {}
        for u in units:
            for ability, level in u.abilities.items():
                if ability not in ability_data:
                    ability_data[ability] = {"count": 0, "total_level": 0}
                ability_data[ability]["count"] += 1
                ability_data[ability]["total_level"] += smart_round(level)

        if not ability_data:
            return Text("None", style="dim")

        result = Text()

        # sort by most common
        sorted_abilities = sorted(
            ability_data.items(), key=lambda x: (x[1]["count"], sort_abilities((x[0], x[1]["total_level"] / x[1]["count"]))),
            reverse=True)

        for ability, data in sorted_abilities:
            line = Text()
            avg_level = data["total_level"] / data["count"]
            line.append(
                        f"{ability.replace(f"{units[0].id}_", "").replace("_", " ").title()}",
                        style=colorer(ability, avg_level, units[0]))
            line.append(f" (Units: {data['count']}, Lv: {avg_level:.1f})\n", style=colorer(ability, avg_level, units[0], dim=True))
            result.append(line)
        return result

    def remove_cretures(cre, team, cur):
        cur -= team[cre] * round(cre_dict[cre]["value"], -1)
        del team[cre]
        return cur

    def is_affordable(cre_key, remaining):
        return round(cre_dict[cre_key]["value"], -1) <= remaining

    def group_by_display_name(team_set, army_display=False):
        groups = {}
        for unit in team_set:
            name = unit.display_name
            if army_display:
                num = sum(
                    x.name == unit.name and abs(x.level - unit.level) < 4
                    for x in team_set
                )
                name = ab_name(name, 1, num)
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

        def stats(self, title, panel, kind="shop"):
            if title == "Troops":
                return "No Stats"

            # -------------------------
            # SHOP VIEW (template data)
            # -------------------------
            if kind == "shop":
                if title == "Santa":
                    from rich.console import Console
                    from textual_image.renderable import Image
                    import time
                    from simwars.paths import SOUND_DIR
                    image = Image(
                        SOUND_DIR / "pictures/SANTA.png",
                        width=panel.size.width - 2)

                    panel.write(image)

                try:
                    m = Monster.from_dict(cre_dict[title], title, template_unit=True, player_controlled=0)
                except KeyError:
                    panel.write("No Stats")
                def offensive(unit:Monster):
                    score = 1
                    for stat in ["power", "accuracy", "attacks"]:
                        score *= unit.__getattribute__(stat)/stat_maxes[stat]
                    return round(score*1200/7, 1)
                def defensive(unit:Monster):
                    score = 1
                    for stat in ["health", "armor"]:
                        score *= unit.__getattribute__(stat)/stat_maxes[stat]
                    return round(score*1200/17, 1)
                color = get_faction_color(title, False, 2)

                panel.write(make_stat_bar("Value", m.value, "#B88A27"))
                panel.write(make_stat_bar("Offensive", offensive(m), "#A11FAA", maximum=100))
                panel.write(make_stat_bar("Defensive", defensive(m), "#2F3AAC", maximum=100))
                panel.write("")
                
                panel.write(make_stat_bar("Health", m.health, "#A83238"))
                panel.write(make_stat_bar("Armor", m.armor, "#386F9B"))
                panel.write(make_stat_bar("Power", m.power, "#75439D"))
                panel.write(make_stat_bar("Accuracy", m.accuracy, "#328267"))
                panel.write(make_stat_bar("Attacks", m.attacks, "#B85B28"))
                panel.write(checker(m.weak_to, "Weak To", color))
                panel.write(checker(m.resist, "Resistant To", color))
                panel.write(checker(m.ranged, "Ranged", color))
                panel.write(checker(m.range, "Range", color))

                if m.abilities:
                    panel.write(Text("\nAbilities:", style=color))
                panel.write(format_abilities([m]))


        CSS_PATH = "tcss/team.tcss"
        selected = "None"
        selected_node = None
        team = team_to_counts(current_team) if current_team else {}
        oteam = team.copy()
        tot_val = 0
        cur_val = 0
        tot = Label(str(tot_val), name="Total Value", id="tot")
        cur = Label(str(cur_val), name="Current Value", id="cur")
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

            self.grouped_units = group_by_display_name(self.all_units, True)

            # UI values
            self.tot = Label(str(tot_value), id="tot")
            self.cur = Label("0", id="cur")
            self.rem = Digits(value=str(tot_value), id="rem")

            super().__init__(driver_class, css_path, watch_css, ansi_color)

        def action_remove_all(self):
            # must have a selected shop unit
            if not self.buy_mode:
                return
            if not self.selected_shop_unit:
                return
            inp = self.query_one("#buy_input", Input)
            # autofill the input box
            have = int(self.purchased_team.get(self.selected_shop_unit, 0))
            # auto-submit:
            self.sub(Input.Submitted(input=inp, value=str(-have), validation_result=None))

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

        def group_stats(self, units, panel):
            if not units:
                return "No Units"

            count = len(units)
            def get_value(obj, attr):
                value = getattr(obj, attr, 0)
                return value() if callable(value) else value
            def avg(attr):
                return round(sum(get_value(u, attr) for u in units) / count, 1)

            regular = next(
            (x for x in cre_dict if cre_dict[x]["name"] == units[0].base_name),
            None
        )
            reg_dict = cre_dict[regular]
            def differance(att, orig):
                perc = round((att/orig)*100, 1)
                perc_str = str(perc)+"%"
                return perc_str
            def offensive(unit=None):
                score = 1
                for stat in ["power", "accuracy", "attacks"]:
                    stat_val = avg(stat) if not unit else cre_dict[unit].get(stat)
                    score *= stat_val/stat_maxes[stat]
                return round(score*1200/7, 1)
            def defensive(unit=None):
                score = 1
                for stat in ["health", "armor"]:
                    stat_val = avg(stat) if not unit else cre_dict[unit].get(stat)
                    score *= stat_val/stat_maxes[stat]
                return round(score*1200/17, 1)

            colord = get_faction_color(units[0].key, False, 2)

            panel.write(Text(units[0].display_name, style=get_faction_color(units[0].inherits, True, tint=2)))
            stat_color_dict = {"value": "#B88A27", "offensive": "#A11FAA", "defensive": "#2F3AAC", "health": "#A83238",
                               "armor": "#386F9B", "power": "#75439D", "accuracy": "#328267", "attacks": "#B85B28", "xp": "#627DF6"}
            panel.write(f"Former Name: {units[0].base_name}" if units[0].base_name != units[0].name else "")
            panel.write(make_stat_bar("Value", avg("value"), "#B88A27", end_append=differance(avg("value"), reg_dict["value"])))
            
            
            panel.write(make_stat_bar("Offensive", offensive(), "#A11FAA", end_append=differance(offensive(), offensive(units[0].key)), maximum=100))
            panel.write(make_stat_bar("Defensive", defensive(), "#2F3AAC", end_append=differance(defensive(), defensive(units[0].key)), maximum=100))
            panel.write("")
            for stat, scolor in stat_color_dict.items():
                if stat in ["value", "offensive", "defensive", "xp"]:
                    continue
                panel.write(make_stat_bar(stat.capitalize(), avg(stat), scolor, end_append=differance(avg(stat), reg_dict[stat])))
            examp_unit = units[0]
            checker_dict = {"Weak To": examp_unit.weak_to, "Resistant To": examp_unit.resist, "Ranged": examp_unit.ranged, "Range": examp_unit.range, "Form": examp_unit.form}
            for name, stats in checker_dict.items():
                if stats:
                    panel.write(checker(stats, name, colord))
            if any(x.item for x in units if x.item):
                panel.write(Text("\nItems: "+", ".join(sorted({x.item for x in units if x.item})), style=colord))
            panel.write(Text(str(f"{"Avg " if count > 1 else ""}Kills: " + str(avg("kills"))), style=colord))
            panel.write(Text(str(f"{"Avg " if count > 1 else ""}Level: " + str(avg("level"))), style=colord))
            if hasattr(examp_unit, "stormlight"):
                panel.write(f"Stormlight: {round(sum(u.stormlight for u in units)/len(units), 1)}")
            panel.write(make_stat_bar("XP", avg("xp"), "#627DF6", maximum = avg("xp_to_next")))
            if any(m.abilities for m in units):
                panel.write(Text("\nAbilities:", style=colord))
                panel.write(format_abilities(units))

        def on_unmount(self):
            if not hasattr(self, "_result"):
                self._result = (self.purchased_team, self.tot_val - self.cur_val)

        def on_shutdown(self):
            if not hasattr(self, "_result"):
                self._result = (self.purchased_team, self.tot_val - self.cur_val)

        @on(Input.Changed, "#search_input")
        def search_changed(self, event: Input.Changed):
            self.run_search()

        def on_mount(self):
            table = self.query_one(DataTable)

            grouped = group_by_display_name(self.all_units)

            for name, units in grouped.items():
                # 🔥 store type + name so we know what was clicked
                table.add_row(f"{name}", f"x{len(units)}", key=f"owned_group::{name}")

        def compose(self):
            yield Header()
            yield Button(
        "Army Hall of Fame",
        id="hall_of_fame"
    )
            yield Footer()
            with Horizontal():
                with Vertical(id="left_panel"):
                    Troops = Tree("Troops", id="Troops")
                    nation_race = []
                    if "Bombadil" in tier2 and random.random() < 0.9:
                        tier2.remove("Bombadil")
                    # 0.03
                    if random.random() < 0.2 and "Bombadil" not in tier2:
                        tier2.append("Bombadil")
                    # if (not any(x.key == "TomBombadil" for x in self.all_units)) and "StarWars" in tier2:
                    #     tier2.remove("Cosmere")
                    #     tier2.remove("StarWars")
                    #     tier2.remove("Random")
                    elif any(x.key == "TomBombadil" for x in self.all_units) and "StarWars" not in tier2:
                        tier2.append("Cosmere")
                        tier2.append("StarWars")
                        tier2.append("Random")
                    for x in tier2:
                        tier_can_show = [w for w in cre_dict if cre_dict[w]["aainherits"] == x and (w not in forbidden_units and cre_dict[w]["aainherits"] not in forbidden_units)]
                        if only_affordable:
                            tier_can_show = [w for w in tier_can_show if cre_dict[w]["value"] <= self.tot_val]
                        if not tier_can_show:
                            continue
                        color = get_faction_color(x, tier2=True)

                        # 🔹 Tier 2 header (bold + tinted)
                        race = Troops.root.add(Text(cre_dict[x]["name"], style=f"bold {color}"))
                        race.data = ("tier2", x)
                        if x == nation or cre_dict[x].get("aainherits") == nation:
                            nation_race.append(race)

                        # 🔹 All children of that tier
                        for y in tier_can_show:
                            unit_color = get_faction_color(y, tint=0)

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
                yield VerticalSplitter(
                    target_id="left_panel",
                    min_size=20,
                    max_size=60,
                )
                with Vertical(id="middle_panel"):
                    yield RichLog(id="stats_panel", markup=True, wrap=True, auto_scroll=False)

                    with Horizontal(id="values"):
                        with Vertical():
                            yield Label("Total Value")
                            yield self.tot
                        with Vertical():
                            yield Label("Team Value")
                            yield self.cur

                    with Vertical(id="remaining_box"):
                        yield Label("Remaining Value")
                        yield self.rem

                yield VerticalSplitter(
                target_id="middle_panel",
                min_size=25,
                max_size=65,
            )
                    
                with Vertical(id="right_panel"):
                    te = DataTable(id="army_table")
                    te.cursor_type = "row"
                    te.add_column("Troop")
                    te.add_column("Number", width=6)
                    grouped = group_by_display_name(self.all_units, army_display=True)
                    for name, units in grouped.items():
                        color = get_faction_color(units[0].key, tint=0)
                        te.add_row(Text(name, style=color), f"x{len(units)}", key=(f"owned_group::{name}"))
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
                    value="value",
                    prompt="Choose stat",
                    id="search_stat",
                )
                yield Input(placeholder="Enter number...", id="search_input", value=str(self.rem.value))
                results = DataTable(id="search_results")
                results.add_column("Creature")
                results.add_column("Stat")
                yield results

        @on(Button.Pressed, "#hall_of_fame")
        def open_hall_of_fame(self, event):
            self.push_screen(
                ArmyHallOfFameScreen(self.all_units)
            )

        def action_toggle_search(self):

            panel = self.query_one("#search_panel")

            self.search_open = not self.search_open

            if self.search_open:
                panel.remove_class("hidden")
                self.run_search(True)
            else:
                panel.add_class("hidden")

        def run_search(self, place_value=False):

            stat_widget = self.query_one("#search_stat", Select)
            input_widget = self.query_one("#search_input", Input)
            table = self.query_one("#search_results", DataTable)

            if place_value:
                input_widget.value = self.rem.value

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

            best = matches[:10]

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

                        color = get_faction_color(value, tint=0)
                        display = cre_dict[value].get("display_name", cre_dict[value]["name"])

                        style = color if affordable else f"{color} dim"

                        node.set_label(Text(display, style=style))

                # 🔁 recurse into children
                for child in node.children:
                    visit(child)

            visit(tree.root)

        def add_unit(self, key):
            pc = 2 if give_titles else 1 if randomized_stats else 0
            m = Monster.from_dict(inherit(key, cre_dict), key, player_controlled=pc)
            m.display_name = cre_dict[key].get("display_name", cre_dict[key]["name"])
            self.all_units.append(m)

        def action_attack(self):
            self._result = (self.purchased_team, self.tot_val - self.cur_val)
            self.exit(self._result)

        # @on(DataTable.RowSelected, "#search_results")

        @on(Select.Changed, "#search_stat")
        def search_stat_changed(self):
            self.run_search()

        @on(DataTable.RowSelected, "#army_table")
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
            grouped = group_by_display_name(self.all_units, army_display=True)
            units = grouped.get(value, [])

            panel = self.query_one("#stats_panel", RichLog)
            panel.clear()
            self.group_stats(units, panel)

            color = get_faction_color(units[0].key)
            panel.border_title = f"{len(units)} {plural(units[0].display_name) if len(units) > 1 else units[0].display_name}"
            panel.styles.border_title_color = color
            panel.styles.border_left = ("heavy", color)
            panel.styles.border_right = ("heavy", color)
            panel.styles.border_top = ("heavy", color)
            panel.styles.border_bottom = ("heavy", color)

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
                cre, submitted, self.tot_val, self.cur_val, self.purchased_team, self.all_units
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

            grouped = group_by_display_name(self.all_units, army_display=True)

            for name, units in grouped.items():
                color = get_faction_color(units[0].key, tint=0)

                teamtable.add_row(
                    Text(name, style=color),
                    f"x{len(units)}",
                    key=f"owned_group::{name}",
                )

            self.cur.update(str(self.cur_val))
            self.rem.update(str(self.tot_val - self.cur_val))
            self.refresh_shop_colors()

            if self.selected_node:
                self.query_one(Tree).move_cursor(self.selected_node)

        @on(Tree.NodeHighlighted, "#Troops")
        def high(self, message: Tree.NodeHighlighted):
            print("highlight", message.node.data)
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
                self.stats(value, panel=panel, kind="shop")

                color = get_faction_color(value)
                panel.border_title = cre_dict[value].get("display_name", cre_dict[value]["name"])
                panel.styles.border_title_color = color
                panel.styles.border_left = ("heavy", color)
                panel.styles.border_right = ("heavy", color)
                panel.styles.border_top = ("heavy", color)
                panel.styles.border_bottom = ("heavy", color)

                self.call_after_refresh(panel.scroll_home, animate=False)
                inp = self.query_one("#buy_input", Input)
                inp.clear()

            elif kind == "owned_group":
                self.buy_mode = False
                self.selected_shop_unit = None
                grouped = group_by_display_name(self.all_units)
                units = grouped.get(value, [])

                panel.clear()
                self.group_stats(units, panel)

                if units:
                    color = get_faction_color(units[0].key)
                    panel.border_title = units[0].display_name
                    panel.styles.border_title_color = color
                    panel.styles.border_left = ("heavy", color)
                    panel.styles.border_right = ("heavy", color)
                    panel.styles.border_top = ("heavy", color)
                    panel.styles.border_bottom = ("heavy", color)

                self.call_after_refresh(panel.scroll_home, animate=False)

            elif kind == "tier2":
                # ✅ SAFE: clicking faction header
                self.buy_mode = False
                self.selected_shop_unit = None

                panel.clear()

                width = max(10, panel.size.width - 2)   # subtract a little for borders/padding

                panel.clear()
                if tier2_descriptions.get(value):
                    panel.write(Text(textwrap.fill(tier2_descriptions[value], width=width), style=get_faction_color(value, True, 2)))


                color = get_faction_color(value, True, tint=2)
                panel.border_title = value
                panel.styles.border_title_color = color
                panel.styles.border_left = ("heavy", color)
                panel.styles.border_right = ("heavy", color)
                panel.styles.border_top = ("heavy", color)
                panel.styles.border_bottom = ("heavy", color)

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
        pc = 2 if give_titles else 1 if randomized_stats else 0
        new_units = teamadd(set(), purchased_dict, cre_dict, pc)

        # FINAL army = old + new
        final_team = set(current_team) if current_team else set()
        final_team.update(new_units)
        if only_purchased:
            return new_units, remaining_gold

        return final_team, remaining_gold

    else:
        possible = {}
        keys = {}
        havnt = final_creatures_list.copy()
        havnt.remove("Mumakil_baby")
        random.shuffle(havnt)
        possible_types = random.choices(final_creatures_list, k=3)
        for unit in possible_types:
            temp_val = random.randint(round(tot_value*0.65), round(tot_value*1.4))
            number = 0
            final_unit = unit
            first = True
            while number == 0 and havnt:
                final_unit = unit if first else random.choice(havnt)
                number = temp_val//cre_dict[final_unit]["value"]
                # If you are at least 75% of the way to the next unit, you get it.
                if temp_val - number*cre_dict[final_unit]["value"] >= 0.75*cre_dict[final_unit]["value"]:
                    number += 1
                if number == 0:
                    if final_unit in havnt:
                       havnt.remove(final_unit)
                else:
                    break
                if not havnt:
                    print("The game ran out of choices for you. This means you are official broke.")
                    return None
                first = False



            if not havnt:
                print("The game ran out of choices for you. This means you are official broke.")

            possible[final_unit] = number
        print("What unit choice would you like:")
        for number, (unit, count) in enumerate(possible.items()):
            print(f"{number+1}: {count} {plural(cre_dict[unit]["name"])}")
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
        pc = 2 if give_titles else 1 if randomized_stats else 0
        new_units = teamadd(set(), {choice: possible[choice]}, cre_dict, pc)
        best = max(
    possible.items(),
    key=lambda item: item[1] * cre_dict[item[0]]["value"]
)
        input(f"The best option was {best[1]} {plural(cre_dict[best[0]]["name"])}")

        final_team = set(current_team) if current_team else set()
        final_team.update(new_units)

        see = input("Would you like to see your army (y/n)? ")
        if see == "y":
            hi = Team_Pick(tot_value=0, current_team=final_team)
            result = hi.run()

        if only_purchased:
            return new_units, 0

        return final_team, 0
