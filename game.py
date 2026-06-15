import simwars.campaign.gamestages as gs
from simwars.paths import DATA_DIR
import simwars.model.nations as ns
from simwars.model.real_creatures import cre_dict, tier2, tier1
import simwars.model.crea_asbly as ca
import json
from simwars.model.team_functions import team_recover, tribes_tension, flanking, testudo, wedge, square, regular, formation_explanations
import random
from simwars.campaign.ring_powers import ring_powers
from simwars.model.army_bonuses import apply_army_bonuses

def set_attack_order(team):
    ify = input("Would you like to order your units attack (y/n)? ")
    ify = True if ify == "y" else False
    if not ify:
        return
    done = []
    for x in team:
        if x.name in done:
            continue
        done.append(x.name)
        value = input(f"Would you like to make the {x.name}s attack earlier (enter a number 0-4 based on how early you want them to attack)? ")
        if value == "":
            value = 0
        else:
            x.front_first = int(value)

def store_team(team):
    team_dict = [x.to_dict() for x in team]
    with open(DATA_DIR / "saved_team.json", "w") as f:
        json.dump(team_dict, f, indent=4)

def align(default:str="3"):
    alignment = input("Choose your alignment: 1: Good, 2: Evil, 3: Neutral ")
    if alignment == "":
        alignment = default
    if alignment == "1":
        print("You have chosen the path of Good.")
        ns.alignment_buffs("Good")
    if alignment == "2":
        print("You have chosen the path of Evil.")
        ns.alignment_buffs("Evil")
    if alignment == "3":
        print("You have chosen neither path.")

def healC(team):
    for x in team:
        x.reset_stats(1)

def carryover_elite(team, stage_number, difficulty, keep_elite_ratio=0.9, keep_chaff_ratio=0.5):
    """
    Keep strong units, lose weak ones.
    """

    keep_chaff_ratio -= stage_number * 0.028
    if not team:
        return team

    # sort by strength (level + value)
    sorted_units = sorted(team, key=lambda u: u.level * 120 * u.value / 150 + u.value, reverse=True)

    # top 25% are elites
    elite_ratio = max(0.50 - stage_number * (0.08+((difficulty-1)/15)), 0.04-((difficulty-1)/100))
    cutoff = max(1, int(len(sorted_units) * elite_ratio))
    elites = set(sorted_units[:cutoff])
    chaff = set(sorted_units[cutoff:])

    new_team = set()

    # elites mostly transfer
    for u in elites:
        if u.is_hero or (u.health > 0 and random.random() < keep_elite_ratio-((difficulty-1)/10)):
            new_team.add(u)

    # weak units mostly leave
    for u in chaff:
        if u.health > 0 and random.random() < keep_chaff_ratio-((difficulty-1)/6):
            new_team.add(u)
    healC(new_team)
    return new_team


def spend_gold(player_team, gold, allowed=None, anti_aligned=None):
    if allowed is None:
        allowed = tier2
    if anti_aligned is None:
        anti_aligned = []
    print("\n=== SHOP ===")
    print(f"You have {gold} gold.")
    available_tiers = [x for x in tier2 if x not in anti_aligned and x in allowed]
    new_units, remaining_gold = ca.team_ui(
        gold, available_tiers, current_team=player_team, nation=ns.nation, only_purchased=True
    )
    spent = gold - remaining_gold
    gold = remaining_gold

    print(f"Spent {spent} gold. Remaining: {gold}")

    player_team |= new_units
    return player_team, gold


def heal_army(team, dif, bonus=False):
    for x in team:
        lost = x.max_health - x.health
        x.health += round(lost * 0.7-dif/8) if not bonus else round(lost * 0.9-dif/8)
    return None


def reward_player(player_team, gold, reward, forbidden=None):
    if forbidden is None:
        forbidden = []
    print(f"\nYou earned {reward} gold!")
    gold += reward
    upkeep_fee = round(
        min(sum([x.value for x in player_team]) ** 0.4 + len(player_team)*1.3, gold)
    )
    gold -= upkeep_fee
    print(f"You had to pay {upkeep_fee} to maintain your army.")
    print(f"Total gold: {gold}")
    if gold > 0:
        spend = input("Spend gold now? (y/n): ")
        if spend.lower() == "y":
            player_team, gold = spend_gold(
                player_team, gold, anti_aligned=ns.anti_alignment, allowed=list(set(tier2)-set(forbidden))
            )

    return player_team, gold


