from simwars.model.monster import apply_titles
from simwars.model.crea_asbly import crereturn
from simwars.model.real_creatures import final_creatures_list, cre_dict
from tests.balancer import balance
from simwars.paths import DATA_DIR
import random
import json

with open(DATA_DIR / "titles.json") as cre_file:
    titles = json.load(cre_file)

test = [
        "MountainDwarfChariot","MordorOrcSword","HighElfSwords","MountainDwarfAxe","HillTroll","UrukHaiSpear","NumenoreanSword","EasterlingKataphrakt"
    ]

title_values = {}
changes = []
for title in ["the Dragon Reborn", "the Legend"]:
    print(f"Testing {title}")
    rangee = 1 if title != "the Legend" else 4
    for creature in test:
        for x in range(rangee):
            cre = crereturn(creature, pc=0)
            apply_titles(cre, titles, 0, specific_add=[title])
            value_dict = balance([], save=False, specific_unit=cre, no_print=True)
            if cre.xp_multiplier > 1.1:
                add_value = (cre.xp_multiplier-1)*(1.3*cre.raw_value * 0.35)
                value_dict[creature] += add_value
            change_per = (value_dict[creature] - cre.raw_value)/ (cre.raw_value / 100)
            changes.append(change_per)
    print(f"All Changes (per 100 units of value): {changes}")
    title_value = round(sum(changes)/len(changes), 1)
    title_values[title] = title_value
    print(f"----------Value of {title}---------")
    print(title_value)
print(title_values)