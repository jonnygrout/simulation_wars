from simwars.campaign.gamestages import final_battle
from simwars.paths import DATA_DIR
from simwars.model.nations import nation_buffs, alignment_buffs, GOOD, EVIL, buff_past
from simwars.model.real_creatures import cre_dict, tier2, final_creatures_list, units_by_faction
from simwars.model.crea_asbly import crereturn
from simwars.ui.team_ui import team_ui
import json
from simwars.model.team_functions import team_recover, tribes_tension, regular, formation_explanations, formation_dict
import random
import math
import sys
from simwars.campaign.items import item_functions, region_items
from simwars.campaign.campaign_functions import personal_shrine, recruitment, shrine, gamble, rest_stop, shop, relic, merchant, training, scout, units_scout
from simwars.sounds.sound_manager import buy_oliphaunt, pause_background
import simwars.sounds.sound_manager as sound_manager

with open(DATA_DIR / "access_dict.json") as access_dict:
    access_dict = json.load(access_dict)
accessable = [*tier2, "Bombadil"]
side_bonus_dict = {personal_shrine:1, recruitment:1, shrine:1, gamble:1, rest_stop:1, shop:1, relic:1, merchant:1, training:1, scout:1}
better = [shrine, merchant, relic, training, personal_shrine, recruitment, scout]
worse = [shrine, gamble, rest_stop, shop, relic, merchant, training, personal_shrine, scout]

difficulty_dict = {"0": 0.5, "": 2}

class PlayerTeam:
    # units are all the units in the team
    units:set
    # scout_groups are a list of the groups of scouts
    scout_groups: list[set] = []
    gold = 0
    difficulty = 2
    hero = 0
    # tension can cause units to be injured and leave the team.
    tension_multiplier = 1
    resting = False
    nation = None
    audio_level = 0
    aligned:list
    anti_aligned:list
    formation = 1
    name = None
    trigger_ring = True
    keep_elite_ratio=0.9
    keep_chaff_ratio=0.35
    invested = 0
    surprised = False
    heal_ratio = 0.7
    type:str
    forbidden:list
    nation_2:str = None
    in_stronghold:bool = False
    scouting_score:float = 0
    scouting_bonus:float = 1
    sub_armies:list[PlayerTeam]

    base_gold = 0
    ambushing = 0
    base_difficulty = 0
    total_team_kills = 0
    total_team_victories = 0
    total_regions_conquered = 0
    total_team_deaths = 0
    total_gold_earned = 0
    base_tension_multiplier = 1
    base_resting = False
    base_formation = None
    time = 1
    base_keep_elite_ratio=0.93
    region_name="None"
    region_number=0
    base_keep_chaff_ratio=0.4
    base_surprised = False
    chokepoint = False
    # 0.6 from alignment, 0.7 from nation, 0.3 from hero, 0.6 for leveled up units, 0.4 for many units, 0.4 for expensive units
    tier_access = dict.fromkeys(accessable, 0)
    tier_access_temp = dict.fromkeys(accessable, 0)
    allowed_units:list
    scouts_beaten = 0

    team_items:list
    location_changes:dict
    team_value:int = 0
    control_multiplier:float = 1


