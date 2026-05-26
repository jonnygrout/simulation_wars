import json

from simwars.paths import DATA_DIR

with open(DATA_DIR / "creatures_scaled.json") as f:
    raw_base = json.load(f)

with open(DATA_DIR / "skilltester.json") as f:
    raw_test = json.load(f)

for unit in raw_base:
    if unit in raw_test and "value" in raw_base[unit]:
        raw_test[unit]["value"] = raw_base[unit]["value"]

with open(DATA_DIR / "skilltester.json", "w") as f:
    json.dump(raw_test, f, indent=4)
