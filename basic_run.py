from simwars.model.crea_asbly import teamadd
import random
import simwars.abilities.unit_abilities as u_abilities
import types

# print(final_creatures_list)
random.seed(9)
team1 = teamadd(set(), {'VolcanoDwarfDemolisher': 100}, pc=2)
team2 = teamadd(set(), {'IronHillsPikeman': 100}, pc=2)

# print(tier2)

functions = [
    name
    for name, obj in u_abilities.__dict__.items()
    if isinstance(obj, types.FunctionType)
]
print([
    name
    for name, obj in u_abilities.__dict__.items()
    if isinstance(obj, types.FunctionType)
])
# team1, _trash = team_ui(50000000, current_team=team1, new_try=False, audio_level=1)

# battlesetup(team1, 0, team2, 0, narration=True, extended_stats=True, sleep=1, plot=True, immediate_show=True, titles=True)
# input("again?")
# battlesetup(teamadd(set(), {'VolcanoDwarfDemolisher': 100}, pc=2), 0, teamadd(set(), {'IronHillsPikeman': 100}, pc=2), 0, narration=True, extended_stats=True, sleep=1, plot=True, immediate_show=True, titles=True)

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

# team = PlayerTeam("campaign", set_army=False, give_ring=False)
# team.gold = 10000
# for x in range(4):
#     shrine(team)
#     gamble(team)
#     rescue(team)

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
