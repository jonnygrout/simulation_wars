from dataclasses import dataclass, field
from simwars.model.ability_progression import get_synergy_bonus
from simwars.model.levels import level_up
import unicodedata


def remove_accents(text):
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))


@dataclass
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
    ranged: bool
    attacked: bool
    champion: bool
    damage_type: str
    final: bool
    kills: int
    resist: dict
    weak_to: dict
    xp: int
    level: int
    abilities: dict

    # optional/default fields
    is_hero: bool = False
    display_name: str = ""
    base_name: str = ""

    # runtime/combat fields
    attack_counter: int = 0
    stunned: bool = False
    chained: bool = False
    first: bool = False
    reincarnated: bool = False
    stunned_duration: int = 0
    total_kills: int = 0
    battle_damage: int = 0

    # derived stats
    max_health: float = field(init=False)
    max_armor: float = field(init=False)
    max_accuracy: float = field(init=False)
    max_power: float = field(init=False)

    synergies: dict = field(init=False)

    def __post_init__(self):

        self.value = round(self.value, -1)

        self.max_health = self.health
        self.max_armor = self.armor
        self.max_accuracy = self.accuracy
        self.max_power = self.power

        if not self.display_name:
            self.display_name = self.name

        if not self.base_name:
            self.base_name = self.name

        self.synergies = get_synergy_bonus(self)

        if self.xp == 0:
            for _ in range(self.level - 1):
                level_up(self, 1)

        self.total_kills = self.kills

    @classmethod
    def from_dict(cls, data: dict):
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
            attacked=data["attacked"],
            champion=data["champion"],
            damage_type=data["damage_type"],
            final=data["final"],
            kills=data["kills"],
            resist=data["resist"].copy(),
            weak_to=data["weak_to"].copy(),
            xp=data["xp"],
            level=data["level"],
            abilities=data["abilities"].copy(),
            is_hero=data.get("is_hero", False),
            display_name=data.get("display_name", data["name"]),
            base_name=data.get("base_name", data["name"]),
        )

    def __hash__(self):
        return id(self)

    def __repr__(self):
        return self.display_name or self.name

    def gain_xp(self, amount, num_unit):
        self.xp += amount

        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            level_up(self, num_unit)

    def xp_to_next(self):
        return (
            32 * (self.level**2.5)
            + 73 * self.level
            + 100
            + (self.value / 60)
            + self.abilities.get("cleave", 0) * 50
            + self.abilities.get("splash", 0) * 50
        )

    def to_dict(self):
        return {
            "aainherits": self.inherits,
            "name": self.name,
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
            "abilities": self.abilities,
            "display_name": self.display_name,
            "base_name": remove_accents(self.base_name),
        }