def campaign():
    difficulty = input("What difficulty do you want: 0: Very Easy, 1: Easy, 2: Medium, 3: Hard, or 4: Very Hard ")
    if difficulty == "0":
        difficulty = 0.5
    elif difficulty == "":
        difficulty = 2
    else:
        difficulty = int(difficulty)
    input("\nChoose a hero to lead your army")

    while True:
        hero_set, _cash = ca.team_ui(round(50000/difficulty), tier2)
        if len(hero_set) == 1:
            break
        input("Select exactly ONE hero.")  # bigger budget for hero choice

    # pick ONE unit only
    hero = next(iter(hero_set))

    hero.is_hero = True

    new_name = input(f"Name your hero ({hero.name}): ")
    if new_name == "":
        new_name = hero.name
    if new_name.strip():
        hero.name = new_name
        hero.display_name = new_name

    hero.health += max(round(hero.health * 0.5-(difficulty/10)), 2)
    hero.max_health = hero.health
    player_team = {hero}
    hero.xp += 100
    tension = 1
    stopped = False

    gold = round(6000/difficulty)
    nation = hero.inherits
    if cre_dict[hero.inherits]["aainherits"] in tier1:
        nation = cre_dict[hero.inherits]["aainherits"]
    print(f"You have aligned with {nation}, and they will fight willingly.")
    ns.nation_buffs(nation)

    if hero.inherits in ns.GOOD:
        align("1")
    elif hero.inherits in ns.EVIL:
        align("2")
    else:
        align()

    ring = input("Do you want to bring the ring (y/n)? ")
    ring = True if ring == "y" else False

    team_name = input("Name your army: ")
    if team_name == "saved army":
        player_team = team_recover()
        skip = input(
            "Saved army loaded. Do you want to skip the campaign and go straight to testing? (y/n): "
        )
        if skip.lower() == "y":
            print("Skipping campaign. Starting tests.")
            try:
                gs.final_battle(player_team)
            except Exception:
                store_team(player_team)
            store_team(player_team)
            return
    else:
        print("\nBuild your starting army:")
        player_team, gold = spend_gold(
            player_team, gold, tier2, anti_aligned=ns.anti_alignment
        )

    for region_id, region_name in region_order:
        print(f"\n=== Entering {region_name} ===")
        try:
            set_attack_order(player_team)
            if region_name == "Mirkwood" and all(("Goblin" in x.base_name or x.is_hero) for x in player_team):
                ns.goblin_buffs()

            formation = input("What kind of formation do you want to have: flanking, testudo, wedge, or square (?)? ")
            if formation == "?":
                for x in formation_explanations:
                    print(x)
                formation = input("What kind of formation do you want to have: flanking, testudo, wedge, or square (?)? ")
            formation = formation_dict.get(formation, regular)(player_team)

            region_data = regiondict[region_id]()  # list of (stage_func, text)
            trigger_ring = True
            # running each stage in the region
            for stage_func, text in region_data:

                # print what creatures you are fighting
                input(text)

                # final "you won region" message
                if stage_func is None:
                    break

                # Ring powers
                if (difficulty == 4 or ring) and trigger_ring:
                    gold = ring_powers(player_team, region_id, gold)
                    trigger_ring = False
                else:
                    trigger_ring = True

                # Group tension
                stop = input("Would you like to stop your army to rest (y/n)? ")
                stopped = True if stop == "y" else False
                tension = tension + 0.03 if not stopped else max(tension - 0.12, 0)

                # THIS is the only line that matters
                player_team, gold = stage_func(player_team, gold, reward_player, difficulty, stopped, formation)
                heal_army(player_team, difficulty, stopped)
                tribes_tension(player_team, tension)
            tension *= 0.5
            player_team = carryover_elite(player_team, region_id, difficulty)
        except Exception as e:
            print("An error occurred during the campaign. Ending campaign.")
            store_team(player_team)
            raise e
        store_team(player_team)

    print("\n=== CAMPAIGN COMPLETE ===")
    test = input("Would you like to test your army against pregressively harder battles? (y/n): ")
    if test.lower() == "y":
        try:
            gs.final_battle(player_team)
            store_team(player_team)
        except Exception as e:
            print("An error occurred during the campaign. Ending campaign.")
            store_team(player_team)
            raise e


region_order = [
    (1, "Misty Mountains"),
    (2, "Harad"),
    (3, "Mirkwood"),
    (4, "IsenGuard"),
    (5, "Rohan"),
    (6, "Gondor"),
    (7, "Khazad-dum"),
    (8, "Numenor"),
    (9, "Gondolin"),
    (10, "Mordor"),
]
regiondict = {
    1: gs.Goblin_Town,
    2: gs.Harad,
    3: gs.Mirkwood,
    4: gs.IsenGuard,
    5: gs.Rohan,
    6: gs.Gondor,
    7: gs.Khazad_dum,
    8: gs.Numenor,
    9: gs.Gondolin,
    10: gs.Mordor,
}
battledict = {
    1: gs.Dagarlad,
    2: gs.Dagarlad,
    3: gs.Helms_Deep,
    4: gs.Helms_Deep,
    5: gs.Pelenor_Fields,
    6: gs.Pelenor_Fields,
}
formation_dict = {
    "flanking": flanking,
    "testudo": testudo,
    "wedge": wedge,
    "square": square
}

# ordor easyest to hardest: Misty Mountains, Harad, Mirkwood, IsenGuard, Rohan, Gondor, Khazad-dum, Numenor, Gondolin, Mordor

play_type = int(
    input("What would you like to play? 1: single round, 2: campaign ")
)
if play_type == 1:
    re = int(input("What would you like to fight? 1: country, 2: battle "))
    if re == 1:
        region = int(
            input(
                "Would you like to play? 1: Goblin Town, 2: Harad, 3: Mirkwood, 4: IsenGuard, 5: Rohan, 6: Gondor, 7: Khazad-dum, 8: Numenor, 9: Gondolin, 10: Mordor "
            )
        )
        region_data = regiondict[region]()
        player_team, gold = ca.team_ui(2200 * region, tier2)
        for stage_func, text in region_data:
            input(text)
            # final "you won region" message
            if stage_func is None:
                break
            gold = 0
            player_team, gold = stage_func(player_team, gold, reward_player, 1)
            heal_army(player_team, 1)
    if re == 2:
        battle = int(
            input(
                "What battle and side would you like to fight in, even numbers are good side, odd is bad. Dagarlad: 1, 2. Helm's Deep: 3, 4. Pelenor Fields: 5, 6. "
            )
        )
        battledict[battle](battle % 2, set())
if play_type == 2:
    campaign()