# Init functions

    def __init__(self, type, set_difficulty=True, set_hero=True, set_nation=True, set_army=True, give_ring=True, set_name=True, extra_cash=0):
        self.sub_armies: list[PlayerTeam] = []
        self.type = type
        self.team_items = []
        self.aligned = []
        self.anti_aligned = []
        self.scout_groups = []
        self.forbidden = []
        if type == "generic":
            set_difficulty, set_hero, set_nation, set_army, give_ring, set_name = False, False, False, False, False, False
            self.move_limit = 1
            self.moved = 0
            self.since_fortress = 0
        if set_difficulty and type != "2_player":
            diff = input("What difficulty do you want: 0: Very Easy, 1: Easy, 2: Medium, 3: Hard, or 4: Very Hard ")
            diff = diff if diff else "2"
            if diff == "test":
                self.set_testing()
                return
            self.difficulty = difficulty_dict.get(diff, float(diff))
        if type == "test":
            self.set_testing()
            return
        if type not in ["2_player", "generic"]:
            audio = input("How much audio do you want(1,2,3)? ")
            try:
                self.audio_level = int(audio)-1
            except Exception:
                self.audio_level = 2
            if self.audio_level >= 2:
                sound_manager.shorter_audio = True


        if set_hero:
            hero_budget = round(100000/(self.difficulty*0.7))
            self.units = {self.make_hero(hero_budget)}
            self.hero.xp_multiplier -= self.difficulty/8 - 2/8
            self.tier_access[self.hero.inherits] += 0.3

        if set_nation:
            self.nation = self.hero.top_inherits
            print(f"You have aligned with the {self.nation}, and they will fight willingly.")
            self.nation_2 = self.hero.inherits
            nation_buffs(self.nation)
            self.align()
            if self.nation in tier2:
                self.tier_access[self.nation] += 0.7
            else:
                for tier in [x for x in tier2 if cre_dict[x]["aainherits"] == self.nation]:
                    self.tier_access[tier] += 0.7

        if type == "campaign":

            self.time = input("How fast do you want battles to go? 1: fast, 2: medium, 3: slow ")
            if self.time == "":
                self.time = 2
            try:
                self.time = float(self.time)
            except Exception:
                self.time = 2
                print("You did not enter a valid option, medium has been chosen.")
            self.time = self.time / 2

            if set_army:
                self.gold = round((8000+extra_cash)/self.difficulty)

            if give_ring:
                ring = input(f"Do you want {self.hero.display_name} to bear the Ring of Power (y/n)? ") == "y"
                if ring:
                    self.hero.item = "The One Ring"
                    self.add_item("The One Ring", self.hero)

        if set_name:
            self.name = input("Name your army: ")
            if self.name == "saved army":
                self.saved_army()
            elif type == "campaign" and set_army:
                print("\nBuild your starting army:")
                self.spend_gold(self.allowed_units)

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
    def control_power(self):
        control = len(self.units)**0.8+20
        for unit in self.units:
            control += round(sum(unit.abilities.get(x, 0) for x in ["banner", "shieldwall", "warcry", "heal_army"])/2)
            if unit.level_value > 400:
                control += max(math.log(unit.level_value)*1.5, 2)
            if unit.is_hero:
                control += max(math.log(unit.level_value)*3, 10)
        return round(control*self.control_multiplier)

    @property
    def allowed_units(self):
        cant = self.forbidden+self.anti_aligned+["HaradrimMumakil"]
        if self.hero.inherits in cant:
            cant.remove(self.hero.inherits)
        can = [x for x in cre_dict if cre_dict[x]["final"] and cre_dict[x]["aainherits"] not in cant]
        for tier in access_dict:
            for unit, access_needed in access_dict[tier].items():
                if self.tier_access_temp[tier] < access_needed and unit in can:
                    can.remove(unit)
        return can

    @property
    def team_items(self):
        return [x.item for x in self.units if x.item]

    @team_items.setter
    def team_items(self, value):
        self._team_items = value


# Stage functions

    def start_stage(self, region_number:int):
        if self.scout_groups:
            if random.random() < len(self.scout_groups)*(1 if len(self.scout_groups[0]) < 10 else 2)*0.08*self.scouting_bonus:
                self.ambushing += 1
        for item in self.team_items:
            for unit in self.units:
                unit.delete_bonus_change(item)
            item_functions[item]["other_powers"](self, region_number)
            item_functions[item]["buff_army"](self)

        # Group tension
        rest = input("Would you like to stop your army to rest (y/n)? ")
        if rest == "pause":
            pause_background()
        self.resting = rest == "y"
        self.surprised = False if not self.resting or self.ambushing else random.random() < 0.3
        self.tension_multiplier = self.tension_multiplier + 0.05 if not self.resting else max(self.tension_multiplier - 0.1, 0)
        self.update_team_value()

        self.update_tier_access()

    def end_stage(self):
        self.total_team_victories += 1
        if self.ambushing > 0:
            self.ambushing -= 1
        self.update_team_stats()
        self.heal_army()
        tribes_tension(self.units, self.tension_multiplier)
        self.unit_interactions()
        if random.random() < 0.7:
            self.random_event()
        self.invested *= 1.3
        self.update_team_value()


