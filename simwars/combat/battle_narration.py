from collections import Counter, defaultdict
import random

def plural(name:str):
    if "man" in name:
        name = name.replace("man", "men")
    else:
        name = name + "s"
    return name

last_kill_index = 0
HEROES = [
    "Húrin Thalion Lord of Dor-lómin",
    "Túrin Turambar Lord of Dor-Cúarthol",
    "Beleg Strongbow",
    "King Fingolfin of the Noldor",
    "Glorfindel Golden-Flower",
    "Gil-galad",
    "Durin the Deathless",
    "Eorl the Young",
    "Helm Hammerhand",
    "Thorin Oakenshield",
    "Witch-King of Angmar",
    "Aragorn Telcontar",
    "Legolas Greenleaf",
    "King Thranduil of Mirkwood",
    "Fangorn",
    "Grond",
    "Rog Lord of the House of the Hammer",
    "Ecthelion Lord of the House of the Fountain",
    "Duilin Lord of the House of the Swallow",
    "Dáin Ironfoot",
    "Ar-Pharazôn the Golden",
    "Elendil the Tall",
    "Gothmog Lieutenant of Morgul",
    "Shelob Ungoliant-spawn"
]

def summarize_round(
    rond: int,
    team1: set,
    team2: set,
    team1_dead: set,
    team2_dead: set,
    damage_events: list,
    round_logs,
):
    global last_kill_index, HEROES
    """
    Creates cinematic narration for a battle round.

    PARAMETERS
    ----------
    rond : int
        Current round number

    team1/team2 : sets
        Alive units after the round

    team1_dead/team2_dead : sets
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

    events = []

    # -------------------------------------------------
    # LARGE KILL EVENTS
    # -------------------------------------------------

    def group_kills(dead_units):
        counts = Counter(x.name for x in dead_units)
        return counts

    t1_losses = group_kills(team1_dead)
    t2_losses = group_kills(team2_dead)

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

    for dead in list(team1_dead) + list(team2_dead):
        if any(k in dead.display_name for k in important_keywords+HEROES):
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

    if len(team1) <= 0.25 * (len(team1) + len(team1_dead)):
        events.append("One army teeters on the brink of destruction.")

    if len(team2) <= 0.25 * (len(team2) + len(team2_dead)):
        events.append("The defenders begin to collapse beneath the assault.")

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
