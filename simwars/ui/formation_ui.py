from dataclasses import dataclass
from simwars.model.monster import Monster
from simwars.model.army_bonuses import ARMY_BONUSES, apply_formation, available_formations
from textual.widgets import ListItem, Label
from simwars.model.real_creatures import plural
from collections import Counter
from textual.app import App

class SimApp(App):

    def __init__(self, army, driver_class = None, css_path = None, watch_css = False, ansi_color = None):
        super().__init__(driver_class, css_path, watch_css, ansi_color)
        self.army = army

    def on_mount(self):
        heros = [x for x in self.army if "hero" in x.tags or x.is_hero]

        self.push_screen(
            DeploymentScreen(self.army, heros, None),
            callback=self.finish
        )

    def finish(self, result):
        self.army = result
        self.exit(result)

def set_formations_ui(army=None, order=True, keep_formations=True):
    if army is None:
        army = set()

    app = SimApp(army)
    narmy = app.run()

    flattened = set()
    if not narmy:
        input("Broken inside SimApp, formation_ui, line 36")
        return army
    for x in army:
        if isinstance(x, set):
            flattened.update(x)
        else:
            flattened.add(x)

    return flattened

@dataclass
class DeploymentGroup:
    name: str
    kind: str
    units: list[Monster]


from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Header,
    Footer,
    ListView,
    RichLog,
)
TAG_PRIORITY = {
    "siege": 5,
    "archer": 4,
    "crossbowman": 4,
    "cavalry": 3,
    "beast": 2,
    "spearman": 1,
    "swordsman": 0,
    "axeman": -1
}

def unit_priority(unit):
    tags = [TAG_PRIORITY.get(t, 99) for t in unit.tags]

    base = 99 if not tags else min(tags)

    if unit.in_block:
        base -= 0.5

    return base
