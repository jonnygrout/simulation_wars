from collections import Counter, defaultdict
import random
from simwars.model.monster import Monster
from simwars.model.real_creatures import inherit, cre_dict, HEROES_LONG
from simwars.paths import SOUND_DIR
from simwars.sounds.sound_manager import play_file, current_file

def teamadd(team: set[Monster], cre_num: dict[str:int], full_dict=cre_dict) -> set[Monster]:
    for x in cre_num:
        for _y in range(cre_num[x]):
            team.add(Monster.from_dict(inherit(x, full_dict), x, player_controlled=1))
    return team

def plural(name:str):
    if "man" in name:
        name = name.replace("man", "men")
    else:
        name = name + "s"
    return name

last_kill_index = 0


def summarize_round(
    battle,
    team1,
    team2,
):
    global last_kill_index
    """
    Creates cinematic narration for a battle round.

    PARAMETERS
    ----------
    rond : int
        Current round number

    team1/team2 : sets
        Alive units after the round

    team1.dead/team2.dead : sets
        Units killed this round

    damage_events : list[dict]
        Optional combat events gathered during attacks

        Example event:
        {
            "attacker": attacker,
            "defender": defender,
            "damage": 12,
            "crit": True,
            "ability": "cleave"
        }

    round_logs : defaultdict(list)
        Your existing narration storage
    """
    rond = battle.round_num
    damage_events = battle.damage_events
    round_logs = battle.round_logs
    random_stuff = battle.random_stuff
    events = []

    # -------------------------------------------------
    # LARGE KILL EVENTS
    # -------------------------------------------------

    def group_kills(dead_units):
        counts = Counter(x.name for x in dead_units)
        return counts

    t1_losses = group_kills(team1.dead)
    t2_losses = group_kills(team2.dead)

    for name, count in t1_losses.items():
        if count >= 5:
            events.append(f"{count} {plural(name)} are cut down in brutal fighting.")

    for name, count in t2_losses.items():
        if count >= 5:
            events.append(f"{count} {plural(name)} fall beneath the assault.")

    # -------------------------------------------------
    # ARCHER VOLLEYS
    # -------------------------------------------------

    ranged_kills = defaultdict(int)

    for e in damage_events:
        attacker = e["attacker"]

        if getattr(attacker, "ranged", False):
            ranged_kills[attacker.name] += int(e.get("kill", False))

    for unit_name, kills in ranged_kills.items():
        if kills >= 4:
            text_options = [
                f"The {plural(unit_name)} unleash a deadly volley, killing {kills} enemies.",
                f"A rain of arrows from the {plural(unit_name)} tears through enemy ranks.",
                f"The {plural(unit_name)} darken the skies with arrows.",
            ]

            events.append(random.choice(text_options))

    # -------------------------------------------------
    # ABILITIES
    # -------------------------------------------------
    for x in events.copy():
        if "!!" in x:
            events.remove(x)
            events.append(x)

    # -------------------------------------------------
    # HEROIC KILL STREAKS
    # -------------------------------------------------

    kill_counter = defaultdict(int)
    new_events = damage_events[last_kill_index:]
    for e in new_events:
        attacker = e["attacker"]

        if e.get("kill", False):
            kill_counter[attacker.display_name] += 1

    for attacker_name, kills in kill_counter.items():
        if kills >= 10:
            events.append(f"{attacker_name} carves through the battlefield, slaying {kills} foes.")
    last_kill_index = len(damage_events)

    # -------------------------------------------------
    # MASSIVE DAMAGE EVENTS
    # -------------------------------------------------

    for e in damage_events:
        if e["damage"] >= 25:
            attacker = e["attacker"]
            defender = e["defender"]

            text = random.choice(
                [
                    f"{attacker.display_name} devastates {defender.display_name} with a crushing blow.",
                    f"{defender.display_name} is nearly destroyed by a massive strike from {attacker.display_name}.",
                    f"{attacker.display_name} lands a catastrophic hit.",
                ]
            )

            events.append(text)

    # -------------------------------------------------
    # SPECIAL ABILITIES
    # -------------------------------------------------

    ability_triggers = defaultdict(int)

    for e in damage_events:
        if e.get("ability"):
            ability_triggers[e["ability"]] += 1

    if ability_triggers["explode"] >= 2:
        events.append("Explosions erupt across the battlefield.")

    if ability_triggers["fear"] >= 3:
        events.append("Terror spreads through the ranks.")

    if ability_triggers["formation_break"] >= 2:
        events.append("Enemy lines collapse under the assault.")

    if ability_triggers["warcry"] >= 1:
        events.append("A mighty warcry rallies nearby warriors.")

    # -------------------------------------------------
    # IMPORTANT DEATHS
    # -------------------------------------------------

    important_keywords = [
        "Captain",
        "King",
        "Nazgul",
        "Witch",
        "Leader",
        "Troll",
        "Oliphaunt",
        "Mumakil",
    ]

    for dead in list(team1.dead) + list(team2.dead):
        if any(k in dead.display_name for k in important_keywords+HEROES_LONG):
            killer = None

            for e in damage_events:
                if e.get("kill") and e["defender"] == dead:
                    killer = e["attacker"]
                    break

            if killer:
                events.append(f"{dead.display_name} is slain by {killer.display_name}!")
            else:
                events.append(f"{dead.display_name} falls in battle!")

    # -------------------------------------------------
    # TEAM COLLAPSE
    # -------------------------------------------------

    if len(team1.units) <= 0.25 * (len(team1.units) + len(team1.dead)):
        events.append("One army teeters on the brink of destruction.")

    if len(team2.units) <= 0.25 * (len(team2.units) + len(team2.dead)):
        events.append("The defenders begin to collapse beneath the assault.")

    # -------------------------------------------------
    # RANDOM THINGS
    # -------------------------------------------------
    if random_stuff:
        random_event(team1, team2)

    # -------------------------------------------------
    # QUIET ROUND HANDLER
    # -------------------------------------------------

    if not events:
        quiet_lines = [
            "The battle rages on.",
            "Steel clashes across the battlefield.",
            "Both sides struggle for ground.",
            "The fighting continues without pause.",
        ]

        events.append(random.choice(quiet_lines))

    # -------------------------------------------------
    # SAVE TO ROUND LOGS
    # -------------------------------------------------

    for e in events[:3]:
        round_logs[rond].append(e)


