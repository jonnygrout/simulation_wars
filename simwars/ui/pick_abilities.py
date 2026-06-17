from simwars.data.ability_info import ABILITY_INFO
from simwars.data.synergies import ABILITY_SYNERGIES, missing_synergies


def pick_abilities(ability_values, ability_level, unit_abilities):
    chosen = []
    remaining = ability_level

    while len(chosen) < 2:
        # show ONLY affordable + unpicked abilities
        available = {
            ability: value
            for ability, value in ability_values.items()
            if value <= remaining and ability not in chosen
        }
        available = dict(sorted(available.items()))
        if not available:
            break
        print("\nAvailable abilities:")
        for ability, value in available.items():
            print(f"{ability.replace("_", " "):<20} cost: {value:>5}")

        print(f"\nRemaining points: {remaining}")

        choice = input("Pick an ability (or ? or no or synergies (s)): ").replace(" ", "_")

        if choice in ["synergies", "s"]:
            print("Reachable synergies:")
            formatted = []
            missing_sy = {}
            for synergy in missing_synergies(unit_abilities, ABILITY_SYNERGIES):
                # find owned vs missing
                owned = next(a for a in synergy if a in unit_abilities)
                missing = next(a for a in synergy if a not in unit_abilities)
                if missing in missing_sy:
                    missing_sy[missing] += 1
                else:
                    missing_sy[missing] = 1
                if missing in available:
                    formatted.append(f"{owned.replace("_", " ")}: {missing.replace("_", " ")}")
            for line in sorted(formatted):
                print(f"  {line}")
            if any(True for x in missing_sy if missing_sy[x] > 1):
                print(f"Most repeated: {max(missing_sy, key=missing_sy.get)}")
            choice = input("Pick an ability (or ? or no): ").replace(" ", "_")
        if choice == "?":
            print(ABILITY_INFO)
            continue
        if choice == "no":
            return chosen

        # invalid choice
        if choice not in available:
            print("Invalid or unaffordable ability.")
            continue

        cost = ability_values[choice]

        chosen.append(choice)
        remaining -= cost
        remaining = round(remaining, 1)

        print(f"Selected {choice}. Remaining: {remaining}")

        if remaining <= 0:
            break

    return chosen
