# /// script
# requires-python = ">=3.9"
# ///

import json
from simwars.model.real_creatures import cre_dict
from simwars.paths import DATA_DIR

INPUT_FILE = "creatures.json"
OUTPUT_FILE = "creatures_scaled.json"


def scale_stat(data, factor, stat):
    global cre_dict
    """
    Multiply every creature's armor by factor
    """
    for name, unit in cre_dict.items():
        if stat in unit and cre_dict[name]["ranged"] is True:
            old = unit[stat]
            new = int(round(old * factor))

            data[name][stat] = new

    return data


def main():
    stat = input("What stat do you want to scale (armor, attacks, power, value,...)? ")
    try:
        factor = float(input(f"Enter {stat} scaling factor (e.g. 1.2, 0.8, 2): "))
    except ValueError:
        print("Invalid number.")
        return

    with open(DATA_DIR / INPUT_FILE, "r") as f:
        data = json.load(f)

    scaled = scale_stat(data, factor, stat)

    with open(DATA_DIR / OUTPUT_FILE, "w") as f:
        json.dump(scaled, f, indent=4)

    print(f"\nDone. Scaled file written to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    main()
