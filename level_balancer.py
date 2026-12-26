from tests.balancer import balance
from simwars.model.crea_asbly import crereturn
from simwars.model.real_creatures import cre_dict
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
        try:
            values.append(value[creature.key])
        except KeyError as e:
            print(creature.name)
            print(values)
            raise e
    final_value = round(sum(values)/len(values), 2)
    if print_text:
        print(f"Lvl {creature.level} {creature.name}: {final_value}")
    return final_value

def test_levels(cre_name, levels:range=range(1, 6), number=3, incremental_print=True, end_print=True):
    level_values = dict.fromkeys(levels, 0)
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

    if end_print:
        print("----Results----")
        print(f"Type of levels: {creature.level_up_type}")
        print(f"--Value of {creature.base_name} Levels--")
        dict_printer(level_values)
        print("--Value gained at each level--")
        dict_printer(level_gain)
        print("--Percent of value gained at each level--")
        dict_printer(perc_level_gain, "%")
    return level_values, level_gain, perc_level_gain



def test_level_type(level_testing_population:list, level_testing_range:range=range(1, 6), number_iterations=2, number_tested=10, incremental_print=False, end_print_unit=False, total_prints=True, only_low_level=1500):
    '''first return a list of how much value each level was worth total, then a dictionary for each creature of each level tested'''
    level_gains = {x: [] for x in level_testing_range}
    perc_level_gains = {x: [] for x in level_testing_range}
    {x: [] for x in level_testing_range}
    creature_level_values = {}
    for _x in range(number_tested):
        level_pop = level_testing_population.copy()
        try:
            subject = random.choice(level_pop)
            while cre_dict[subject]["value"] > only_low_level:
                level_pop.remove(subject)
                if not level_pop:
                    print("There arn't enough units to test.")
                    subject = False
                    break
                subject = random.choice(level_pop)
            if not subject:
                break
            creature_level_values[subject] = dict.fromkeys(level_testing_range, 0)
            values, gains, perc_gains = test_levels(subject, levels=level_testing_range, number=number_iterations, incremental_print=incremental_print, end_print=end_print_unit)
        except KeyboardInterrupt:
            del creature_level_values[subject]
            break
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

#higher level units genraly have much less perc gain. avg perc gain and actual gain?

TOUGH_LEVEL_GAINS = {
    2:  {"percent": 0.380625, "flat": 2898.053},
    3:  {"percent": 0.323036, "flat": 999.000},
    4:  {"percent": 0.553325, "flat": 967.303},
    5:  {"percent": 2.407925, "flat": 5806.175},
    6:  {"percent": 1.195000, "flat": 2179.375},
    7:  {"percent": 0.506675, "flat": 1063.750},
    8:  {"percent": 1.292500, "flat": 2491.950},
    9:  {"percent": 0.905425, "flat": 1364.250},
    10: {"percent": 1.575425, "flat": 2627.875},
    11: {"percent": 0.856520, "flat": 1452.530},
    12: {"percent": 1.437980, "flat": 3643.370},
    13: {"percent": 0.892500, "flat": 1060.630},
    14: {"percent": 1.101320, "flat": 2864.848},
    15: {"percent": 0.882840, "flat": 1825.082},
    16: {"percent": 1.080000, "flat": 2500.772},
    17: {"percent": 0.573180, "flat": 1176.080},
    18: {"percent": 0.703000, "flat": 2824.220},
    19: {"percent": 0.621200, "flat": 1085.820},
    20: {"percent": 0.843840, "flat": 1638.550},
}
DAMAGING_LEVEL_GAINS = {
    2:  {"percent": 0.1200, "flat": 118.0},
    3:  {"percent": 0.2150, "flat": 194.5},
    4:  {"percent": 0.1450, "flat": 91.0},
    5:  {"percent": 0.4150, "flat": 333.5},
    6:  {"percent": 0.1750, "flat": 216.0},
    7:  {"percent": 0.2650, "flat": 325.5},
    8:  {"percent": 0.2050, "flat": 162.0},
    9:  {"percent": 0.4950, "flat": 609.5},
    10: {"percent": 0.6650, "flat": 519.5},
    11: {"percent": 0.3900, "flat": 432.0},
    12: {"percent": 0.3100, "flat": 491.5},
    13: {"percent": 0.5400, "flat": 591.5},
    14: {"percent": 0.5300, "flat": 351.5},
    15: {"percent": 1.4550, "flat": 1346.5},
    16: {"percent": 0.3650, "flat": 467.5},
    17: {"percent": 0.7000, "flat": 500.5},
    18: {"percent": 0.4050, "flat": 379.0},
    19: {"percent": 0.8500, "flat": 588.0},
    20: {"percent": 0.9500, "flat": 898.0},
}