# Region functions

    def start_region(self, region_name, forbidden):
        units_scout(self)
        self.region_name = region_name
        self.region_number += 1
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

    def end_region(self, region_number:int, possible_items:list, beaten:list):
        self.units.update([unit for group in self.scout_groups for unit in group])
        self.scout_groups = []
        self.scouting_score = 0
        self.in_stronghold = False
        self.scouts_beaten = 0
        self.tension_multiplier *= 0.8

        keep_chaff = self.keep_chaff_ratio
        keep_elite = self.keep_elite_ratio
        keep_chaff -= region_number * 0.065

        # sort by strength (level + value)
        sorted_units = sorted(self.units, key=lambda u: u.level_value, reverse=True)

        # top % are elites
        elite_ratio = max(0.5 - region_number * (0.1+((self.difficulty-1)/10)), 0.04-((self.difficulty-1)/70))
        cutoff = max(1, int(len(sorted_units) * elite_ratio))
        elites = set(sorted_units[:cutoff])
        chaff = set(sorted_units[cutoff:])

        self.units = set()

        # elites mostly transfer
        for u in elites:
            # 0.1 for every 500 value and for every 8 levels, auto-transfer for being a hero or for having an item
            keeping_bonus = u.value/5000 + u.level/8
            if u.is_hero or (u.health > 0 and random.random() < keep_elite-((self.difficulty-1)/10)+keeping_bonus) or u.item:
                self.units.add(u)

        # weak units mostly leave
        for u in chaff:
            keeping_bonus = u.value/5000 + u.level/8
            if u.is_hero or random.random() < keep_chaff-((self.difficulty-1)/6)+keeping_bonus or u.item:
                self.units.add(u)

        self.gold = round(1.3*self.gold)
        self.invested = round(1.3*self.invested)

        self.heal_army(True)
        self.random_event(better_ones=True)

        if random.random() < 0.1+region_number/8 and possible_items:
            if [x for x in possible_items if x not in self.team_items]:
                item = random.choice([x for x in possible_items if x not in self.team_items])
                input(f"You will recive {item}")
                names = {x.name for x in self.units if not x.item}
                unit = False
                while names:
                    unit = input(f"Who do you want to recive the item: {", ".join(sorted(names))}? ")
                    try:
                        unit = next(iter(sorted([u for u in self.units if u.name == unit], key=lambda x: x.level)))
                        break
                    except StopIteration:
                        print("Please type in a valid unit.")
                if unit:
                    self.add_item(item, unit)

        buff_past(beaten)
        for tier in beaten:
            if tier in self.tier_access:
                self.tier_access[tier] += 0.15



# Constant region helper functions

    def update_tier_access(self):
        self.tier_access_temp = self.tier_access.copy()
        for tier in self.tier_access_temp:
            tier_units = [x for x in self.units if x.inherits == tier]
            if any(x.level >= 3 for x in tier_units):
                self.tier_access_temp[tier] += 0.3
            if any(x.level >= 5 for x in tier_units):
                self.tier_access_temp[tier] += 0.35
            if len(tier_units) >= 20:
                self.tier_access_temp[tier] += 0.25
            if len(tier_units) >= 40:
                self.tier_access_temp[tier] += 0.3
            if sum(x.level_value for x in tier_units if not x.is_hero) >= 30000:
                self.tier_access_temp[tier] += 0.4
            if sum(x.level_value for x in tier_units if not x.is_hero) >= 5000:
                self.tier_access_temp[tier] += 0.15
            if any(x.value >= 1500 for x in tier_units):
                self.tier_access_temp[tier] += 0.4
            if any("hero" in x.tags and not x.is_hero for x in tier_units):
                self.tier_access_temp[tier] += 0.2


    def spend_gold(self, allowed:list|None=None, invested=False, spend_limit=None, return_units=False):
        if allowed is None:
            allowed = self.allowed_units
        if allowed[0] == self.nation:
            print("Wow, you are only allowed to buy units from your nation. That is a very limiting restriction.")
        for thing in allowed:
            if thing in units_by_faction:
                allowed.remove(thing)
                allowed.extend(units_by_faction[thing])

        print("\n=== SHOP ===")
        self.gold = round(self.gold)
        print(f"You have {self.gold} gold.")
        spend = self.gold if not invested else round(self.gold + self.invested)
        if spend_limit:
            spend = min(spend, spend_limit)
        units_bought, remaining_gold = team_ui(
            spend, tier2, current_team=self.units, nation=self.nation, new_try=False, only_purchased=True, forbidden_units=[x for x in final_creatures_list if x not in allowed], give_titles=True, audio_level=self.audio_level
        )
        self.units.update(units_bought)
        print(f"Spent {self.gold - remaining_gold} gold. Remaining: {remaining_gold}")
        self.gold = remaining_gold
        self.invested = 0
        if spend_limit:
            self.gold += max(0, spend-spend_limit)
        if return_units:
            return units_bought

    def heal_army(self, complete:bool=False):
        for x in self.units:
            x.reset_battle_stat_changes((self.heal_ratio if not self.resting else self.heal_ratio+0.3)-self.difficulty/8)
            if complete:
                x.reset_battle_stat_changes(1, complete=True)


