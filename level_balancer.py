from tests.balancer import balence
from simwars.model.crea_asbly import crereturn
import random
import statistics

def level_unit(unit, target_level, num_unit=1):
    """
    Proper leveling using xp_to_next()
    """
    while getattr(unit, "level", 1) < target_level:
        unit.gain_xp(int(unit.xp_to_next()), num_unit, auto_choose=True, print_text=False)

def dict_printer(dict, add_to_end=""):
    for x in dict:
        print(str(x)+": "+str(dict[x])+add_to_end+" ", end="  ")
    print("")

def test_creature(creature, number=3, print_text=True):
    values = []
    for x in range(number):
        if print_text:
            print(f"{((x)/number)*100}%  ", end="\r")
        use_creature = creature.copy(1, copy_exact=True)[0]
        value = balence([], save=False, specific_unit=use_creature, no_print=True)
        values.append(value[creature.name])
    final_value = round(sum(values)/len(values), 2)
    if print_text:
        print(f"Lvl {creature.level} {creature.name}: {final_value}")
    return final_value

def test_levels(cre_name, levels:range=range(1, 5), number=3, incremental_print=True, end_print=True):
    level_values = {x: 0 for x in levels}
    for level in levels:
        creature = crereturn(cre_name, 0)
        level_unit(creature, level)
        if incremental_print:
            print(f"Testing level {level} {creature.name}."+" "*15)
        lvl_value = test_creature(creature, number, print_text=incremental_print)
        #print(f"Finished testing level {level} {creature.name}."+" "*15, end="\r")
        level_values[level] = round(lvl_value)

    level_gain = {level: round(level_values[level]-level_values.get(level-1, 0)) for level in level_values}
    perc_level_gain = {level: round((value/creature.raw_value)*100) for level, value in level_gain.items()}
    level_type = max(set(creature.level_up_type), key=creature.level_up_type.count)

    if end_print:
        print("----Results----")
        print(f"Type of levels: {level_type}")
        print("--Value of "+creature.name+" Levels--")
        dict_printer(level_values)
        print("--Value gained at each level--")
        dict_printer(level_gain)
        print("--Percent of value gained at each level--")
        dict_printer(perc_level_gain, "%")
    return level_values, level_gain, perc_level_gain


tough = ['Bandobras', 'BlackGuard', 'BlackNumenoreanChampion', 'BlackNumenoreanDreadKnight', 'Hurin', 'Boromir', 'Imrahil', 'SwanKnight', 'GondorianCaptain', 'GondorianSpear', 'GondorianSword', 'GondorianShield', 'NumenoreanChampion', 'NumenoreanShield', 'NumenoreanSword', 'GreatEagle', 'Durin', 'Dain', 'KhazadHearthguard', 'MountainDwarfChampion', 'MountainDwarfCaptain', 'IronHillsPikeman', 'MountainDwarfChariot', 'MountainDwarfIronbreaker', 'MountainDwarfDreadnought', 'MountainDwarfAxe', 'MountainDwarfWarHorner', 'MountainDwarfShield', 'HouseOfTheHammer', 'Glorfindel', 'Elrond', 'HighElfSentinel', 'Huorn', 'Shelob', 'TomBombadil', 'GoblinCaveBurrower', 'GoblinSword', 'MordorOrcCaptain', 'MordorOrcChampion', 'MordorOrcSpear', 'MordorOrcSword', 'UrukHaiShield', 'UrukHaiCaptain', 'UrukHaiChampion', 'UrukHaiVanguard', 'UrukHaiSpear', 'UrukHaiSword', 'RhunShield', 'HaradrimMumakil', 'EasterlingKataphrakt', 'HaradrimSpear', 'HaradrimSword', 'Mumakil_baby', 'Gandalf', 'MorgulKnight', 'Helm', 'RoyalGuard']
level_gains = {1: [], 2: [], 3: [], 4: []}
perc_level_gains = {1: [], 2: [], 3: [], 4: []}
for x in range(5):
    values, gains, perc_gains = test_levels(random.choice(tough), levels=range(1, 5), number=2, incremental_print=False)
    for level in gains:
        level_gains[level].append(gains[level])
    for level in perc_gains:
        perc_level_gains[level].append(perc_gains[level])

avg_level_gains = {level: round(sum(gains)/len(gains)) for level, gains in level_gains.items()}
sd_level_gains = {level: round(statistics.stdev(gains), 1) for level, gains in level_gains.items()}
avg_perc_gains = {level: round(sum(gains)/len(gains)) for level, gains in perc_level_gains.items()}
sd_perc_gains = {level: round(statistics.stdev(gains), 1) for level, gains in perc_level_gains.items()}

print("---TOTAL STATS---")
print("---Level gains---")
print("Average-----")
dict_printer(avg_level_gains)
print("Standard Deviation-----")
dict_printer(sd_level_gains)
print("---Percent gains---")
print("Average-----")
dict_printer(avg_perc_gains)
print("Standard Deviation-----")
print(sd_perc_gains)

avg_perc_gains_8 = {1:118, 2:37, 3:26, 4:50}