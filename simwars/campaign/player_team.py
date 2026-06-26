from simwars.campaign.gamestages import final_battle
from simwars.paths import DATA_DIR
from simwars.model.nations import nation_buffs, alignment_buffs, GOOD, EVIL
from simwars.model.real_creatures import cre_dict, tier2, tier1
from simwars.model.crea_asbly import crereturn, plural
from simwars.ui.team_ui import team_ui
import json
from simwars.model.team_functions import team_recover, tribes_tension, regular, formation_explanations, formation_dict
import random
import sys
from simwars.campaign.items import item_functions

difficulty_dict = {"0": 0.5, "": 2}

class PlayerTeam:
    units:set
    gold = 0
    difficulty = 2
    hero = 0
    tension_multiplier = 1
    resting = False
    nation = None
    aligned:list
    anti_aligned:list
    formation = None
    name = None
    trigger_ring = True
    keep_elite_ratio=0.9
    keep_chaff_ratio=0.5
    surprised = False
    heal_ratio = 0.7
    type:str
    forbidden:list

    base_gold = 0
    base_difficulty = 0
    base_tension_multiplier = 1
    base_resting = False
    base_formation = None
    base_keep_elite_ratio=0.9
    base_keep_chaff_ratio=0.4
    base_surprised = False
    chokepoint = False

    team_items:list
    location_changes = {}


# Init functions

    def __init__(self, type, set_difficulty=True, set_hero=True, set_nation=True, set_army=True, give_ring=True):
        self.type = type
        self.team_items = []
        self.aligned = []
        self.anti_aligned = []
        self.forbidden = []
        if set_difficulty:
            diff = input("What difficulty do you want: 0: Very Easy, 1: Easy, 2: Medium, 3: Hard, or 4: Very Hard ")
            diff = diff if diff else "2"
            self.difficulty = difficulty_dict.get(diff, int(diff))

        if set_hero:
            self.units = {self.make_hero(round(35000/(self.difficulty*0.7)))}
            self.hero.xp_multiplier -= self.difficulty/8 - 2/8

        if set_nation:
            self.nation = cre_dict[self.hero.inherits]["aainherits"] if cre_dict[self.hero.inherits]["aainherits"] in tier1 else self.hero.inherits
            print(f"You have aligned with {self.nation}, and they will fight willingly.")
            nation_buffs(self.nation)
            self.align()

        if type == "campaign":
            if set_army:
                self.gold = round(6000/self.difficulty)

            if give_ring:
                ring = input(f"Do you want {self.hero.display_name} to bear the Ring of Power (y/n)? ") == "y"
                if ring:
                    self.hero.item = "The One Ring"
                    self.add_item("The One Ring", self.hero)

        self.name = input("Name your army: ")
        if self.name == "saved army":
            self.saved_army()
        elif type == "campaign" and set_army:
            print("\nBuild your starting army:")
            self.spend_gold()

    def __post_init__(self):
        self.base_gold = self.gold
        self.base_difficulty = self.difficulty
        self.base_tension_multiplier = self.tension_multiplier
        self.base_resting = self.resting
        self.base_formation = self.formation
        self.base_keep_elite_ratio=self.keep_elite_ratio
        self.base_keep_chaff_ratio=self.keep_chaff_ratio
        self.base_surprised = self.surprised
        self.base_heal_ratio = self.heal_ratio


# Team items at suff

    @property
    def team_items(self):
        return [x.item for x in self.units if x.item]
    
    @team_items.setter
    def team_items(self, value):
        self._team_items = value


# Stage functions

    def start_stage(self, region_number:int):
        for item in self.team_items:
            for unit in self.units:
                unit.delete_bonus_change(item)
            item_functions[item]["other_powers"](self, region_number)
            item_functions[item]["buff_army"](self)

        # Group tension
        self.resting = input("Would you like to stop your army to rest (y/n)? ") == "y"
        self.surprised = False if not self.resting else random.random() < 0.3
        self.tension_multiplier = self.tension_multiplier + 0.03 if not self.resting else max(self.tension_multiplier - 0.12, 0)

    def end_stage(self):
        self.heal_army()
        tribes_tension(self.units, self.tension_multiplier)


# Region functions

    def start_region(self, forbidden):
        self.forbidden = forbidden

        for unit in self.units:
            unit.delete_bonus_change("formation")
        formation = input("What kind of army arrangement do you want to have: 1: flanking, 2: testudo, 3: wedge, or 4: square (?)? ")
        if formation == "?":
            for form, expl in formation_explanations.items():
                print(f"{form}: {expl}")
            formation = input("What kind of army arrangement do you want to have: 1: flanking, 2: testudo, 3: wedge, or 4: square? ")
        self.formation = formation_dict.get(formation, regular)(self.units)
        self.trigger_ring = True

    def end_region(self, region_number:int, possible_items:list):
        
        self.tension_multiplier *= 0.5

        keep_chaff = self.keep_chaff_ratio
        keep_elite = self.keep_elite_ratio
        keep_chaff -= region_number * 0.038

        # sort by strength (level + value)
        sorted_units = sorted(self.units, key=lambda u: u.level * 120 * u.value / 150 + u.value, reverse=True)

        # top 25% are elites
        elite_ratio = max(0.45 - region_number * (0.08+((self.difficulty-1)/12.5)), 0.04-((self.difficulty-1)/100))
        cutoff = max(1, int(len(sorted_units) * elite_ratio))
        elites = set(sorted_units[:cutoff])
        chaff = set(sorted_units[cutoff:])

        self.units = set()

        # elites mostly transfer
        for u in elites:
            if u.is_hero or (u.health > 0 and random.random() < keep_elite-((self.difficulty-1)/10)):
                self.units.add(u)

        # weak units mostly leave
        for u in chaff:
            if u.health > 0 and random.random() < keep_chaff-((self.difficulty-1)/6):
                self.units.add(u)

        for x in self.units:
            if x.xp_multiplier == 1:
                x.xp_multiplier -= self.difficulty/8 - 2/8

        self.gold *= 1.2

        self.heal_army(True)

        if random.random() < 0.1+region_number/10 and possible_items:
            item = random.choice([x for x in possible_items if x not in self.team_items])
            input(f"You will recive {item}")
            names = {x.name for x in self.units}
            while True:
                unit = input(f"Who do you want to recive the item: {", ".join(sorted(names))}? ")
                try:
                    unit = next(iter(x for x in self.units if x.name == unit and not x.item))
                    break
                except StopIteration:
                    print("Please type in a valid unit.")
            self.add_item(item, unit)



