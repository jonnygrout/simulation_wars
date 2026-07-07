from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd, battlesetup
import json
from tests.chat_test import balence
import random
import math
from simwars.campaign.locations import kazad_dum

team1 = teamadd(set(), {"MountainDwarfAxe": 300, "MountainDwarfCrossbow": 100})
team2 = teamadd(set(), {"MountainDwarfAxe": 300, "MountainDwarfCrossbow": 100})

team2, chokepoint = kazad_dum(team2, False)

battlesetup(team1, 0, team2, 0, narration=True, chokepoint=chokepoint)