def split_rounds(total_rounds, summary_lines):
    """
    Evenly splits rounds into grouped ranges.
    Example:
    20 rounds, 5 summaries ->
    [(1,4), (5,8), (9,12), (13,16), (17,20)]
    """

    groups = []

    for i in range(summary_lines):
        start = int(i * total_rounds / summary_lines) + 1
        end = int((i + 1) * total_rounds / summary_lines)

        groups.append((start, end))

    return groups


def narration_line_count(rounds):
    """
    Controls narration density.
    """

    if rounds <= 3:
        return rounds

    return max(3, round(rounds**0.55))


def build_narrative(round_logs, total_rounds):
    global last_kill_index
    """
    Combines many round events into fewer narrative summaries.
    """

    lines = narration_line_count(total_rounds)

    grouped = split_rounds(total_rounds, lines)

    final_lines = []

    for start, end in grouped:
        events = []

        for r in range(start, end + 1):
            events.extend(round_logs.get(r, []))

        if not events:
            continue

        # prioritize important events
        deaths = [x for x in events if "slain" in x or "fallen" in x]
        abilities = [x for x in events if "!!" in x]
        normal = [x for x in events if x not in deaths and x not in abilities]

        chosen = []

        chosen.extend(deaths[:2])
        chosen.extend(abilities[:2])

        remaining = 3 - len(chosen)

        if remaining > 0:
            chosen.extend(random.sample(normal, min(len(normal), remaining)))

        text = " ".join(chosen)

        if start == end:
            final_lines.append(f"Round {start}: {text}")
        else:
            final_lines.append(f"Rounds {start}-{end}: {text}")

    last_kill_index = 0

    return final_lines


def add_event(round_logs, rond, text):
    """
    Safely appends narration events.
    """

    round_logs[rond].append(text)