from textual.binding import Binding
class DeploymentScreen(Screen):
    BINDINGS = [
        ("w", "move_up", "Move Up"),
        ("s", "move_down", "Move Down"),
        ("W", "move_up_full", "Move Up Full"),
        ("S", "move_down_full", "Move Down Full"),
        Binding("enter", "battle", "Start Battle", priority=True),
        ("-", "delete_selected", "Delete Formation"),
        ("=", "create_selected", "Create Formation"),
        Binding("a", "create_all", "Create All Selected", priority=True)
    ]
    CSS_PATH = "tcss/formation.tcss"

    def __init__(self, army, heroes=None, campaign_state=None):
        super().__init__()
        self.heroes = heroes or []
        self.state = campaign_state
        self.resolved_units: list[Monster] = []
        self.order: list[DeploymentGroup] = []

        groups = {}

        for unit in army:

            if unit.is_hero or unit in self.heroes:
                group_name = f"{unit.display_name}"
                group_kind = "hero"
            else:
                try:
                    group_name = min(unit.tags, key=lambda t: TAG_PRIORITY.get(t, 99))
                except ValueError:
                    group_name = "unknown"
                group_kind = "free_group"

            groups.setdefault((group_kind, group_name), []).append(unit)

        for (kind, name), units in groups.items():
            self.order.append(
                DeploymentGroup(
                    name=name,
                    kind=kind,
                    units=units,
                )
            )


    def on_mount(self):
        self.set_focus(None)
        self.refresh_formations()
        self.refresh_deployment()

    def build_rows(self):
        return self.order

    def remaining_units(self) -> list[Monster]:
        units = []

        for group in self.remaining:
            units.extend(group.units)

        return units

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)

        with Horizontal(id="main"):

            #
            # LEFT
            #
            with Vertical(id="formations", classes="panel"):
                yield Label("Available Formations", classes="title")

                yield ListView(
                    id="formation_list"
                )

            #
            # CENTER
            #
            with Vertical(id="details", classes="panel"):
                yield Label("Details", classes="title")

                yield RichLog(
                    id="details_panel",
                    wrap=True,
                    highlight=True,
                    markup=True,
                )

            #
            # RIGHT
            #
            with Vertical(id="deployment", classes="panel"):
                yield Label("Deployment Order", classes="title")

                yield ListView(
                    id="deployment_list"
                )

        yield Footer()



    def refresh_formations(self):

        listview = self.query_one("#formation_list", ListView)
        listview.clear()

        self.choices = available_formations(self.remaining_units())

        for choice in self.choices:

            item = ListItem(Label(
                f"{choice.name.replace('_',' ').title()} ×{choice.max_blocks}"
            ))

            item.data = choice
            listview.append(item)


    def on_list_view_selected(self, event: ListView.Selected):

        if event.item is None:
            return

        if event.list_view.id == "formation_list":
            choice = getattr(event.item, "data", None)
            if choice:
                self.show_formation(choice)

        elif event.list_view.id == "deployment_list":
            group = getattr(event.item, "group", None)
            if group:
                self.show_deployment_group(group)

    def show_deployment_group(self, group: DeploymentGroup):
        panel = self.query_one("#details_panel", RichLog)

        panel.clear()

        panel.write(f"[b]{group.name.replace('_',' ').title()}[/b]\n")
        panel.write(f"Type: {group.kind}")
        if group.kind == "formation":
            bonus = ARMY_BONUSES[group.name]
            panel.write("\nEffects:")
            for stat, value in bonus["effects"].items():
                panel.write(f"  +{value} {stat}")

            panel.write("\nAbilities:")
            for ability, level in bonus["abilities"].items():
                panel.write(f"  {ability} {level}")
        panel.write(f"Units: {len(group.units)}\n")

        counts = Counter(u.display_name for u in group.units)

        for name, amount in sorted(counts.items()):
            panel.write(f"  {amount} {plural(name)}")

    def show_formation(self, choice):

        panel = self.query_one("#details_panel", RichLog)

        panel.clear()

        bonus = ARMY_BONUSES[choice.name]

        panel.write(f"[b]{choice.name.replace('_',' ').title()}[/b]\n")

        panel.write("Requirements:")

        for tag, amount in bonus["requirements"].items():
            panel.write(f"  {amount} {plural(tag)}")

        panel.write(f"\nEffects ({bonus["effect frequency"]*100}%):")

        for stat, value in bonus["effects"].items():
            panel.write(f"  +{value} {stat}")

        panel.write(f"\nAbilities ({bonus["ability frequency"]*100}%):")

        for ability, level in bonus["abilities"].items():
            panel.write(f"  {ability} {level}")

        panel.write("\nUnits Used:")

        counts = Counter(u.name for u in choice.preview)

        for name, amount in sorted(counts.items()):
            panel.write(f"  {amount} {plural(name)}")

    def action_move_up(self):
        item = self.query_one("#deployment_list").highlighted_child
        if not item:
            return

        group = item.group
        rows = self.build_rows()

        i = rows.index(group)
        if i <= 0:
            return

        rows[i - 1], rows[i] = rows[i], rows[i - 1]

        self.apply_row_order(rows)

    def action_move_up_full(self):
        item = self.query_one("#deployment_list").highlighted_child
        if not item:
            return

        group = item.group
        rows = self.build_rows()

        i = rows.index(group)
        if i <= 0:
            return

        rows.insert(0, rows.pop(i))

        self.apply_row_order(rows)


    def action_move_down(self):
        item = self.query_one("#deployment_list").highlighted_child
        if not item:
            return

        group = item.group
        rows = self.build_rows()

        i = rows.index(group)
        if i >= len(rows) - 1:
            return

        rows[i + 1], rows[i] = rows[i], rows[i + 1]

        self.apply_row_order(rows)

    def action_move_down_full(self):
        item = self.query_one("#deployment_list").highlighted_child
        if not item:
            return

        group = item.group
        rows = self.build_rows()

        i = rows.index(group)
        if i >= len(rows) - 1:
            return

        rows.append(rows.pop(i))

        self.apply_row_order(rows)

    def action_battle(self):
        result = set(self.resolve_battle_order())
        self.app.exit(result)


    @property
    def deployment(self):
        return [g for g in self.order if g.kind == "formation"]

    @property
    def remaining(self):
        return [g for g in self.order if g.kind != "formation"]

    def apply_row_order(self, rows):
        self.order = rows
        self.refresh_deployment()

    def action_delete_selected(self):
        item = self.query_one("#deployment_list").highlighted_child
        if item is None:
            return

        group = item.group
        if group.kind != "formation":
            return



        # rebuild remaining cleanly
        restored_units = group.units
        for u in restored_units:
            u.in_block = False

        # reinsert into remaining as proper groups
        tag_groups = {}

        for u in restored_units:
            tag = min(u.tags, key=lambda t: TAG_PRIORITY.get(t, 99))
            tag_groups.setdefault(tag, []).append(u)

        self.order.remove(group)

        for tag, units in tag_groups.items():
            for g in self.order:
                if g.kind == "free_group" and g.name == tag:
                    g.units.extend(units)
                    break
            else:
                self.order.append(
                    DeploymentGroup(
                        name=tag,
                        kind="free_group",
                        units=units,
                    )
                )

        self.refresh_formations()
        self.refresh_deployment()

    def action_create_selected(self):

        listview = self.query_one("#formation_list", ListView)
        item = listview.highlighted_child
        if item is None:
            return

        choice = item.data

        selected_index = listview.index
        total_choices = len(listview.children)

        self.make_formation(choice, selected_index, total_choices)

        self.refresh_formations()
        self.refresh_deployment()

    def make_formation(self, choice, selected_index, total_choices):
        # 1. build formation first (NO mutation yet)
        formation = next(
        (
            c.preview
            for c in available_formations(self.remaining_units())
            if c.name == choice.name
        ),
        None
    )

        if formation is None:
            return

        # 2. apply formation effects (safe now)
        apply_formation(formation, choice.name)

        # 3. REMOVE units from ALL groups (single unified pass)
        new_order = []
        ratio = selected_index / max(total_choices - 1, 1)
        index = round(ratio * len(new_order))
        for group in self.order:

            # remove units that are now in formation
            filtered = [u for u in group.units if u not in formation]

            # skip empty groups
            if not filtered:
                continue

            group.units = filtered

            new_order.append(group)

        index = round(ratio * len(new_order))
        self.order = new_order

        # 4. add formation group
        self.order.insert(index,
            DeploymentGroup(
                name=choice.name,
                kind="formation",
                units=formation,
            )
        )

    def action_create_all(self):
        listview = self.query_one("#formation_list", ListView)
        item = listview.highlighted_child

        if item is None:
            return

        choice = item.data
        formation_name = choice.name
        selected_index = listview.index
        total_choices = len(listview.children)

        for _ in range(choice.max_blocks):

            # Recalculate how many formations can still be made
            current_choices = available_formations(self.remaining_units())

            current_choice = next(
                (
                    c for c in current_choices
                    if c.name == formation_name
                ),
                None
            )

            if current_choice is None:
                break

            self.make_formation(
                current_choice,
                selected_index,
                total_choices
            )

        self.refresh_formations()
        self.refresh_deployment()

    def refresh_deployment(self):

        listview = self.query_one("#deployment_list", ListView)
        current = listview.highlighted_child
        current_group = getattr(current, "group", None) if current else None
        listview.clear()

        new_index = None

        for i, group in enumerate(self.build_rows()):
            if group.kind == "formation":
                text = f"🛡 {group.name.replace('_',' ').title()} ({len(group.units)})"
            elif group.kind == "free_group":
                text = f"• {group.name.replace('_',' ').title()} ({len(group.units)})"
            elif group.kind == "hero":
                text = f"⭐ {group.name.replace('_',' ').title()} ({len(group.units)})"

            item = ListItem(Label(text))
            item.disabled = False
            item.can_focus = True
            item.group = group

            listview.append(item)

            if group == current_group:
                new_index = i

        if new_index is not None:
            listview.index = new_index

    def resolve_battle_order(self):
        """
        Flattens deployment groups into the final battle order.
        Formation order is preserved, while loose units are sorted
        within their own group.
        """

        # Mark units
        for group in self.remaining:
            for u in group.units:
                u.in_block = False

        for group in self.deployment:
            for u in group.units:
                u.in_block = True

        units = []
        # Build the final list in deployment order
        for group in reversed(self.order):

            if group.kind == "formation":
                # Keep formation exactly as built
                units.extend(group.units)

            else:
                # Sort only the loose units in this group
                # ordered = sorted(
                #     group.units,
                #     key=lambda u: (
                #         unit_priority(u),
                #         -u.health,
                #         -u.power,
                #     ),
                # )

                units.extend(group.units)

        # Assign battle positions
        for i, u in enumerate(units):
            u.front_first = i

        return units
