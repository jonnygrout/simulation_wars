from dataclasses import dataclass
from simwars.ui.team_ui import team_ui
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Header,
    Footer,
    Static,
    Button,
    Input,
    Checkbox,
    RadioSet,
    RadioButton,
    Select,)
from textual import on
from simwars.model.monster import Monster
from simwars.model.real_creatures import tier2, cre_dict, tier1
from simwars.model.nations import GOOD, EVIL


@dataclass
class CampaignConfig:
    army_name: str = ""
    difficulty: float = 2
    audio_level: int = 1
    hero: Monster | None = None
    nation: str = ""
    alignment: str = ""
    give_ring: bool = False


class CampaignSetupScreen(App):
    CSS = """
    Screen {
        align: center middle;
    }

    Horizontal {
        width: 90;
        height: auto;
    }

    Vertical {
        width: 1fr;
        padding: 1;
        border: solid $primary;
    }

    Button {
        margin-top: 1;
    }
    """

    def __init__(self):
        super().__init__()
        self.config = CampaignConfig()
        self.DIFFICULTIES = [0.5, 1, 2, 3, 4]

    def compose(self) -> ComposeResult:
        yield Header()

        with Horizontal():
            with Vertical():
                yield Static("Army Name")
                yield Input(placeholder="Enter army name...", id="army_name")

                yield Static("Difficulty")
                with RadioSet(id="difficulty"):
                    yield RadioButton("Very Easy")
                    yield RadioButton("Easy")
                    yield RadioButton("Medium", value=True)
                    yield RadioButton("Hard")
                    yield RadioButton("Very Hard")

                yield Static("Audio")
                yield Select(
                    [
                        ("None", 0),
                        ("Low", 1),
                        ("All", 2),
                    ],
                    value=1,
                    id="audio",
                )

                yield Checkbox("Give the One Ring", id="ring")

                yield Button("Choose Hero", id="hero")
                yield Button.success("Start Campaign", id="start")

            with Vertical():
                yield Static("Hero", classes="title")
                yield Static("None", id="hero_info")

                yield Static("Nation")
                yield Select(
                    [],
                    prompt="Choose a nation",
                    id="nation_info",
                )

                yield Static("Alignment")
                yield Select(
                    [
                        ("Good", "Good"),
                        ("Evil", "Evil"),
                        ("Neutral", "Neutral"),
                    ],
                    prompt="Choose an alignment",
                    id="alignment_info",
                )

        yield Footer()


    @on(Button.Pressed, "#hero")
    def choose_hero(self):
        amount = round(500000/(self.config.difficulty*0.7))
        hero_set, _cash = self.push_screen(team_ui(amount, tier2, new_try=False, only_affordable=True, give_titles=True, audio_level=self.config.audio_level))
        if len(hero_set) == 1:
            self.config.hero = hero_set.pop()
            self.query_one("#hero_info", Static).update(f"{self.config.hero.name}")
            self.config.nation = cre_dict[self.config.hero.inherits]["aainherits"] if cre_dict[self.config.hero.inherits]["aainherits"] in tier1 else self.config.hero.inherits
            nation_select = self.query_one("#nation_info", Select)
            valid_nations = []

            for nation in self.config.hero.top_inherits:
                if nation in tier1:
                    valid_nations.extend(
                        tier
                        for tier in tier2
                        if cre_dict[tier]["aainherits"] == nation
                    )
                else:
                    valid_nations.append(nation)

            nation_select.set_options(
                [(n, n) for n in sorted(set(valid_nations))]
            )
            nation_select.value = self.config.nation
            alignment = ("Good"
                if self.config.nation in GOOD
                else "Evil"
                if self.config.nation in EVIL
                else "Neutral")
            self.config.alignment = alignment
            self.query_one("#alignment_info", Select).value = alignment
            return None
        input("Select exactly ONE hero.")


    @on(Select.Changed, "#nation_info")
    def nation_changed(self, event: Select.Changed):
        self.config.nation = event.value

    @on(Select.Changed, "#alignment_info")
    def alignment_changed(self, event: Select.Changed):
        self.config.alignment = event.value


    @on(RadioSet.Changed, "#difficulty")
    def difficulty_changed(self, event: RadioSet.Changed):
        self.config.difficulty = self.DIFFICULTIES[event.index]

    @on(Checkbox.Changed, "#ring")
    def ring_changed(self, event: Checkbox.Changed):
        self.config.give_ring = event.value

    @on(Select.Changed, "#audio")
    def audio_level_changed(self, event: Select.Changed):
        self.config.audio_level = event.value

    @on(Input.Changed, "#army_name")
    def army_name_changed(self, event: Input.Changed):
        self.config.army_name = event.value

    @on(Button.Pressed, "#start")
    def start_campaign(self):
        self.exit(self.config)

if __name__ == "__main__":
    CampaignSetupScreen().run()
