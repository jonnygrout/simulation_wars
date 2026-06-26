from simwars.model.real_creatures import cre_dict, tier2
from simwars.paths import DATA_DIR
from simwars.model.crea_asbly import teamadd
from simwars.ui.formation_ui import DeploymentScreen
import json
from chat_test import balence
import random

# value = int(input("How much money do you want to be able to spend? "))
# t1, t2 = battlesetup(set(), value, set(), value, xp=0, sleep=False, immediate_show=True, extended_stats=True, army_bonuses=True)
# prak = {k: v["aainherits"] for k, v in cre_dict.items()}
# for x in prak:
#     print(f"{x}: inherits from {prak[x]}")

# import json
# from pathlib import Path

# with open(DATA_DIR / "creatures.json", encoding="utf-8") as f:c
#     raw_creatures = json.load(f)

# sorted_creatures = js.sort_creatures(raw_creatures)


# with open(DATA_DIR / "creatures.json", "w", encoding="utf-8") as f:
#     json.dump(sorted_creatures, f, indent=4, ensure_ascii=False)


# avg_results = {"BaseStrong":[599], "BaseElite":[], "BaseGreat":[], "BaseLegendary":[]}
# for x in range(30):
#     results = balence(["BaseStrong", "BaseElite", "BaseGreat", "BaseLegendary"])
#     for unit in results:
#         avg_results[unit].append(results[unit])

# for x in avg_results:
#     avg_results[x] = sum(avg_results[x])/len(avg_results[x])

# for x in avg_results:
#     print(f"{x}: {avg_results[x]}")


# from copy import deepcopy

# BASE = "Base"

# stats = {
#     "accuracy": range(0, 16),
#     "armor": range(2, 25),
#     "attacks": range(1, 5),
#     "power": range(2, 26),
#     "health": range(3, 81),
# }

# TRIALS = 20

# for stat in stats:

#     print(f"\n===== {stat.upper()} =====")

#     previous = None

#     for value in stats[stat]:

#         # Build a test unit
#         unit = deepcopy(cre_dict[BASE])

#         unit[stat] = value
#         unit["name"] = f"{stat}_{value}"
#         unit["final"] = True

#         cre_dict[f"Test_{stat}_{value}"] = unit

#         # Average several runs
#         total = 0

#         for _ in range(TRIALS):
#             result = balence([f"Test_{stat}_{value}"])
#             total += result[f"Test_{stat}_{value}"]

#         average = total / TRIALS

#         if previous is None:
#             gain = 0
#         else:
#             gain = average - previous

#         print(
#             f"{value:>2}: value={average:8.1f}   "
#             f"+1 {stat} worth {gain:6.2f}"
#         )

#         previous = average
def dict_return():
    return {0:[],1:[],2:[],3:[],4:[],5:[],6:[],7:[],8:[],9:[],10:[],}

test_creature = "BaseStrong"
creatures = ["BaseStrong", "BaseElite", "BaseGreat", "BaseLegendary"]
baseline = {
    "accuracy": cre_dict[test_creature]["accuracy"],
    "armor": cre_dict[test_creature]["armor"],
    "attacks": cre_dict[test_creature]["attacks"],
    "power": cre_dict[test_creature]["power"],
    "health": cre_dict[test_creature]["health"],
}
for x in creatures:
    diff = {
    "accuracy": dict_return(),
    "armor": dict_return(),
    "attacks": dict_return(),
    "power": dict_return(),
    "health": dict_return(),
}
    test_creature = x
    for stat in baseline:

        base_score = cre_dict[test_creature]["value"]

        for delta in range(0, 11):
            test = baseline.copy()
            cre_dict[test_creature][stat] += delta
            for x in range(3):
                

                score = balence(test_creature, full_test=cre_dict, save=False, no_print=True)
                
                diff[stat][delta].append(score[test_creature] - base_score)
                # print(
                #     stat,
                #     f"+{delta}",
                #     "=", score[test_creature] - base_score
                # )
            cre_dict[test_creature][stat] -= delta

    for stat in diff:
        print(stat)
        for change_amount in diff[stat]:
            avg = sum(diff[stat][change_amount])/len(diff[stat][change_amount])
            diff[stat][change_amount] = avg
            print(f"+{change_amount} = {round(diff[stat][change_amount], 1)}")