from dataclasses import dataclass, field
import json
import random
from simwars.model.ability_progression import get_synergy_bonus
from simwars.model.levels import level_up
import unicodedata
from collections import defaultdict
from simwars.model.real_creatures import cre_dict, HEROES_SHORT
from simwars.campaign.items import item_list
from simwars.paths import DATA_DIR
from simwars.data.ability_info import ALL_ABILITIES
import sys

with open(DATA_DIR / "naming/tags.json") as cre_file:
    tags = json.load(cre_file)

def one(z=1):
    return 1

base_units = {
    "BlackBeast": "Werewolf",
    "BlackNumenorean": "BlackNumenoreanSword",
    "Dunedain": "DunedainBow",
    "Edain": "Edain",
    "Eldar": "HighElfSwords",
    "Ents": "Ent",
    "Eorlingas": "Rohirrim",
    "Goblin": "GoblinSword",
    "Gondorian": "GondorianSword",
    "HighElf": "HighElfSwords",
    "Hobbits": "TookSword",
    "Meteors": "Meteor",
    "MordorOrc": "MordorOrcSword",
    "MountainDwarf": "MountainDwarfAxe",
    "Numenorean": "NumenoreanSword",
    "Ringwraith": "Nazgul",
    "Southrons": "HaradrimSword",
    "Troll": "HillTroll",
    "UrukHai": "UrukHaiSword",
    "VolcanoDwarf": "VolcanoDwarfBroadsword",
    "WildBeasts": "WildBeasts",
    "Wizard": "Wizard",
    "WoodElf": "WoodElfBow",
}
commanding_abilities = ["banner", "shieldwall", "warcry", "heal_army", "formation_break"]
CAVALRY = ["cavalry", "rider", "horse", "knight", "chariot", "mounted", "kataphrakt"]
SPEARMAN = ["spear", "sentinel"]
SWORDSMAN = ["sword", "blade"]
AXEMAN = ["axe"]
PIKEMAN = ["pike"]
CROSSBOWMAN = ["crossbow"]
ARCHER = ["bow", "archer", "yeoman"]
SHIELD = ["shield"]
SIEGE = ["trebuchet", "ballista", "grond", "mumakil", 'meteor', "stone"]

title_short = {" The Grim": " (Gr)", " The Giant": " (Gi)", " The Large": " (Lr)", " The Colossal": " (CO)", " The Lucky": " (Lu)", " The Masterful": " (M)",
               " The Deadly": " (D)", " The Thorned": " (T)", " The Dread": " (Dr)", " The Legend": " (LE)", " The Dragon Reborn": " (DR)"}

def make_stat_block(default= float):
    dictionary = {
        "block": defaultdict(default),
        "formation": defaultdict(default),
        "item": defaultdict(default),
        "location": defaultdict(default),
        "terrain": defaultdict(default),
    }
    for x in item_list:
        dictionary[x] = defaultdict(default)
    return dictionary

def give_titles(unit, chance_multiplier=1):
    if unit.key in HEROES_SHORT:
        chance_multiplier *= 1.15
    if unit.value > 5000:
        chance_multiplier *= 1.1
    if unit.value > 50000:
        chance_multiplier *= 1.1

    if random.random() < 0.02 * chance_multiplier:
        unit.xp_multiplier = random.uniform(3, 6)
        unit.accuracy *= 1.2
        unit.display_name += " The Masterful"

    if random.random() < 0.03 * chance_multiplier:
        unit.add_ability("dodge", 3.5)
        unit.add_ability("disengage", 3.5)
        unit.health *= 1.2
        unit.display_name += " The Lucky"

    if random.random() < 0.015 * chance_multiplier:
        unit.add_ability("revenge", 2)
        unit.add_ability("fortify", 2)
        unit.add_ability("deflect", 2)
        unit.armor *= 1.3
        unit.display_name += " The Grim"

    if random.random() < 0.01 * chance_multiplier:
        size_dict = {" The Large": 0.8, " The Giant": 1, " The Colossal": 2}
        size_chances = [0.6, 0.3, 0.1]
        size = random.choices(list(size_dict.keys()), weights=size_chances)[0]
        mul = size_dict[size]
        unit.add_ability("splash", 1.6*mul)
        unit.add_ability("berserk", 0.8*mul)
        unit.add_ability("crit", 1*mul)
        unit.power *= 1.3*mul
        unit.health *= 1.5*mul
        unit.armor -= unit.armor*0.15*mul
        unit.accuracy -= unit.armor*0.15*mul
        unit.display_name += size

    if random.random() < 0.025 * chance_multiplier:
        unit.power *= 1.15
        unit.add_ability("crit", 3)
        unit.add_ability("charge", 1)
        unit.display_name += " The Deadly"

    if random.random() < 0.015 * chance_multiplier:
        unit.add_ability("thorns", 3)
        unit.health *= 1.25
        unit.display_name += " The Thorned"

    if random.random() < 0.008 * chance_multiplier:
        unit.add_ability("fear", 2)
        unit.add_ability("dread", 1.5)
        unit.add_ability("terror", 3)
        unit.health *= 1.15
        unit.display_name += " The Dread"

    if random.random() < 0.003 * chance_multiplier:
        unit.xp_multiplier = random.uniform(3, 6)
        for x in range(random.randint(2, 5)):
            ability = random.choice(list(ALL_ABILITIES.keys()))
            unit.add_ability(ability, random.randint(3, 7), ignore_max=True)
        unit.health *= 1.3
        unit.armor *= 1.2
        unit.attacks += random.randint(1, 2)
        unit.display_name += " The Legend"

    if random.random() < 0.001 * chance_multiplier:
        unit.attacks += 1
        unit.ranged = True
        unit.accuracy *= 1.3
        unit.add_ability("splash", 5, ignore_max=True)
        unit.damage_type = "fire"
        unit.health *= 2
        unit.display_name += " The Dragon Reborn"

