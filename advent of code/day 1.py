import csv

with open("advent.txt") as file:
    id_str = file.read()
id_list = id_str.splitlines()
ans = 1
ans2 = 1
id_set = set(id_list)

# Part 1
three_common = sorted(id_set, key=lambda y: len([x for x in id_list if x == y]))[-3:]
for num in three_common:
    ans *= int(num)
print("Part 1:")
print(ans)

# Part 2
three_common = sorted(id_set, key=lambda y: len([x for x in id_list if x == y]))[:3]
for num in three_common:
    ans2 *= int(num)

print("Part 2:")
print(three_common)
print(ans2)