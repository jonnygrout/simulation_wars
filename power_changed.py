# /// script
# requires-python = ">=3.9"
# ///

import json

INPUT_FILE = "creatures.json"
OUTPUT_FILE = "creatures_scaled.json"


def scale_armor(data, factor):
    """
    Multiply every creature's armor by factor
    """
    for name, unit in data.items():
        if "armor" in unit:
            old = unit["armor"] - 2
            new = int(round(old * factor))

            # keep it clean (round but don't kill small values)
            if new >= 1:
                new = int(round(new))
            else:
                new = round(new, 3)

            unit["armor"] = new + 2

    return data


def main():
    try:
        factor = float(input("Enter armor scaling factor (e.g. 1.2, 0.8, 2): "))
    except ValueError:
        print("Invalid number.")
        return

    with open(INPUT_FILE, "r") as f:
        data = json.load(f)

    scaled = scale_armor(data, factor)

    with open(OUTPUT_FILE, "w") as f:
        json.dump(scaled, f, indent=4)

    print(f"\nDone. Scaled file written to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    main()