CROWD_CONTROL_LEVEL_GAINS = {
    2:  {"percent": 0.123544, "flat": 777.429},
    3:  {"percent": 0.219591, "flat": 1151.286},
    4:  {"percent": 0.048970, "flat": 692.000},
    5:  {"percent": 0.090767, "flat": 878.857},
    6:  {"percent": 0.404819, "flat": 1546.286},
    7:  {"percent": 0.061759, "flat": 1065.429},
    8:  {"percent": 0.103488, "flat": 529.143},
    9:  {"percent": 0.254084, "flat": 2224.000},
    10: {"percent": 0.069842, "flat": 321.714},
    11: {"percent": 0.223731, "flat": 1986.000},
    12: {"percent": 0.258097, "flat": 3384.857},
    13: {"percent": 0.114485, "flat": 1128.571},
    14: {"percent": 0.044626, "flat": 1303.714},
    15: {"percent": 0.213537, "flat": 4242.571},
    16: {"percent": 0.160355, "flat": 2751.286},
    17: {"percent": 0.025647, "flat": 604.000},
    18: {"percent": 0.122361, "flat": 3791.143},
    19: {"percent": 0.042445, "flat": 1240.571},
    20: {"percent": 0.051831, "flat": 1808.286},
}
tough = ['Bandobras', 'BlackGuard', 'BlackNumenoreanChampion', 'BlackNumenoreanDreadKnight', 'Boromir', 'Imrahil', 'SwanKnight', 'GondorianCaptain', 'GondorianSpear', 'GondorianSword', 'GondorianShield', 'NumenoreanChampion', 'NumenoreanShield', 'NumenoreanSword', 'GreatEagle', 'Durin', 'Dain', 'KhazadHearthguard', 'MountainDwarfChampion', 'MountainDwarfCaptain', 'IronHillsPikeman', 'MountainDwarfChariot', 'MountainDwarfIronbreaker', 'MountainDwarfDreadnought', 'MountainDwarfAxe', 'MountainDwarfWarHorner', 'MountainDwarfShield', 'HouseOfTheHammer', 'Glorfindel', 'Elrond', 'HighElfSentinel', 'Huorn', 'Shelob', 'GoblinCaveBurrower', 'GoblinSword', 'MordorOrcCaptain', 'MordorOrcChampion', 'MordorOrcSpear', 'MordorOrcSword', 'UrukHaiShield', 'UrukHaiCaptain', 'UrukHaiChampion', 'UrukHaiVanguard', 'UrukHaiSpear', 'UrukHaiSword', 'RhunShield', 'HaradrimMumakil', 'EasterlingKataphrakt', 'HaradrimSpear', 'HaradrimSword', 'Mumakil_baby', 'Gandalf', 'MorgulKnight', 'Helm', 'RoyalGuard']
damaging = ['TookSword', 'Ar-Pharazon', 'BlackNumenoreanAxe', 'BlackNumenoreanCaptain', 'BlackNumenoreanSword', 'Tuor', 'Turin', 'Aragorn', 'Elendil', 'DunedainChampion', 'DunedainSword', 'Isildur', 'GondorianCitadelGuard', 'NumenoreanCaptain', 'NumenoreanCavalry', 'NumenoreanSpear','WolfoftheNorth', 'WactcherOfTheWaters', 'Beorn', 'Thorin', 'BelegostDwarfCaptain', 'BelegostDwarfChampion', 'BelegostDwarfDemolisher', 'BelegostDwarfBroadsword', 'Rog', 'HouseOfTheFountain', 'Ecthelion', 'HouseOfTheWing', 'Fingolfin', 'NoldorBlademaster', 'Gil-galad', 'Elrohir', 'HighElfCaptain', 'HighElfChampion', 'HighElfCavalry', 'HighElfSpear', 'HighElfBladeDancer', 'HighElfSwords', 'Thranduil', 'WoodElfSwords', 'GiantSpider', 'Werewolf', 'Azog', 'GoblinCaptain', 'Gothmog', 'MordorOrcWarg', 'MorannonOrc', 'MordorOrcDrummer', 'UrukHaiWarg', 'UrukHaiBerserker', 'RhunAxe', 'RhunCrossbow', 'CorsairReaver', 'HaradrimSerpentGuard', 'HaradrimStandardBearer', 'HaradrimChampion', 'Eorl', 'RohirrimCaptain', 'OathboundRider', 'Rohirrim', 'WestfoldMilitia']
crowd_control = ['Meteor', 'TrollKing', 'OlogHai', 'MountainTroll', 'CaveTroll', 'HillTroll', 'TrollSoulCrusher', 'Fangorn', 'Ent', 'Balrog', 'DragonOfTheNorth', 'ColdDrake', 'FellBeast', 'GoblinFanatic', 'Grond', 'MouthOfSauron', 'Witch-King', 'NazgulMounted', 'Nazgul', 'MorgulStalker', 'MorgulKingSlayer', 'RohirrimChampion']
def calculate_level_value(base_value, level):
    """Calculate a unit's value at a given level from its Level 1 value."""
    if level < 1 or level > 20:
        raise ValueError("Level must be between 1 and 20.")

    value = base_value

    for current_level in range(2, level + 1):
        #needs flexibility
        gains = TOUGH_LEVEL_GAINS[current_level]

        total_gain = (
            0.95 * value * gains["percent"]
            + 0.05 * gains["flat"]
        )

        value = round(value + total_gain)

    return value

_use, creature_level_values = test_level_type(tough, range(1, 6), number_tested=10, end_print_unit=True, number_iterations=1, incremental_print=True)
# all_perc_off = []
# for creature, values in creature_level_values.items():
#     perc_off_total = []
#     print("\n\n")
#     print(creature)
#     for level, value in values.items():
#         estimated = calculate_level_value(cre_dict[creature]["value"], level)
#         perc_off = ((estimated-value)/value)
#         perc_off_total.append(perc_off)
#         print(f"Level {level}: est: {estimated} cal: {value} perc off: {perc_off*100}")
#     avg_perc_off = sum(perc_off_total)/len(perc_off_total)
#     all_perc_off.append(avg_perc_off)
#     print(f"\nAverage Percent Off: {avg_perc_off*100}")
# print(f"\n\n\n---Total Average Percent Off---")
# print(sum(all_perc_off)*100/len(all_perc_off))
