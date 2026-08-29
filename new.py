import random

working_energies = ["Thermal", "Light", "Electrical", "Sound", "Kinetic"]
potential_energies = ["Chemical", "Nuclear", "Gravitational", "Elastic"]

working_working_combos = {
    "Thermal-Thermal": ("Balancer", "Cool things to make things hot"),
    "Light-Thermal": ("Thakandar's Blood", "Absorb light to make heat"),
    "Electrical-Thermal": ("Coil", "Absorb electricity to make heat"),
    "Sound-Thermal": ("Ember", "Absorb sound to make heat"),
    "Kinetic-Thermal": ("Frictionist", "Absorb kinetic energy to make heat"),

    "Thermal-Light": ("Glow", "Absorb heat to make light"),
    "Light-Light": ("Mirror", "Make darkness to make light"),
    "Electrical-Light": ("Bulb", "Absorb electricity to make light"),
    "Sound-Light": ("Illuminator", "Make silence to make light"),
    "Kinetic-Light": ("Karukan's Bones", "Absorb movement to make light"),

    "Thermal-Electrical": ("Shatterer", "Make cold to make lightning"),
    "Light-Electrical": ("Bolter", "Make darkness to make lightning"),
    "Electrical-Electrical": ("Conductor", "Lessen and increase electricity"),
    "Sound-Electrical": ("Charged", "Make silence to make lightning"),
    "Kinetic-Electrical": ("Generator", "Absorb movement to make lightning"),

    "Thermal-Sound": ("Cracker", "Make cold to make thunder"),
    "Light-Sound": ("Voice of Darkness", "Make darkness to make sound"),
    "Electrical-Sound": ("Thundard", "Use electricity to make sound"),
    "Sound-Sound": ("Echoist", "Decrease sound to increase sound"),
    "Kinetic-Sound": ("Banger", "Decrease movement to make sound"),

    "Thermal-Kinetic": ("Skater", "Make cold to make movement"),
    "Light-Kinetic": ("Ninja", "Make darkness to make movement"),
    "Electrical-Kinetic": ("Motorist", "Use electricity to make movement"),
    "Sound-Kinetic": ("Svakdor's Bones", "Make silence to make movement"),
    "Kinetic-Kinetic": ("Transmitter", "Absorb kinetic energy to make movement"),
}
working_potential_combos = {
    "Thermal-Chemical": ("Chillguard", "Making things cooler to gain energy"),
    "Light-Chemical": ("Domondred's Blood", "Draining light to gain energy"),
    "Electrical-Chemical": ("Zapguard", "Draining electricity to gain energy"),
    "Sound-Chemical": ("Assassin", "Suppressing sound to gain energy"),
    "Kinetic-Chemical": ("Endurer", "Absorbing energy to gain energy"),

    "Thermal-Nuclear": ("Icer", "Draining heat to make nuclear bonds"),
    "Light-Nuclear": ("Rouwlyn's Blood", "Draining light to make atomic bonds"),
    "Electrical-Nuclear": ("Dromlyn's Bones", "Draining electricity to make atomic bonds"),
    "Sound-Nuclear": ("Silencer", "Draining sound to make atomic bonds"),
    "Kinetic-Nuclear": ("Absorber", "Absorbing energy to make atomic bonds"),

    "Thermal-Gravitational": ("Glacier", "Cool things to make yourself heavier"),
    "Light-Gravitational": ("Shadow Binder", "Absorb light to make yourself heavier"),
    "Electrical-Gravitational": ("Grounder", "Absorb electricity to make yourself heavier"),
    "Sound-Gravitational": ("Brooder", "Absorb sound to make yourself heavier"),
    "Kinetic-Gravitational": ("Juggernaut", "Absorb movement to make yourself heavier"),

    "Thermal-Elastic": ("Brittlizer", "Cool things to make things stiffer"),
    "Light-Elastic": ("Dark-Blade", "Absorb light to make things stiffer"),
    "Electrical-Elastic": ("Polarizer", "Absorb electricity to make things stiffer"),
    "Sound-Elastic": ("Tenser", "Absorb sound to make things stiffer"),
    "Kinetic-Elastic": ("Stopper", "Absorb movement to make things stiffer"),
}
potential_potential_combos = {
    "Chemical-Chemical": ("Transferer", "Giving your energy to another"),
    "Nuclear-Chemical": ("Burster", "Breaking atomic bonds to gain energy"),
    "Gravitational-Chemical": ("Courier", "Making yourself lighter to gain energy"),
    "Elastic-Chemical": ("Restorer", "Making things floppy to gain energy"),

    "Chemical-Nuclear": ("Fusionist", "Making atomic bonds with your energy"),
    "Nuclear-Nuclear": ("Transmuter", "Breaking atomic bonds to create atomic bonds"),
    "Gravitational-Nuclear": ("Zar'ark's Bones", "Making yourself light to create atomic bonds"),
    "Elastic-Nuclear": ("Looser", "Making things floppy to create atomic bonds"),

    "Chemical-Gravitational": ("Anchor", "Using your energy to make yourself heavier"),
    "Nuclear-Gravitational": ("Crusher", "Breaking bonds to make yourself heavier"),
    "Gravitational-Gravitational": ("Launcher", "Making things light to make things heavy"),
    "Elastic-Gravitational": ("Collapser", "Making things floppy to increase weight"),

    "Chemical-Elastic": ("Stiffener", "Using your energy to make things stiff"),
    "Nuclear-Elastic": ("Yurian's Bones", "Breaking atomic bonds to make things stiff"),
    "Gravitational-Elastic": ("Vaulter", "Making yourself lighter to make things stiffer"),
    "Elastic-Elastic": ("Stabilizer", "Making things bendy to make other things stiffer"),
}
potential_working_combos = {
    "Chemical-Thermal": ("Flameheart", "Channeling energy from yourself into heat"),
    "Nuclear-Thermal": ("Combuster", "Breaking bonds to create bursts of heat"),
    "Gravitational-Thermal": ("Flame-dropper", "Making yourself physically lighter to create heat"),
    "Elastic-Thermal": ("Melter", "Making things floppy to create heat"),

    "Chemical-Light": ("Puresoul", "Using energy from yourself into light"),
    "Nuclear-Light": ("Flasher", "Breaking atomic bonds to create light"),
    "Gravitational-Light": ("Davian's Bones", "Making yourself lighter to make light"),
    "Elastic-Light": ("Revealer", "Making things floppy to create light"),

    "Chemical-Electrical": ("Shocker", "Using energy from yourself to make electricity"),
    "Nuclear-Electrical": ("Zapper", "Breaking atomic bonds to create electricity"),
    "Gravitational-Electrical": ("Varkin's Ashes", "Making yourself lighter to create electricity"),
    "Elastic-Electrical": ("Spark Bender", "Making things floppy to make electricity"),

    "Chemical-Sound": ("Screamer", "Using your energy to make sound"),
    "Nuclear-Sound": ("Barchandor's Bones", "Breaking atomic bonds to make sound"),
    "Gravitational-Sound": ("Caller", "Making yourself lighter to create sound"),
    "Elastic-Sound": ("Herald", "Making things floppy to create sound"),

    "Chemical-Kinetic": ("Lifter", "Using your energy to make movement"),
    "Nuclear-Kinetic": ("Smasher", "Using atomic energy to make movement"),
    "Gravitational-Kinetic": ("Sprinter", "Making yourself lighter to create movement"),
    "Elastic-Kinetic": ("Slayer", "Making things floppy to create movement"),
}

all_combos = {
    **working_working_combos,
    **working_potential_combos,
    **potential_potential_combos,
    **potential_working_combos,
}

energies = working_energies+potential_energies

channel_in = random.choice(energies)
channel_out = random.choice(energies)

print(f"Channeling type: {channel_in}-{channel_out}")
channel_type = all_combos[f"{channel_in}-{channel_out}"]
print(f"Title: {channel_type[0]}")
print(channel_type[1])