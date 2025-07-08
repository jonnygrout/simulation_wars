creatures = {
    "Monster":
    dict(
        aainherits=None,
        health = 10,
        armor = 10,
        accuracy = 0,
        power = 6,
        attacks = 1,
        kills = 0,
        name = "Monster",
        ranged = False,
        damage_type = "slash",
        resist = [],
        weak_to = [],
        value = 100,
        speed = 0,
        attacked = False,
        attack_counter = 0,
        champion = False
    ),
    "Elf":
    dict(
        aainherits="Monster",
        health = 18,
        armor = 13,
        attacks = 2,
        power = 5,
        accuracy = 8,
        name = "Elves",
    ),
    "HighElf":
    dict(
        aainherits="Elf",
        armor = 15,
        power = 7,
        name = "High Elves"
    )
}

import json

with open('creatures.json', 'w') as f:
    json.dump(creatures, f, indent=2, sort_keys=True)

    