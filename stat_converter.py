import json
from pathlib import Path


def convert_abilities(data):
    """
    Converts:
        "abilities": ["fear", "block"]

    into:
        "abilities": {
            "fear": 1,
            "block": 1
        }
    """

    for unit_name, unit_data in data.items():

        if "abilities" not in unit_data:
            continue

        abilities = unit_data["abilities"]

        # only convert lists
        if isinstance(abilities, list):

            # convert list -> dict
            unit_data["abilities"] = {
                ability: 1 for ability in abilities
            }

    return data


# -----------------------------
# LOAD FILE
# -----------------------------

input_file = "creatures.json"
output_file = "creatures.json"

with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

# -----------------------------
# CONVERT
# -----------------------------

converted = convert_abilities(data)

# -----------------------------
# SAVE
# -----------------------------

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(converted, f, indent=4)

print(f"Converted abilities saved to: {output_file}")