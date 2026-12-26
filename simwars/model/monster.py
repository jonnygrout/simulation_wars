from dataclasses import dataclass, field
import json
import random
from simwars.model.ability_progression import get_synergy_bonus
from simwars.model.levels import level_up
import unicodedata
from collections import defaultdict
from simwars.model.real_creatures import cre_dict, HEROES_SHORT
from simwars.paths import DATA_DIR
from simwars.data.ability_info import ALL_ABILITIES


ITEM_PREFIXES = {
    "The One Ring": "one_ring",
    "Nenya": "nenya",
    "Anduril": "anduril",
    "The Banner of Elendil": "banner_of_elendil",
    "The Dragon-helm of Dor-lomin": "dragon_helm",
    "Glamdring": "glamdring",
    "The Axe of Durin": "axe_of_durin",
    "The Morgul Blade": "morgul_blade",
    "Horn of the Mark": "horn_of_the_mark",
    "White Tree Sapling": "white_tree",
    "Black Serpent Standard": "black_serpent_standard",
    "Gurthang": "gurthang",
    "Dwarven Ring": "dwarven_ring",
    "Lorien Cloak": "lorien_cloak",
    "Shadowfax": "shadowfax",
    "Staff of Saruman": "staff_of_saruman",
    "Ring of Power": "ring_of_power",
    "Palantír": "palantir",
    "Bow of Galadriel": "bow_of_galadriel"
}
item_list = list(ITEM_PREFIXES)

def apply_titles(unit, title_dict, chance_multiplier=0.3, all_abilities=None, specific_add=None):
    """Randomly apply titles and their effects to a unit.

    Args:
        unit: The unit being modified.
        title_dict: Dictionary containing title definitions.
        chance_multiplier: Multiplier applied to each title's chance.
        all_abilities: Dictionary of all available abilities, used for
                       titles with random_abilities.

    Returns:
        list[str]: Names of titles applied.
    """

    if specific_add is None:
        specific_add = []
    if all_abilities is None:
        all_abilities = globals().get("ALL_ABILITIES", {})

    applied_titles = []

    def valuer(value, multiplier=1):
        """Resolve a fixed value or [minimum, maximum] range."""
        if isinstance(value, list):
            minimum, maximum = value
            return round(random.uniform(float(minimum*multiplier), float(maximum*multiplier)), 1)
        return value*multiplier

    def set_unit_attr(unit:Monster, attr, data):
        unit.__setattr__(attr, unit.__getattribute__(attr) if data.get(attr, None) is None else data.get(attr, None))

    def add_stat(stat, amount, multiplier=1):
        setattr(unit, stat, getattr(unit, stat) + amount*multiplier)

    def multiply_stat(stat, multiplier):
        setattr(unit, stat, getattr(unit, stat) * multiplier)

    def add_ability(ability, level, ignore_max=True):
        unit.add_ability(ability, level, ignore_max=ignore_max)

    def apply_title_bonuses(title, info, multiplier=1):
        for stat, amount in info.get("stat_changes_add", {}).items():
            add_stat(stat, valuer(amount, multiplier))

        for stat, mul in info.get("stat_changes_multiply", {}).items():
            multi = valuer(mul, 1)-1
            multi = round(multiplier*multi, 2)
            multiply_stat(stat, 1+multi)

        for ability, level in info.get("abilities", {}).items():
            add_ability(ability, valuer(level, multiplier))

        random_abilities = info.get("random_abilities")
        if random_abilities:
            number = valuer(random_abilities["number"], multiplier)
            for _ in range(round(number)):
                ability = random.choice(list(all_abilities.keys()))
                add_ability(ability, valuer(random_abilities["level"], multiplier), ignore_max=True)

        for attr in ["ranged", "damage_type"]:
            set_unit_attr(unit, attr, info)

        unit.display_name += " " + title
        applied_titles.append(title)

    for title_name, data in title_dict.items():
        if random.random() < data.get("chance")*chance_multiplier or title_name in specific_add or any(fam_title in specific_add for fam_title in data.get("types", [])):
            # Family titles have one shared chance and select a weighted variant.
            if data.get("family", False):
                variants = data["types"]
                variant_weights = data["type_chances"]
                chosen_title = random.choices(
                    list(variants.keys()),
                    weights=variant_weights,
                    k=1)[0] if not any(var in specific_add for var in variants) else next(x for x in variants if x in specific_add)
                multiplier = variants[chosen_title]
                apply_title_bonuses(chosen_title, data, multiplier)
            else:
                apply_title_bonuses(title_name, data)

    return applied_titles