# Constant region helper functions

    def spend_gold(self, allowed:list|None=None):
        if allowed is None:
            allowed = tier2
        print("\n=== SHOP ===")
        self.gold = round(self.gold)
        print(f"You have {self.gold} gold.")
        available_tiers = [x for x in tier2 if x not in self.anti_aligned and x in allowed]
        self.units, remaining_gold = team_ui(
            self.gold, available_tiers, current_team=self.units, nation=self.nation, new_try=False
        )
        print(f"Spent {self.gold - remaining_gold} gold. Remaining: {remaining_gold}")
        self.gold = remaining_gold

    def heal_army(self, complete:bool=False):
        for x in self.units:
            lost = x.max_health - x.health
            x.health += round(lost * (self.heal_ratio if not self.resting else self.heal_ratio+0.2)-self.difficulty/9)
            if complete:
                x.reset_stats(1)

    def set_attack_order(self):
        # ify = input("Would you like to order your units attack (y/n)? ")
        # if ify != "y":
        #     return
        # done = []
        # for x in self.units:
        #     if x.name in done:
        #         continue
        #     done.append(x.name)
        #     value = input(f"Would you like to make the {plural(x.name)} attack earlier (enter a number 0-4 based on how early you want them to attack)? ")
        #     x.front_first = 0 if not value else int(value)
        return None


# Stuff functions

    def add_item(self, item, user):
        user.item = item
        item_functions[item]["buff_user"](user)
        item_functions[item]["buff_army"](self)

    def reward(self, reward, forbidden=None, spend=True):
        if forbidden is None:
            forbidden = []
        print(f"\nYou earned {reward} gold!")
        self.gold += reward
        upkeep_fee = round(
            min(sum([x.value for x in self.units]) ** 0.4 + len(self.units)*1.3, self.gold))
        self.gold -= upkeep_fee
        self.gold = round(round(self.gold*2, -1)/2)
        print(f"You had to pay {upkeep_fee} to maintain your army.")
        print(f"Total gold: {self.gold}")
        if self.gold > 0 and spend:
            spend = input("Spend gold now? (y/n): ")
            if spend.lower() == "y":
                self.spend_gold(list(set(tier2)-set(forbidden)))


# Init helper functions

    def make_hero(self, amount:int):
        input("\nChoose a hero to lead your army")

        while self.type == "campaign":
            hero_set, _cash = team_ui(amount, tier2, new_try=False)
            if len(hero_set) == 1:
                break
            input("Select exactly ONE hero.")

        if self.type == "hero":
            heros = ["Aragorn", "Thorin", "Gandalf"]
            hero = input("Would you like to be 1: Aragorn fighting various monsters in the defense and safty of hobbits" \
"2: Thorin on his quest to retake Erebor" \
"3: Gandalf striving to stop Sauron (with the fellowship)" \
"")
            hero = 3 if not hero else heros[hero-1]
            self.hero = crereturn(hero)


        # pick ONE unit only
        self.hero = next(iter(hero_set))

        self.hero.is_hero = True

        new_name = input(f"Name your hero ({self.hero.name}): ")
        new_name = self.hero.name if not new_name else new_name
        self.hero.name, self.hero.display_name = new_name, new_name

        self.hero.health += max(round(self.hero.health * 0.5-(self.difficulty/10)), 2)
        self.hero.max_health = self.hero.health
        self.hero.xp += 100

        return self.hero



    def align(self):
        self.aligned = "1" if self.hero.inherits in GOOD else "2" if self.hero.inherits in EVIL else "3"
        alignment = input("Choose your alignment: 1: Good, 2: Evil, 3: Neutral ")
        alignment = self.aligned if not alignment else alignment
        alignment = alignment_buffs("Good") if alignment == "1" else alignment_buffs("Evil") if alignment == "2" else ([], [])
        self.aligned, self.anti_aligned = alignment[0], alignment[1]


# Saving functions

    def store_team(self):
        team_dict = [x.to_dict() for x in self.units]
        with open(DATA_DIR / "saved_team.json", "w") as f:
            json.dump(team_dict, f, indent=4)

    def saved_army(self):
        self.units = team_recover()
        skip = input(
            "Saved army loaded. Do you want to skip the campaign and go straight to testing? (y/n): "
        )
        if skip == "y":
            print("Skipping campaign. Starting tests.")
            try:
                final_battle(self.units)
            except Exception:
                self.store_team(self.units)
            self.store_team(self.units)
            sys.exit()