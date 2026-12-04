with open("advent of code/advent.txt") as f:
    grid_forest = f.readlines()

square_counter = 0
forest_trees = []
for row_num, row in enumerate(grid_forest):
    row = row.replace("\n", "")
    for index, tile in enumerate(row):
        if tile == "#":
            forest_trees.append((row_num, index))

def tree_right(tree):
    for index, tile in enumerate(grid_forest[tree[0]]):
        if index > tree[1] and tile == "#" and (tree[0], index) not in used_starters:
            used_starters.append((tree[0], index))
            return True, index-tree[1]
    return False, 0
def tree_down(tree, amount):
    if len(grid_forest) > tree[0] + amount:
        if grid_forest[tree[0]+amount][tree[1]] == "#":
            return True
def tree_right_down(tree, amount):
    if len(grid_forest[0]) > tree[1]+amount:
        if grid_forest[tree[0]+amount][tree[1]+amount] == "#":
            return True

# Part 1

for tree in forest_trees:
    used_starters = []
    while True:
        right, right_num = tree_right(tree)
        if not right:
            break
        down = tree_down(tree, right_num)
        if not down:
            continue
        riwn = tree_right_down(tree, right_num)
        if not riwn:
            continue
        square_counter += 1

print(f"Grid squares: {square_counter}")

# Part 2
square_tracker = []
used_changes = []
for tree in forest_trees:
    for tree_2 in forest_trees:
        if tree_2 == tree:
            continue
        change = (tree_2[0]-tree[0], tree_2[1]-tree[1])
        tree_3 = (tree_2[0] + change[1], tree_2[1]-change[0])
        if tree_3 in forest_trees:
            tree_4 = (tree[0] + change[1], tree[1]-change[0])
            if tree_4 in forest_trees and {tree, tree_2, tree_3, tree_4} not in square_tracker:
                square_ids = {tree, tree_2, tree_3, tree_4}
                square_tracker.append(square_ids)

print(len(square_tracker))