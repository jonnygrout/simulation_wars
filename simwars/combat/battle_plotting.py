# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
from collections import defaultdict
import os

def pad(x):
    return int(x * 1.1) + 1

def get_terminal_size():
    size = os.get_terminal_size()
    return size.columns, size.lines

def group_by_name(team):
    groups = defaultdict(list)

    for unit in team:
        groups[unit.name].append(unit)

    return groups


def init_plot_state(team1, team2):

    t1names = sorted({x.name for x in team1})
    t2names = sorted({x.name for x in team2})
    vertical = len(t1names)+len(t2names) >= 15

    state = {
        "t1names": t1names,
        "t2names": t2names,
        "labels": [f"1: {n}" for n in t1names] + [f"2: {n}" for n in t2names],
        "rounds": [],
        "b1hc": [],
        "b2hc": [],
        "b1dc": [],
        "b2dc": [],
        "b1nc": [],
        "b2nc": [],
        "b1adc": [],
        "b2adc": [],
        "b1vc": [],
        "b2vc": [],
        "max_health": 1,
        "max_damage": 1,
        "max_units": 1,
        "max_value": 1,
        "vertical": vertical
    }

    return state


def update_plots(state, team1, team2, t1d, t2d):
    t1names = state["t1names"]
    t2names = state["t2names"]

    team1_groups = group_by_name(team1)
    team2_groups = group_by_name(team2)

    bar_h = [sum(u.health for u in team1_groups[n]) for n in t1names]
    bar_d = [sum(u.power for u in team1_groups[n]) for n in t1names]
    bar_n = [len(team1_groups[n]) for n in t1names]
    bar_v = [sum(u.value for u in team1_groups[n]) for n in t1names]

    bar_h2 = [sum(u.health for u in team2_groups[n]) for n in t2names]
    bar_d2 = [sum(u.power for u in team2_groups[n]) for n in t2names]
    bar_n2 = [len(team2_groups[n]) for n in t2names]
    bar_v2 = [sum(u.value for u in team2_groups[n]) for n in t2names]

    # history
    state["b1hc"].append(sum(bar_h))
    state["b2hc"].append(sum(bar_h2))

    state["b1dc"].append(sum(bar_d))
    state["b2dc"].append(sum(bar_d2))

    state["b1nc"].append(sum(bar_n))
    state["b2nc"].append(sum(bar_n2))

    state["b1adc"].append(sum(x for x in t1d if x is not None))
    state["b2adc"].append(sum(x for x in t2d if x is not None))

    state["b1vc"].append(sum(bar_v))
    state["b2vc"].append(sum(bar_v2))

    state["rounds"].append(len(state["rounds"]) + 1)

    state["max_health"] = max(state["max_health"], max(bar_h, default=0), max(bar_h2, default=0))
    state["max_damage"] = max(state["max_damage"], max(bar_d, default=0), max(bar_d2, default=0))
    state["max_units"] = max(state["max_units"], max(bar_n, default=0), max(bar_n2, default=0))
    state["max_value"] = max(state["max_value"], max(bar_v, default=0), max(bar_v2, default=0))

    # Rendering
    width, height = plt.terminal.size(update=True)

    fig = plt.figure
    fig.clear()
    fig.plot_size(width, height - 2)

    if state["vertical"]:
        fig.subplots(1, 2)
    else:
        fig.subplots(2, 1)

    labels = state["labels"]

    # Health graph
    health_plot = fig.subplot(1, 1)
    markers = (
    [plt.marker("brick", pixel="blue") for _ in bar_h]
    + [plt.marker("brick", pixel="red") for _ in bar_h2]
)
    health_plot.draw(
        health_plot.bar(
            labels,
            bar_h + bar_h2,
            orientation="horizontal",
            marker=markers,
            width=0.2,
        )
    )

    health_plot.ruler("x").lim(0, pad(state["max_health"]))
    health_plot.title("Health")

    # Number graph
    if state["vertical"]:
        number_plot = fig.subplot(1, 2)
    else:
        number_plot = fig.subplot(2, 1)
    markers = (
        [plt.marker("brick", pixel="blue") for _ in bar_n]
        + [plt.marker("brick", pixel="red") for _ in bar_n2]
    )
    number_plot.draw(
        number_plot.bar(
            labels,
            bar_n + bar_n2,
            orientation="horizontal",
            marker=markers,
            width=0.2,
        )
    )

    number_plot.ruler("x").lim(0, pad(state["max_units"]))
    number_plot.title("Number")

    plt.terminal.clean()
    fig.show(flush=True)


def final_plots(state):
    fig = plt.figure

    # Reset previous plot data and subplot configuration
    fig.clear()

    r = state["rounds"]

    # Create 2x2 subplot grid
    fig.subplots(2, 2)

    # Health
    sub = fig.subplot(1, 1)
    sub.draw(sub.signal(r, state["b1hc"], marker=plt.marker("brick", pixel="blue")).lines())
    sub.draw(sub.signal(r, state["b2hc"], marker=plt.marker("brick", pixel="red")).lines())
    sub.title("Health")

    # Power
    sub = fig.subplot(1, 2)
    sub.draw(sub.signal(r, state["b1dc"], marker=plt.marker("brick", pixel="blue")).lines())
    sub.draw(sub.signal(r, state["b2dc"], marker=plt.marker("brick", pixel="red")).lines())
    sub.title("Power")

    # Units
    sub = fig.subplot(2, 1)
    sub.draw(sub.signal(r, state["b1nc"], marker=plt.marker("brick", pixel="blue")).lines())
    sub.draw(sub.signal(r, state["b2nc"], marker=plt.marker("brick", pixel="red")).lines())
    sub.title("Units")

    # Damage
    sub = fig.subplot(2, 2)
    sub.draw(sub.signal(r, state["b1adc"], marker=plt.marker("brick", pixel="blue")).lines())
    sub.draw(sub.signal(r, state["b2adc"], marker=plt.marker("brick", pixel="red")).lines())
    sub.title("Damage")

    # Display
    plt.terminal.clean()
    fig.show(flush=True)
