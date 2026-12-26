from simwars.model.crea_asbly import teamadd, crereturn
import random
from simwars.model.crea_asbly import battlesetup
from simwars.model.real_creatures import final_creatures_list, cre_dict, stat_maxes
from simwars.ui.team_ui import team_ui
import sys

# print(final_creatures_list)
random.seed(0)
battlesetup(teamadd(set(), {"MagnifiedOne": 300}), 0, teamadd(set(), {"HighElfSwords": 1000}), 0, narration=True, pause=False, extended_stats=True, sleep=0, plot=False, immediate_show=True, titles=True, audio_level=2)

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



# for creature in ["Gandalf", "Aragorn", "Balrog", "Saruman", "Fangorn", "Grond", "Witch-King", "Elrond", "Elendil", "Ghan-buri-Ghan", "Boromir",
#                  "Legolas", "Durin", "HaradrimMumakil", "CaveTroll", "TrollKing", "Ar-Pharazon", "HaradrimStandardBearer", "Helm", "MountainDwarfWarHorner", "Eorl",
#                  "NazgulMounted", "Nazgul", "Shelob", "GreatEagle", "GoblinFanatic", "MordorOrcDrummer", "Druadan", "Eorlingas", "Ents", "Dunedain", "WactcherOfTheWaters", "Thranduil",
#                  "KhazadHearthguard", "RohirrimCaptain", 'Volcano', "Meteor", "DragonOfTheNorth", "SwanKnight", "Imrahil", "UrukHaiChampion", "UrukHaiBerserker", "MouthOfSauron",
#                  "Gil-galad", "Bard", "ColdDrake", "Azog", "Dain", "Thorin", "TomBombadil"]:
#     file = pathlib.Path(SOUND_DIR / f"on_buy/{creature}.wav")
#     if not file.exists():
#         file = pathlib.Path(SOUND_DIR / f"on_buy/#{creature}.wav")
#     if not file.exists():
#         print(f"Missing sound file for {creature}")

# for creature in HEROES_SHORT:
#     file = pathlib.Path(SOUND_DIR / f"on_buy/{creature}.wav")
#     if not file.exists():
#         file = pathlib.Path(SOUND_DIR / f"on_buy/#{creature}.wav")
#     if not file.exists():
#         print(f"No sound file for {creature}")