def random_event(team1, team2):
    # 0.5% chance
    if random.random() < 0.005:
        input("You find buried treasure!")
        team1.gold += random.randint(5000, 30000)
        
    # 0.3% chance
    if random.random() < 0.003 and any(unit.inherits == "MountainDwarf" for unit in team1.units):
        accendant_dwarf = random.choice([unit for unit in team1.units if unit.inherits == "MountainDwarf"])
        input(f"{accendant_dwarf.display_name} has become Durin the Deathless")
        accendant_dwarf.name = "Durin the Deathless"
        accendant_dwarf.base_name = "Durin the Deathless"
        accendant_dwarf.display = "Durin the Deathless the Ascended"
        accendant_dwarf.id = "Durin"
        accendant_dwarf.max_health *= 3
        accendant_dwarf.max_armor *= 1.3
        accendant_dwarf.max_power *= 1.3
        accendant_dwarf.xp_multiplier *= 1.9
        abilities = ["unyielding", "formation_break", "warcry", "revenge", "cleave"]
        for x in abilities:
            accendant_dwarf.add_ability(x)
        accendant_dwarf.unique_abilities["Durin_dwarf_king"] = 3
        play_file(SOUND_DIR / "abilities/Durin_wakes.wav")

    # 0.3% chance
    if random.random() < 0.003 and any(unit.inherits == "Eldar" for unit in team1.units):
        accendant_elf = random.choice([unit for unit in team1.units if unit.inherits == "Eldar"])
        input(f"{accendant_elf.display_name} has been blessed by Manwe with great power")
        accendant_elf.display += "Blessed by Manwe"
        accendant_elf.max_health *= 1.3
        accendant_elf.max_attacks += 1
        accendant_elf.xp_multiplier *= 1.3
        abilities = ["reincarnate", "dodge", "double_strike", "execute", "regenerate"]
        for x in abilities:
            accendant_elf.add_ability(x)
        accendant_elf.unique_abilities["Fingolfin_eldar_king"] = 3

    # 0.3% chance
    elif random.random() < 0.003:
        input("The Eagles are comming! the Eagles are comming!")
        team1.units = teamadd(team1.units, {"GreatEagle": 15})
        play_file(SOUND_DIR / "abilities/Eagles.wav", no_overlap=True)

    # 0.3% chance
    elif random.random() < 0.003 and team1.dead:
        chosen = random.choice(list(team1.dead))
        input(f"{chosen.display_name} was favored by the Valar and returned to Middle Earth!")
        chosen.max_health *= 2.5
        chosen.max_accuracy *= 2
        chosen.health = chosen.max_health
        chosen.add_ability("heal_elite", value=2.5, ignore_max=True)
        chosen.add_ability("heal_army", value=3, ignore_max=True)
        chosen.add_ability("reincarnate")
        chosen.name += " Valar-blessed"
        chosen.display_name += " Valar-blessed"
        chosen.xp_multiplier *= 1.5
        team1.dead.remove(chosen)
        team1.units.add(chosen)

    # 1% chance
    elif random.random() < 0.001:
        input("Somewhere, Tom Bombadil is laughing.")

    elif random.random() < 0.01 and any(unit.top_inherits == "Dwarf" for unit in team1.units|team2.units) and any(unit.top_inherits == "Elf" for unit in team1.units|team2.units):
        input("An elf corrected a dwarf's pronunciation.")

    elif random.random() < 0.007 and any(unit.top_inherits == "Dwarf" for unit in team1.units) and any(unit.top_inherits in ["Westron Man", "Southrons"] for unit in team2.units):
        target = random.choice([x for x in team2.units if x.top_inherits in ["Westron Man", "Southrons"]])
        shooter = random.choice([x for x in team1.units if x.top_inherits == "Dwarf"])
        input(f"{shooter.display_name} has a grivence against {target.display_name}, and has decided to settle it the simple way.")
        team2.units.remove(target)
        team2.dead.add(target)
        team2.frontline.discard(target)
        shooter.kills += 1
        shooter.xp_multiplier += 0.2
        gained_levels = random.randint(1, 6)
        for x in range(gained_levels):
            shooter.gain_xp(shooter.xp_to_next(), 1)
        shooter.power *= 1.3
        shooter.add_ability("pierce", 2, ignore_max=True)
        shooter.add_ability("execute", 1.5, ignore_max=True)
        if "Bombastic" not in shooter.display_name:
            shooter.display_name += " The Bombastic"
        play_file(SOUND_DIR / "Gimli'sRevenge.wav")