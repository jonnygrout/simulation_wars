from simwars.model.real_creatures import cre_dict, tier2, final_creatures_list, HEROES_SHORT
from simwars.paths import DATA_DIR
import json
from simwars.campaign.gamestages import gamestages
import unicodedata

with open(DATA_DIR / "naming/sirnames.json") as cre_file:
    sirnames = json.load(cre_file)
with open(DATA_DIR / "naming/name_titles.json") as cre_file:
    titles = json.load(cre_file)
with open(DATA_DIR / "naming/names.json") as cre_file:
    names = json.load(cre_file)
with open(DATA_DIR / "naming/tags.json") as cre_file:
    tags = json.load(cre_file)
all_used = {
    unit
    for game in gamestages.values()
    for stage in game["stages"]
    for unit in stage
}
region_order = [
    (1, "Goblin town"),
    (2, "Harad"),
    (3, "Mirkwood"),
    (4, "Isengard"),
    (5, "Rohan"),
    (6, "Gondor"),
    (7, "Khazad-dum"),
    (8, "Numenor"),
    (9, "Gondolin"),
    (10, "Mordor"),
]
def remove_accents(text):
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))
not_used = [x for x in cre_dict if cre_dict[x]["final"] is True and cre_dict[x]["aainherits"] not in [False, "Base"] and x not in all_used]
# for numb, region in region_order:
#     game = gamestages[region]
#     for stage_number, stage in enumerate(game["stages"]):
#         print(f"{region} stage {stage_number+1}: {test_dict_team(stage)}")
all_tag_listed = {unit for tag, u_list in tags.items() for unit in u_list}
no_titles = [remove_accents(cre_dict[x]["name"]) for x in cre_dict if remove_accents(cre_dict[x]["name"]) not in titles and cre_dict[x]["final"]]
no_sirnames = [remove_accents(cre_dict[x]["name"]) for x in cre_dict if remove_accents(cre_dict[x]["name"]) not in sirnames and cre_dict[x]["final"]]
no_names = [x for x in tier2 if x not in names]
no_tag = [x for x in final_creatures_list if x not in all_tag_listed and x not in HEROES_SHORT]
def remove_extra(lst):
    return [x for x in lst if not (any(True for word in ["base", "monster", "meteor"] if word in x.lower()))]
no_titles = remove_extra(no_titles)
no_sirnames = remove_extra(no_sirnames)
no_names = remove_extra(no_names)
no_tag = remove_extra(no_tag)
print("Missing Titles: ", end="")
print(", ".join(no_titles))
print("\n\nMissing Sirnames: ", end="")
print(", ".join(no_sirnames))
print("\n\nMissing Names: ", end="")
print(", ".join(no_names))
print("\n\nNot in tag list: ", end="")
print(", ".join(no_tag))