# Stuff functions

    def add_item(self, item, user):
        user.item = item
        item_functions[item]["buff_user"](user)
        item_functions[item]["buff_army"](self)

    def reward(self, reward, spend=True):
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
                self.spend_gold(self.allowed_units)


# Init helper functions

    def make_hero(self, amount:int, hero:str=False):
        if hero:
            self.hero = crereturn(hero)
        else:
            input("\nChoose a hero to lead your army")

            while self.type in ["campaign", "2_player"]:
                hero_set, _cash = team_ui(amount, tier2, new_try=False, only_affordable=True, give_titles=True, audio_level=self.audio_level)
                if len(hero_set) == 1:
                    break
                input("Select exactly ONE hero.")
            self.hero = next(iter(hero_set))

            if self.type == "hero":
                heros = ["Aragorn", "Thorin", "Gandalf"]
                herop = input("Would you like to be 1: Aragorn fighting various monsters in the defense and safty of hobbits" \
    "2: Thorin on his quest to retake Erebor" \
    "3: Gandalf striving to stop Sauron (with the fellowship)" \
    "")
                herop = 3 if not herop else heros[hero-1]
                self.hero = crereturn(herop)




        self.hero.is_hero = True
        if not hero:
            new_name = input(f"Name your hero ({self.hero.name}): ")
            new_name = new_name if new_name else self.hero.name
            self.hero.name, self.hero.display_name = new_name, new_name

        self.hero.health += max(round(self.hero.health * 0.5-(self.difficulty/10)), 2)
        self.hero.max_health = self.hero.health
        self.hero.xp += 100

        return self.hero



    def align(self, auto_choose=False):
        self.aligned = "1" if self.hero.inherits in GOOD else "2" if self.hero.inherits in EVIL else "3"
        alignment = input("Choose your alignment: 1: Good, 2: Evil, 3: Neutral ") if not auto_choose else False
        alignment = alignment if alignment else self.aligned
        alignment = alignment_buffs("Good", self.tier_access) if alignment == "1" else alignment_buffs("Evil", self.tier_access) if alignment == "2" else ([], [])
        self.aligned, self.anti_aligned = alignment[0], alignment[1]
        if self.aligned == []:
            for tier, unit_dict in access_dict.items():
                for _unit, access in unit_dict.items():
                    if access > 2.6:
                        access = 2.6
            for tier, access in self.tier_access.items():
                access += 0.2 if tier in GOOD+EVIL else 0.3