with open(DATA_DIR / "naming/tags.json") as cre_file:
    tags = json.load(cre_file)
with open(DATA_DIR / "titles.json") as cre_file:
    titles = json.load(cre_file)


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
    "BelegostDwarf": "BelegostDwarfBroadsword",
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
title_short = {}
for title, data in titles.items():
    if data.get("family", False):
        for type, short in data.get("types_short", {}).items():
            title_short[" "+type] = " "+short
    else:
        title_short[" "+title] = " "+data.get("short", "(__)")

STAT_KEYS = ("block", "formation", "item", "location", "terrain", *item_list)

def make_stat_block(default=float):
    return {key: defaultdict(default) for key in STAT_KEYS}


def give_titles(unit, chance_multiplier=0.7):
    if unit.key in HEROES_SHORT:
        chance_multiplier *= 1.2
    if unit.value > 5000:
        chance_multiplier *= 1.1
    if unit.value > 50000:
        chance_multiplier *= 1.2
    apply_titles(unit, titles, chance_multiplier)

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

TAGS_BY_UNIT = defaultdict(list)

def tagger(unit):
    if unit.base_name in TAGS_BY_UNIT:
        unit.tags.update(TAGS_BY_UNIT[unit.base_name])
        return
    tags_to_add = set()
    for tag, units in tags.items():
        if unit.id in units:
            if "heavy" in tag:
                tags_to_add.add("heavy")
            if "light" in tag:
                tags_to_add.add("light")
            if "medium" in tag:
                tags_to_add.add("medium")
            tags_to_add.add(tag)
    name = unit.base_name.lower()
    if any(word in name for word in SPEARMAN):
        tags_to_add.add("spearman")
    if any(word in name for word in SWORDSMAN):
        tags_to_add.add("swordsman")
    if any(word in name for word in AXEMAN):
        tags_to_add.add("axeman")
    if any(word in name for word in PIKEMAN):
        tags_to_add.add("pikeman")
    if any(word in name for word in CROSSBOWMAN):
        tags_to_add.add("crossbowman")
    elif any(word in name for word in ARCHER):
        tags_to_add.add("archer")
    if any(word in name for word in CAVALRY):
        if unit.ranged:
            tags_to_add.add("ranged cavalry")
        else:
            tags_to_add.add("charge cavalry")
    if any(word in name for word in SHIELD):
        tags_to_add.add("shieldbearer")
    if unit.inherits in ["Troll", "BlackBeast", "WildBeasts"] or "mumakil" in name:
        tags_to_add.add("beast")
    if any(unit._abilities.get(y, 0) >= 1 for y in unit._abilities if y in commanding_abilities) or "captain" in name:
        tags_to_add.add("commander")
    if unit.top_inherits in ["Orc", "Elf", "Dwarf", "Westron Man", "Southrons", "Eorlingas", "BlackNumenorean"] and ("Champion" in unit.name or ((unit.value+(unit.level-1)*unit.value/5)*(0.8 if unit.ranged else 1)) > cre_dict[base_units.get(unit.inherits, "Monster")]["value"]*1.85) and unit.value > 120:
        tags_to_add.add("elite")
    if unit.is_hero or unit.base_name in HEROES_SHORT:
        tags_to_add.add("hero")
    if any(word in name for word in SIEGE):
        tags_to_add.add("siege")
    TAGS_BY_UNIT[unit.base_name] = tags_to_add
    unit.tags.update(tags_to_add)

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
    flying_damage: int = 0
    flying_duration: int = 0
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
    initiative: float = 0.0
    assassinated: int = 0
    battle_start_health: int = 0
    his_stats: defaultdict = field(default_factory=int)
    targeted_list: list = None
    _abilities_cache = None


    # derived stats
    max_health: float = field(init=False)
    max_armor: float = field(init=False)
    max_accuracy: float = field(init=False)
    max_power: float = field(init=False)
    max_attacks: float = field(init=False)
    

    synergies: dict = field(init=False)


    def __post_init__(self):
        
        self.targeted_list = []
        if not self.template_unit:
            self.health = round(random.uniform(self.health*0.9, self.health*1.1))
        if self.player_controlled >= 1:
            self.armor = round(random.uniform(self.armor*0.95, self.armor*1.05), 1)
            self.accuracy = round(random.uniform(self.accuracy*0.95, self.accuracy*1.05), 1)
            self.power = round(random.uniform(self.power*0.95, self.power*1.05), 1)
            self.attacks = round(random.uniform(self.attacks*0.95, self.attacks*1.05), 1)
            self.speed = round(random.uniform(self.speed*0.95, self.speed*1.05), 2)
            self.xp_multiplier = random.uniform(0.8, 1.3)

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
        if self.base_name == "Szeth":
            self.stormlight = 10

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
        self.his_stats = {"tot_dam_don":0, "tot_dam_rec":0, "tot_fig":0, "bat_his": [], "imp_kil": [], "abi_trg_rnd": []}

        if self.ranged and self.range == 0:
            self.range = 2

        self._abilities = self.abilities
        self.level_value = self.value

        if "Oliphaunt" in self.name:
            self.is_hero = True
            self.xp_multiplier *= 2


