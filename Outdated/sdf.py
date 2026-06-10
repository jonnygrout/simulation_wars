import re

text = open("asdf.txt").read()

results = {}

current_unit = None
matchups = {}

for line in text.splitlines():
    m = re.match(r"Balancing ([\w\-]+)\.\.\.", line)
    if m:
        if current_unit and matchups:
            weak = min(matchups, key=matchups.get)
            strong = max(matchups, key=matchups.get)
            results[current_unit] = {
                "weak against": weak,
                "strong against": strong,
            }

        current_unit = m.group(1)
        matchups = {}
        continue

    m = re.match(r"\s*-\s*vs\s+([\w\-]+)\s+→\s+value\s+≈\s+(\d+)", line)
    if m:
        enemy = m.group(1)
        value = int(m.group(2))
        matchups[enemy] = value

# Save final unit
if current_unit and matchups:
    weak = min(matchups, key=matchups.get)
    strong = max(matchups, key=matchups.get)
    results[current_unit] = {
        "weak against": weak,
        "strong against": strong,
    }

from pprint import pprint
for x, y in results.items():
    print(f"{x}: {w.strip()}")