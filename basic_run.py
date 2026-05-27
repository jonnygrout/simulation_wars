import simwars.model.crea_asbly as crea_asbly
from simwars.paths import DATA_DIR
import json
import simwars.model.real_creatures as rs
import unicodedata

def remove_accents(text):
    if isinstance(text, str): 
        normalized = unicodedata.normalize("NFKD", text)
        return "".join(c for c in normalized if not unicodedata.combining(c))
# t1 = crea_asbly.teamadd(set(), {"UrukHaiSpear": 100, "UrukHaiCrossbow": 20})
# t2 = crea_asbly.teamadd(set(), {"MordorOrcSword": 100, "MordorOrcBow": 20})
# crea_asbly.battlesetup(t1, 0, t2, 0, sleep=True, plot=True, immediate_show=True)

with open(DATA_DIR / "names.json", "r") as f:
    names = json.load(f)
with open(DATA_DIR / "sirnames.json", "r") as f:
    sirnames = json.load(f)
with open(DATA_DIR / "titles.json", "r") as f:
    titles = json.load(f)

missing_names = [rs.cre_dict[x]["name"] for x in rs.cre_dict if remove_accents(rs.cre_dict[x]["aainherits"]) not in names and rs.cre_dict[x]["final"] is True]
missing_sirnames = [rs.cre_dict[x]["name"] for x in rs.cre_dict if remove_accents(rs.cre_dict[x]["name"]) not in sirnames and rs.cre_dict[x]["final"] is True]
missing_titles = [rs.cre_dict[x]["name"] for x in rs.cre_dict if remove_accents(rs.cre_dict[x]["name"]) not in titles and rs.cre_dict[x]["final"] is True]
print(f"Missing Names: {missing_names}")
print(f"Missing Sirnames: {missing_sirnames}")
print(f"Missing Titles: {missing_titles}")