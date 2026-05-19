# Simulation Wars Strategic Refactor Review

This review focuses on high-level changes that would make the codebase simpler, easier to test, and more robust. I did not read `REVIEW.md`.

The short version: the game has a strong data-driven core trying to emerge, but combat state, ability effects, narration, plotting, CLI prompts, and balance tooling are currently coupled together. The biggest wins will come from separating pure game rules from side effects, validating data early, and making battle simulation deterministic when desired.

## 1. Split Combat Into A Small Domain Core

Primary files:

- [simwars/combat/battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py)
- [simwars/abilities/abilities.py](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py)
- [simwars/combat/battleplotting.py](/Users/jason/projects/simulation_wars/simwars/combat/battleplotting.py)
- [simwars/combat/battle_narration.py](/Users/jason/projects/simulation_wars/simwars/combat/battle_narration.py)

`simulate_battle()` in [battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py:40) currently owns nearly every battle concern:

- Frontline sizing and formation maintenance.
- Turn order.
- Melee and ranged attack loops.
- Hit chance and damage calculation.
- Ability hooks.
- Death cleanup.
- Plotting.
- Narration event collection.
- Sleeping/animation timing.
- XP grants.
- Final result formatting.

That makes the function hard to reason about because every rule can affect every other rule through shared mutable sets and unit fields.

Recommended direction:

- Keep `simulate_battle()` as the public entry point for now.
- Extract mechanics into small modules with stable contracts.
- Return a structured `BattleResult` instead of a long tuple.
- Keep plotting, sleeping, narration printing, and XP outside the core simulation.

Example shape:

```python
from dataclasses import dataclass, field
from random import Random

@dataclass
class BattleOptions:
    narration: bool = False
    xp: bool = False
    chokepoint: int | None = None
    seed: int | None = None

@dataclass
class BattleResult:
    team1_alive: set
    team2_alive: set
    team1_start: frozenset
    team2_start: frozenset
    rounds: int
    events: list

def simulate_battle(team1, team2, options=None):
    options = options or BattleOptions()
    rng = Random(options.seed)
    state = BattleState.from_teams(team1, team2, rng=rng, chokepoint=options.chokepoint)

    while not state.finished:
        run_round(state)

    return BattleResult.from_state(state)
```

The point is not to add ceremony. The point is to make battle rules testable without also invoking plotting, sleeping, narration, and XP.

## 2. Introduce Explicit Battle State

Primary file:

- [simwars/combat/battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py)

Right now, battle state is spread across local variables and mutable objects:

- `team1`, `team2`
- `team1_front`, `team2_front`
- `t1dead`, `t2dead`
- `t1d`, `t2d`
- `round_logs`
- `damage_events`
- per-unit fields like `attacked`, `attack_counter`, `first`, `chained`, `stunned_duration`

This creates subtle lifecycle problems. For example, some unit fields are reset every round, some are not, and some are reset only by campaign healing. A `BattleState` object would make ownership clearer.

Example:

```python
@dataclass
class BattleState:
    team1: set
    team2: set
    team1_front: set
    team2_front: set
    round_number: int = 0
    events: list = field(default_factory=list)
    rng: Random = field(default_factory=Random)

    def alive_team(self, side: int) -> set:
        return self.team1 if side == 1 else self.team2

    def front(self, side: int) -> set:
        return self.team1_front if side == 1 else self.team2_front

    @property
    def finished(self) -> bool:
        return not self.team1 or not self.team2
```

Then helpers can accept `state` plus a `side` instead of carrying many parameters:

```python
def remove_dead(state: BattleState, side: int, dead: set) -> None:
    team = state.alive_team(side)
    front = state.front(side)
    team.difference_update(dead)
    front.difference_update(dead)
```

This would simplify signatures like [melee_attack()](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py:236), [ranged_team_attack()](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py:215), and [attack()](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py:291).

## 3. Move Abilities To A Registry Of Hooks

Primary file:

