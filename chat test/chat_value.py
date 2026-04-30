import json
from jsonclasses import inherit, cre_dict


def calc_value(cre):
    # Core stats
    hp = cre.get("health", 10)
    power = cre.get("power", 6)
    acc = cre.get("accuracy", 7)
    armor = cre.get("armor", 7)
    attacks = cre.get("attacks", 1)

    # Base scaling
    offense = power * acc * attacks
    defense = hp * (armor + 5)

    value = offense * 1.2 + defense

    # Ranged bonus
    if cre.get("ranged", False):
        value *= 1.25

    # Damage type bonus
    if cre.get("damage_type") not in [None, "slash"]:
        value *= 1.05

    # Resist / weak modifiers
    value *= (1 + 0.08 * len(cre.get("resist", [])))
    value *= (1 - 0.05 * len(cre.get("weak_to", [])))

    return int(value)

def smart_round(value):
    if value < 1000:
        return int(round(value / 10) * 10)
    else:
        return int(round(value / 50) * 50)

def update_values(output_file="updated_creatures.json"):
    # Copy original dict so we don’t mutate mid-loop
    new_dict = json.loads(json.dumps(cre_dict))

    print("=" * 60)
    print(f"{'UNIT':<30} {'OLD':<10} {'NEW':<10}")
    print("=" * 60)

    for key in new_dict:
        if not new_dict[key].get("final", False):
            continue

        # Apply inheritance BEFORE calculating value
        full_cre = inherit(key, cre_dict)

        raw_val = calc_value(full_cre)
        new_val = smart_round(raw_val)
        old_val = new_dict[key].get("value", 0)

        new_dict[key]["value"] = new_val

        name = full_cre.get("name", key)
        print(f"{name:<30} {old_val:<10} {new_val:<10}")

    # Save updated JSON
    with open(output_file, "w") as f:
        json.dump(new_dict, f, indent=2)

    print("\nSaved to:", output_file)


if __name__ == "__main__":
    update_values()