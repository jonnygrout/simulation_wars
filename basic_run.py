from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd, battlesetup
import json
from chat_test import balence
import random
import math
from simwars.combat.battlesim import TeamState, CombatStatus, attack, start_turn

# team1 = teamadd(set(), {"MountainDwarfAxe": 100, "MountainDwarfCrossbow": 50})
# team2 = teamadd(set(), {"MountainDwarfAxe": 100, "MountainDwarfCrossbow": 50})


# battlesetup(team1, 0, team2, 0, narration=True)

finals = {cre_dict[x]["name"]: cre_dict[x]["value"] for x in cre_dict if cre_dict[x]["final"]}
print(finals)