- [simwars/abilities/abilities.py](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py)

The ability system is the most important refactor target after `simulate_battle()`. Abilities are currently implemented as long `if ability` chains in:

- [apply_on_attack()](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py:7)
- [apply_on_kill()](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py:39)
- [apply_on_hit()](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py:100)
- [apply_on_turn_start()](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py:245)

This makes abilities hard to test independently. It also makes small mistakes easy, such as `deflect` using the `"duelist"` level instead of `"deflect"` at [abilities.py](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py:32).

Recommended direction:

- Keep the hook concept: `on_attack`, `on_hit`, `on_kill`, `on_turn_start`.
- Move each ability into its own function or small class.
- Register abilities by string ID.
- Validate that every ability in JSON has a registered implementation.

Example shape:

```python
@dataclass
class AttackContext:
    attacker: Monster
    target: Monster
    enemy_team: set
    friendly_team: set
    hit_chance: float
    damage: float = 0
    events: list = field(default_factory=list)
    rng: Random = field(default_factory=Random)

def deflect_on_attack(ctx: AttackContext, level: float) -> None:
    if ctx.attacker.ranged:
        ctx.hit_chance -= level

ABILITY_HOOKS = {
    "deflect": {"on_attack": deflect_on_attack},
}

def apply_hook(hook_name: str, unit: Monster, ctx: AttackContext) -> None:
    for ability_name, level in unit.abilities.items():
        hook = ABILITY_HOOKS.get(ability_name, {}).get(hook_name)
        if hook:
            hook(ctx, level)
```

This turns ability code from a giant conditional block into many small pieces with small tests:

```python
def test_deflect_reduces_ranged_hit_chance():
    ctx = AttackContext(attacker=ranged_unit, target=deflect_unit, hit_chance=10, ...)
    deflect_on_attack(ctx, level=2)
    assert ctx.hit_chance == 8
```

## 4. Make Randomness Injectable

Primary files:

- [simwars/combat/battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py)
- [simwars/abilities/abilities.py](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py)
- [tests/chat_test.py](/Users/jason/projects/simulation_wars/tests/chat_test.py)

The balance tools pass a `seed` into [simulate_once()](/Users/jason/projects/simulation_wars/tests/chat_test.py:75), but that seed is not actually used by `simulate_battle()`. Combat calls module-level `random` directly throughout [battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py:8) and [abilities.py](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py:1).

That makes tests and balance runs noisy. If a balance result looks wrong, it is difficult to reproduce the exact battle.

Recommended direction:

- Add `rng: random.Random | None = None` to `simulate_battle()`.
- Store it on `BattleState`.
- Replace `random.choice`, `random.sample`, `random.randint`, and `random.random` with `state.rng.*`.

Example:

```python
def simulate_battle(team1, team2, *, rng=None, **options):
    rng = rng or random.Random()
    state = BattleState.from_teams(team1, team2, rng=rng)
    ...
```

Then tools can become deterministic:

```python
def simulate_once(unit_a, unit_b, n_a, n_b, seed, full_base, full_test):
    rng = random.Random(seed)
    a = ca.teamadd(set(), {unit_a: n_a}, full_base)
    b = ca.teamadd(set(), {unit_b: max(n_b, 1)}, full_test)
    r1, r2, *_ = bs.simulate_battle(a, b, stats=False, Sleep=False, xp=False, rng=rng)
```

This one change makes future refactors much safer because you can compare old and new behavior under the same seed.

## 5. Validate Creature Data At Startup

Primary files:

- [simwars/data/creatures.json](/Users/jason/projects/simulation_wars/simwars/data/creatures.json)
- [simwars/model/jsonclasses.py](/Users/jason/projects/simulation_wars/simwars/model/jsonclasses.py)
- [simwars/campaign/gamestages.py](/Users/jason/projects/simulation_wars/simwars/campaign/gamestages.py)

