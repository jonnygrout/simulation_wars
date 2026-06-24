from dataclasses import dataclass
from simwars.model.monster import Monster
from simwars.model.army_bonuses_copy import ARMY_BONUSES, build_formation, apply_formation, available_formations
from textual.widgets import ListItem, Label
from collections import Counter
from simwars.model.crea_asbly import teamadd

def plural(name:str):
    if "man" in name:
        name = name.replace("man", "men")
    else:
        name = name + "s"
    return name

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
    Label,
    ListView,
    RichLog,
    Button,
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
    tags = [TAG_PRIORITY.get(t) for t in unit.tags if t in TAG_PRIORITY]

    if not tags:
        base = 99
    else:
        base = min(tags)

    if unit.in_block:
        base -= 0.5

    return base

class DeploymentScreen(Screen):
    BINDINGS = [
        ("p", "move_up", "Move Up"),
        ("n", "move_down", "Move Down"),
        ("enter", "battle", "Start Battle"),
        ("d", "delete_selected", "Delete Formation"),
        ("c", "create_selected", "Create Formation"),
    ]
    CSS_PATH = "formation.tcss"

    def resolve_battle_order(self):

        units = []

        # deployed units
        for group in self.deployment:
            units.extend(group.units)

        # remaining units (IMPORTANT)
        units.extend(self.remaining)

        # safety: remove duplicates (important if shared refs happen)
        units = list(set(units))

        units.sort(
            key=lambda u: (
                unit_priority(u),
                -u.health,
                -u.power,
            )
        )

        for i, u in enumerate(units):
            u.front_first = i * 10

        self.resolved_units = units
        return units

    def __init__(self, army, heroes=None, campaign_state=None):
        super().__init__()
        self.heroes = heroes or []
        self.state = campaign_state
        self.resolved_units: list[Monster] = []
        self.deployment: list[DeploymentGroup] = []

        self.remaining: list[DeploymentGroup] = []

        groups = {}

        for unit in army:
            tag = min(unit.tags, key=lambda t: TAG_PRIORITY.get(t, 99))
            groups.setdefault(tag, []).append(unit)

        for tag, units in groups.items():
            self.remaining.append(
                DeploymentGroup(
                    name=tag,
                    kind="free_group",
                    units=units,
                )
            )

    def on_mount(self):
        self.set_focus(None)
        self.refresh_formations()
        self.refresh_deployment()

    def build_rows(self):
        return self.deployment + self.remaining
    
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

                with Horizontal(id="formation_buttons"):
                    yield Button(
                        "Create",
                        id="create_formation",
                        variant="success",
                    )

                    yield Button(
                        "Delete",
                        id="delete_formation",
                        variant="error",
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

        # ✅ IMPORTANT: auto-highlight first item
        if listview.children:
            listview.index = 0

    def on_list_view_highlighted(self, event: ListView.Highlighted):

        item = event.item
        if item is None:
            return

        choice = getattr(item, "data", None)
        if choice is None:
            return

        self.show_formation(choice)


    def show_formation(self, choice):

        panel = self.query_one("#details_panel", RichLog)

        panel.clear()

        bonus = ARMY_BONUSES[choice.name]

        panel.write(f"[b]{choice.name.replace('_',' ').title()}[/b]\n")

        panel.write("Requirements:")

        for tag, amount in bonus["requirements"].items():
            panel.write(f"  {amount} {plural(tag)}")

        panel.write("\nEffects:")

        for stat, value in bonus["effects"].items():
            panel.write(f"  +{value} {stat}")

        panel.write("\nAbilities:")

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

    def action_battle(self):
        result = self.resolve_battle_order()
        self.dismiss(result)


    def apply_row_order(self, rows):

        new_deployment = []
        new_remaining = []

        for group in rows:

            if group.kind == "formation":
                new_deployment.append(group)

            elif group.kind == "free_group":
                new_remaining.append(group)

        self.deployment = new_deployment
        self.remaining = new_remaining

        self.refresh_deployment()

    def action_delete_selected(self):
        item = self.query_one("#deployment_list").highlighted_child
        if item is None:
            return

        group = item.group
        if group.kind != "formation":
            return

        # remove from deployment
        self.deployment = [g for g in self.deployment if g is not group]

        # rebuild remaining cleanly
        restored_units = group.units
        for u in restored_units:
            u.in_block = False

        # reinsert into remaining as proper groups
        tag_groups = {}

        for u in restored_units:
            tag = min(u.tags, key=lambda t: TAG_PRIORITY.get(t, 99))
            tag_groups.setdefault(tag, []).append(u)

        new_remaining = self.remaining.copy()

        for tag, units in tag_groups.items():
            found = False

            for g in new_remaining:
                if g.name == tag:
                    g.units.extend(units)
                    found = True
                    break

            if not found:
                new_remaining.append(
                    DeploymentGroup(
                        name=tag,
                        kind="free_group",
                        units=units,
                    )
                )

        self.remaining = new_remaining

        self.refresh_formations()
        self.refresh_deployment()

    def action_create_selected(self):

        listview = self.query_one("#formation_list", ListView)
        item = listview.highlighted_child
        if item is None:
            return

        choice = item.data

        # use actual formation (single block creation)
        formation = build_formation(self.remaining_units(), choice.name)

        if formation is None:
            return

        apply_formation(formation, choice.name)

        new_remaining = []

        for group in self.remaining:
            filtered = [u for u in group.units if u not in formation]

            if filtered:
                new_remaining.append(
                    DeploymentGroup(
                        name=group.name,
                        kind="free_group",
                        units=filtered,
                    )
                )

        self.remaining = new_remaining

        self.remaining = [
            g for g in self.remaining
            if len(g.units) > 0
        ]

        self.deployment.append(
            DeploymentGroup(
                name=choice.name,
                kind="formation",
                units=formation,
            )
        )

        self.refresh_formations()
        self.refresh_deployment()

    def refresh_deployment(self):

        listview = self.query_one("#deployment_list", ListView)
        listview.clear()

        for group in self.build_rows():

            if group.kind == "formation":
                text = f"🛡 {group.name.replace('_',' ').title()} ({len(group.units)})"
            else:
                text = f"• {group.name.replace('_',' ').title()} ({len(group.units)})"

            item = ListItem(Label(text))
            item.group = group

            listview.append(item)

    def resolve_battle_order(self):
        """
        Flattens deployment groups into a final ordered list of units
        and assigns front_first values.
        """

        units = []

        units = []

        for group in self.deployment:
            units.extend(group.units)

        for group in self.remaining:
            units.extend(group.units)

        for group in self.remaining:
            for u in group.units:
                u.in_block = False

        for g in self.deployment:
            for u in g.units:
                u.in_block = True

        # 2. sort (YOU decide rule — example below)
        units.sort(
            key=lambda u: (
                unit_priority(u),
                -u.health,
                -u.power,
            )
        )

        # 3. assign front_first (can be ANY int)
        for i, u in enumerate(units):
            u.front_first = int(unit_priority(u) * 1000) + i  # or custom spacing like i * 10

        return units

if __name__ == "__main__":
    army = teamadd(set(), {"MordorOrcSpear": 50})
    hi = DeploymentScreen(army, None, None)
    hi.run()