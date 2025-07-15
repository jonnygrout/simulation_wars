creatures = {
    "Monster":
    dict(
        aainherits = None,
        armor = 10,
        health = 10,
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
        champion = False,
        final = True,
    ),
    "Elf":
    dict(
        aainherits = "Monster",
        armor = 13,
        health = 18,
        accuracy = 8,
        power = 5,
        attacks = 2,
        name = "Elves",
        final = False
    ),
    "HighElf":
    dict(
        aainherits = "Elf",
        armor = 15,
        power = 7,
        name = "High Elves",
        final = False
    ),
    "WoodElf":
    dict(
        aainherits = "Elf",
        accuracy = 9,
        ranged = True,
        name = "Wood Elves",
        final = False
    ),
    "Dwarf":
    dict(
        aainherits = "Monster",
        armor = 14,
        health = 15,
        accuracy = 6,
        power = 8,
        name = "Dwarves",
        final = False
    ),
    "MountainDwarf":
    dict(
        aainherits = "Dwarf",
        armor = 16,
        health = 18,
        name = "Mountain Dwarves",
        final = False
    ),
    "VolcanoDwarf":
    dict(
        aainherits = "Dwarf",
        power = 10,
        resist = ["fire"],
        damage_type = "fire",
        name = "Volcano Dwarves",
        final = False
    ),
    "Orc":
    dict(
        aainherits = "Monster",
        armor = 11,
        health = 7,
        accuracy = 3,
        name = "Orcs",
        final = False
    ),
    "MordorOrc":
    dict(
        aainherits = "Orc",
        armor = 13,
        name = "Mordor Orcs",
        final = False
    ),
    "UrukHai":
    dict(
        aainherits = "Orc",
        armor = 14,
        health = 9,
        accuracy = 5,
        power = 7,
        name = "Uruk Hai",
        final = False
    ),
    "Goblin":
    dict(
        aainherits = "Orc",
        armor = 8,
        health = 4,
        power = 3,
        accuracy = 0,
        name = "Goblins",
        final = False
    ),
    "Gondorian":
    dict(
        aainherits = "Monster",
        health = 8,
        armor = 14,
        accuracy = 5,
        power = 6,
        name = "Gondorians",
        final = False
    ),
    "Numenorean":
    dict(
        aainherits = "Monster",
        health = 22,
        armor = 15,
        power = 9,
        accuracy = 10,
        attacks = 2,
        name = "Numenoreans",
        final = False
    ),
    "Rohirrims":
    dict(
        aainherits = "Monster",
        health = 12,
        armor = 13,
        accuracy = 6,
        power = 9,
        name = "Rohirrims",
        final = False
    ),
    "Troll":
    dict(
        aainherits = "Monster",
        health = 45,
        armor = 11,
        accuracy = 8,
        power = 12,
        attacks = 2,
        damage_type = "smash",
        name = "Trolls",
        final = False
    ),
    "BlackNumenorean":
    dict(
        aainherits = "Monster",
        health = 20,
        armor = 14,
        accuracy = 11,
        power = 12,
        attacks = 2,
        name = "Black Numenoreans",
        final = False
    ),
    "Ents":
    dict(
        aainherits = "Monster",
        health = 50,
        armor = 12,
        accuracy = 10,
        power = 14,
        attacks = 3,
        damage_type = "smash",
        weak_to = ["fire"],
        name = "Ents",
        final = False
    ),
    "Haradrim":
    dict(
        aainherits = "Monster",
        health = 8,
        armor = 12,
        accuracy = 6,
        power = 7,
        name = "Haradrim",
        final = False
    ),
    "Ringwraith":
    dict(
        aainherits = "Monster",
        health = 28,
        armor = 17,
        accuracy = 13,
        power = 10,
        attacks = 2,
        damage_type = "necrotic",
        resist = ["smash", "stab", "slash"],
        name = "Ringwraith",
        final = False
    ),
    "Dunedain":
    dict(
        aainherits = "Monster",
        health = 13,
        armor = 13,
        accuracy = 9,
        power = 7,
        attacks = 2,
        ranged = True,
        name = "Dunedain",
        final = False
    ),
    "HighElfCaptain":
    dict(
        aainherits = "HighElf",
        final = True,
health = 48,
    accuracy = 11,
    power = 9,
    attacks = 3,
    name = "High Elf Captain",
    value = 1550,
    ),
    "HighElfSwords":
    dict(
        aainherits = "HighElf",
        final = True,
name = "High Elf Dual Swordsman",
    value = 440,
    ),
    "HighElfSpear":
    dict(
        aainherits = "HighElf",
        final = True,
power = 8,
    accuracy = 9,
    name = "High Elf Spearman",
    value = 540,
    damage_type = "stab",
    ),
    "HighElfBow":
    dict(
        aainherits = "HighElf",
        final = True,
armor = 13,
    ranged = True,
    health = 10,
    name = "High Elf Archer",
    value = 770,
    damage_type = "stab",
    ),
    "HighElfCavalry":
    dict(
        aainherits = "HighElf",
        final = True,
armor = 14,
    health = 28,
    power = 10,
    name = "High Elf Cavalry",
    value = 810,
    ),
    "WoodElfCaptain":
    dict(
        aainherits = "WoodElf",
        final = True,
health = 18,
    accuracy = 15,
    power = 7,
    attacks = 3,
    name = "Wood Elf Captain",
    value = 3120,
    ),
    "WoodElfSwords":
    dict(
        aainherits = "WoodElf",
        final = True,
armor = 14,
    ranged = False,
    name = "Wood Elf Dual Swordsman",
    value = 320,
    ),
    "WoodElfBow":
    dict(
        aainherits = "WoodElf",
        final = True,
armor = 12,
    health = 10,
    name = "Wood Elf Archer",
    value = 300,
    damage_type = "stab",
    ),
    "MountainDwarfCaptain":
    dict(
        aainherits = "MountainDwarf",
        final = True,
health = 50,
    armor = 18,
    accuracy = 10,
    power = 12,
    name = "Mountain Dwarf Captain",
    value = 2510,
    ),
    "MountainDwarfAxe":
    dict(
        aainherits = "MountainDwarf",
        final = True,
power = 10,
    name = "Mountain Dwarf Axeman",
    value = 570,
    ),
    "MountainDwarfShield":
    dict(
        aainherits = "MountainDwarf",
        final = True,
health = 22,
    armor = 17,
    power = 5,
    damage_type = "smash",
    name = "Mountain Dwarf Shieldman",
    value = 440,
    ),
    "MountainDwarfChariot":
    dict(
        aainherits = "MountainDwarf",
        final = True,
health = 48,
    power = 14,
    armor = 15,
    name = "Mountain Dwarf Chariot",
    value = 1550,
    ),
    "MountainDwarfCrossbow":
    dict(
        aainherits = "MountainDwarf",
        final = True,
health = 10,
    armor = 14,
    power = 6,
    ranged = True,
    name = "Mountain Dwarf Crossbowman",
    value = 210,
    damage_type = "stab",
    ),
    "VolcanoDwarfCaptain":
    dict(
        aainherits = "VolcanoDwarf",
        final = True,
health = 30,
    armor = 15,
    accuracy = 9,
    power = 15,
    attacks = 2,
    name = "Volcano Dwarf Captain",
    value = 1250,
    damage_type = "fire",
    ),
    "VolcanoDwarfBroadsword":
    dict(
        aainherits = "VolcanoDwarf",
        final = True,
name = "Volcano Dwarf Berserker",
    value = 400,
    damage_type = "fire",
    ),
    "MordorOrcCaptain":
    dict(
        aainherits = "MordorOrc",
        final = True,
health = 18,
    armor = 15,
    accuracy = 8,
    power = 8,
    name = "Mordor Orc Captain",
    value = 500,
    ),
    "MordorOrcSword":
    dict(
        aainherits = "MordorOrc",
        final = True,
name = "Mordor Orc Swordman",
    value = 100,
    ),
    "MordorOrcSpear":
    dict(
        aainherits = "MordorOrc",
        final = True,
health = 8,
    accuracy = 5,
    name = "Mordor Orc Spearman",
    value = 130,
    damage_type = "stab",
    ),
    "MordorOrcBow":
    dict(
        aainherits = "MordorOrc",
        final = True,
armor = 11,
    accuracy = 0,
    ranged = True,
    health = 5,
    power = 5,
    name = "Mordor Orc Archer",
    value = 90,
    damage_type = "stab",
    ),
    "MordorOrcWarg":
    dict(
        aainherits = "MordorOrc",
        final = True,
armor = 12,
    health = 24,
    power = 12,
    accuracy = 9,
    name = "Mordor Orc Warg Ridder",
    value = 770,
    ),
    "UrukHaiCaptain":
    dict(
        aainherits = "UrukHai",
        final = True,
health = 24,
    armor = 16,
    accuracy = 9,
    power = 6,
    attacks = 2,
    name = "Uruk Hai Captain",
    value = 590,
    ),
    "UrukHaiSword":
    dict(
        aainherits = "UrukHai",
        final = True,
name = "Uruk Hai Swordman",
    value = 180,
    ),
    "UrukHaiSpear":
    dict(
        aainherits = "UrukHai",
        final = True,
power = 8,
    accuracy = 6,
    damage_type = "stab",
    name = "Uruk Hai Spearman",
    value = 230,
    ),
    "UrukHaiCrossbow":
    dict(
        aainherits = "UrukHai",
        final = True,
health = 6,
    armor = 12,
    accuracy = 3,
    power = 5,
    ranged = True,
    damage_type = "stab",
    name = "Uruk Hai Crossbowman",
    value = 120,
    ),
    "UrukHaiWarg":
    dict(
        aainherits = "UrukHai",
        final = True,
health = 25,
    power = 15,
    armor = 13,
    accuracy = 10,
    name = "Uruk Hai Warg Ridder",
    value = 1050,
    ),
    "GoblinCaptain":
    dict(
        aainherits = "Goblin",
        final = True,
health = 10,
    armor = 12,
    accuracy = 5,
    power = 7,
    name = "Goblin Leader",
    value = 160,
    ),
    "GoblinSword":
    dict(
        aainherits = "Goblin",
        final = True,
name = "Goblin Swordman",
    value = 20,
    ),
    "GoblinBow":
    dict(
        aainherits = "Goblin",
        final = True,
ranged = True,
    health = 2,
    accuracy = -1,
    name = "Goblin Archer",
    value = 60,
    damage_type = "stab",
    ),
    "GondorianCaptain":
    dict(
        aainherits = "Gondorian",
        final = True,
health = 30,
    armor = 16,
    accuracy = 9,
    power = 8,
    attacks = 2,
    name = "Gondorian Captain",
    value = 900,
    ),
    "GondorianSword":
    dict(
        aainherits = "Gondorian",
        final = True,
name = "Gondorian Swordman",
    value = 140,
    ),
    "GondorianSpear":
    dict(
        aainherits = "Gondorian",
        final = True,
accuracy = 6,
    power = 8,
    name = "Gondorian Spearman",
    value = 210,
    damage_type = "stab",
    ),
    "GondorianBow":
    dict(
        aainherits = "Gondorian",
        final = True,
armor = 12,
    health = 5,
    ranged = True,
    damage_type = "stab",
    name = "Gondorian Archer",
    value = 130,
    ),
    "NumenoreanCaptain":
    dict(
        aainherits = "Numenorean",
        final = True,
health = 55,
    armor = 17,
    accuracy = 14,
    power = 12,
    attacks = 3,
    name = "Numonorean Captain",
    value = 2900,
    ),
    "NumenoreanSword":
    dict(
        aainherits = "Numenorean",
        final = True,
name = "Numenorean Swordman",
    value = 750,
    ),
    "NumenoreanSpear":
    dict(
        aainherits = "Numenorean",
        final = True,
power = 11,
    accuracy = 11,
    damage_type = "stab",
    name = "Numenorean Spearman",
    value = 890,
    ),
    "NumenoreanBow":
    dict(
        aainherits = "Numenorean",
        final = True,
health = 10,
    armor = 13,
    accuracy = 9,
    power = 8,
    ranged = True,
    damage_type = "stab",
    name = "Numenorean Archer",
    value = 1200,
    ),
    "NumenoreanCavalry":
    dict(
        aainherits = "Numenorean",
        final = True,
health = 33,
    power = 13,
    accuracy = 12,
    name = "Numenorean Cavalry",
    value = 1550,
    ),
    "RohirrimCaptain":
    dict(
        aainherits = "Rohirrims",
        final = True,
health = 38,
    armor = 16,
    accuracy = 9,
    attacks = 2,
    name = "Rohirrim Captain",
    value = 1200,
    ),
    "Rohirrim":
    dict(
        aainherits = "Rohirrims",
        final = True,
name = "Rohirrim Cavalry",
    value = 290,
    ),
    "TrollCaptain":
    dict(
        aainherits = "Troll",
        final = True,
health = 100,
    armor = 13,
    accuracy = 9,
    power = 20,
    attacks = 2,
    name = "Troll King",
    value = 3900,
    ),
    "MountainTroll":
    dict(
        aainherits = "Troll",
        final = True,
accuracy = 9,
    armor = 14,
    power = 14,
    name = "Mountain Troll",
    value = 1600,
    ),
    "HillTroll":
    dict(
        aainherits = "Troll",
        final = True,
health = 48,
    armor = 10,
    name = "Hill Troll",
    value = 1190,
    ),
    "CaveTroll":
    dict(
        aainherits = "Troll",
        final = True,
accuracy = 7,
    armor = 15,
    name = "Cave Troll",
    value = 1360,
    ),
    "BlackNumenoreanCaptain":
    dict(
        aainherits = "BlackNumenorean",
        final = True,
health = 48,
    armor = 15,
    accuracy = 13,
    power = 14,
    attacks = 3,
    name = "Black Numonorean Captain",
    value = 2400,
    ),
    "BlackNumenoreanSword":
    dict(
        aainherits = "BlackNumenorean",
        final = True,
name = "Black Numenorean Swordman",
    value = 850,
    ),
    "BlackNumenoreanBow":
    dict(
        aainherits = "BlackNumenorean",
        final = True,
ranged = True,
    health = 10,
    accuracy = 8,
    armor = 11,
    power = 10,
    name = "Black Numenorean Archer",
    value = 1200,
    ),
    "EntCaptain":
    dict(
        aainherits = "Ents",
        final = True,
health = 70,
    armor = 15,
    accuracy = 12,
    power = 18,
    attacks = 4,
    name = "Ent Leader",
    value = 3580,
    ),
    "Ent":
    dict(
        aainherits = "Ents",
        final = True,
name = "Ent",
    value = 1680,
    ),
    "HaradrimCaptain":
    dict(
        aainherits = "Haradrim",
        final = True,
health = 28,
    armor = 15,
    accuracy = 10,
    power = 8,
    attacks = 2,
    name = "Haradrim Captain",
    value = 830,
    ),
    "HaradrimSword":
    dict(
        aainherits = "Haradrim",
        final = True,
name = "Haradrim Swordman",
    value = 150,
    ),
    "HaradrimSpear":
    dict(
        aainherits = "Haradrim",
        final = True,
power = 8,
    accuracy = 7,
    name = "Haradrim Spearman",
    value = 190,
    damage_type = "stab",
    ),
    "HaradrimBow":
    dict(
        aainherits = "Haradrim",
        final = True,
health = 6,
    armor = 10,
    accuracy = 5,
    ranged = True,
    power = 6,
    damage_type = "stab",
    name = "Haradrim Archer",
    value = 130,
    ),
    "HaradrimMumikil":
    dict(
        aainherits = "Haradrim",
        final = True,
health = 100,
    armor = 14,
    accuracy = 10,
    power = 12,
    attacks = 5,
    damage_type = "smash",
    resist = ["slash", "smash"],
    name = "Mumikil",
    value = 9600,
    ),
    "RingWraithCaptain":
    dict(
        aainherits = "Ringwraith",
        final = True,
health = 63,
    armor = 18,
    accuracy = 17,
    power = 17,
    attacks = 3,
    name = "Witch-King of Angmar",
    value = 13000,
    ),
    "Nazgul":
    dict(
        aainherits = "Ringwraith",
        final = True,
name = "Nazgul",
    value = 360,
    ),
    "NazgulMounted":
    dict(
        aainherits = "Ringwraith",
        final = True,
health = 42,
    armor = 15,
    power = 13,
    accuracy = 14,
    name = "Mounted Nazgul",
    value = 5850,
    ),
    "DunedainCaptain":
    dict(
        aainherits = "Dunedain",
        final = True,
health = 15,
    armor = 13,
    accuracy = 10,
    power = 9,
    ranged = True,
    name = "Dunedain Captain",
    value = 2160,
    ),
    "DunedainSword":
    dict(
        aainherits = "Dunedain",
        final = True,
ranged = False,
    armor = 15,
    health = 17,
    name = "Dunedain Swordman",
    value = 500,
    ),
    "DunedainBow":
    dict(
        aainherits = "Dunedain",
        final = True,
health = 10,
    name = "Dunedain Archer",
    power = 7,
    value = 910,
    ),
}

import json

with open('creatures.json', 'w') as f:
    json.dump(creatures, f, indent=2, sort_keys=True)

    