# Code Review — Simulation Wars

This is an impressive first big Python project: the scope is real, the design has interesting structure (decorator-registered abilities, faction inheritance via JSON, terminal plots, a Textual UI). The biggest opportunities now are about **strategy** — the kind of things that compound as the project grows. The goal of this review is to flag the patterns that will hurt you the most as you add more abilities, more units, and more scenarios, and to show idiomatic Python alternatives for each.

The order roughly follows impact: bugs first, then architectural simplifications, then idiomatic polish.

---

## 1. Real bugs

### 1a. `stunned` is misspelled — feature silently broken

[simwars/abilities/abilities.py:132](simwars/abilities/abilities.py#L132):
```python
unit.sunned = True   # ← typo, creates a brand new attribute
```
But [simwars/combat/battlesim.py:43](simwars/combat/battlesim.py#L43) reads from the correctly-spelled one:
```python
if defender.stunned:
    dam *= 1.2
```
The +20% damage on stunned defenders never triggers, because the only writer of "stunned" is misspelled "sunned". `Monster.__init__` initializes `self.stunned = False` and nothing else ever sets it.

**Recommendation:** Fix the typo. More importantly, this is exactly the kind of bug that *type hints + a linter* would catch. With `mypy --strict` or even just enabling Pylance's strict mode in VS Code, `unit.sunned = True` would be flagged because `sunned` isn't declared anywhere.

```python
# After fixing, consider dataclass + slots so typos error at runtime:
from dataclasses import dataclass

@dataclass(slots=True)
class Monster:
    health: int
    stunned: bool = False
    # ...

m = Monster(health=10)
m.sunned = True   # AttributeError: 'Monster' object has no attribute 'sunned'
```

### 1b. `stunned_duration` decrement also sets `sunned`, not `stunned`

Same file, same function. The branch `if unit.stunned_duration > 0 and "focus" not in unit.abilities` decrements duration but never actually flags `unit.stunned = True`. So even ignoring the typo, the damage bonus check would be reading a stale value.

### 1c. `damage()` is called *before* `apply_on_hit` runs

[simwars/combat/battlesim.py:77-79](simwars/combat/battlesim.py#L77-L79):
```python
tdamage = damage(attacker, defender)
if attacker.abilities or defender.abilities:
    tdamage, adset, ddset = apply_on_hit(...)
```
`damage()` already applied the `defender.stunned` ×1.2 multiplier, *then* `apply_on_hit` runs (which can include `stun`, which sets `stunned_duration`). So the stun applied this hit only takes effect on the *next* hit — that's probably intentional and fine. Flagging only because it depends on the order, which isn't obvious from the code. A short comment would help.

### 1d. `explode` references `damage` outside the loop

[simwars/abilities/abilities.py:228-235](simwars/abilities/abilities.py#L228-L235):
```python
for x in ctx.friendly_team:
    ...
    damage = 2 + round(explode_level*1.75, 1)
    ...
if damage > 5:   # ← uses the loop variable after the loop; UnboundLocalError if loop didn't run
    add_event(...)
```
If `ctx.friendly_team` is empty, `damage` is never bound. Also, `damage` is constant per call, so computing it inside the loop is wasteful.

```python
damage = 2 + round(explode_level * 1.75, 1)
for x in ctx.friendly_team:
    ...
```

### 1e. Bare `except:` swallows everything (including KeyboardInterrupt)

[simwars/ui/team_ui.py:180-181](simwars/ui/team_ui.py#L180-L181), [ability_tester.py:71-73](ability_tester.py#L71-L73), [chat_ranged_test.py:563-564](chat_ranged_test.py#L563-L564):
```python
try:
    lvl = int(lvl)
except:
    lvl = 1
```
Bare `except` catches `KeyboardInterrupt`, `SystemExit`, and `MemoryError`, which makes the program impossible to Ctrl-C out of. Always catch the specific exception:
```python
try:
    lvl = int(lvl)
except ValueError:
    lvl = 1
```

### 1f. `defender:` ability lookup never finds defender-only abilities

[simwars/abilities/abilities.py:18-26](simwars/abilities/abilities.py#L18-L26):
```python
def ability_runner(attacker, ctx, dict, defender=False, unit=False):
    for ability in attacker.abilities:
        if not defender:
            func = dict.get(ability)
        else:
            func = dict.get(f"defender:{ability}")
```
`attacker.abilities` holds keys like `"deflect"`, but the function is registered under `"defender:deflect"`. So when the defender has `deflect`, the runner correctly looks up `defender:deflect`. **However**, abilities like `defender:reincarnate` only exist as defender variants — `unit.abilities` will contain `"reincarnate"`, not `"defender:reincarnate"`. That works. But this *also* means an attacker who happens to have `deflect` in their abilities still tries to call `ON_ATTACK.get("deflect")`, which is `None`. Fine for now, but it means abilities like `deflect` can never function as attacker abilities. Document this convention, or make the registration explicit:

```python
# Better: explicit role at registration time
@on_attack("pierce", role="attacker")
@on_attack("deflect", role="defender")
```

### 1g. `apply_on_kill` recursion in `splash`/`thorns`/`cleave`

`splash` calls `apply_on_kill` (which runs the killer's on_kill abilities, which may include nothing recursive — fine). But `cleave`'s `apply_on_hit` recursion inside itself is guarded by `is_cleave=True`, which is good. Just make sure all future AoE abilities follow that pattern. Document the invariant: *"On-hit handlers may call apply_on_hit again, but must pass a flag to prevent self-triggering."*

### 1h. `default mutable argument` in `spend_gold`

[game.py:61](game.py#L61):
```python
def spend_gold(player_team, gold, allowed=[], nation=ns.nation, anti_aligned=[]):
```
A default `[]` (or `{}`, or `set()`) is **shared between all calls** — appending to it mutates the default for the next caller. Always use `None`:
```python
def spend_gold(player_team, gold, allowed=None, nation=ns.nation, anti_aligned=None):
    allowed = allowed or []
    anti_aligned = anti_aligned or []
```
Also, `nation=ns.nation` is evaluated once at *function definition time*, so if `ns.nation` later changes, the default never updates. Use a sentinel:
```python
def spend_gold(..., nation=None):
    if nation is None:
        nation = ns.nation
```

### 1i. `stat_ transferer.py` has a space in the filename

[simwars/stat_modifiers/stat_ transferer.py](simwars/stat_modifiers/stat_%20transferer.py). The space makes it unimportable as a module (`from simwars.stat_modifiers import stat_ transferer` is a syntax error). Rename to `stat_transferer.py`.

---

## 2. Tame the global mutable state

You have several module-level mutables that are read and written from many places. This is the single biggest source of "spooky" bugs in Python projects of this size:

- [simwars/model/nations.py:5-7](simwars/model/nations.py#L5-L7) — `nation`, `alignment`, `anti_alignment` (mutated via `global` from `nation_buffs` / `alignment_buffs`, AND nations.py *mutates `rc.cre_dict` in place*, permanently altering creature values).
- [simwars/combat/battleplotting.py:8-9](simwars/combat/battleplotting.py#L8-L9) — `vertical`, `changed_vertical` (mutated inside `update_plots`).
- [simwars/combat/battle_narration.py:4](simwars/combat/battle_narration.py#L4) — `last_kill_index`.
- [simwars/model/levels.py:13](simwars/model/levels.py#L13) — `LEVEL_UP_DEFAULTS` (and `global Heros`, which is never reassigned — read-only globals don't need `global`).

**The nations.py case is the worst** — `nation_buffs()` permanently mutates `cre_dict["UrukHai"]["value"] *= 0.9`, etc. If you run two campaigns in one session, the second one inherits the first's discounts. If you ever load a saved team, the stat values are different from what they were when saved.

**Recommendations:**

1. **Store mutable state inside an object, not the module.** A `GameState` (or `World`) class your `simulate_battle` and `team_ui` accept as a parameter:

```python
@dataclass
class World:
    nation: str = "None"
    alignment: str = "None"
    anti_alignment: list[str] = field(default_factory=list)
    cre_dict: dict = field(default_factory=dict)

def nation_buffs(world: World, nation: str) -> None:
    world.nation = nation
    # apply buffs to world.cre_dict — but ideally NOT by mutating it permanently,
    # instead store a multiplier and apply at lookup time
```

2. **Don't mutate `cre_dict` in place** to apply buffs. Either:
   - Keep a separate `value_modifiers: dict[str, float]` and look up `base_value * modifier`, or
   - Apply the discount at the moment a `Monster` is constructed.

3. **Battleplotting's `vertical` flag**: just compute it inside `init_plot_state()` and stash it in `state`. The "do this once" pattern with a module-level `changed_vertical` flag is exactly what `state` is for.

```python
def init_plot_state(team1, team2):
    name_count = len({x.name for x in team1} | {x.name for x in team2})
    return {"vertical": name_count > 12, ...}
```

4. **`last_kill_index`**: pass it back as part of round state, or store it in the `round_logs` defaultdict. Module-level state means you can't run two battles in parallel or rerun cleanly.

---

## 3. The "too many positional parameters" problem

This is probably the highest-leverage refactor for the whole project. Look at `simulate_battle`:

```python
def simulate_battle(team1:set, team2:set, Narration:bool=False, Surprise:int=0,
                    Sup_team:int=None, Champion=None, stats:bool=True,
                    Sleep:bool=True, xp:int=0, Chokepoint:int=None):
```
…and at `attack`:
```python
def attack(attacker, defender, enemy_front, friendly_front, adset:set, ddset:set,
           ranged: bool, round_logs, rond, damage_events, ranged_size=None, narrate=False):
```
…and `melee_attack` takes **12** parameters, `ranged_team_attack` takes **9**. Then `attack` returns a 3-tuple unpacked by index: `t1d.append(result[0]); t1dead, t2dead = result[1], result[2]`. This is brittle — adding a return field is a refactor through every caller.

### Recommendation: introduce a `BattleState` (and you've already half-done it with `CombatContext`)

```python
from dataclasses import dataclass, field

@dataclass
class BattleState:
    team1: set
    team2: set
    team1_front: set = field(default_factory=set)
    team2_front: set = field(default_factory=set)
    team1_dead: set = field(default_factory=set)
    team2_dead: set = field(default_factory=set)
    round: int = 0
    chokepoint: int | None = None
    narrate: bool = False
    round_logs: dict = field(default_factory=lambda: defaultdict(list))
    damage_events: list = field(default_factory=list)
```

Then `attack(attacker, defender, state)`, `melee_attack(state)`, etc. — three parameters instead of twelve. The state object holds everything, you mutate it where needed, you don't need to return tuples. Adding new state (a new "weather" parameter, say) is a one-line change.

The same applies to `CombatContext`: you've already built it! Push it further — make `BattleState` and `CombatContext` the same idea at different scopes (one per battle, one per attack), and make every helper take only those.

### Bonus: kill the unused parameters

`Surprise`, `Sup_team`, `Champion` in `simulate_battle` are never read inside the function. Either remove them or implement them. Dead parameters are a trap — readers think they matter.

---

## 4. PEP 8 naming conventions

Python has very strong conventions, and your code mixes them in a way that makes it harder to read:

| Convention                        | Should look like      | You have                          |
|-----------------------------------|-----------------------|-----------------------------------|
| Functions / variables / args      | `snake_case`          | `Narration`, `Sleep`, `Chokepoint`, `Sup_team`, `Champion`, `Heros` (also misspelled), `Team_Pick` (class is OK but `team_pick_app` for instance) |
| Classes                           | `PascalCase`          | ✓ `Monster`, `CombatContext`      |
| Constants                         | `UPPER_SNAKE`         | ✓ `ABILITY_INFO`, `LEVEL_UP_DEFAULTS` |
| "Internal-use" helpers            | `_leading_underscore` | not used                          |

**Example:** function parameters should be lowercase. Compare:
```python
# Current
simulate_battle(team1, team2, Narration=True, Sleep=False, Chokepoint=20)

# Conventional
simulate_battle(team1, team2, narrate=True, sleep=False, chokepoint=20)
```
Capitalized keywords look like classes; readers will get confused.

Also: a lot of your variable names are too short to read. `t1d`, `t2d`, `t1dead`, `t2dead`, `ddset`, `adset`, `dteam`, `ateam`, `tdamage`, `rond` (intentional?), `b1hc`, `b2dc`, `b1adc`, `bar_h2`. Pay the few extra characters:

```python
# Current
def attack(attacker, defender, enemy_front, friendly_front, adset, ddset, ...):

# Better
def attack(attacker, defender, enemy_front, friendly_front,
           attacker_dead, defender_dead, ...):
```

You'll thank yourself in a month.

---

## 5. Stop using `is True` / `is False` / `is None` (mostly)

Python convention is to test booleans with truthiness, and only use `is` for `None`:

```python
# Current (battlesim.py, lots of places)
if ranged is False:
if t1a.attacked is False:
if cre_dict[x]["final"] is True:
if attacker.chained is False and ...

# Conventional
if not ranged:
if not t1a.attacked:
if cre_dict[x]["final"]:
if not attacker.chained and ...
```

`is True` works (since `True` is a singleton in CPython), but it's noisy and slower, and looks like you don't trust truthiness. The one exception: `if x is None:` is correct and preferred over `if not x:` when `x` could be `0`, `[]`, `""`, etc.

---

## 6. Don't open the same JSON file every level-up

[simwars/model/levels.py:80-94](simwars/model/levels.py#L80-L94) opens `names.json`, `sirnames.json`, `titles.json` *and* `faction_abilities.json` inside `level_up()`. Every single time a unit levels up. In a battle with 1000 units leveling up many times, that's many thousands of disk reads.

```python
# Current
def level_up(unit, num_unit):
    ...
    with open(DATA_DIR / "faction_abilities.json", "r") as cre_file:
        cant = json.load(cre_file)
    ...
    if unit.level == 20:
        with open(DATA_DIR / "names.json", "r") as cre_file:
            names = json.load(cre_file)
        ...

# Better — load once at module scope
import json
from simwars.paths import DATA_DIR

with open(DATA_DIR / "faction_abilities.json") as f:
    FACTION_ABILITIES = json.load(f)
with open(DATA_DIR / "names.json") as f:
    HERO_NAMES = json.load(f)
# ...

def level_up(unit, num_unit):
    ...
    cant_pick = FACTION_ABILITIES[unit.inherits]
```

(You already do this correctly in [simwars/model/real_creatures.py:4-5](simwars/model/real_creatures.py#L4-L5).)

---

## 7. `game.py` runs top-level code on import

[game.py:193-213](game.py#L193-L213):
```python
play_type = int(input("would you like to 1: play a single round, or 2: a campain? respond with a number "))
if play_type == 1:
    ...
```
This runs the moment something imports `game`. Convention is:

```python
def main():
    play_type = int(input("..."))
    if play_type == 1:
        ...

if __name__ == "__main__":
    main()
```

The benefit isn't just style — it means `import game` for tests, REPL exploration, or refactoring won't prompt the user.

---

## 8. Don't define classes/functions inside other functions (when there's no closure reason)

[simwars/ui/team_ui.py:18](simwars/ui/team_ui.py#L18) defines `team_ui()` as a function… inside which it defines `Team_Pick(App)`… inside which methods reference `tot_value`, `tier2`, `current_team`, etc. from the enclosing scope. The class also defines methods like `format_abilities`, `is_affordable`, `add_cretures` as *closures over module-level imports*.

This makes the file 800+ lines for what's really a "200-line class + some helpers". Each call to `team_ui()` re-defines the class.

**Recommendation:** Make `Team_Pick` a top-level class, lift the helpers out to module functions, and have `team_ui` just instantiate and run:

```python
# team_ui.py (module level)

def _get_faction_color(cre_key): ...
def _team_to_counts(team_set): ...
def _add_creatures(cre, num, tot, cur, team): ...

class TeamPickApp(App):
    CSS_PATH = "team.tcss"
    BINDINGS = [...]

    def __init__(self, tot_value, current_team=None, tier2=None, nation="None"):
        super().__init__()
        self.tot_val = tot_value
        ...

    def compose(self): ...
    # all your methods

def team_ui(tot_value, tier2, current_team=None, nation="None"):
    app = TeamPickApp(tot_value, current_team=current_team, tier2=tier2, nation=nation)
    result = app.run()
    ...
    return final_team, remaining_gold
```

---

## 9. Code duplication: `teamadd`, `crereturn`

You have **identical** `teamadd()` and `crereturn()` implementations in both [simwars/model/crea_asbly.py:7-19](simwars/model/crea_asbly.py#L7-L19) and [simwars/ui/team_ui.py:56-89](simwars/ui/team_ui.py#L56-L89). Pick one, import it everywhere else. Future-you will edit one and forget the other.

```python
# In simwars/model/crea_asbly.py
def teamadd(team: set, cre_num: dict, full_dict=None) -> set:
    full_dict = full_dict or cre_dict
    ...

# In simwars/ui/team_ui.py (don't redefine; import it)
from simwars.model.crea_asbly import teamadd
```

Similarly, `healC` exists in both [game.py:16](game.py#L16) and [simwars/campaign/gamestages.py:8](simwars/campaign/gamestages.py#L8) — and they're slightly different! (One heals to full, the other heals 30% of missing.) Pick deliberately different names: `heal_to_full()` and `heal_partial()`.

---

## 10. The `*_dead` set + return-the-set-back pattern

Many functions return mutated sets that the caller already passed in:

```python
adset, ddset = apply_on_attack(attacker, defender, hit_chance, adset, ddset, ...)
```

But `apply_on_attack` mutates `ctx.atk_dead` (which *is* `adset`), then returns it. The reassignment is a no-op — `adset is ctx.atk_dead` already. Either:

1. **Be honest about mutation:** don't return them, document "this mutates `atk_dead` and `tar_dead`".
   ```python
   def apply_on_attack(attacker, defender, hit_chance, ctx):
       """Mutates ctx.atk_dead and ctx.tar_dead. Returns new hit_chance."""
       ...
       return ctx.value
   ```

2. **Or be pure:** return a *new* set each time. Functional, easier to reason about, but more allocation.

Right now you have the worst of both — the appearance of purity (returns) with the reality of mutation (same object IDs). Newcomers reading the code can't tell whether `adset = result[1]` matters.

---

## 11. Use dataclasses for `Monster` and similar "data bags"

[simwars/model/monster.py](simwars/model/monster.py) is a 60-line `__init__` that unpacks a dict. Then `to_dict()` packs it back. A dataclass gives you `__init__`, `__repr__`, `__eq__`, optional `to_dict`, optional `slots` — all for free:

```python
from dataclasses import dataclass, field, asdict

@dataclass
class Monster:
    inherits: str
    name: str
    value: int
    armor: int
    health: int
    max_health: int
    accuracy: int
    power: int
    attacks: int
    ranged: bool
    damage_type: str
    abilities: dict = field(default_factory=dict)
    resist: list = field(default_factory=list)
    weak_to: list = field(default_factory=list)
    stunned: bool = False
    stunned_duration: int = 0
    kills: int = 0
    # ... etc.

    @classmethod
    def from_data(cls, data: dict) -> "Monster":
        return cls(
            inherits=data["aainherits"],
            name=data["name"],
            value=round(data["value"], -1),
            ...
            abilities=data["abilities"].copy(),
            resist=data["resist"].copy(),
            ...
        )

    def to_dict(self) -> dict:
        return asdict(self)
```

You'd cut [simwars/model/monster.py](simwars/model/monster.py) by ~40%, the repetition of `to_dict` would go away, and you'd get a real `__repr__` instead of writing your own. Use `field(default_factory=dict)` for mutable defaults so you don't fall into the same "shared default" trap as `def f(x=[])`.

---

## 12. Comprehensions and built-ins over manual loops

Several places hand-roll patterns Python has a built-in for:

### Filter + map

```python
# Current (levels.py:35-37)
level_dict["crowd_control"] += sum([unit.abilities[x] for x in unit.abilities if x in ap.crowd_control_abilities])
level_dict["tough"]         += sum([unit.abilities[x] for x in unit.abilities if x in ap.tough_abilities])

# Better — drop the unnecessary list, set up the data
def _ability_total(unit, ability_set):
    return sum(level for name, level in unit.abilities.items() if name in ability_set)

level_dict = {
    "tough": _ability_total(unit, ap.tough_abilities),
    "crowd_control": _ability_total(unit, ap.crowd_control_abilities),
    "damaging": _ability_total(unit, ap.damaging_abilities),
}
```

Also: `sum([... for x in ...])` (with brackets) builds a throwaway list. `sum(... for x in ...)` (generator) doesn't. Tiny win, but cleaner.

### Counting

```python
# Current (crea_asbly.py:11)
if len([1 for z in team if z.name == "Mumakil"]) >= 2:

# Better — sum a boolean generator
if sum(z.name == "Mumakil" for z in team) >= 2:
```

### Filtering dicts

```python
# Current (levels.py:137-139)
pickable_abilities = copy.copy(pickable)
for x in pickable:
    if x in cant_pick and x not in unit.abilities:
        del pickable_abilities[x]

# Better — build the new dict directly
pickable_abilities = {
    name: cost for name, cost in pickable.items()
    if not (name in cant_pick and name not in unit.abilities)
}
```

### `frozenset(x for x in team1)` is just `frozenset(team1)`

[simwars/combat/battlesim.py:185-186](simwars/combat/battlesim.py#L185-L186):
```python
team1_full = frozenset(x for x in team1)   # → frozenset(team1)
team2_full = frozenset(x for x in team2)   # → frozenset(team2)
```

---

## 13. Type hints — opt in, gradually

You've used type hints on a few function signatures (`team1:set`, `Narration:bool=False`) but inconsistently. The big win is **letting your editor catch typos and wrong-type calls**. Try adding them on:

1. Every dataclass / class attribute.
2. Public function signatures (the ones called from many places).

Don't worry about internals at first.

```python
from typing import Iterable

def grant_battle_xp(team: Iterable["Monster"], enemy_team: Iterable["Monster"], multiplier: float) -> None:
    ...
```

Then turn on Pylance's `"python.analysis.typeCheckingMode": "basic"` in [.vscode/settings.json](.vscode/settings.json) and watch how many bugs it finds for free. (The `sunned`/`stunned` typo would be flagged the moment you make `Monster` a dataclass.)

---

## 14. Avoid `input()` deep in business logic

[simwars/model/levels.py:70-76](simwars/model/levels.py#L70-L76):
```python
def namer(unit):
    ...
    if unit.level == 20:
        unit.name = input(f"What do you want {unit.display_name} to be called? ")
```

`namer()` is called from `level_up()` is called from `attack()` is called from `simulate_battle()`. The "simulation" function is prompting for hero names through three layers of indirection — and any test or batch script that runs a battle will *hang* waiting for stdin.

**Recommendation:** Split "what name should this hero get?" out of the simulation. Either:

- Collect a `pending_name_requests` list during the battle and prompt after, or
- Inject a `name_provider` callable that defaults to `input` but can be replaced with a deterministic function in tests:

```python
def namer(unit, name_provider=input):
    ...
    if unit.level == 20:
        unit.name = name_provider(f"What do you want {unit.display_name} to be called? ")
```

The same applies to `pick_abilities` and the campaign prompts. Right now `chat_test.py` and other scripts can't run a battle without a human at the terminal.

---

## 15. Magic numbers

Combat is full of numeric constants:

```python
dam = random.randint(int(attacker.power * 0.75), int(attacker.power * 1.25))
hit_chance = randint(-7, 17) + attacker.accuracy
ctx.value *= 1.3+duelist_level/5+attacker.synergies["elite_damage_bonus"]
```

These aren't terrible — they're effectively the game's design tuning. But: when you tune the game, you'll be hunting them across 20 files. Consider a `tuning.py`:

```python
# simwars/data/tuning.py
DAMAGE_VARIANCE_LOW = 0.75
DAMAGE_VARIANCE_HIGH = 1.25
MELEE_HIT_ROLL = (-7, 17)
ARMOR_CAP = 25
DUELIST_BASE_MULTIPLIER = 1.3
```

You'll still have plenty of formulas, but the *named constants* will live in one place.

---

## 16. Dead / unused code

A few things stood out:

- [simwars/combat/battlesim.py:16-18](simwars/combat/battlesim.py#L16-L18): `team_num_to_round_print` — defined, never called.
- [simwars/combat/battlesim.py:180](simwars/combat/battlesim.py#L180): `damages = [...]` — defined, never used.
- [simwars/combat/battlesim.py:182](simwars/combat/battlesim.py#L182): `Surprise`, `Sup_team`, `Champion` parameters of `simulate_battle` — never referenced.
- [simwars/abilities/abilities.py:4-5](simwars/abilities/abilities.py#L4-L5): `from simwars.model.real_creatures import cre_dict` and `from itertools import combinations` — used elsewhere but not in this file. Same with `import copy`.
- [simwars/combat/battle_narration.py:87-90](simwars/combat/battle_narration.py#L87-L90): mutating `events` during iteration over `events` (the `if "!!" in x: events.remove(x); events.append(x)` block) — this is a classic footgun (skips elements), and it appears to do nothing because nothing has been added to `events` with `!!` yet at this point in the function. Remove it or reorder if you actually want priority sorting.
- [simwars/combat/battlesim.py:198-208](simwars/combat/battlesim.py#L198-L208): `team1_ranged = False`, `team2_melee = False`, etc., are assigned then immediately overwritten on the next lines.
- [chat_test.py:99-139](chat_test.py#L99-L139): a long commented-out duplicate of the loop above it. Delete or move to a "scratch" file.

`# todo.txt` is fine for personal notes, but consider moving these to GitHub issues or a `TODO.md` so they're version-controlled with rationale.

---

## 17. A few minor things

### `Heros` — global misspelling, and doesn't need `global`

[simwars/model/levels.py:14-30](simwars/model/levels.py#L14-L30) and [simwars/model/levels.py:59](simwars/model/levels.py#L59):
```python
Heros = [ ... ]   # also: "Heroes"

def namer(unit):
    global Heros   # ← only needed if you reassign Heros
    ...
    if unit.name not in Heros:
```
You're only reading `Heros`, never assigning to it. `global` is unnecessary. Same for `LEVEL_UP_DEFAULTS` in `level_up` — you mutate it (`LEVEL_UP_DEFAULTS[key] = ad_abi`) but never *rebind* it, so you don't need `global`. (Reassignment needs `global`; in-place mutation doesn't.)

### `update_kills` is a confusing name

`update_kills(team)` actually *snapshots* `kills → total_kills`. That's a "save the baseline so we can compute the delta later" operation. Rename: `snapshot_kill_baseline(team)` — and ideally just return the kill counts from `simulate_battle` as part of its return value, instead of stashing them on the units.

### `damage_type` matching uses substring/membership ambiguity

[simwars/combat/battlesim.py:39-42](simwars/combat/battlesim.py#L39-L42):
```python
if attacker.damage_type in defender.resist:
    dam = int(dam*0.6)
```
If `damage_type` is `"fire"` and `resist` is `["fire", "cold"]`, this works. Good. But if `resist` is the string `"fire"`, then `"fire" in "fire"` is `True` by *substring* — fragile. Make sure `resist` and `weak_to` are always lists/sets in your JSON (a type hint on the dataclass would enforce this).

### `inherit()` reverses then merges

[simwars/model/real_creatures.py:7-21](simwars/model/real_creatures.py#L7-L21) walks parent chain, collects, reverses, then merges by `|=`. Cleaner with a chain-from-root approach:

```python
def inherit(creature, data):
    chain = []
    cur = creature
    while cur:
        chain.append(data[cur])
        cur = data[cur].get("aainherits") or None
    merged = {}
    for ancestor in reversed(chain):
        merged |= ancestor
    return merged
```
Same effect, fewer steps to follow.

### Spelling

This isn't a code issue but it'll bite you the day you want to grep for things or share with players:

- `crea_asbly` → `creature_assembly`
- `imidiate_show` → `immediate_show`
- `compain` → `campaign`
- `pregressively` → `progressively`
- `Adolecent Oliphaunt` → `Adolescent`
- `Adolecent`, `succeded`, `cretures` (many places), `vurablility`, `fantesy`, `sucseded`, `sirname` → `surname`, `barly` → `barely`, `frome` patterns, `unyielding` ✓.
- Module names with typos become *permanent* once anything imports them — fix sooner than later.

### `team_ui.py` colors and dictionaries

`get_faction_color` defines `mapping = {...}` inside the function — re-created every call. Lift to module scope as `FACTION_COLORS`. Same for the `prefix` dict in `namer()`.

---

## 18. What I think is good — keep doing this

Some patterns are already working well; don't lose them in a refactor:

- **Decorator-based ability registration** (`@on_attack("pierce")`) is excellent. It scales beautifully, and adding a new ability is one function in one place. Keep this.
- **JSON-driven creature data** with inheritance via `aainherits` — clean separation of data and code.
- **`CombatContext`** — you're already discovering "pass a context object instead of 10 args." Push this further (see §3).
- **`paths.py`** as a single source of truth for `DATA_DIR` — perfect.
- **Avoiding hard dependencies in script files** with `# /// script ... # ///` PEP 723 headers — nicely done.
- **`xp_to_next`** on `Monster` as a method, rather than a global formula — good OO instinct.

---

## 19. Add `ruff` as a linter (and formatter)

A huge fraction of the bugs in §1 and the cleanups in §5, §12, §16, and §17 would have been flagged automatically by [ruff](https://docs.astral.sh/ruff/) — a fast, all-in-one Python linter and formatter that replaces `flake8`, `isort`, `pyupgrade`, parts of `pylint`, and `black`. It's written in Rust, runs in milliseconds on this entire codebase, and needs no per-file configuration to be useful.

### Install

```bash
uv pip install ruff      # or: pip install ruff
ruff check .             # lint
ruff check . --fix       # lint and auto-fix what's safe
ruff format .            # format (Black-compatible)
```

### Minimal config — drop this in `pyproject.toml`

```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = [
    "E", "W",   # pycodestyle: whitespace, indentation
    "F",        # pyflakes: undefined names, unused imports, unused vars
    "B",        # bugbear: mutable-default-arg, bare except, etc.
    "UP",       # pyupgrade: modernize syntax
    "SIM",      # simplify: redundant `if x is True`, nested ifs
    "C4",       # comprehensions: `sum([... for x])` → `sum(... for x)`
    "RUF",      # ruff-specific
]
ignore = [
    "E501",   # line too long — let the formatter handle wrapping
]
```

### What it would have caught in this codebase, for free

| Rule    | Finding                                                                                       | Section |
|---------|-----------------------------------------------------------------------------------------------|---------|
| `F841`  | `damages = [...]` in [battlesim.py:180](simwars/combat/battlesim.py#L180) — assigned, never used | §16     |
| `F401`  | Unused `import copy`, `from itertools import combinations` in [abilities.py](simwars/abilities/abilities.py) | §16     |
| `B006`  | Mutable default `allowed=[]` in [game.py:61](game.py#L61)                                      | §1h     |
| `B008`  | `nation=ns.nation` evaluated at definition time                                                | §1h     |
| `E722`  | Bare `except:` in [team_ui.py:180](simwars/ui/team_ui.py#L180), [ability_tester.py:71](ability_tester.py#L71), [chat_ranged_test.py:563](chat_ranged_test.py#L563) | §1e     |
| `E712`  | `if ranged is False:` / `if cre_dict[x]["final"] is True:` — recommends `not ranged` / truthiness | §5      |
| `C419`  | `sum([... for x in ...])` (list inside sum) — recommends generator                            | §12     |
| `C416`  | `frozenset(x for x in team1)` → `frozenset(team1)`                                            | §12     |
| `SIM118`| `for x in some_dict.keys():` → `for x in some_dict:`                                          | §12     |
| `B007`  | Loop variable `damage` used after loop in `explode` (would also flag the bug in §1d)           | §1d     |
| `UP*`   | Modernize `Optional[X]` → `X | None`, `Dict[...]` → `dict[...]`, f-string conversions          | —       |

A single `ruff check . --fix` pass would resolve most of the §5, §12, §16 items mechanically.

### What it won't catch (so you still need §13)

Ruff is a syntactic / pattern-based linter; it doesn't know types. It won't catch `unit.sunned = True` (§1a) because there's no schema to compare against. That's why ruff and a type checker (`mypy`, Pylance) are complementary, not substitutes. Add both.

### Wire it into your editor and CI

- **VS Code:** install the `Ruff` extension by Astral. Lint and format on save.
- **Pre-commit:** add a `.pre-commit-config.yaml` with `ruff` + `ruff-format` hooks so violations can't land in `main`.
- **CI:** `ruff check .` as a step in any GitHub Actions workflow — it takes under a second.

Once ruff is green and a basic type-check is green, the whole class of "silent typo" and "obviously unused" bugs disappears from your review burden, and you can spend reviews on the interesting design questions.

---

## Suggested order of attack

If you do nothing else from this review, do these things and the rest gets easier:

1. **Add `ruff` and run `ruff check . --fix`** (§19). It takes ten minutes to set up and will auto-resolve a large chunk of §5, §12, and §16 — plus surface the bare-except and mutable-default bugs in §1e and §1h. Do this first so the rest of the review shrinks before you start working through it.
2. **Fix the `sunned`/`stunned` typo** (§1a) and any other bugs in §1 that ruff didn't catch.
3. **Turn `Monster` into a dataclass** (§11) — and turn on Pylance basic type checking. This will surface more bugs automatically.
4. **Build a `BattleState` dataclass and thread it through `simulate_battle` / `attack` / `melee_attack`** (§3). This is the biggest readability win in the codebase, and it'll make future ability additions much smoother.

Then tackle the global state (§2), the duplicated `teamadd`/`healC` (§9), the JSON-on-every-level-up (§6), and the `input()` calls buried in simulation (§14) — in whichever order matches what you're working on next.

Strong project. The instincts are good; the polish will follow.
