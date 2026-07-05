from typing import Counter

from textual.screen import ModalScreen
from textual.widgets import Button, Checkbox, Header, Label, Static, SelectionList
from textual.containers import Horizontal, Vertical
from textual import on
from textual.app import App

from simwars.data.ability_info import ABILITY_INFO
from simwars.data.synergies import ABILITY_SYNERGIES, missing_synergies
from collections import defaultdict

def format_abilities(abilities):
    if not abilities:
        return "None"

    parts = [f"{ability} {smart_round(level)}" for ability, level in abilities.items()]

    # group into chunks of 2
    lines = [", ".join(parts[i : i + 2]) for i in range(0, len(parts), 2)]

    return "\n".join(lines)

def smart_round(value):
    if value % 1 == 0:
        return int(value)
    else:
        return round(value, 1)
    
class AbilityPickerScreen(ModalScreen[list[str]]):
    CSS_PATH = "abilities.tcss"
    def __init__(
        self,
        ability_values,
        ability_level,
        unit_abilities,
        unit_name
    ):
        super().__init__()

        self.ability_values = ability_values
        self.remaining = ability_level
        self.unit_abilities_levels = unit_abilities
        self.unit_abilities = set(unit_abilities.keys())
        self.selected = []
        self.unit_name = unit_name

    def compose(self):

        yield Header(show_clock=False, id="header")

        yield Label(f"Remaining: {self.remaining}", id="remaining")

        with Horizontal():

            with Vertical():

                yield Label("Abilities")

                yield SelectionList(
                *[
                    (
                        f"{ability.replace('_', ' '):20} Cost {cost:<5} Lv {smart_round(self.unit_abilities_levels.get(ability, 0))}",
                        ability,
                        False,
                    )
                    for ability, cost in sorted(self.ability_values.items())
                ],
                id="abilities",
            )

            with Vertical():
                yield Label(f"Choose Abilities for {self.unit_name}", id="name")
                yield Label("Ability Description", classes="tier2")
                yield Static(id="info")

                yield Label("Reachable Synergies", classes="tier2")
                yield Static(id="synergies")

                yield Label("Current Abilities", classes="tier2")
                yield Static(id="current_abilities")

                yield Label("Abilities with Most Synergies", classes="tier2")
                yield Static(id="most_synergies")

        yield Checkbox("Make default", id="default")

        with Horizontal(id="buttons"):
            yield Button("Confirm", variant="success", id="confirm")
            yield Button("Cancel", variant="error", id="cancel")

    def on_mount(self):

        remaining = self.remaining

        selection = self.query_one(SelectionList)

        for option in selection.options:

            cost = self.ability_values[option.value]

            option.disabled = (
                option.value not in self.selected
                and cost > remaining
            )

        self.query_one("#current_abilities", Static).update(
                format_abilities(self.unit_abilities_levels))

        selection.refresh()
        self.update_synergies()

    @on(Button.Pressed)
    def pressed(self):

        self.dismiss({
        "abilities": self.selected,
        "make_default": self.query_one("#default", Checkbox).value,
        })

    @on(SelectionList.SelectedChanged)
    def ability_changed(self, event):

        selected = list(event.selection_list.selected)

        total_cost = sum(
            self.ability_values[a]
            for a in selected
        )

        # Too many abilities
        if len(selected) > 2:
            event.selection_list.deselect(selected[-1])
            return

        # Too expensive
        if total_cost > self.remaining + sum(
            self.ability_values[a]
            for a in self.selected
        ):
            event.selection_list.deselect(selected[-1])
            return

        self.selected = selected
        remaining = smart_round(self.remaining - total_cost)
        self.query_one("#remaining", Label).update(
            f"Remaining: {remaining}"
        )


        if selected:
            self.update_synergies()
            self.query_one("#info", Static).update(
                ABILITY_INFO.get(selected[-1], "")
            )

        selection = self.query_one(SelectionList)

        for option in selection.options:

            cost = self.ability_values[option.value]

            option.disabled = (
                option.value not in self.selected
                and cost > remaining
            )

        selection.refresh()

    def update_synergies(self):

        lines = []

        for synergy in missing_synergies(
            self.unit_abilities,
            ABILITY_SYNERGIES,
        ):
            if not self.selected:
                break

            if self.selected[-1] not in synergy:
                continue

            owned_ability = next(a for a in synergy if a != self.selected[-1])

            lines.append(
                f"{owned_ability} → {self.selected[-1]}"
            )

        self.query_one("#synergies", Static).update(
            "\n".join(lines)
        )

        best = defaultdict(list)

        owned = self.unit_abilities | set(self.selected)

        for synergy in ABILITY_SYNERGIES:

            missing = synergy - owned

            if len(missing) != 1:
                continue

            missing_ability = next(iter(missing))
            owned_ability = next(iter(synergy & owned))

            best[missing_ability].append(owned_ability)

        best = sorted(
    best.items(),
    key=lambda x: len(x[1]),
    reverse=True,
)

        lines = []

        for ability, owned_list in best:

            lines.append(
                f"{ability.replace('_',' ')} ({len(owned_list)})"
            )

            for owned in owned_list:

                lines.append(
                    f"  • {owned.replace('_',' ')} + {ability.replace('_',' ')}"
                )

            lines.append("")

        self.query_one("#most_synergies", Static).update(
            "\n".join(lines)
        )



class AbilityPicker(App):
    abilities = []
    make_default = False
    
    def __init__(self, new_ability_values, ability_level, unit):
        super().__init__()
        self.ability_values = new_ability_values
        self.ability_level = ability_level
        self.unit = unit

    def on_mount(self):
        self.push_screen(
            AbilityPickerScreen(
                ability_values=self.ability_values,
                ability_level=self.ability_level,
                unit_abilities=self.unit.base_abilities,
                unit_name=self.unit.display_name
            ),
            callback=self.abilities_chosen,
        )

    def abilities_chosen(self, result):
        self.abilities = result["abilities"]
        self.make_default = result["make_default"]
        self.exit()