
from textual.screen import Screen
from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widgets import Header, Footer, Static, Select, DataTable
from textual import on
from rich.text import Text


LEADERBOARDS = {
    "Most kills": ("kills", None),
    "Most damage dealt": ("his_stats", "tot_dam_don"),
    "Most damage absorbed": ("his_stats", "tot_dam_rec"),
    "Most XP earned": ("xp", None),
    "Most battles": ("his_stats", "tot_fig"),
    "Most important kills": ("his_stats", "imp_kil")
}

class ArmyHallOfFameScreen(Screen):

    BINDINGS = [
        ("escape", "app.pop_screen", "Back"),
    ]
    CSS_PATH = "tcss/hof.tcss"
    HORIZONTAL_BREAKPOINTS = [
        (0, "-narrow"),
        (80, "-wide"),
    ]
    def __init__(self, units):
        super().__init__()
        self.units = list(units)

    def on_resize(self, event):
        self.set_class(event.size.width <= 80, "narrow")

    def compose(self) -> ComposeResult:
        yield Header()

        with Vertical(id="hof-panel"):

            yield Static(
                "Army Hall of Fame",
                id="hof-title"
            )

            yield Select(
                [(name, name) for name in LEADERBOARDS],
                value="Most kills",
                id="hof-category"
            )
            results = DataTable(id="leaderboard")
            results.add_column("Creature")
            results.add_column("Stat")
            yield results

        yield Footer()

    def on_mount(self):
        self.refresh_board()

    @on(Select.Changed, "#hof-category")
    def category_changed(self, event):
        self.refresh_board()

    def refresh_board(self):

        category = self.query_one(
            "#hof-category", Select
        ).value

        if category == Select.BLANK:
            return
        table = self.query_one("#leaderboard", DataTable)
        rows = []

        attribute, key = LEADERBOARDS[category]

        for unit in self.units:
            if key is None:
                value = getattr(unit, attribute, 0)
            else:
                value = getattr(unit, attribute, {}).get(key, 0)

            if isinstance(value, list):
                value = "\n".join(str(kill) for kill in value)

            if isinstance(value, int|float):
                rows.append((unit, round(abs(value))))
            else:
                rows.append((unit, value))
        rows.sort(
            key=lambda x: x[1],
            reverse=True
        )

        rows = rows[:10]

        highest = max(
            (value for _, value in rows),
            default=1
        ) or 1



        colours = ["#E0B54F", "#AAAAAA", "#BD8050"]
        table.clear()
        for rank, (unit, value) in enumerate(rows, 1):

            colour = colours[rank - 1] if rank <= 3 else "white"

            table.add_row(Text(unit.display_name, style=colour), str(value))