The game is data-driven, which is good, but the data layer does not yet protect the rest of the code. [Monster.__init__()](/Users/jason/projects/simulation_wars/simwars/model/jsonclasses.py:258) assumes keys like `ranged`, `attack_counter`, `resist`, `weak_to`, `xp`, `kills`, and `damage_type` exist after inheritance.

Meanwhile [build_full_cre_dict()](/Users/jason/projects/simulation_wars/simwars/model/jsonclasses.py:235) only defaults some fields. This means malformed data can fail later in combat instead of at load time.

Recommended direction:

- Define a single creature schema with required fields and defaults.
- Validate all inherited creature records once at startup.
- Validate all campaign fight dictionaries reference real creature IDs.
- Validate all ability names exist in the ability registry.

Example:

```python
CREATURE_DEFAULTS = {
    "health": 0,
    "armor": 0,
    "accuracy": 0,
    "power": 0,
    "attacks": 1,
    "value": 0,
    "ranged": False,
    "attack_counter": 0,
    "attacked": False,
    "champion": False,
    "damage_type": "slash",
    "final": False,
    "kills": 0,
    "resist": [],
    "weak_to": [],
    "xp": 0,
    "level": 1,
    "abilities": {},
}

def normalize_creature(key: str, data: dict) -> dict:
    normalized = CREATURE_DEFAULTS | data
    normalized.setdefault("name", key)
    return normalized
```

Campaign validation example:

```python
def validate_fight_dict(fight: dict, creature_ids: set[str]) -> None:
    unknown = sorted(set(fight) - creature_ids)
    if unknown:
        raise ValueError(f"Unknown creature ids in fight: {unknown}")
```

This would catch issues like `RingWraithCaptain` vs `RingwraithCaptain` before a player reaches that battle.

## 6. Replace Sets With Identity-Aware Teams Or Lists

Primary files:

- [simwars/model/crea_asbly.py](/Users/jason/projects/simulation_wars/simwars/model/crea_asbly.py)
- [simwars/combat/battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py)
- [simwars/ui/team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py)

Teams are currently represented as `set[Monster]`. This works because `Monster` objects are identity-hashable by default, but it is an awkward fit:

- Large armies are unordered, making behavior harder to reproduce.
- Random sampling from sets requires conversions.
- Display grouping often has to rediscover creature identity by names.
- It would become fragile if `Monster.__eq__` is ever added.

Recommended direction:

- Use `list[Monster]` for army membership and `set[Monster]` only for temporary membership tests, or
- Add a `Team` wrapper that owns units and exposes helpful methods.

Example:

```python
@dataclass
class Team:
    units: list[Monster]

    def alive(self) -> list[Monster]:
        return [u for u in self.units if u.health > 0]

    def total_value(self) -> int:
        return sum(u.value for u in self.alive())

    def by_creature_id(self) -> Counter[str]:
        return Counter(u.creature_id for u in self.units)
```

This also pairs well with adding a stable `creature_id` to `Monster`, instead of guessing keys from `name` in [team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py:243).

## 7. Give Monster A Stable Creature ID

Primary files:

- [simwars/model/jsonclasses.py](/Users/jason/projects/simulation_wars/simwars/model/jsonclasses.py)
- [simwars/model/crea_asbly.py](/Users/jason/projects/simulation_wars/simwars/model/crea_asbly.py)
- [simwars/ui/team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py)

The UI currently patches `key` onto units in several places, for example [team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py:74), [team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py:243), and [team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py:533). This is a sign that creature identity belongs in the model.

Recommended direction:

- Pass the creature ID into `Monster`.
- Store it as `unit.creature_id`.
- Use display names only for display, never for identity.

Example:

```python
class Monster:
    def __init__(self, creature_id: str, data: dict):
        self.creature_id = creature_id
        self.name = data["name"]
        self.display_name = data.get("display_name", self.name)
        ...
```

Then [teamadd()](/Users/jason/projects/simulation_wars/simwars/model/crea_asbly.py:6) becomes:

