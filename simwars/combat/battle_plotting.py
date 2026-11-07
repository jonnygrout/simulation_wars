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

    t1names = {x.name for x in team1}
    t2names = {x.name for x in team2}
    vertical = len(t2names | t2names) >= 15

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

    state["max_health"] = max(state["max_health"], max(bar_h), max(bar_h2))
    state["max_damage"] = max(state["max_damage"], max(bar_d), max(bar_d2))
    state["max_units"] = max(state["max_units"], max(bar_n), max(bar_n2))
    state["max_value"] = max(state["max_value"], max(bar_v), max(bar_v2))

    # rendering
    plt.terminal_size()
    width, height = get_terminal_size()
    plt.plot_size(width, height - 3)
    plt.clear_data()
    if state["vertical"]:
        plt.subplots(1, 2)
    else:
        plt.subplots(2, 1)

    labels = state["labels"]

    plt.subplot(1, 1)
    plt.bar(labels, bar_h + bar_h2, orientation="h")
    plt.xlim(0, pad(state["max_health"]))
    plt.title("Health")

    if state["vertical"]:
        plt.subplot(1, 2)
    else:
        plt.subplot(2, 1)
    plt.bar(labels, bar_n + bar_n2, orientation="h")
    plt.xlim(0, pad(state["max_units"]))
    plt.title("Number")

    # plt.subplot(1, 2)
    # plt.bar(labels, bar_d + bar_d2, orientation="h")
    # plt.xlim(0, pad(state["max_damage"]))
    # plt.title("Damage")

    # plt.subplot(2, 2)
    # plt.bar(labels, bar_v + bar_v2, orientation="h")
    # plt.xlim(0, pad(state["max_value"]))
    # plt.title("Value")

    plt.clear_terminal()
    plt.show()


def final_plots(state):

    plt.clear_data()
    plt.subplots(2, 2)

    r = state["rounds"]

    plt.subplot(1, 1)
    plt.plot(r, state["b1hc"])
    plt.plot(r, state["b2hc"])
    plt.title("Health")

    plt.subplot(1, 2)
    plt.plot(r, state["b1dc"])
    plt.plot(r, state["b2dc"])
    plt.title("Power")

    plt.subplot(2, 1)
    plt.plot(r, state["b1nc"])
    plt.plot(r, state["b2nc"])
    plt.title("Units")

    plt.subplot(2, 2)
    plt.plot(r, state["b1adc"])
    plt.plot(r, state["b2adc"])
    plt.title("Damage")

    plt.clear_terminal()
    plt.show()