# XP section
    def gain_xp(self, amount, num_unit, auto_choose=False, print_text=True):
        self.xp += amount * self.xp_multiplier

        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            level_up(self, num_unit, num_unit < 500 and print_text, auto_choose)
            tagger(self)
            self.level_value += (self.value / 100) * 60 if self.raw_value <= 300 else (self.value / 100) * 20

    def xp_to_next(self):
        return (
            26 * round(self.level**2) # higher values decrease high level units
            + 53 * self.level # higher values decrease high and low level units
            + 85 # higher values decrease low level units
            + round(self.value / 90) # higher values increase high value units' levels

            + self._abilities.get("cleave", 0) * 25 # these two are for stopping low level unit farming
            + self._abilities.get("splash", 0) * 25
        )


    # Ability section
    @property
    def abilities(self):
        if self._abilities_cache is None:
            merged = self.base_abilities.copy()

            for source in (self.temp_abilities, self.unique_abilities):
                for k, v in source.items():
                    merged[k] = merged.get(k, 0) + v

            self._abilities_cache = merged

        return self._abilities_cache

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
        self._abilities_cache = None


        if not temporary:
            self._refresh_post_ability_change()

    def _refresh_post_ability_change(self):
        self.synergies = get_synergy_bonus(self)

# Reset section
    def reset_battle_round(self):
        if self.battle_start_health == 0:
            self.battle_start_health = round(self.health)
        self.attack_counter = round(self.attacks)
        self.has_attacked = 0
        self.attack_ratio = 0
        self.attacked = False
        self.started_turn = False
        self.his_stats["abi_trg_rnd"] = []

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
        self.his_stats["tot_dam_don"] += self.battle_damage
        self.his_stats["tot_dam_rec"] += self.battle_start_health-self.health
        self.his_stats["tot_fig"] += 1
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
        self.next_shift = 0
        self.initiative = 0
        self.battle_start_health = 0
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
            if ability not in self.base_abilities:
                input(f"Problem in monster.py line 559\ncreature: {self.name}\nbonus: {bonus}\nability, amount: {ability} {amount}")
                # broken right after power of fear from one ring? focus?
                continue
            self.base_abilities[ability] -= amount*perc_delete
            self.ability_changes[bonus][ability] -= amount*perc_delete
            if self.base_abilities[ability] <= 0:
                del self.base_abilities[ability]

        if perc_delete == 1:
            self.ability_changes[bonus] = defaultdict(float)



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
        for _iteration in range(number):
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
            form=data["form"],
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
            xp=0,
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
            item=data.get("item"),
            _abilities={},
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
            "_abilities":{},
            "level_value": self.level_value,
            "id": self.id,
            "form": self.form
        }

# Other section
    def __repr__(self):
        return self.display_name or self.name
