# /// script
# requires-python = ">=3.9"
# dependencies = ["textual"]
# ///

from textual import on
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Tree, Log, Input, DataTable, Digits, Label
from jsonclasses import cre_dict, Monster, inherit

def team_ui(tot_value: int, teir2: list):
    def teamadd(team:set, cre_num:dict):
        '''cre_num is dict of {name:number} like {"MordorOrcSword":100}'''
        for x in cre_num:
            for y in range(cre_num[x]):
                team.add(Monster(inherit(x, cre_dict)))
        return team

    def crereturn(cre:str):
        if cre in cre_dict:
            return Monster(inherit(cre, cre_dict))
        else:
            return Monster(inherit("HighElf", cre_dict))
        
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

    def add_cretures(cre, num, tot, cur, team):
        team[cre] = 0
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

    class Team_Pick(App):
        CSS_PATH = "team.tcss"
        BINDINGS = [("r", "attack", "Ready to Attack")]
        selected = "None"
        selected_node = None
        team = {}
        oteam = team
        tot_val = 0
        cur_val = 0
        tot = Digits(value=str(tot_val), name="Total Value", id="tot")
        cur = Digits(value=str(cur_val), name="Current Value", id="cur")
        rem = Digits(value=str(tot_val-cur_val), name="Remaining Value", id="rem")

        def __init__(self, tot_value, driver_class = None, css_path = None, watch_css = False, ansi_color = False):
            self.tot_val = tot_value
            self.tot = Digits(value=str(tot_value), name="Total Value", id="tot")
            self.rem = Digits(value=str(tot_value-self.cur_val), name="Remaining Value", id="rem")
            super().__init__(driver_class, css_path, watch_css, ansi_color)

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
                    te.add_column("Troop")
                    te.add_column("Number")
                    yield te

        def action_attack(self):
            self.exit(self.team)

        @on(Input.Submitted)
        # fix entering in 0
        def sub(self, message: Input.Submitted):
            if cre_dict[self.selected]["aainherits"] not in teir2:
                return None
            # if self.cur_val + cre_dict[self.selected]["value"] >= self.tot_val:
            #     return None
            inp = self.query_one(Input)
            try:
                submited = int(message.value)
            except ValueError:
                submited = 0
            inp.clear()
            teamtable = self.query_one(DataTable)
            if self.selected in self.team:
                self.cur_val = remove_cretures(self.selected, self.team, self.cur_val)
                self.cur_val = add_cretures(self.selected, submited, self.tot_val, self.cur_val, self.team)
            else:
                self.team[self.selected] = 0
                self.cur_val = add_cretures(self.selected, submited, self.tot_val, self.cur_val, self.team)
            if self.team[self.selected] < 0:
                del self.team[self.selected]
                return None
            if self.team[self.selected] != submited:
                self.notify(f"The creatures were to expensive, and we only managed to buy {self.team[self.selected]} of them, buy less expensive troops, remove other creatures, or be satisfied with your team.", title="Not Enough Money", timeout=12, severity="warning")
            teamtable.clear(columns=False)
            if self.team[self.selected] == 0:
                del self.team[self.selected]
            for x in self.team:
                teamtable.add_row(x, self.team[x])
            self.cur.update(str(self.cur_val))
            self.rem.update(str(self.tot_val-self.cur_val))
            self.query_one(Tree).move_cursor(self.selected_node)

        @on(Tree.NodeHighlighted, "#Troops")
        def high(self, message: Tree.NodeHighlighted):
            self.selected_node = message.node
            self.selected = message.node.label.plain
            highlighted = self.query_one(Log)
            highlighted.refresh_lines(0, 7)
            disp = stats(self.selected)
            if disp == "No Stats":
                highlighted.clear()
            highlighted.write_line(disp)
            inp = self.query_one(Input)
            inp.clear()
            if self.selected in self.team:
                inp.insert(str(self.team[self.selected]), 0)


    hi = Team_Pick(tot_value=tot_value)
    return teamadd(set(), hi.run())