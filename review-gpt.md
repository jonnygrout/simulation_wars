# GPT Codebase Review

I read every Python file in the repository and intentionally did not read
`review.md`.

This project has a lot of creative energy in it. The game has real systems:
creature inheritance, ability hooks, campaign stages, leveling, army building,
frontlines, narration, and balancing scripts. The biggest opportunity is not
"write cleverer code"; it is to make the existing ideas easier to see, test,
and change.

## Highest-Value Refactors

### 1. Separate game logic from user input and display

Right now many important functions both decide game rules and talk to the
player. That makes them hard to test, reuse, or run automatically.

Examples:

- `game.py` starts asking for input at import time: `game.py:193`.
- `simwars/model/levels.py` asks questions during leveling: `levels.py:66`,
  `levels.py:196`.
- `simwars/model/crea_asbly.py` mixes battle setup, team shopping, battle
  simulation, printing, and stats display in one function: `crea_asbly.py:76`.
- `simwars/campaign/gamestages.py` has campaign data, battle execution, player
  prompts, and reward logic in the same module.

A cleaner structure would be:

- `simwars/core`: pure game rules such as combat, leveling, abilities, rewards.
- `simwars/data`: loading and validating JSON data.
- `simwars/ui`: Textual UI and console prompts.
- `simwars/scripts`: balancing tools, stat modifiers, experiments.
- `game.py`: a tiny entrypoint that calls a `main()` function.

For example, `level_up(unit, choices=None)` should update the unit and return
events like `["Gondorian Spear reached level 4"]`. A UI layer can decide whether
to ask the player, print text, or show a Textual screen.

This one refactor would make almost every other improvement easier.

### 2. Introduce clear data models

`Monster` is the heart of the codebase, but it is built from a loose dictionary
with many required keys: `simwars/model/monster.py:4`. That works at first, but
it makes bugs show up late and in surprising places.

A good next step is to split the idea of a creature template from a creature
instance:

```python
@dataclass(frozen=True)
class CreatureTemplate:
    key: str
    name: str
    value: int
    health: int
    armor: int
    accuracy: int
    power: int
    attacks: int
    ranged: bool
    abilities: dict[str, int]


@dataclass
class Unit:
    template: CreatureTemplate
    health: int
    armor: int
    xp: int = 0
    level: int = 1
    kills: int = 0
```

This would remove a lot of guessing around `name`, `base_name`, `display_name`,
and `key`. It would also make saved teams safer because the save file could
store the creature key plus instance state instead of rewriting all creature
stats.

It is also worth reconsidering `set` for armies. Most teams are collections of
mutable units, and sets are unordered. That makes battle order, UI order, and
debugging less predictable. A `list[Unit]` is often a better fit for individual
units. A `Counter[str]` or `dict[str, int]` is a better fit for army purchase
plans.

### 3. Centralize creature loading and inheritance

Creature inheritance is duplicated in several places:

- `simwars/model/real_creatures.py:7`
- `chat_test.py:59`
- `chat_ranged_test.py:43`
- `simwars/model/levels.py:111`
- `simwars/model/crea_asbly.py:8`
- `simwars/ui/team_ui.py:57`

The project would be much easier to maintain if there were one authoritative
data-loading module:

```python
templates = load_creature_templates(DATA_DIR / "creatures.json")
template = templates["GondorianSpear"]
unit = create_unit(template)
```

That module could also validate required fields and give friendly errors when a
JSON entry is missing `health`, `abilities`, `resist`, etc.

Also be careful with global mutable data. `simwars/model/nations.py` changes
`rc.cre_dict` directly when applying nation or alignment buffs. That means one
game run can silently affect later simulations in the same Python process. A
safer design is to keep base creature data unchanged and calculate adjusted
shop prices in a `CampaignState`.

### 4. Break up the very large functions

Two places are doing too much:

- `simulate_battle` in `simwars/combat/battlesim.py:26`
- `team_ui` / `Team_Pick` in `simwars/ui/team_ui.py:18`

`simulate_battle` has nested functions for damage, ranged attacks, melee
attacks, death cleanup, plotting, narration, XP, and the round loop. These are
all real concepts, so they deserve names of their own.

Suggested combat split:

- `BattleState`: teams, frontlines, round number, dead units, logs.
- `DamageCalculator`: hit chance and damage.
- `CombatRound`: runs ranged phase, melee phase, cleanup.
- `BattleResult`: survivors, rounds, logs, XP changes.

Suggested UI split:

- `TeamPickerApp`: the Textual app only.
- `ShopState`: current budget, purchased counts, base army.
- `CreatureBrowser`: tree/search behavior.
- `ArmySummary`: table and stats formatting.

The goal is not shorter code for its own sake. The goal is that each function
can be understood without keeping the whole game in your head.

### 5. Keep leaning into the ability registry

The decorator-based ability system is one of the strongest ideas in the code:
`simwars/abilities/abilities.py:28`. It gives every ability a named hook, which
is exactly the kind of structure this project needs.

I would build on that pattern:

- Rename the parameter `dict` in `ability_runner` because it shadows the built-in
  `dict`: `abilities.py:18`.
