creatures  = {
    "BlackNumenorean":
    dict(
        aainherits = "Monster",
        accuracy = 11,
        armor = 14,
        attacks = 2,
        final = False,
        health = 20,
        name = "Black Numenoreans",
        power = 12
    ),
    "BlackNumenoreanBow":
    dict(
        aainherits = "BlackNumenorean",
        accuracy = 8,
        armor = 11,
        final = True,
        health = 10,
        name = "Black Numenorean Archer",
        power = 7,
        ranged = True,
        value = 1200
    ),
    "BlackNumenoreanCaptain":
    dict(
        aainherits = "BlackNumenorean",
        accuracy = 13,
        armor = 15,
        attacks = 3,
        final = True,
        health = 48,
        name = "Black Numenorean Captain",
        power = 14,
        value = 2400
    ),
    "BlackNumenoreanSword":
    dict(
        aainherits = "BlackNumenorean",
        final = True,
        name = "Black Numenorean Swordsman",
        value = 850
    ),
    "CaveTroll":
    dict(
        aainherits = "Troll",
        accuracy = 7,
        armor = 15,
        final = True,
        name = "Cave Troll",
        value = 1360
    ),
    "Dunedain":
    dict(
        aainherits = "Monster",
        accuracy = 9,
        armor = 13,
        attacks = 2,
        final = False,
        health = 13,
        name = "Dunedain",
        power = 6,
        ranged = True
    ),
    "DunedainBow":
    dict(
        aainherits = "Dunedain",
        final = True,
        health = 10,
        name = "Dunedain Archer",
        power = 5,
        value = 910
    ),
    "DunedainCaptain":
    dict(
        aainherits = "Dunedain",
        accuracy = 10,
        armor = 13,
        final = True,
        health = 15,
        name = "Dunedain Captain",
        power = 9,
        ranged = True,
        value = 2160
    ),
    "DunedainSword":
    dict(
        aainherits = "Dunedain",
        armor = 15,
        final = True,
        health = 17,
        name = "Dunedain Swordsman",
        ranged = False,
        value = 500
    ),
    "Dwarf":
    dict(
        aainherits = "Monster",
        accuracy = 6,
        armor = 14,
        final = False,
        health = 15,
        name = "Dwarves",
        power = 8
    ),
    "Elf":
    dict(
        aainherits = "Monster",
        accuracy = 8,
        armor = 13,
        attacks = 2,
        final = False,
        health = 18,
        name = "Elves",
        power = 5
    ),
    "Ent":
    dict(
        aainherits = "Ents",
        final = True,
        name = "Ent",
        value = 1680
    ),
    "EntCaptain":
    dict(
        aainherits = "Ents",
        accuracy = 12,
        armor = 15,
        attacks = 4,
        final = True,
        health = 70,
        name = "Ent Leader",
        power = 18,
        value = 3580
    ),
    "Ents":
    dict(
        aainherits = "Monster",
        accuracy = 10,
        armor = 12,
        attacks = 3,
        damage_type = "smash",
        final = False,
        health = 50,
        name = "Ents",
        power = 14,
        weak_to = [
            "fire"
        ]
    ),
    "Goblin":
    dict(
        aainherits = "Orc",
        accuracy = 0,
        armor = 8,
        final = False,
        health = 4,
        name = "Goblins",
        power = 3
    ),
    "GoblinBow":
    dict(
        aainherits = "Goblin",
        accuracy = -3,
        damage_type = "stab",
        final = True,
        health = 2,
        name = "Goblin Archer",
        ranged = True,
        value = 60
    ),
    "GoblinCaptain":
    dict(
        aainherits = "Goblin",
        accuracy = 5,
        armor = 12,
        final = True,
        health = 10,
        name = "Goblin Leader",
        power = 7,
        value = 160
    ),
    "GoblinSword":
    dict(
        aainherits = "Goblin",
        final = True,
        name = "Goblin Swordsman",
        value = 20
    ),
    "Gondorian":
    dict(
        aainherits = "Monster",
        accuracy = 5,
        armor = 14,
        final = False,
        health = 8,
        name = "Gondorians",
        power = 6
    ),
    "GondorianBow":
    dict(
        aainherits = "Gondorian",
        armor = 12,
        damage_type = "stab",
        final = True,
        health = 5,
        name = "Gondorian Archer",
        ranged = True,
        power = 4,
        value = 130
    ),
    "GondorianCaptain":
    dict(
        aainherits = "Gondorian",
        accuracy = 9,
        armor = 16,
        attacks = 2,
        final = True,
        health = 30,
        name = "Gondorian Captain",
        power = 8,
        value = 900
    ),
    "GondorianSpear":
    dict(
        aainherits = "Gondorian",
        accuracy = 6,
        damage_type = "stab",
        final = True,
        name = "Gondorian Spearman",
        power = 8,
        value = 210
    ),
    "GondorianSword":
    dict(
        aainherits = "Gondorian",
        final = True,
        name = "Gondorian Swordsman",
        value = 140
    ),
    "Haradrim":
    dict(
        aainherits = "Monster",
        accuracy = 6,
        armor = 12,
        final = False,
        health = 8,
        name = "Haradrim",
        power = 7
    ),
    "HaradrimBow":
    dict(
        aainherits = "Haradrim",
        accuracy = 5,
        armor = 10,
        damage_type = "stab",
        final = True,
        health = 6,
        name = "Haradrim Archer",
        power = 4,
        ranged = True,
        value = 130
    ),
    "HaradrimCaptain":
    dict(
        aainherits = "Haradrim",
        accuracy = 10,
        armor = 15,
        attacks = 2,
        final = True,
        health = 28,
        name = "Haradrim Captain",
        power = 8,
        value = 830
    ),
    "HaradrimMumakil":
    dict(
        aainherits = "Haradrim",
        accuracy = 10,
        armor = 14,
        attacks = 5,
        damage_type = "smash",
        final = True,
        health = 100,
        name = "Mumakil",
        power = 12,
        resist = [
            "slash",
            "smash"
        ],
        value = 9600
    ),
    "HaradrimSpear":
    dict(
        aainherits = "Haradrim",
        accuracy = 7,
        damage_type = "stab",
        final = True,
        name = "Haradrim Spearman",
        power = 8,
        value = 190
    ),
    "HaradrimSword":
    dict(
        aainherits = "Haradrim",
        final = True,
        name = "Haradrim Swordsman",
        value = 150
    ),
    "HighElf":
    dict(
        aainherits = "Elf",
        armor = 15,
        final = False,
        name = "High Elves",
        power = 7
    ),
    "HighElfBow":
    dict(
        aainherits = "HighElf",
        armor = 13,
        damage_type = "stab",
        final = True,
        health = 10,
        power = 6,
        name = "High Elf Archer",
        ranged = True,
        value = 770
    ),
    "HighElfCaptain":
    dict(
        aainherits = "HighElf",
        accuracy = 11,
        attacks = 3,
        final = True,
        health = 48,
        name = "High Elf Captain",
        power = 9,
        value = 1550
    ),
    "HighElfCavalry":
    dict(
        aainherits = "HighElf",
        armor = 14,
        final = True,
        health = 28,
        name = "High Elf Cavalry",
        power = 10,
        value = 810
    ),
    "HighElfSpear":
    dict(
        aainherits = "HighElf",
        accuracy = 9,
        damage_type = "stab",
        final = True,
        name = "High Elf Spearman",
        power = 8,
        value = 540
    ),
    "HighElfSwords":
    dict(
        aainherits = "HighElf",
        final = True,
        name = "High Elf Dual Swordsman",
        value = 440
    ),
    "HillTroll":
    dict(
        aainherits = "Troll",
        armor = 10,
        final = True,
        health = 48,
        name = "Hill Troll",
        value = 1190
    ),
    "Monster":
    dict(
        aainherits = None,
        accuracy = 0,
        armor = 10,
        attack_counter = 0,
        attacked = False,
        attacks = 1,
        champion = False,
        damage_type = "slash",
        final = True,
        health = 10,
        kills = 0,
        name = "Monster",
        power = 6,
        ranged = False,
        resist = [],
        speed = 0,
        value = 100,
        weak_to = []
    ),
    "MordorOrc":
    dict(
        aainherits = "Orc",
        armor = 13,
        final = False,
        name = "Mordor Orcs"
    ),
    "MordorOrcBow":
    dict(
        aainherits = "MordorOrc",
        accuracy = 0,
        armor = 11,
        damage_type = "stab",
        final = True,
        health = 5,
        name = "Mordor Orc Archer",
        power = 4,
        ranged = True,
        value = 90
    ),
    "MordorOrcCaptain":
    dict(
        aainherits = "MordorOrc",
        accuracy = 8,
        armor = 15,
        final = True,
        health = 18,
        name = "Mordor Orc Captain",
        power = 8,
        value = 500
    ),
    "MordorOrcSpear":
    dict(
        aainherits = "MordorOrc",
        accuracy = 5,
        damage_type = "stab",
        final = True,
        health = 8,
        name = "Mordor Orc Spearman",
        value = 130
    ),
    "MordorOrcSword":
    dict(
        aainherits = "MordorOrc",
        final = True,
        name = "Mordor Orc Swordsman",
        value = 100
    ),
    "MordorOrcWarg":
    dict(
        aainherits = "MordorOrc",
        accuracy = 9,
        armor = 12,
        final = True,
        health = 24,
        name = "Mordor Orc Warg Rider",
        power = 12,
        value = 770
    ),
    "MountainDwarf":
    dict(
        aainherits = "Dwarf",
        armor = 16,
        final = False,
        health = 18,
        name = "Mountain Dwarves"
    ),
    "MountainDwarfAxe":
    dict(
        aainherits = "MountainDwarf",
        final = True,
        name = "Mountain Dwarf Axeman",
        power = 10,
        value = 570
    ),
    "MountainDwarfCaptain":
    dict(
        aainherits = "MountainDwarf",
        accuracy = 10,
        armor = 22,
        final = True,
        health = 50,
        name = "Mountain Dwarf Captain",
        power = 12,
        attacks = 10,
        value = 2510
    ),
    "MountainDwarfChariot":
    dict(
        aainherits = "MountainDwarf",
        armor = 15,
        final = True,
        health = 48,
        name = "Mountain Dwarf Chariot",
        power = 14,
        value = 1550
    ),
    "MountainDwarfCrossbow":
    dict(
        aainherits = "MountainDwarf",
        armor = 14,
        damage_type = "stab",
        final = True,
        health = 10,
        name = "Mountain Dwarf Crossbowman",
        power = 6,
        ranged = True,
        value = 210
    ),
    "MountainDwarfShield":
    dict(
        aainherits = "MountainDwarf",
        armor = 17,
        damage_type = "smash",
        final = True,
        health = 22,
        name = "Mountain Dwarf Shieldman",
        power = 5,
        value = 440
    ),
    "MountainTroll":
    dict(
        aainherits = "Troll",
        accuracy = 9,
        armor = 14,
        final = True,
        name = "Mountain Troll",
        power = 14,
        value = 1600
    ),
    "Nazgul":
    dict(
        aainherits = "Ringwraith",
        final = True,
        name = "Nazgul",
        value = 360
    ),
    "NazgulMounted":
    dict(
        aainherits = "Ringwraith",
        accuracy = 14,
        armor = 15,
        final = True,
        health = 42,
        name = "Mounted Nazgul",
        power = 13,
        value = 5850
    ),
    "Numenorean":
    dict(
        aainherits = "Monster",
        accuracy = 10,
        armor = 15,
        attacks = 2,
        final = False,
        health = 22,
        name = "Numenoreans",
        power = 9
    ),
    "NumenoreanBow":
    dict(
        aainherits = "Numenorean",
        accuracy = 9,
        armor = 13,
        damage_type = "stab",
        final = True,
        health = 10,
        name = "Numenorean Archer",
        power = 8,
        ranged = True,
        value = 1200
    ),
    "NumenoreanCaptain":
    dict(
        aainherits = "Numenorean",
        accuracy = 14,
        armor = 17,
        attacks = 3,
        final = True,
        health = 55,
        name = "Numenorean Captain",
        power = 12,
        value = 2900
    ),
    "NumenoreanCavalry":
    dict(
        aainherits = "Numenorean",
        accuracy = 12,
        final = True,
        health = 33,
        name = "Numenorean Cavalry",
        power = 13,
        value = 1550
    ),
    "NumenoreanSpear":
    dict(
        aainherits = "Numenorean",
        accuracy = 11,
        damage_type = "stab",
        final = True,
        name = "Numenorean Spearman",
        power = 11,
        value = 890
    ),
    "NumenoreanSword":
    dict(
        aainherits = "Numenorean",
        final = True,
        name = "Numenorean Swordsman",
        value = 750
    ),
    "Orc":
    dict(
        aainherits = "Monster",
        accuracy = 3,
        armor = 11,
        final = False,
        health = 7,
        name = "Orcs"
    ),
    "RingWraithCaptain":
    dict(
        aainherits = "Ringwraith",
        accuracy = 17,
        armor = 18,
        attacks = 3,
        final = True,
        health = 63,
        name = "Witch-King of Angmar",
        power = 17,
        value = 13000
    ),
    "Ringwraith":
    dict(
        aainherits = "Monster",
        accuracy = 13,
        armor = 17,
        attacks = 2,
        damage_type = "necrotic",
        final = False,
        health = 28,
        name = "Ringwraith",
        power = 10,
        resist = [
            "smash",
            "stab",
            "slash"
        ]
    ),
    "Rohirrim":
    dict(
        aainherits = "Eorlingas",
        final = True,
        name = "Rohirrim Cavalry",
        value = 290
    ),
    "RohirrimCaptain":
    dict(
        aainherits = "Eorlingas",
        accuracy = 9,
        armor = 16,
        attacks = 2,
        final = True,
        health = 38,
        name = "Rohirrim Captain",
        value = 1200
    ),
    "Eorlingas":
    dict(
        aainherits = "Monster",
        accuracy = 6,
        armor = 13,
        final = False,
        health = 12,
        name = "Eorlingas",
        power = 9
    ),
    "Troll":
    dict(
        aainherits = "Monster",
        accuracy = 8,
        armor = 11,
        attacks = 2,
        damage_type = "smash",
        final = False,
        health = 45,
        name = "Trolls",
        power = 12
    ),
    "TrollCaptain":
    dict(
        aainherits = "Troll",
        accuracy = 9,
        armor = 13,
        attacks = 2,
        final = True,
        health = 100,
        name = "Troll King",
        power = 20,
        value = 3900
    ),
    "Troops":
    dict(
        aainherits = "Monster",
        final = False,
        name = "Troops"
    ),
    "UrukHai":
    dict(
        aainherits = "Orc",
        accuracy = 5,
        armor = 14,
        final = False,
        health = 9,
        name = "Uruk Hai",
        power = 7
    ),
    "UrukHaiCaptain":
    dict(
        aainherits = "UrukHai",
        accuracy = 9,
        armor = 16,
        attacks = 2,
        final = True,
        health = 24,
        name = "Uruk Hai Captain",
        power = 6,
        value = 590
    ),
    "UrukHaiCrossbow":
    dict(
        aainherits = "UrukHai",
        accuracy = 3,
        armor = 12,
        damage_type = "stab",
        final = True,
        health = 6,
        name = "Uruk Hai Crossbowman",
        power = 5,
        ranged = True,
        value = 120
    ),
    "UrukHaiSpear":
    dict(
        aainherits = "UrukHai",
        accuracy = 6,
        damage_type = "stab",
        final = True,
        name = "Uruk Hai Spearman",
        power = 8,
        value = 230
    ),
    "UrukHaiSword":
    dict(
        aainherits = "UrukHai",
        final = True,
        name = "Uruk Hai Swordsman",
        value = 180
    ),
    "UrukHaiWarg":
    dict(
        aainherits = "UrukHai",
        accuracy = 10,
        armor = 13,
        final = True,
        health = 25,
        name = "Uruk Hai Warg Rider",
        power = 15,
        value = 1050
    ),
    "VolcanoDwarf":
    dict(
        aainherits = "Dwarf",
        damage_type = "fire",
        final = False,
        name = "Volcano Dwarves",
        power = 10,
        resist = [
            "fire"
        ]
    ),
    "VolcanoDwarfBroadsword":
    dict(
        aainherits = "VolcanoDwarf",
        damage_type = "fire",
        final = True,
        name = "Volcano Dwarf Berserker",
        value = 400
    ),
    "VolcanoDwarfCaptain":
    dict(
        aainherits = "VolcanoDwarf",
        accuracy = 9,
        armor = 15,
        attacks = 2,
        damage_type = "fire",
        final = True,
        health = 30,
        name = "Volcano Dwarf Captain",
        power = 15,
        value = 1250
    ),
    "WoodElf":
    dict(
        aainherits = "Elf",
        accuracy = 9,
        final = False,
        name = "Wood Elves",
        ranged = True
    ),
    "WoodElfBow":
    dict(
        aainherits = "WoodElf",
        armor = 12,
        damage_type = "stab",
        final = True,
        health = 10,
        name = "Wood Elf Archer",
        power = 5,
        value = 300
    ),
    "WoodElfCaptain":
    dict(
        aainherits = "WoodElf",
        accuracy = 15,
        attacks = 3,
        final = True,
        health = 18,
        name = "Wood Elf Captain",
        power = 7,
        value = 3120
    ),
    "WoodElfSwords":
    dict(
        aainherits = "WoodElf",
        armor = 14,
        final = True,
        name = "Wood Elf Dual Swordsman",
        ranged = False,
        value = 320
    )
}

import json

with open('creatures.json', 'w') as f:
    json.dump(creatures, f, indent=2, sort_keys=True)

    