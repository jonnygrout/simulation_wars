from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd, battlesetup, test_dict_team
from simwars.ui.formation_ui import DeploymentScreen
import json
from tests.chat_test import balence
import random
import math
from simwars.campaign.gamestages import gamestages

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
    (4, "IsenGuard"),
    (5, "Rohan"),
    (6, "Gondor"),
    (7, "Khazad-dum"),
    (8, "Numenor"),
    (9, "Gondolin"),
    (10, "Mordor"),
]
not_used = [x for x in cre_dict if cre_dict[x]["final"] is True and cre_dict[x]["aainherits"] not in [False, "Base"] and x not in all_used]
for numb, region in region_order:
    game = gamestages[region]
    for stage_number, stage in enumerate(game["stages"]):
        print(f"{region} stage {stage_number+1}: {test_dict_team(stage)}")