def ab_name(name:str, type:int=0, number:int=1):
    titles = []
    for title in title_short:
        if title in name:
            titles.append(title)
    for title in titles:
        if type == 0 or (number > 30 and len(titles) < 2):
            name = name.replace(title, "")
        if type == 1:
            name = name.replace(title, title_short[title])
    return name

def inherit(creature: str, data: dict[str, dict]) -> dict:
    inher = []
    try:
        if creature not in data:
            print(creature)
        cre = data[creature]
    except KeyError as e:
        print(f"You misspelled {e} (it is on one of your teams)")
        #sys.exit()
    inher.append(cre)
    while True:
        if cre["aainherits"]:
            cre = data[cre["aainherits"]]
            inher.append(cre)
        else:
            break
    inher.reverse()
    cre = {}
    for x in inher:
        cre |= x
    
    return cre

def tagger(unit):
        for tag, units in tags.items():
            if unit.id in units:
                if "heavy" in tag:
                    unit.tags.add("heavy")
                if "light" in tag:
                    unit.tags.add("light")
                if "medium" in tag:
                    unit.tags.add("medium")
                unit.tags.add(tag)
        name = unit.base_name.lower()
        if any(word in name for word in SPEARMAN):
            unit.tags.add("spearman")
        if any(word in name for word in SWORDSMAN):
            unit.tags.add("swordsman")
        if any(word in name for word in AXEMAN):
            unit.tags.add("axeman")
        if any(word in name for word in PIKEMAN):
            unit.tags.add("pikeman")
        if any(word in name for word in CROSSBOWMAN):
            unit.tags.add("crossbowman")
        elif any(word in name for word in ARCHER):
            unit.tags.add("archer")
        if any(word in name for word in CAVALRY):
            if unit.ranged:
                unit.tags.add("ranged cavalry")
            else:
                unit.tags.add("charge cavalry")
        if any(word in name for word in SHIELD):
            unit.tags.add("shieldbearer")
        if unit.inherits in ["Troll", "BlackBeast", "WildBeasts"] or "mumakil" in name:
            unit.tags.add("beast")
        if any(unit._abilities.get(y, 0) >= 1 for y in unit._abilities if y in commanding_abilities) or "captain" in name:
            unit.tags.add("commander")
        if unit.top_inherits in ["Orc", "Elf", "Dwarf", "Westron Man", "Southrons", "Eorlingas", "BlackNumenorean"] and ("Champion" in unit.name or ((unit.value+(unit.level-1)*unit.value/5)*(0.8 if unit.ranged else 1)) > cre_dict[base_units.get(unit.inherits, "Monster")]["value"]*1.85) and unit.value > 120:
            unit.tags.add("elite")
        if unit.is_hero or any(word in unit.base_name for word in HEROES_SHORT):
            unit.tags.add("hero")
        if any(word in name for word in SIEGE):
            unit.tags.add("siege")

def remove_accents(text):
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))

