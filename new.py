from simwars.model.crea_asbly import crereturn
from simwars.model.real_creatures import final_creatures_list

def level_unit(unit, target_level, num_unit=1):
    """
    Proper leveling using xp_to_next()
    """
    while getattr(unit, "level", 1) < target_level:
        unit.gain_xp(int(unit.xp_to_next()), num_unit, auto_choose=True, print_text=False)

type_dict = {"m_tough": [], "m_crowd_control": [],
"m_damaging": [],
"r_assassin": [],
"r_crowd_control": [],
"r_damaging": []}

melee_tough = []
melee_crowd_control = []
melee_damaging = []
ranged_assassin = []
ranged_crowd_control = []
ranged_damaging = []

for creature in final_creatures_list:
    cre = crereturn(creature, pc=0)
    level_unit(cre, 18)
    level_type = max(set(cre.level_up_type), key=cre.level_up_type.count)
    lvl_type = ("r" if cre.ranged else "m") + "_"+level_type
    type_dict[lvl_type].append(cre.key)

for type in type_dict:
    print(type+": "+str(len(type_dict[type])))
print(type_dict["m_tough"])