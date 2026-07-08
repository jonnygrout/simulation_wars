from simwars.model.real_creatures import cre_dict

# team1 = teamadd(set(), {"MountainDwarfAxe": 100, "MountainDwarfCrossbow": 50})
# team2 = teamadd(set(), {"MountainDwarfAxe": 100, "MountainDwarfCrossbow": 50})


# battlesetup(team1, 100, team2, 0, narration=True)

finals = {cre_dict[x]["name"]: cre_dict[x]["value"] for x in cre_dict if cre_dict[x]["final"]}
for x in finals:
    print(x)