@dataclass(eq=False)
class Monster:
    inherits: str
    name: str
    raw_value: int
    value: int
    armor: float
    health: float
    accuracy: float
    power: float
    attacks: int
    skirmish_accuracy: float
    skirmish_power: float
    skirmish_attacks: float
    skirmisher: bool
    ranged: bool
    speed: int
    attacked: bool
    champion: bool
    damage_type: str
    final: bool
    kills: int
    resist: list
    weak_to: dict
    xp: int
    level: int
    range: int
    # Base abilities are upgraded, given, and modified and re-modified
    base_abilities: dict
    # Unique abilities are ones that come with the character and level with the unit
    unique_abilities: dict
    tags: set
    _abilities: dict
    level_value: float
    id: str
    key: str
    # Temperary abilities are reset every battle
    temp_abilities: dict = field(default_factory=dict)
    stat_changes: dict = field(default_factory=dict)
    stat_mul_changes: dict = field(default_factory=dict)
    ability_mul_changes: dict = field(default_factory=dict)
    ability_changes: dict = field(default_factory=dict)
    item: str = ""
    xp_multiplier: int = 1
    top_inherits: str = ""
    template_unit: bool = False
    player_controlled: int = 0
    level_up_type: str = ""

    # optional/default fields
    is_hero: bool = False
    display_name: str = ""
    base_name: str = ""
    in_block: bool = False
    formation_id: tuple = (None, None)


    # runtime/combat fields
    attack_counter: int = 0
    attack_readiness: int = 0
    attack_ratio: int = 1
    has_attacked: int = 0
    started_turn: bool = False
    stunned: bool = False
    chained: bool = False
    first: bool = False
    reincarnated: bool = False
    stunned_duration: int = 0
    burn_damage: int = 0
    burn_duration: int = 0
    poison_damage: int = 0
    poison_duration: int = 0
    total_kills: int = 0
    battle_damage: int = 0
    next_shift: int = 0
    form: str = ""
    front_first: int = 0
    rounds_on_front: int = 0
    towards_ranged:int = 0
    battle_stat_changes: defaultdict = field(default_factory=lambda: defaultdict(float))
    battle_stat_mul_changes: defaultdict = field(default_factory=lambda: defaultdict(one))
    battle_ability_changes: defaultdict = field(default_factory=lambda: defaultdict(float))
    battle_ability_mul_changes: defaultdict = field(default_factory=lambda: defaultdict(one))
    title: str = ""
    tier: str = ""
    assassinated: int = 0


    # derived stats
    max_health: float = field(init=False)
    max_armor: float = field(init=False)
    max_accuracy: float = field(init=False)
    max_power: float = field(init=False)
    max_attacks: float = field(init=False)

    synergies: dict = field(init=False)


    def __post_init__(self):
        if not self.template_unit:
            self.health = round(random.uniform(self.health*0.9, self.health*1.1))
        if self.player_controlled >= 1:
            self.armor = round(random.uniform(self.armor*0.95, self.armor*1.05), 1)
            self.accuracy = round(random.uniform(self.accuracy*0.95, self.accuracy*1.05), 1)
            self.power = round(random.uniform(self.power*0.95, self.power*1.05), 1)
            self.attacks = round(random.uniform(self.attacks*0.95, self.attacks*1.05), 1)
            self.speed = round(random.uniform(self.speed*0.95, self.speed*1.05), 2)
            self.xp_multiplier = random.uniform(0.7, 1.4)

            if self.ranged:
                self.range = round(random.uniform(self.speed*0.95, self.speed*1.05), 2)

        if self.player_controlled >= 2:
            give_titles(self)

        attacks_add = round(self.attacks % 1, 1)
        if random.random() < attacks_add:
            self.attacks += 1
        self.attacks = round(self.attacks - attacks_add)

        self.value = round(self.value, -1)
        self.top_inherits = cre_dict[self.inherits]["aainherits"] if cre_dict[self.inherits]["aainherits"] != "Monster" else self.inherits
        if self.top_inherits != self.inherits:
            self.top_inherits = cre_dict[self.top_inherits]["aainherits"] if cre_dict[self.top_inherits]["aainherits"] != "Monster" else self.top_inherits

        self.max_health = self.health
        self.max_armor = self.armor
        self.max_accuracy = self.accuracy
        self.max_power = self.power
        self.max_attacks = self.attacks

        if not self.display_name:
            self.display_name = self.name

        if not self.base_name:
            self.base_name = self.name

        self.synergies = get_synergy_bonus(self)

        if self.level != 1:
            for _ in range(self.level - 1):
                level_up(self, 1)

        self.total_kills = self.kills
        tagger(self)

        self.ability_changes = make_stat_block()
        self.ability_mul_changes = make_stat_block(default=one)
        self.stat_changes = make_stat_block()
        self.stat_mul_changes = make_stat_block(default=one)

        if self.ranged and self.range == 0:
            self.range = 2

        self._abilities = self.abilities
        self.level_value = self.value

        if "Oliphaunt" in self.name:
            self.xp_multiplier *= 2