```python
def create_unit(creature_id: str, full_dict=cre_dict) -> Monster:
    return Monster(creature_id, inherit(creature_id, full_dict))

def teamadd(team, cre_num, full_dict=cre_dict):
    for creature_id, count in cre_num.items():
        for _ in range(count):
            team.add(create_unit(creature_id, full_dict))
    return team
```

This removes several fragile name-based fallbacks.

## 8. Separate Model Logic From User Input

Primary files:

- [game.py](/Users/jason/projects/simulation_wars/game.py)
- [simwars/model/jsonclasses.py](/Users/jason/projects/simulation_wars/simwars/model/jsonclasses.py)
- [simwars/model/crea_asbly.py](/Users/jason/projects/simulation_wars/simwars/model/crea_asbly.py)

Core model logic currently prompts the user. For example, `level_up()` calls `pick_abilities()`, which calls `input()` at [jsonclasses.py](/Users/jason/projects/simulation_wars/simwars/model/jsonclasses.py:352). It can also ask for a custom legendary name at [jsonclasses.py](/Users/jason/projects/simulation_wars/simwars/model/jsonclasses.py:408).

This makes automated tests and non-interactive simulations hard. It also means a battle can unexpectedly block waiting for user input.

Recommended direction:

- Make leveling return a structured request when a choice is needed.
- Let CLI/Textual code answer that request.
- Provide an automatic strategy for tests and batch simulations.

Example:

```python
@dataclass
class LevelUpChoice:
    unit: Monster
    ability_prices: dict[str, float]
    budget: float

def level_up(unit, num_unit, chooser=None):
    ...
    if needs_choice:
        if chooser is None:
            chosen = choose_default_abilities(unit, ability_prices, ability_level)
        else:
            chosen = chooser(LevelUpChoice(unit, ability_prices, ability_level))
```

The CLI can still prompt:

```python
def cli_ability_chooser(choice: LevelUpChoice) -> list[str]:
    print(choice.ability_prices)
    return pick_abilities(choice.ability_prices, choice.budget)
```

But tests and balance scripts can use deterministic choices.

## 9. Make Game Entry Points Import-Safe

Primary file:

- [game.py](/Users/jason/projects/simulation_wars/game.py)

[game.py](/Users/jason/projects/simulation_wars/game.py:153) prompts as soon as the module is imported. That makes it unsafe to import from tests or tools.

Recommended direction:

```python
def main():
    play_type = int(input("would you like to 1: play a single round, or 2: a campaign? "))
    ...

if __name__ == "__main__":
    main()
```

This is small but high leverage. It lets scripts import campaign maps, helpers, and setup code without accidentally starting the game.

## 10. Move Balance Tools Out Of Tests

Primary files:

- [tests/chat_test.py](/Users/jason/projects/simulation_wars/tests/chat_test.py)
- [tests/chat_ranged_test.py](/Users/jason/projects/simulation_wars/tests/chat_ranged_test.py)
- [tests/ability_tester.py](/Users/jason/projects/simulation_wars/tests/ability_tester.py)
- [simwars/chat_test.py](/Users/jason/projects/simulation_wars/simwars/chat_test.py)
- [simwars/stat modifiers/stat_multiplier.py](/Users/jason/projects/simulation_wars/simwars/stat%20modifiers/stat_multiplier.py)
- [simwars/stat modifiers/stat_ transferer.py](/Users/jason/projects/simulation_wars/simwars/stat%20modifiers/stat_%20transferer.py)

Several files under `tests/` are actually balance/dev scripts. Some execute work at import time, such as [ability_tester.py](/Users/jason/projects/simulation_wars/tests/ability_tester.py:56). Some write to source data, such as [chat_ranged_test.py](/Users/jason/projects/simulation_wars/tests/chat_ranged_test.py:205).

Recommended direction:

- Create `tools/` or `simwars/tools/` for balance scripts.
- Keep tests as fast, automated checks.
- Make every data-writing script require an explicit output path or `--write` flag.
- Never write `creatures.json` by default.

