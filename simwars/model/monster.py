from simwars.model.ability_progression import get_synergy_bonus
from simwars.model.levels import level_up
import unicodedata

def remove_accents(text):
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))

class Monster:
    def __init__(self, data: dict):
        self.inherits = data["aainherits"]
        self.name = data["name"]
        self.raw_value = data["value"]
        self.value = round(data["value"], -1)
        self.armor = data["armor"]
        self.health = data["health"]
        self.max_health = data["health"]
        self.accuracy = data["accuracy"]
        self.power = data["power"]
        self.attacks = data["attacks"]
        self.ranged = data["ranged"]
        self.attack_counter = 0
        self.attacked = data["attacked"]
        self.champion = data["champion"]
        self.damage_type = data["damage_type"]
        self.final = data["final"]
        self.kills = data["kills"]
        self.resist = data["resist"].copy()
        self.weak_to = data["weak_to"].copy()
        self.xp = data["xp"]
        self.level = data["level"]
        self.is_hero = data.get("is_hero", False)
        self.display_name = data.get("display_name", self.name)
        self.abilities = data["abilities"].copy()
        self.stunned = False
        self.max_armor = self.armor
        self.max_accuracy = self.accuracy
        self.max_power = self.power
        self.chained = False
        self.first = False
        self.reincarnated = False
        self.stunned_duration = 0
        self.base_name = data.get("base_name", data["name"])
        self.total_kills = 0
        self.synergies = get_synergy_bonus(self)
        if self.xp == 0:
            for _x in range(self.level - 1):
                level_up(self, 1)

    def __repr__(self):
        return self.display_name if self.display_name else self.name

    def gain_xp(self, amount, num_unit):
        self.xp += amount

        # simple leveling curve
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            level_up(self, num_unit)

    def xp_to_next(self):
        return (
            21 * (self.level**2)
            + 48 * self.level
            + 70
            + (self.value / 45)
            + self.abilities.get("cleave", 0) * 55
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
            "xp": self.xp,
            "level": self.level,
            "abilities": self.abilities,
            "display_name": self.display_name,
            "base_name": remove_accents(self.base_name),
        }