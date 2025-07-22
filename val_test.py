import ast
import crea_asbly
import TestValue

army_dict = ast.literal_eval(input("dict: "))
army = crea_asbly.teamadd(set(), army_dict)
print("{:,}".format(TestValue.test_team(army)))