Example command structure:

```text
tools/
  balance_units.py
  balance_ranged.py
  ability_tester.py
tests/
  test_data_validation.py
  test_battle_smoke.py
  test_abilities.py
```

Example safer write pattern:

```python
def main(argv=None):
    args = parse_args(argv)
    results = run_balancer(...)

    if not args.write:
        print(json.dumps(results, indent=2))
        return

    write_results(args.output, results)
```

## 11. Add Focused Tests Around The New Boundaries

Primary current test files:

- [tests/test_levels.py](/Users/jason/projects/simulation_wars/tests/test_levels.py)
- [tests/chat_test.py](/Users/jason/projects/simulation_wars/tests/chat_test.py)
- [tests/chat_ranged_test.py](/Users/jason/projects/simulation_wars/tests/chat_ranged_test.py)
- [tests/ability_tester.py](/Users/jason/projects/simulation_wars/tests/ability_tester.py)

Before doing a large refactor, add a small safety net. The best first tests are not exhaustive balance tests. They are smoke tests around invariants.

Recommended initial tests:

```python
def test_all_creatures_load():
    for creature_id in cre_dict:
        Monster(creature_id, cre_dict[creature_id])
```

```python
def test_campaign_fight_ids_exist():
    creature_ids = set(cre_dict)
    for fight in iter_all_campaign_fights():
        assert not (set(fight) - creature_ids)
```

```python
def test_seeded_battle_finishes():
    t1 = ca.teamadd(set(), {"MordorOrcSword": 5})
    t2 = ca.teamadd(set(), {"GoblinSword": 5})
    result = bs.simulate_battle(t1, t2, stats=False, Sleep=False, rng=random.Random(1))
    assert result.rounds > 0
```

```python
def test_known_ability_names_are_registered():
    for creature in cre_dict.values():
        for ability in creature.get("abilities", {}):
            assert ability in ABILITY_HOOKS
```

These tests make future cleanup much less nerve-wracking.

## 12. Decouple Narration From Combat Mechanics

Primary files:

- [simwars/combat/battle_narration.py](/Users/jason/projects/simulation_wars/simwars/combat/battle_narration.py)
- [simwars/combat/battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py)

Narration currently depends on raw damage event dictionaries and a module-level `last_kill_index` at [battle_narration.py](/Users/jason/projects/simulation_wars/simwars/combat/battle_narration.py:4). That state can leak across battles.

Also, [battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py:327) currently records every hit with `"ability": "cleave"`, which makes downstream narration inaccurate.

Recommended direction:

- Combat emits typed `CombatEvent` records.
- Narration is a pure renderer from `list[CombatEvent]` to strings.
- Any summarization cursor belongs to a `NarrationState`, not module globals.

Example:

```python
@dataclass
class CombatEvent:
    round_number: int
    kind: str
    actor: Monster | None = None
    target: Monster | None = None
    amount: float = 0
    ability: str | None = None

def narrate(events: list[CombatEvent], total_rounds: int) -> list[str]:
    # no global state
    ...
```

This also makes combat logs useful for debugging and balance analysis.

## 13. Reduce Duplicate Reward And Team-Building Logic

Primary files:

- [game.py](/Users/jason/projects/simulation_wars/game.py)
- [simwars/rewards.py](/Users/jason/projects/simulation_wars/simwars/rewards.py)
- [simwars/campaign/rewards.py](/Users/jason/projects/simulation_wars/simwars/campaign/rewards.py)
- [simwars/model/crea_asbly.py](/Users/jason/projects/simulation_wars/simwars/model/crea_asbly.py)
- [simwars/ui/team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py)

There are multiple XP reward implementations:

- [game.py](/Users/jason/projects/simulation_wars/game.py:48)
- [simwars/rewards.py](/Users/jason/projects/simulation_wars/simwars/rewards.py:3)
- [simwars/campaign/rewards.py](/Users/jason/projects/simulation_wars/simwars/campaign/rewards.py:3)

