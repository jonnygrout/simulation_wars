from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd, battlesetup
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
not_used = [x for x in cre_dict if cre_dict[x]["final"] is True and cre_dict[x]["aainherits"] not in [False, "Base"] and x not in all_used]
print(not_used)