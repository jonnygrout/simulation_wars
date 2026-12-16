from simwars.model.crea_asbly import teamadd, crereturn
import random
from simwars.model.crea_asbly import battlesetup
from simwars.model.real_creatures import final_creatures_list, cre_dict, stat_maxes

def offensive(unit):
    score = 1
    for stat in ["power", "accuracy", "attacks"]:
        score *= unit.__getattribute__(stat)/stat_maxes[stat]
    return round(score*100)
def defensive(unit):
    score = 1
    for stat in ["health", "armor"]:
        score *= unit.__getattribute__(stat)/stat_maxes[stat]
    return round(score*100)
# print(final_creatures_list)
random.seed(9)
team1 = teamadd(set(), {'MordorOrcSpear': 200, "MordorOrcSword": 5, "MountainDwarfAxe":10, "MountainDwarfShield":15}, pc=2)
team2 = teamadd(set(), {'IronHillsPikeman': 100, "WactcherOfTheWaters": 1, "MountainDwarfWarHorner":5, "Dain":1}, pc=2)
# print(tier2)
offensive_dict = {}
defensive_dict = {}
for cre in final_creatures_list:
    cre_a = crereturn(cre)
    offensive_dict[cre] = offensive(cre_a)
    defensive_dict[cre] = defensive(cre_a)

print("Average offensive score: "+str(round(sum(offensive_dict.values())/len(offensive_dict))))
print("Average defensive score: "+str(round(sum(defensive_dict.values())/len(defensive_dict))))
# battlesetup(team1, 0, team2, 0, narration=True, pause=True, extended_stats=True, sleep=1, plot=True, immediate_show=True, titles=True, audio_level=2)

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
