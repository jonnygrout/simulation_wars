from collections import Counter
import statistics


# sort by display_name
def stats(
    winteam: set,
    winteamf: set,
    rond: int,
    table_level: int,
    perc_level: int,
    winteamh: int,
    loseteam: set,
    very_extended: bool=False
):

    def display(name:str):
        new = name.replace(" The Masterful", "")
        new = new.replace(" The Lucky", "")
        new = new.replace(" The Grim", "")
        new = new.replace(" The Giant", "")
        return new

    def tracker(team):
        names = sorted(team, key=lambda x: (x.kills-x.total_kills), reverse=True)
        return Counter(display(x.display_name) for x in names)

    maxname = max(max(len(display(x.display_name)) for x in winteamf | loseteam), 8)

    # --- BASIC INFO ---
    if perc_level >= 1:
        print(f"The winning team still has {len(winteam)} alive out of {len(winteamf)}")

    if perc_level == 2 and winteam:
        ahm = round(statistics.fmean(x.health for x in winteam))
        dhm = round(winteamh / len(winteamf))
        ahs = sum(x.health for x in winteam)
        ahp = round((1 - (ahs / winteamh)) * 100, 1)

        print(f"Average remaining life: {ahm}")
        print(f"Starting average life: {dhm}")
        print(f"Total health lost: {ahp}%")

        print("\nAlive units:")
        counts = tracker(winteam)
        for name, count in counts.items():
            print(f"{name:<{maxname}} : {count}")

        print("\nDead units:")
        counts = tracker([x for x in winteamf if x.health <= 0])
        for name, count in counts.items():
            print(f"{name:<{maxname}} : {count}")

        # FIXED: damage dealt calculation
        print(f"\nBattle lasted {rond} rounds")

        if rond != 0:
            total_enemy_health = sum(x.health for x in loseteam)
            avg_damage = abs(round(total_enemy_health / rond, 1)) if rond > 0 else 0
            print(f"Average damage per round: {avg_damage}")

    # --- SIMPLE TABLE ---
    if table_level == 1:
        header = f"{'Creature':<{maxname}} | LvL | Life | Kills | Battle Kills"
        print(header)
        print("-" * len(header))

        for x in sorted(winteam, key=lambda x: (x.kills-x.total_kills), reverse=True):
            print(f"{display(x.display_name):<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills:>4} | {x.kills-x.total_kills:>12}")
        print("")
        for x in sorted(loseteam, key=lambda x: (x.kills-x.total_kills), reverse=True):
            print(f"{display(x.display_name):<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills:>4} | {x.kills-x.total_kills:>12}")

    # --- ADVANCED TABLE ---
    if table_level == 2:

        def high_tables(team_alive, team_full, dead=False):
            counts = tracker(team_full)
            unit_printout = []

            if very_extended:
                total_damage = sum(u.battle_damage for u in team_full)
                total_value = sum(u.level_value for u in team_full)
                total_health = sum(x.max_health for x in team_full)


            if len(team_full) < 15:
                header = f"{'Creature':<{maxname}} | LvL | Life | Kills | Battle Kills"
                if very_extended:
                    header += " | Battle Score"
                print(header)
                print("-" * len(header))

                for x in sorted(team_alive, key=lambda x: (x.kills-x.total_kills), reverse=True):
                    printout = f"{display(x.display_name):<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills:>4} | {x.kills-x.total_kills:>12}"
                    if very_extended:
                        printout += battle_score([x], total_damage, total_value, total_health)
                    unit_printout.append(printout)

                if not dead:
                    dead_units = [x for x in team_full if x.health <= 0]
                    for x in sorted(dead_units, key=lambda x: (x.kills-x.total_kills), reverse=True):
                        printout = f"{display(x.display_name):<{maxname}} | {x.level:<3} | {round(x.health):>4} | {x.kills:>4} | {x.kills-x.total_kills:>12}"
                        if very_extended:
                            printout += battle_score([x], total_damage, total_value, total_health)
                        unit_printout.append(printout)

                for x in unit_printout:
                    print(x)

            else:
                header = f"{'Creature':<{maxname}} | Number | Avg Life | Total Kills | Avg Kills | Battle Kills | Avg Level"
                if very_extended:
                    header += " | Battle Score"
                print(header)
                print("-" * len(header))

                for name in counts:
                    units = [u for u in team_full if display(u.display_name) == name]
                    avg_life = round(statistics.fmean(u.health for u in units), 1)
                    total_kills = sum(u.kills for u in units)
                    avg_kills = round(statistics.fmean(u.kills for u in units), 2)
                    avg_level = round(statistics.fmean(u.level for u in units))
                    battle_kills = sum((u.kills-u.total_kills) for u in units)
                    printout = f"{name:<{maxname}} | {len(units):^6} | {avg_life:^8} | {total_kills:^11} | {avg_kills:^10} | {battle_kills:^12} | {avg_level:^9}"

                    if very_extended:
                        printout += battle_score(units, total_damage, total_value, total_health)

                    unit_printout.append(printout)

                for line in unit_printout:
                    print(line)

        high_tables(winteam, winteamf)
        print("")
        high_tables(loseteam, loseteam, dead=True)
        print("")

def battle_score(units, total_damage, total_value, total_health):

    units_damage = sum(u.battle_damage for u in units)
    if units_damage < 0:
        input("I'm Broken. l.128 battlestats.py")
    perc_damage = 0 if total_damage == 0 else units_damage/total_damage
    units_lost_health = sum(u.max_health - max(u.health, 0) for u in units)
    perc_lost_health = 0 if total_health == 0 else units_lost_health/total_health
    if units_lost_health > total_health:
        input("I'm Broken. l.133 battlestats.py")
    units_value = sum(u.level_value for u in units)
    perc_value = units_value/total_value
    battle_score = round((perc_damage * (1-perc_lost_health) / perc_value) * 100)
    if perc_lost_health == 0 and perc_damage != 0:
        battle_score = "∞?"
    return f" | {battle_score:^12}"
