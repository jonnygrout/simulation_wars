import random
from collections import defaultdict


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

    return max(3, round(rounds ** 0.55))


def build_narrative(round_logs, total_rounds):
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

    return final_lines


def add_event(round_logs, rond, text):
    """
    Safely appends narration events.
    """

    round_logs[rond].append(text)