- Make `CombatContext` a dataclass.
- Consider separate context types for attack roll, hit damage, kill, and turn
  start. Right now `ctx.value` sometimes means hit chance and sometimes means
  damage: `abilities.py:69`.
- Make ability functions return changes or events where possible, instead of
  mutating many objects at once.

There are also a few correctness issues in this area:

- `unit.chained == False` compares instead of assigning, so it does nothing:
  `abilities.py:128`.
- `assassinate_target` changes `ctx.target`, but `apply_on_attack` does not
  return the new target to the caller, so the retargeting likely has no effect:
  `abilities.py:162`.
- Some formulas can divide by zero, for example using `u.health * u.armor` in
  `abilities.py:168` if armor or health is zero.

## Specific Bugs and Risky Patterns

- `heal_army` only heals the first unit because `return None` is inside the
  loop: `game.py:75`.
- `spend_gold` has mutable default arguments and ignores some parameters:
  `game.py:61`. Use `None` defaults, and pass the `nation` argument through
  instead of always using `ns.nation`.
- `game.py` should wrap the bottom interactive code in
  `if __name__ == "__main__":`. Importing `game.py` currently starts the game.
- `print_creatures` has mutable defaults and can reference `tier2` before
  assignment if `allowed` is empty: `crea_asbly.py:45`.
- `chat_test.run_balancer` has a mutable default argument:
  `chat_test.py:192`.
- `chat_test.simulate_once` accepts `seed` but never uses it:
  `chat_test.py:86`.
- `chat_test.py` asks "Ready to update file?" but ignores the answer and then
  renames `creatures.json`: `chat_test.py:267`. That is dangerous for a
  balancing script.
- `battle_narration.py` uses a module-level `last_kill_index`, which can leak
  between battles: `battle_narration.py:4`.
- `team_ui.py` defines many mutable class attributes inside `Team_Pick`:
  `team_ui.py:240`. Most of those should be instance attributes initialized in
  `__init__`.
- `team_ui.py` mixes row key formats. `on_mount` adds a tuple key at
  `team_ui.py:460`, while `table_select` expects a string containing `"::"` at
  `team_ui.py:652`.
- `basic_run.py` assigns to `list`, shadowing the built-in type: `basic_run.py:10`.
- `simwars/stat_modifiers/stat_ transferer.py` has a space in the filename,
  which makes imports and command-line usage awkward.

## Python Style Improvements

These are not moral rules; they are habits that make code easier for Future You.

- Use `snake_case` for functions and variables: `heal_creatures` instead of
  `healC`, `campaign` instead of `campain`.
- Avoid `== True` and `== False`. Prefer `if unit.ranged:` and
  `if not unit.ranged:`.
- Avoid bare `except:`. Catch the specific error you expect, usually
  `ValueError`, `KeyError`, or `FileNotFoundError`.
- Avoid mutable defaults such as `allowed=[]`. Use `allowed=None`, then set
  `allowed = []` inside the function.
- Avoid names that shadow Python built-ins: `list`, `dict`, `type`, `max`.
- Remove unused imports. There are several, such as `copy` and `rewards` in
  `game.py`, `statistics` and `math` in `battlesim.py`, and `Static`, `random`,
  `copy` in `team_ui.py`.
- Use constants for repeated magic numbers. Combat formulas have many values
  like `0.13`, `7`, `1.6`, `25`, `0.75`, `1.25`. Give important ones names.
- Fix spelling in public names before the codebase grows: `forbiden`,
  `imidiate_show`, `cretures`, `campain`.

## Testing Strategy

The best tests for this project are small and boring. Start with pure functions
after separating them from input/output.

Good first tests:

- `inherit` combines parent and child creature data correctly.
- `teamadd` creates the requested number of units.
- `get_synergy_bonus` returns the expected bonuses for two abilities.
- `heal_army` heals every unit, not just the first.
- A tiny deterministic battle with one unit versus one unit ends with exactly
  one winner.
- Leveling a unit updates level, stats, max stats, and abilities consistently.

Randomness is everywhere, so pass in a `random.Random` object or seed value
instead of calling the global `random` module directly. That lets tests run the
same way every time.

## Tooling

Add a `pyproject.toml` with a small toolchain:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "B", "UP", "SIM"]

[tool.black]
line-length = 100
```

Then use:

```bash
python -m ruff check .
python -m black .
python -m pytest
```

Ruff would catch many issues automatically: unused imports, shadowed built-ins,
bare `except`, mutable defaults, and some likely bugs.

## Suggested Refactor Order

1. Add `if __name__ == "__main__":` guards to interactive scripts.
2. Fix the obvious correctness bugs listed above.
3. Create one creature repository/loader and delete duplicate inheritance
   helpers.
4. Replace global campaign mutations with a `CampaignState` object.
5. Move console `input()` and `print()` out of core game-rule functions.
6. Split `simulate_battle` into battle state, attack resolution, round phases,
   and result reporting.
7. Split `team_ui.py` into UI, state, formatting, and creature browsing.
8. Add tests around each extracted pure function as it appears.

The project does not need a rewrite. It needs boundaries. The ideas are already
there; the next level is making each idea live in one clear place.