# XP section
    def gain_xp(self, amount, num_unit, auto_choose=False, print_text=True):
        self.xp += amount * self.xp_multiplier

        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            level_up(self, num_unit, num_unit < 500 and print_text, auto_choose)
            tagger(self)
            self.level_value += self.value / 10 + 20 if self.level % 4 != 0 else self.value / 8 + 40

    def xp_to_next(self):
        return (
            26 * round(self.level**2) # higher values decrease high level units
            + 56 * self.level # higher values decrease high and low level units
            + 85 # higher values decrease low level units
            + round(self.value / 90) # higher values increase high value units' levels

            + self._abilities.get("cleave", 0) * 25 # these two are for stopping low level unit farming
            + self._abilities.get("splash", 0) * 25
        )


# Ability section
    @property
    def abilities(self):
        merged = defaultdict(float)

        # base abilities
        for k, v in self.base_abilities.items():
            merged[k] += v

        # temporary abilities
        for k, v in self.temp_abilities.items():
            merged[k] += v

        # unique abilities
        for k, v in self.unique_abilities.items():
            merged[k] += v

        return dict(merged)
    
    @abilities.setter
    def abilities(self, value):
        self.base_abilities = dict(value)

    def add_ability(self, name, value=1, temporary=False, ignore_max=False):
        target = self.temp_abilities if temporary else self.base_abilities

        if value >= 0:
            target[name] = target.get(name, 0) + value
            target[name] = round(target[name], 1) if ignore_max else min(round(target[name], 1), 5)
        else:
            if name in target:
                target[name] = target.get(name, 0) + value
                if target[name] <= 0:
                    del target[name]
                else:
                    target[name] = round(target[name], 1)
        self._abilities = self.abilities



        self._refresh_post_ability_change()

    def _refresh_post_ability_change(self):
        self.synergies = get_synergy_bonus(self)

# Reset section
    def reset_battle_round(self):
        self.attack_counter = round(self.attacks)
        self.has_attacked = 0
        self.attack_ratio = 0
        self.attacked = False
        self.started_turn = False

    def reset_battle_stat(self, max_stat, stat_name, health=False, health_mul=1):
        stat = max_stat + sum(
            x.get(stat_name, 0)
            for x in self.stat_changes.values()
        )

        for bonus in self.stat_mul_changes.values():
            if stat_name in bonus:
                stat *= bonus[stat_name]

        return stat

    def reset_battle_stat_changes(self, regain, complete=False):
        self.armor = self.reset_battle_stat(self.max_armor, "armor")
        self.power = self.reset_battle_stat(self.max_power, "power")
        self.accuracy = self.reset_battle_stat(self.max_accuracy, "accuracy")
        self.attacks = self.reset_battle_stat(self.max_attacks, "attacks")

        lost = self.max_health - self.health
        self.health += round(lost * regain)

        self.health = self.reset_battle_stat(self.max_health, "health", health=self.health)
        self.temp_abilities = {}
        self.chained = False
        self.total_kills = self.kills
        self.battle_damage = 0
        self.rounds_on_front = 0
        self.towards_ranged = 0
        if complete:
            self.reincarnated = False
        


    def delete_bonus_change(self, bonus, perc_delete=1):

        # undo flat stat bonuses
        for stat, amount in self.stat_changes[bonus].items():
            setattr(self, stat, getattr(self, stat) - perc_delete*amount)
            self.stat_changes[bonus][stat] -= perc_delete*amount

        for stat, mul_amount in self.stat_mul_changes[bonus].items():
            setattr(
                self,
                stat,
                getattr(self, stat) / (1+(mul_amount-1)*perc_delete)
            )
            self.stat_mul_changes[bonus][stat] -= (mul_amount-1)*perc_delete

        # undo flat ability bonuses
        for ability, amount in self.ability_changes[bonus].items():
            self.base_abilities[ability] -= amount*perc_delete
            self.ability_changes[bonus][ability] -= amount*perc_delete
            if self.base_abilities[ability] <= 0:
                del self.base_abilities[ability]

        for ability, mul_amount in self.ability_mul_changes[bonus].items():
            self.base_abilities[ability] = self.base_abilities[ability]/(1+(mul_amount-1)*perc_delete)
            self.base_abilities[ability] = round(self.base_abilities[ability], 1)
            self.ability_mul_changes[bonus][ability] -= (mul_amount-1)*perc_delete
            if self.base_abilities[ability] <= 0:
                del self.base_abilities[ability]

        # self.stat_changes[bonus] = defaultdict(float)
        # self.ability_changes[bonus] = defaultdict(float)
        # self.stat_mul_changes[bonus] = defaultdict(one)
        # self.ability_mul_changes[bonus] = defaultdict(one)


