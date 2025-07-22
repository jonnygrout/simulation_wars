# /// script
# requires-python = ">=3.9"
# dependencies = ["textual"]
# ///

from textual import on
from textual.app import App
from textual.containers import Horizontal, Container, Vertical
from textual.widgets import Footer, Header, Static, Tree, Log, Input
from textual.validation import Validator, ValidationResult
from textual.reactive import reactive
from jsonclasses import cre_dict
from crea_asbly import crereturn

teir2 = ["HighElf", "WoodElf", "MountainDwarf", "VolcanoDwarf", "MordorOrc", "UrukHai", "Goblin", "Gondorian", "Numenorean", "Troll", "BlackNumenorean", "Rohirrims", "Ents", "Haradrim", "Ringwraith", "Dunedain"]

def stats(title):
    if title == "Troops":
        return "No Stats"
    cre = crereturn(title)
    stats = f"""Name: {cre.name}
Value: {cre.value}
Armor: {cre.armor}
Health: {cre.health}
Accuracy: {cre.accuracy}
Damage: {cre.power}
Attacks: {cre.attacks}"""
    return stats

class Team_Pick(App):
    CSS_PATH = "team.tcss"
    BINDINGS = [("q", "quit", "quit")]
    selected = "None"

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
                Troops.action_toggle_node()
                yield Troops
                yield Input(type="integer", placeholder="enter to add/remove")
            with Vertical():
                yield Log(max_lines=7)
            yield Static(classes="box")

    @on(Input.Submitted)
    def sub(self, message: Input.Submitted):
        inp = self.query_one(Input)
        submited = str(message.value)
        inp.clear()

    @on(Tree.NodeHighlighted, "#Troops")
    def high(self, message: Tree.NodeHighlighted):
        selected = stats(str(message.node)[10:][:-8])
        highlighted = self.query_one(Log)
        highlighted.refresh_lines(0, 7)
        highlighted.write_line(selected)

hi = Team_Pick()
hi.run()