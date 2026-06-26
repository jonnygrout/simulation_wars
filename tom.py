from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd, battlesetup
from simwars.ui.formation_ui import DeploymentScreen
import json
from tests.chat_test import balence
import random
import math

tops = {k: [] for k in tier2}
for inherit in tier2:
    units = [x for x in cre_dict if cre_dict[x]["aainherits"] == inherit]
    tops[inherit].append(sorted(units, key=lambda unit: cre_dict[unit]["value"], reverse=True)[0])
    if len(units)>1:
        tops[inherit].append(sorted(units, key=lambda unit: cre_dict[unit]["value"], reverse=True)[1])

print(tops)