There are also multiple versions of `teamadd()`:

- [crea_asbly.py](/Users/jason/projects/simulation_wars/simwars/model/crea_asbly.py:6)
- [team_ui.py](/Users/jason/projects/simulation_wars/simwars/ui/team_ui.py:51)

Recommended direction:

- Keep one reward module.
- Keep one unit factory/team builder.
- Let UI call the model builder instead of duplicating it.

Example:

```python
def grant_campaign_xp(player_team, enemy_team, *, hero_multiplier=1.5):
    base_xp = max(int(round(total_team_value(enemy_team) ** 0.45)), 5)
    for unit in alive_units(player_team):
        multiplier = hero_multiplier if unit.is_hero else 1
        unit.gain_xp(int(base_xp * multiplier), count_same_display_name(player_team, unit))
```

## 14. Rename And Normalize Public API

Primary files:

- [game.py](/Users/jason/projects/simulation_wars/game.py)
- [simwars/model/crea_asbly.py](/Users/jason/projects/simulation_wars/simwars/model/crea_asbly.py)
- [simwars/campaign/gamestages.py](/Users/jason/projects/simulation_wars/simwars/campaign/gamestages.py)

There are several naming inconsistencies that make the code harder to search and maintain:

- `campain` should be `campaign`.
- `forbiden` should be `forbidden`.
- `imidiate_show` should be `immediate_show`.
- `assasinate` should eventually become `assassinate`, ideally with a migration alias.
- `crea_asbly` could become `creature_factory` or `teams`.

Do this carefully because JSON ability names and campaign IDs depend on strings. A safe approach:

```python
ABILITY_ALIASES = {
    "assasinate": "assassinate",
}

def canonical_ability_name(name: str) -> str:
    return ABILITY_ALIASES.get(name, name)
```

Then migrate data later after code supports both spellings.

## 15. Suggested Refactor Order

This is the order I would use to reduce risk:

1. Add import-safe entry points (`if __name__ == "__main__"`).
2. Add data validation for creature IDs, fields, and ability names.
3. Add a seedable RNG path through `simulate_battle()`.
4. Add smoke tests for creature loading, campaign IDs, and tiny battles.
5. Introduce `BattleOptions` and `BattleResult` while preserving the old tuple wrapper temporarily.
6. Extract formation/frontline helpers from `simulate_battle()`.
7. Extract attack resolution into a small module.
8. Convert abilities into a registry one hook at a time.
9. Move narration and plotting fully outside the core battle loop.
10. Move balance/dev scripts out of `tests/` and make data writes explicit.

The key is to avoid a heroic rewrite. Put the rails down first: validation, deterministic RNG, smoke tests, and structured results. After that, each extraction becomes a smaller, safer move.

## Quick Wins Worth Doing Soon

- Fix `deflect` reading `"duelist"` in [abilities.py](/Users/jason/projects/simulation_wars/simwars/abilities/abilities.py:32).
- Remove global narration state from [battle_narration.py](/Users/jason/projects/simulation_wars/simwars/combat/battle_narration.py:4).
- Stop tagging every damage event as `"cleave"` in [battlesim.py](/Users/jason/projects/simulation_wars/simwars/combat/battlesim.py:327).
- Add `main()` guard to [game.py](/Users/jason/projects/simulation_wars/game.py:153).
- Consolidate duplicate reward code in [simwars/rewards.py](/Users/jason/projects/simulation_wars/simwars/rewards.py) and [simwars/campaign/rewards.py](/Users/jason/projects/simulation_wars/simwars/campaign/rewards.py).
- Add a script/test that validates every campaign fight dictionary references an existing creature ID.

## Verification Note

I ran:

```bash
python3 -m compileall game.py simwars tests
```

Compilation passed. I did not run interactive gameplay or balance scripts because several prompt for input or can write data files.