# Saving functions

    def update_team_stats(self):
        self.total_team_kills += 0

    def update_team_value(self):
        all_units = self.units
        all_units.update(x for group in self.scout_groups for x in group)
        self.team_value = sum(x.level_value for x in all_units)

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
            # try:
            final_battle(self)
            # except Exception as ex:
            #     print(ex)
            #     self.store_team()
            self.store_team()
            sys.exit()


    def unit_interactions(self):
        # key is the key for the cre_dict for that creature
        unit_names = [x.id for x in self.units]

        if all(elf in unit_names for elf in ["Elladan", "Elrohir"]):
            self.ambushing += 1
            self.scouting_bonus += 0.1
            input("You have combined Elladan and Elrohir, who will scout for you the dangerous roads ahead.")

        if (len([True for z in self.units if "Mumakil" in z.name]) >= 2
            and all("Oliphaunt" not in z.name for z in self.units)):
            self.units.add(crereturn("Mumakil_baby"))
            input("You now have a baby Oliphaunt on your team. Keep him alive, and he might grow up someday.")
            buy_oliphaunt()

        if all(hunter in unit_names for hunter in ["Aragorn", "Legolas", "Thorin"]):
            input("The Three great hunters have gathered together: Elf, Dwarf, and Man.")
            for hunter in ["Aragorn", "Legolas", "Thorin"]:
                hunter = random.choice([unit for unit in self.units if unit.key == hunter])
                hunter.add_ability("orc_hunter")

        if all(men_king in unit_names for men_king in ["Aragorn", "Elendil", "Turin"]):
            input("You have gathered together the three greatest leaders man will every know.")
            for king in ["Aragorn", "Elendil", "Turin"]:
                king = random.choice([unit for unit in self.units if unit.id == king])
                for ability in king.unique_abilities:
                    king.unique_abilities[ability] += 1

        if all(men_king in unit_names for men_king in ["Aragorn", "Gandalf", "Elrond", "Saruman"]):
            input("You have gathered together the White Counsil.")
            for member in ["Aragorn", "Gandalf", "Elrond", "Saruman"]:
                member = random.choice([unit for unit in self.units if unit.id == member])
                for ability in member.unique_abilities:
                    member.unique_abilities[ability] += 1

        if any(True for unit in self.units if unit.id == "Ghan-buri-Ghan"):
            for tier in self.tier_access:
                self.tier_access[tier] += 0.05
            for unit in self.units:
                if unit.xp_multiplier < 1.3:
                    unit.xp_multiplier += 0.06
            if any(unit.is_hero for unit in self.units):
                self.hero = next(iter(unit for unit in self.units if unit.is_hero))
                self.hero.xp_multiplier += 0.05
                if self.hero.health < self.hero.max_health:
                    self.hero.health = min(self.hero.health+3, self.hero.max_health)
            elif any("hero" in unit.tags for unit in self.units):
                hero = next(iter(sorted(self.units, key=lambda x: x.level_value)))
                hero.xp_multiplier += 0.02
                if hero.health < hero.max_health:
                    hero.health = min(hero.health+1, hero.max_health)


        if any(unit.id == "TomBombadil" for unit in self.units):
            for tier in self.tier_access:
                self.tier_access[tier] += 0.12
            for unit in self.units:
                if unit.xp_multiplier < 1.5:
                    unit.xp_multiplier += 0.08
            if any(unit.is_hero for unit in self.units):
                self.hero = next(iter(unit for unit in self.units if unit.is_hero))
                self.hero.xp_multiplier += 0.1
                if self.hero.health < self.hero.max_health:
                    self.hero.health = min(self.hero.health+5, self.hero.max_health)
            elif any("hero" in unit.tags for unit in self.units):
                hero = next(iter(sorted(self.units, key=lambda x: x.level_value)))
                hero.xp_multiplier += 0.07
                hero.max_health += 1
                if hero.health < hero.max_health:
                    hero.health = min(hero.health+3, hero.max_health)
            if any("Oliphaunt" in unit.name for unit in self.units):
                oliphaunt = next(iter(unit for unit in self.units if "Oliphaunt" in unit.name))
                oliphaunt.xp_multiplier += 0.07
                oliphaunt.max_power += 1
                oliphaunt.max_health += 2
                if oliphaunt.health < oliphaunt.max_health:
                    oliphaunt.health = min(oliphaunt.health+5, oliphaunt.max_health)

    def random_event(self, number_of_events=1, better_ones=False, scenario=False, specific_event=None, not_relic=False):
        for event_num in range(number_of_events):
            if specific_event:
                event_func = globals()[specific_event]()
            else:
                event_func = random.choices(worse, weights=[side_bonus_dict[x] for x in worse])[0]
                if better_ones:
                    event_func = random.choices(better, weights=[side_bonus_dict[x] for x in better])[0]
            if event_func != relic:
                event_func(self)
            elif not not_relic:
                event_func(self, region_items[self.region_name])

    def set_testing(self):
        self.difficulty = 2
        self.audio_level = 1
        self.hero = crereturn(random.choice(["Aragorn", "Durin", "Fingolfin", "Gil-galad", "Bard", "Eorl", "Thorin", "Legolas", "Elendil", "Balrog"]), pc=2)
        self.units = {self.hero}
        self.nation = self.hero.top_inherits
        self.nation_2 = self.hero.inherits
        self.time = 2
        self.gold = 8000
        self.hero.item = "The One Ring"
        self.add_item("The One Ring", self.hero)
        nation_buffs(self.nation)
        self.align(auto_choose=True)
        if self.nation in tier2:
            self.tier_access[self.nation] += 0.7
        else:
            for tier in [x for x in tier2 if cre_dict[x]["aainherits"] == self.nation]:
                self.tier_access[tier] += 0.7
