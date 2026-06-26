from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd, battlesetup
from simwars.ui.formation_ui import DeploymentScreen
import json
from tests.chat_test import balence
import random
import math

# Core Sub-Formula Framework
def get_sub_values(accuracy, armor, attacks, power, health):
    return {
        "accuracy_v": -0.14 * (accuracy ** 2) + 10.5 * accuracy,
        "armor_v": 5.3 * (armor ** 1.5),
        "attacks_v": 63 * attacks,
        "power_v": -0.29 * (power ** 2) + 15.6 * power,
        "health_v": 6.2 * health
    }

# Archetype Definitions 
TIER_TEMPLATES = {
    "Weak":   {"base_val": 36,    "stats": (2.5, 6, 1, 3.5, 6.5)},
    "Test":   {"base_val": 106,   "stats": (4, 9.5, 1, 6, 11)},
    "Strong": {"base_val": 601,   "stats": (6.5, 13.5, 2, 9, 17)},
    "Elite":  {"base_val": 3248,  "stats": (9, 17.5, 2.5, 13, 30.5)},
    "Great":  {"base_val": 30277, "stats": (11.5, 21, 3, 19, 47.5)}
}

def calculate_creature_value(tier, c_acc, c_arm, c_att, c_pwr, c_hp):
    # 1. Grab baseline data for the tier
    tier_data = TIER_TEMPLATES[tier]
    base_target = tier_data["base_val"]
    
    # 2. Evaluate the sub-formulas for the Tier Template
    t_subs = get_sub_values(*tier_data["stats"])
    t_sum = sum(t_subs.values())
    
    # 3. Calculate scaling weight for any extra added points
    tier_weight = base_target / t_sum
    
    # 4. Evaluate the sub-formulas for the actual creature
    c_subs = get_sub_values(c_acc, c_arm, c_att, c_pwr, c_hp)
    c_sum = sum(c_subs.values())
    
    # 5. Determine total value (Baseline + Delta value)
    stat_sum_delta = c_sum - t_sum
    final_value = base_target + (stat_sum_delta * tier_weight)
    
    return round(final_value)

balence(["Base3Test"])
print(calculate_creature_value("Test", 8, 7, 3, 8, 9))


# avg_results = {"BaseStrong":[599], "BaseElite":[], "BaseGreat":[], "BaseLegendary":[]}
# for x in range(30):
#     results = balence(["BaseStrong", "BaseElite", "BaseGreat", "BaseLegendary"])
#     for unit in results:
#         avg_results[unit].append(results[unit])

# for x in avg_results:
#     avg_results[x] = sum(avg_results[x])/len(avg_results[x])

# for x in avg_results:
#     print(f"{x}: {avg_results[x]}")



# def dict_return():
#     return {0:[],1:[],2:[],3:[],4:[],5:[],6:[],7:[],8:[],9:[],10:[],}

# test_creature = "BaseStrong"
# creatures = ["BaseStrong", "BaseElite", "BaseGreat", "BaseLegendary"]
# baseline = {
#     "accuracy": cre_dict[test_creature]["accuracy"],
#     "armor": cre_dict[test_creature]["armor"],
#     "attacks": cre_dict[test_creature]["attacks"],
#     "power": cre_dict[test_creature]["power"],
#     "health": cre_dict[test_creature]["health"],
# }
# for x in creatures:
#     diff = {
#     "accuracy": dict_return(),
#     "armor": dict_return(),
#     "attacks": dict_return(),
#     "power": dict_return(),
#     "health": dict_return(),
# }
#     test_creature = x
#     for stat in baseline:

#         base_score = cre_dict[test_creature]["value"]

#         for delta in range(0, 11):
#             test = baseline.copy()
#             cre_dict[test_creature][stat] += delta
#             for x in range(3):
                

#                 score = balence(test_creature, full_test=cre_dict, save=False, no_print=True)
                
#                 diff[stat][delta].append(score[test_creature] - base_score)
#                 # print(
#                 #     stat,
#                 #     f"+{delta}",
#                 #     "=", score[test_creature] - base_score
#                 # )
#             cre_dict[test_creature][stat] -= delta

#     for stat in diff:
#         print(stat)
#         for change_amount in diff[stat]:
#             avg = sum(diff[stat][change_amount])/len(diff[stat][change_amount])
#             diff[stat][change_amount] = avg
#             print(f"+{change_amount} = {round(diff[stat][change_amount], 1)}")