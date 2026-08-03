from simwars.model.real_creatures import cre_dict, tier2
from simwars.model.crea_asbly import teamadd, battlesetup, crereturn
import random
from simwars.model.monster import ALL_ABILITIES
from simwars.abilities.abilities import ON_ROUND_START, ON_TURN_START
import json
from simwars.paths import DATA_DIR, SOUND_DIR
from simwars.ui.team_ui import team_ui
import os
import pathlib
from simwars.ui.campaign_screen import CampaignSetupScreen, CampaignConfig

end = CampaignSetupScreen().run()
print(end)

team1 = teamadd(set(), {'UrukHaiSpear': 20, 'UrukHaiCrossbow': 10})
team2 = teamadd(set(), {'UrukHaiSpear': 20, 'UrukHaiCrossbow': 10})
random.seed(0)
# team1, _trash = team_ui(50000000, current_team=team1, new_try=False, audio_level=2)
battlesetup(team1, 0, team2, 0, pause=True, narration=False, extended_stats=True, sleep=0.5, plot=True, immediate_show=True, titles=True)

finals = {cre_dict[x]["name"]: cre_dict[x]["value"] for x in cre_dict if cre_dict[x]["final"] and "Oliphaunt" not in x}
final_keys = {x for x in cre_dict if cre_dict[x]["final"] and "Oliphaunt" not in x}
# with open(DATA_DIR / "gamestages.json") as cre_file:
#     gamestages = json.load(cre_file)

# for x in finals:
#     print(x, finals[x])

# for x in tier2:
#     print(f"--{x}--")
#     for y in [z for z in cre_dict if cre_dict[z]["aainherits"] == x]:
#         print(y)

# unique = [x for x in cre_dict if cre_dict[x]["final"] and any(True for ability in ALL_ABILITIES if x in ability)]
# print(unique)

# print(tier2)

# all_units = {
#     unit
#     for region in gamestages.values()
#     for stage in region["stages"]
#     for unit in stage
# }

# not_used = [x for x in final_keys if x not in all_units]


# for tier in tier2:
#     print(f"------{tier}------")
#     tier_cretures = [x for x in cre_dict if cre_dict[x]["aainherits"] == tier]
#     for creture in tier_cretures:
#         act = crereturn(creture)
#         print(f"{act.name}: {act.tags}")

# listt = ["Gandalf", "Aragorn", "Balrog", "Saruman", "Fangorn", "Grond", "Witch-King", "Elrond", "Elendil", "Ghan-buri-Ghan", "Boromir",
#                  "Legolas", "Durin", "HaradrimMumakil", "CaveTroll", "TrollKing", "Ar-Pharazon", "HaradrimStandardBearer", "Helm", "MountainDwarfWarHorner", "Eorl",
#                  "NazgulMounted", "Nazgul", "Shelob", "GoblinFanatic", "MordorOrcDrummer", "Druadan", "Eorlingas", "Ents", "Dunedain"]
# for name in listt:
#     file = pathlib.Path(SOUND_DIR / f"on_buy/#{name}.wav")
#     if file.exists():
#         os.rename(SOUND_DIR / f"on_buy/#{name}.wav", SOUND_DIR / f"on_buy/{name}.wav")