# Dictionary section
    def copy(self, number, copy_xp=False, copy_exact=False):
        '''Returns a list of copies of the creature.'''
        copies = []
        attr_list = ["power", "accuracy", "health", "armor", "xp", "level", "abilities", "xp_multiplier", "name", "display_name", "level_value"]
        for iteration in range(number):
            new_copy = Monster.from_dict(inherit(self.key, cre_dict), self.key, template_unit=True)
            if copy_exact:
                for attr in attr_list:
                    new_copy.__setattr__(attr, self.__getattribute__(attr))
            elif copy_xp:
                new_copy.gain_xp(self.xp, 1)
            copies.append(new_copy)
        return copies

    @classmethod
    def from_dict(cls, data: dict, id:str, template_unit=False, player_controlled=0):
        top_inherits = cre_dict[data["aainherits"]]["aainherits"] if cre_dict[data["aainherits"]]["aainherits"] != "Monster" else data["aainherits"]
        if top_inherits != data["aainherits"]:
            top_inherits = cre_dict[top_inherits]["aainherits"] if cre_dict[top_inherits]["aainherits"] != "Monster" else top_inherits
        return cls(
            inherits=data["aainherits"],
            name=data["name"],
            raw_value=data["value"],
            value=data["value"],
            armor=data["armor"],
            health=data["health"],
            accuracy=data["accuracy"],
            power=data["power"],
            attacks=data["attacks"],
            ranged=data["ranged"],
            champion=data["champion"],
            speed=data["speed"],
            damage_type=data["damage_type"],
            skirmish_accuracy=data.get("skirmish_accuracy", 0),
            skirmish_power=data.get("skirmish_power", 0),
            skirmish_attacks=data.get("skirmish_attacks", 0),
            skirmisher=data.get("skirmisher", 0),
            range=data.get("range", 0),
            final=data["final"],
            kills=data["kills"],
            resist=data["resist"].copy(),
            weak_to=data["weak_to"].copy(),
            xp=data["xp"],
            level=data["level"],
            attacked=False,
            base_abilities=data["abilities"].copy(),
            unique_abilities={ability_name: 1 for ability_name in ALL_ABILITIES if id in ability_name or data["aainherits"] in ability_name or top_inherits in ability_name},
            is_hero=data.get("is_hero", False),
            display_name=data.get("display_name", data["name"]),
            base_name=data.get("base_name", data["name"]),
            tags=set(data.get("tags", []).copy()),
            front_first=data.get("front_first", 0),
            template_unit=template_unit,
            player_controlled=player_controlled,
            item=data.get("item", None),
            _abilities=dict(),
            level_value=data.get("value"),
            id=id,
            key=id
        )

    def to_dict(self):
        return {
            "aainherits": self.inherits,
            "name": self.name,
            "base_name": self.base_name,
            "value": self.value,
            "armor": self.max_armor,
            "health": self.max_health,
            "accuracy": self.max_accuracy,
            "power": self.max_power,
            "attacks": self.attacks,
            "ranged": self.ranged,
            "attack_counter": 0,
            "attacked": False,
            "champion": self.champion,
            "damage_type": self.damage_type,
            "is_hero": self.is_hero,
            "final": self.final,
            "kills": self.kills,
            "resist": self.resist,
            "weak_to": self.weak_to,
            "xp": 1,
            "level": self.level,
            "abilities": self.base_abilities,
            "display_name": self.display_name,
            "tags": list(self.tags),
            "front_first": self.front_first,
            "template_unit": self.template_unit,
            "player_controlled": self.player_controlled,
            "speed": self.speed,
            "range": self.range,
            "item": self.item,
            "_abilities":dict(),
            "level_value": self.level_value,
            "id": self.id
        }

# Other section
    def __repr__(self):
        return self.display_name or self.name
