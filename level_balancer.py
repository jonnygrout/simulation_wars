from tests.balancer import balance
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
        value = balance([], save=False, specific_unit=use_creature, no_print=True)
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



tough = ['Bandobras', 'BlackGuard', 'BlackNumenoreanChampion', 'BlackNumenoreanDreadKnight', 'Hurin', 'Boromir', 'Imrahil', 'SwanKnight', 'GondorianCaptain', 'GondorianSpear', 'GondorianSword', 'GondorianShield', 'NumenoreanChampion', 'NumenoreanShield', 'NumenoreanSword', 'GreatEagle', 'Durin', 'Dain', 'KhazadHearthguard', 'MountainDwarfChampion', 'MountainDwarfCaptain', 'IronHillsPikeman', 'MountainDwarfChariot', 'MountainDwarfIronbreaker', 'MountainDwarfDreadnought', 'MountainDwarfAxe', 'MountainDwarfWarHorner', 'MountainDwarfShield', 'HouseOfTheHammer', 'Glorfindel', 'Elrond', 'HighElfSentinel', 'Huorn', 'Shelob', 'GoblinCaveBurrower', 'GoblinSword', 'MordorOrcCaptain', 'MordorOrcChampion', 'MordorOrcSpear', 'MordorOrcSword', 'UrukHaiShield', 'UrukHaiCaptain', 'UrukHaiChampion', 'UrukHaiVanguard', 'UrukHaiSpear', 'UrukHaiSword', 'RhunShield', 'HaradrimMumakil', 'EasterlingKataphrakt', 'HaradrimSpear', 'HaradrimSword', 'Mumakil_baby', 'Gandalf', 'MorgulKnight', 'Helm', 'RoyalGuard']
def test_level_type(level_testing_population:list, level_testing_range:range=range(1, 6), number_iterations=2, number_tested=10, incremental_print=False, end_print_unit=False, total_prints=True):
    '''first return a list of how much value each level was worth total, then a dictionary for each creature of each level tested'''
    level_testing_range = range(1, 21)
    level_gains = {x: [] for x in level_testing_range}
    perc_level_gains = {x: [] for x in level_testing_range}
    level_values = {x: [] for x in level_testing_range}
    creature_level_values = {}
    for x in range(number_tested):
        subject = random.choice(level_testing_population)
        creature_level_values[subject] = {x: 0 for x in level_testing_range}
        values, gains, perc_gains = test_levels(random.choice(level_testing_population), levels=level_testing_range, number=number_iterations, incremental_print=incremental_print, end_print=end_print_unit)
        for level in values:
            creature_level_values[subject][level] = values[level]
            level_gains[level].append(values[level])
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
    print(avg_level_gains)
    print("Standard Deviation-----")
    print(sd_level_gains)
    print("---Percent gains---")
    print("Average-----")
    print(avg_perc_gains)
    print("Standard Deviation-----")
    print(sd_perc_gains)

    return values, creature_level_values

avg_perc_gains_8 = {1:118, 2:37, 3:26, 4:50}
#higher level units genraly have much less perc gain. avg perc gain and actual gain?

LEVEL_GAINS = {
    2:  {"percent": 0.3700, "flat": 3525.571},
    3:  {"percent": 0.310714, "flat": 1076.0},
    4:  {"percent": 0.5450, "flat": 949.571},
    5:  {"percent": 3.07, "flat": 7482},
    6:  {"percent": 1.15, "flat": 2161},
    7:  {"percent": 0.58, "flat": 1216},
    8:  {"percent": 1.27, "flat": 2485},
    9:  {"percent": 0.97, "flat": 1552},
    10: {"percent": 1.51, "flat": 2645},
    11: {"percent": 0.8642, "flat": 1134.75},
    12: {"percent": 1.3533, "flat": 4753.75},
    13: {"percent": 0.6775, "flat": 1187.25},
    14: {"percent": 0.9900, "flat": 3870.08},
    15: {"percent": 0.6692, "flat": 2239.67},
    16: {"percent": 0.8500, "flat": 2873.42},
    17: {"percent": 0.5075, "flat": 1327.00},
    18: {"percent": 0.5950, "flat": 3621.50},
    19: {"percent": 0.5542, "flat": 1062.50},
    20: {"percent": 0.7642, "flat": 2062.25},
}

def calculate_level_value(base_value, level):
    """Calculate a unit's value at a given level from its Level 1 value."""
    if level < 1 or level > 20:
        raise ValueError("Level must be between 1 and 20.")

    value = base_value

    for current_level in range(2, level + 1):
        gains = LEVEL_GAINS[current_level]

        total_gain = (
            (2 / 3) * value * gains["percent"]
            + (1 / 3) * gains["flat"]
        )

        value = round(value + total_gain)

    return value

