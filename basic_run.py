from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd
from simwars.ui.formation_ui import DeploymentScreen
import json


# value = int(input("How much money do you want to be able to spend? "))
# t1, t2 = battlesetup(set(), value, set(), value, xp=0, sleep=False, immediate_show=True, extended_stats=True, army_bonuses=True)
# prak = {k: v["aainherits"] for k, v in cre_dict.items()}
# for x in prak:
#     print(f"{x}: inherits from {prak[x]}")

# import json
# from pathlib import Path

# with open(DATA_DIR / "creatures.json", encoding="utf-8") as f:c
#     raw_creatures = json.load(f)

# sorted_creatures = js.sort_creatures(raw_creatures)


# with open(DATA_DIR / "creatures.json", "w", encoding="utf-8") as f:
#     json.dump(sorted_creatures, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    from textual.app import App

    class SimApp(App):
        def on_mount(self):
            army = teamadd(set(), {"Aragorn": 1, "UrukHaiWarg": 20})
            self.push_screen(DeploymentScreen(army, [x for x in army if "hero" in x.tags], None))
            


    SimApp().run()