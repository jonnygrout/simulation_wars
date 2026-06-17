from collections import defaultdict, OrderedDict

FIELD_ORDER = [
    "aainherits",
    "name",
    "final"
    "accuracy",
    "power",
    "attacks",
    "armor",
    "health",
    "abilities",
    "value",
]

def sort_unit_dict(d):
    ordered = OrderedDict()

    # 1. put priority fields first (in fixed order)
    for key in FIELD_ORDER:
        if key in d:
            ordered[key] = d[key]

    # 2. collect remaining keys
    remaining = [k for k in d.keys() if k not in ordered]

    # 3. sort remaining alphabetically
    for key in sorted(remaining):
        ordered[key] = d[key]

    return ordered

def get_parent(node, data):
    return data.get(node, {}).get("aainherits")

def get_depth(node, data):
    depth = 0
    current = node

    while True:
        parent = data.get(current, {}).get("aainherits")
        if not parent or parent == "Monster":
            break
        depth += 1
        current = parent

    return depth

def get_root(node, data):
    current = node
    parent = get_parent(current, data)

    while parent and parent in data and parent != "Monster":
        current = parent
        parent = data[current].get("aainherits")

    return current


def is_generic(node, data):
    return data.get(node, {}).get("aainherits") == "Monster"


def sort_creatures(creatures):

    groups = defaultdict(list)

    # group by ROOT faction first
    for k, v in creatures.items():
        root = get_root(k, creatures)
        groups[root].append((k, v))

    output = OrderedDict()

    for root, units in groups.items():

        generics = []
        children_by_parent = defaultdict(list)

        # STEP 1: split
        for k, v in units:
            parent = v.get("aainherits")

            if parent == "Monster":
                generics.append((k, v))
            else:
                children_by_parent[parent].append((k, v))

        # STEP 2: write generic first
        for k, v in generics:
            output[k] = sort_unit_dict(v)

        # STEP 3: sort EACH parent group separately  👇 THIS FIXES YOUR BUG
        for parent, child_list in children_by_parent.items():

            child_list.sort(
                key=lambda x: x[1].get("value", 0),
                reverse=True
            )

            for k, v in child_list:
                output[k] = sort_unit_dict(v)

    return output
