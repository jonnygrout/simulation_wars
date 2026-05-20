# Simulation Wars — Strategic Review

## Codebase overview

~4,400 lines of Python; one-developer "LOTR battle simulator" with a Textual TUI, deterministic-ish stochastic combat, a campaign mode, an XP/leveling system, and offline balancing/scaling scripts. 118 creatures in JSON (95 "final"), ~35 abilities, ~25 synergies, 10 regions. It works — but it's grown organically and is now stiff in several places.

---

## The biggest strategic wins

### 1. Replace the if/elif ability cascade with a registry (already in `todo.txt`)

`simwars/abilities/abilities.py` has four 60–300 line functions (`apply_on_attack`, `apply_on_hit`, `apply_on_kill`, `apply_on_turn_start`) that are walls of `if a_abilities.get("X", 0): …`. Each new ability touches multiple functions. Move to:

```python
ON_HIT = {}
def on_hit(name): return lambda fn: ON_HIT.setdefault(name, fn)

@on_hit("crit")
def _crit(ctx): ...
```

Each ability becomes one file/section co-located with its mechanics and structural metadata; balance numbers can still live in machine-writable JSON. `battlesim.attack` just iterates the relevant registry. This is the single largest readability/extensibility win available, and it makes the synergy + powerfulness tables self-documenting (you'd know an ability exists only if it's registered).

### 2. Collapse the three near-identical balancer scripts

`simwars/chat_test.py`, `tests/chat_test.py`, and `tests/chat_ranged_test.py` are 80% the same code (`build_full_cre_dict`, `resolve_units`, `solve_unit_value`, etc.) with three sets of constants. The `simwars/chat_test.py` and `tests/chat_test.py` files are near-copies with only tiny import/spacing drift. Pick one location (a `simwars/balance/` package), parameterize ranged-vs-melee, and delete the duplicates. `tests/ability_tester.py` then imports from there instead of `from tests.chat_test import …` (which is the wrong direction anyway).

### 3. Split `model/jsonclasses.py` (already flagged in `todo.txt`)

This file does eight unrelated jobs: data loading, inheritance resolution, `Monster` class, `level_up`, hero/oliphaunt progression, ability picker UI, synergy lookup, `tier2` derivation. The fact that *Textual UI code* (`team_ui.py`) imports from "jsonclasses" already signals the abstraction is wrong. Suggested split:

- `model/creature_data.py` — JSON loading, `inherit`, `build_full_cre_dict`, `tier2_maker`
- `model/monster.py` — `Monster` class only
- `progression/leveling.py` — `level_up`, `xp_to_next`, `Oliphaunt_advancement`, `hero_powers`, `pick_abilities`
- `data/abilities.py` — merge `abilities_powerfulness.py` + `synergies.py` + `ABILITY_INFO` (currently spread across three files)

### 4. Move region/battle definitions into JSON (already flagged in `todo.txt`)

`simwars/campaign/gamestages.py` is 266 lines of pure data masquerading as code: each region is a list of dicts, a list of multipliers, and a list of forbidden tags. Make `regions.json`:

```json
{ "Mordor": { "stages": [...], "multipliers": [...], "allowed": ["MordorOrc", ...] } }
```

Then `gamestages.py` collapses to ~40 lines of stage-runner logic, and balance tweaks become data edits.

### 5. Cut `battlesim.simulate_battle` into pieces

537-line file, much of it inside one function with deeply nested closures. The closures (`frontnumbers`, `frontline`, `compute_frontlines`, `assemble_fronts`, `melee_attack`, `attack`, etc.) capture nothing important from the outer scope except `Chokepoint`, `Narration`, `Sleep` — which should be a `BattleConfig` dataclass passed explicitly. Promote them all to module-level functions taking `cfg`. This will also make the file unit-testable, which it currently isn't.

### 6. Clean the dead/confused state

| Issue | Where | Fix |
|---|---|---|
| Three `reward_xp` definitions, slightly different | `game.py`, `simwars/rewards.py`, `simwars/campaign/rewards.py` | Keep one, delete two |
| `grant_xp` (battlesim) + `reward_xp` (campaign) — two XP systems | `battlesim.grant_xp` vs `campaign/rewards.py` | Pick one (todo: "one-home for xp") |
| `cre_dict = build_full_cre_dict(cre_dict)` reassigns the imported dict | `jsonclasses.py:256` | Use two names; right now `inherit()` is called on the already-merged dict from outside callers |
| `tier2` import path is `from simwars.model.jsonclasses import cre_dict, tier2` but also reassigned at module bottom | jsonclasses + crea_asbly | Already a source of subtle bugs |
| Folder with space: `simwars/stat modifiers/` | filesystem | Rename to `stat_modifiers/` — currently un-importable as a package |
| `Outdated/` folder with one cprofile note | repo root | Delete or move to `docs/` |
| `Monster.__init__` calls `level_up` before core fields are initialized | `jsonclasses.py:281` | Initialize state first, and keep interactive leveling outside construction |
| `LEVEL_UP_DEFAULTS = {}` global mutated by manual user input during leveling | jsonclasses.py | Move into campaign/UI state; constructing or testing a Monster should never prompt for input |
| Top-level `last_kill_index` global in `battle_narration.py` | bugs across battles | Pass state in or make per-battle |

### 7. The `Monster.__init__` / `level_up` coupling is a correctness and testability bug

A Monster of level 5 can trigger interactive ability prompts during construction. Worse, the loop runs before `is_hero`, `display_name`, `abilities`, and `base_name` are initialized, while `level_up()` reads several of those fields on some paths. This is why the balancer scripts have to disable so many things, and why testing is hard. Separate **constructing a stat-block** from **leveling a unit interactively** — level-ups during balancer runs should be fully deterministic.

### 8. Typos in names will bite you eventually

`assasinate` → `assassinate`, `RingWraith` vs `Ringwraith` (both appear — `Ringwraith` in `Mordor` allowed-list, `RingwraithCaptain` as a unit key, `RingWraithCaptain` in `Dagarlad`/`Pelenor_Fields` — these are silently different strings), `forbiden` → `forbidden`, `tem_dead`/`atk_dead`/`adset` inconsistent. Do one bulk rename per concept; "spelling" is already in `todo.txt`.

---

## Smaller cleanups (worth doing in passing)

- `paths.py` exists for `DATA_DIR` but `team_ui.py` still uses `CSS_PATH = "team.tcss"` (relative). Use `DATA_DIR`/`paths.py` style for the CSS file too.
- `battleplotting.py` and `battlesim.py` both carry the `# /// script` PEP-723 header — but they're libraries, not scripts. Move that header only onto entry-point scripts (`game.py`, `basic_run.py`, balance scripts).
- `combat/battle_worker.py` is 26 lines and re-implements `teamadd` + `simulate_battle` glue used only by one balancer. Inline it.
- Both `simwars/rewards.py` and `simwars/campaign/rewards.py` exist; pick one.
- `abilities/abilities.py` uses `target.synergies` and `attacker.synergies` heavily — but synergies are only recomputed on level-up/init. If you ever buff abilities mid-battle (`revenge` adds `target.power`), synergies stay stale. Either freeze at the structural level (current behavior, document it) or recompute on ability change.
- `chat_test.py` (the production one in `simwars/`) calls `os.rename(creatures.json → outdated_creatures.json)` then writes `creatures_balanced.json` — meaning every run renames the source file and the next run fails. Either write in place or write to a fresh name.
- The `tier2_maker` hard-codes `tier2.remove("HaradrimMumakil")`. Make that a `"hidden": true` flag in JSON instead.
- `frozenset(("crit", "execute"))` pattern in `synergies.py` is fine, but `apply_on_attack` references `attacker.synergies["armor_ignore_bonus"]` with a bare `[]` lookup — and `synergies` is a `defaultdict(int)`, so any typo silently returns 0. Promote to a typed dataclass or at least a fixed-key dict-from-the-keys-list with `KeyError` on miss.
- `deflect` is declared in `ABILITY_INFO`/`medium_power` and implemented in `apply_on_attack`, but it is missing from `ability_values`, so pricing/upgrade logic cannot select it consistently.
- `apply_on_attack` has a real copy-paste bug: the `deflect` branch reads `t_abilities.get("duelist")`, so a deflect-only defender can subtract `None` from ranged hit chance.

---

## Recommended order of attack

1. **Add validation first.** Validate creature keys, parent keys, ability keys, synergy keys, and campaign unit references at startup or in a dedicated test. This catches `RingWraithCaptain`, `TrollCaptian`, missing ability pricing, and orphan ability branches before any refactor moves code around. *(1 small commit, high leverage)*
2. **Add one seeded golden battle test.** Seed RNG, run a small fixed battle, and snapshot the winner/basic stats. It will not prove balance, but it gives every later refactor a tripwire. *(1 commit, low complexity)*
3. **Fix the known correctness bugs.** `deflect`, invalid campaign unit names, and the `Monster.__init__`/`level_up` ordering belong here. *(1 commit, visible behavior fix)*
4. **Consolidate duplicate balancers and reward modules.** Move balancers under `simwars/balance/`; keep one `reward_xp`. *(1 commit, mostly mechanical once validation exists)*
5. **Ability registry** (`@on_hit`, `@on_kill`, etc.). Biggest design win. Migrate a few abilities at a time, with unit tests as each one moves. *(1–2 commits)*
6. **Split `jsonclasses.py`** along the lines above; keep interactive choices in campaign/UI code, not constructors. *(1 commit, touches imports widely)*
7. **Move data out of `gamestages.py`** into `regions.json`. The validator from step 1 makes this much safer. *(1 commit, mostly mechanical)*
8. **`battlesim` decomposition** — extract `BattleConfig`, lift inner functions. *(1 commit)*

The key refinement: do not start with spelling/rename work. Those changes look cosmetic, but here they cross Python, JSON, tests, UI color maps, campaign data, and saved balance assumptions. Add validation and one golden test first, then rename with confidence.

---

## Appendix A — Ability registry, worked example (`lifesteal`)

### Current state

In `simwars/abilities/abilities.py`, inside the 100+ line `apply_on_hit` function, mixed in with 20 other `if a_abilities.get(...)` branches:

```python
if a_abilities.get("lifesteal", 0):
    lifesteal_level = a_abilities.get("lifesteal")
    if random.random() < 0.4 + lifesteal_level/10:
        mul = 0.1+lifesteal_level/5+attacker.synergies["lifesteal_multiplier_bonus"]
        heal = int(min(adamage, target.health) * mul)
        heal += attacker.synergies["berserk_heal_bonus"]
        attacker.health = min(attacker.max_health, attacker.health + heal)
        adamage -= round(max(heal/(4+lifesteal_level/2), 1))
        if heal >= 10 or attacker.health-heal < 5:
            add_event(round_logs, rond, f"{attacker.display_name} healed for {heal}!!")
```

To know that `lifesteal` exists you have to grep four files: this branch in `abilities.py`, its cost in `data/abilities_powerfulness.py`, its description in `model/jsonclasses.py:ABILITY_INFO`, and its synergies in `data/synergies.py`. Add a new ability and you'll forget one — `deflect` is in `ABILITY_INFO`, appears in `medium_power`, and is used in `apply_on_attack`, but is missing from `ability_values`, so pricing/upgrade logic cannot select it consistently.

### After the refactor

#### `simwars/abilities/registry.py` — new file (~40 lines)

```python
from dataclasses import dataclass, field
from collections import defaultdict

ON_ATTACK_ATK,   ON_ATTACK_TGT   = {}, {}
ON_HIT_ATK,      ON_HIT_TGT      = {}, {}
ON_KILL_ATK,     ON_KILL_TGT     = {}, {}
ON_TURN_START                    = {}

@dataclass
class Ability:
    # --- structural (declared in code, changes rarely) ---
    name: str
    description: str                  # was ABILITY_INFO[name]
    synergies: list[str] = field(default_factory=list)  # pairings only
    bonuses:   list[str] = field(default_factory=list)  # bonus keys this ability reads
    # --- numerical (filled at startup from balance.json) ---
    cost: float = 0.0                 # was ability_values[name]
    tier: str   = ""                  # "low" | "medium" | "high" | "extreme"
    hooks: dict[str, object] = field(default_factory=dict)

REGISTRY: dict[str, Ability] = {}

def _register(table, hook_name, name, **meta):
    def deco(fn):
        ability = REGISTRY.setdefault(name, Ability(name=name, **meta))
        for key, value in meta.items():
            setattr(ability, key, value)
        ability.hooks[hook_name] = fn
        table[name] = fn
        return fn
    return deco

# Tiny helpers so call sites read nicely
def on_hit_atk(name, **m):  return _register(ON_HIT_ATK, "on_hit_atk", name, **m)
def on_hit_tgt(name, **m):  return _register(ON_HIT_TGT, "on_hit_tgt", name, **m)
def on_kill_atk(name, **m): return _register(ON_KILL_ATK, "on_kill_atk", name, **m)
# ... etc

@dataclass
class HitCtx:
    attacker: object
    target: object
    damage: float
    enemy_team: set
    friendly_team: set
    atk_dead: set
    tar_dead: set
    round_logs: object
    rond: int
    is_cleave: bool = False
    events: list = field(default_factory=list)   # narration buffer
```

#### `simwars/abilities/sustain.py` — `lifesteal` lives here, with everything it needs

```python
import random
from simwars.abilities.registry import on_hit_atk

@on_hit_atk(
    "lifesteal",
    description="Heals based on damage dealt.",
    synergies=["crit", "berserk"],          # WHICH abilities synergize
    bonuses=["lifesteal_multiplier",        # WHICH bonus keys it reads
             "berserk_heal"],
)
def lifesteal(ctx, lvl):
    if random.random() >= 0.4 + lvl/10:
        return

    syn = ctx.attacker.synergies
    mul = 0.1 + lvl/5 + syn["lifesteal_multiplier"]
    heal = int(min(ctx.damage, ctx.target.health) * mul) + syn["berserk_heal"]

    ctx.attacker.health = min(ctx.attacker.max_health, ctx.attacker.health + heal)
    ctx.damage -= round(max(heal / (4 + lvl/2), 1))

    if heal >= 10 or ctx.attacker.health - heal < 5:
        ctx.events.append(f"{ctx.attacker.display_name} healed for {heal}!!")
```

The decorator carries the **structural** knowledge: this ability exists, what it does, which other abilities it cares about, which bonus keys it reads, and which hook(s) it participates in. It does **not** carry numbers. The registry should merge repeated decorators for the same ability instead of overwriting the previous spec, because some abilities may eventually need both attacker and defender hooks.

#### Numbers live in `data/balance.json` — machine-writable, balancer-owned

The numerical knobs the balancer tunes (cost, tier, synergy magnitudes) live in one JSON file:

```json
{
  "abilities": {
    "lifesteal": {"cost": 9.6,  "tier": "low"},
    "crit":      {"cost": 16.6, "tier": "low"},
    "cleave":    {"cost": 62.3, "tier": "high"}
  },
  "synergies": {
    "lifesteal+crit":    {"lifesteal_multiplier": 0.1},
    "lifesteal+berserk": {"berserk_heal": 1},
    "crit+execute":      {"crit_multiplier": 0.15, "execute_threshold": 0.05}
  }
}
```

At startup the registry stitches the two halves together and cross-validates:

```python
# every registered ability must have an entry, and vice versa
for name, ab in REGISTRY.items():
    cfg = balance["abilities"][name]      # KeyError = loud failure at startup
    ab.cost, ab.tier = cfg["cost"], cfg["tier"]

unknown = set(balance["abilities"]) - set(REGISTRY)
if unknown: raise ValueError(f"balance.json references unknown abilities: {unknown}")
```

`get_synergy_bonus()` (currently in `jsonclasses.py`) becomes a dozen lines that walks `REGISTRY[*].synergies` for the pairings and `balance["synergies"]` for the magnitudes.

#### Why split mechanics from numbers

The reason for keeping the code/data split isn't aesthetic — it's about **who can write each file safely**.

- **Mechanics change rarely** and require human judgment (new ability, behavior tweak). A developer edits Python.
- **Numbers change every balance run** — `tests/ability_tester.py` already produces updated costs, and you'll want to do this often. A *script* needs to rewrite this file.

If costs lived in the decorator, the balancer would have to do source-level edits (AST or regex) to update them: fragile, ugly diffs, easy to corrupt the file. The current `data/abilities_powerfulness.py` works as a data file *only because* it happens to be a flat dict literal — it's pretending to be JSON. Make it actually JSON and the balancer becomes `data = json.load(f); tune(data); json.dump(data, f)` — a trivial round-trip with no risk of touching code.

The decorator stays the source of truth for **structure** (the things a balancer should never invent on its own). The JSON file is the source of truth for **numbers** (the things a balancer must be free to rewrite). Startup validation between the two catches drift in both directions — same pattern as Appendix B.

#### `battlesim.attack` — the dispatcher

The current call:

```python
if attacker.abilities or defender.abilities:
    tdamage, adset, ddset = apply_on_hit(
        attacker, defender, tdamage, adset, ddset,
        enemy_front, friendly_front, round_logs, rond)
```

Becomes:

```python
from simwars.abilities.registry import ON_HIT_ATK, ON_HIT_TGT, HitCtx

ctx = HitCtx(attacker, defender, tdamage, enemy_front, friendly_front,
             adset, ddset, round_logs, rond)

for name, lvl in attacker.abilities.items():
    fn = ON_HIT_ATK.get(name)
    if fn: fn(ctx, lvl)

for name, lvl in defender.abilities.items():
    fn = ON_HIT_TGT.get(name)
    if fn: fn(ctx, lvl)

for e in ctx.events:
    add_event(round_logs, rond, e)

tdamage, adset, ddset = ctx.damage, ctx.atk_dead, ctx.tar_dead
```

### What this buys you, concretely

| Before | After |
|---|---|
| Ability mechanics + structural metadata live across several files | Ability mechanics + structural metadata live together; balance numbers stay in JSON |
| Adding `vampirism` = edit `abilities.py`, `abilities_powerfulness.py`, `synergies.py`, `ABILITY_INFO` | Adding `vampirism` = add one decorated function plus one balance JSON entry |
| Drift: `deflect` is in `ABILITY_INFO`, `medium_power`, and `apply_on_attack` but absent from `ability_values`. Pricing/upgrade logic cannot select it consistently. | Startup validation requires every registered ability to have an entry in `balance.json` (and vice versa); a missing one is a loud error at import, not a silent bug. |
| Balancer rewrites `abilities_powerfulness.py` — a Python source file, awkward to edit programmatically | Balancer rewrites `balance.json` — a pure data round-trip via `json.dump` |
| `assasinate` vs `assassinate` typos compound across 4 files | One spot to fix |
| `unit.synergies["lifesteal_multiplier_bonus"]` typos return 0 silently (it's a `defaultdict(int)`) | Synergy keys can be auto-generated from `REGISTRY[*].synergies`, validated at startup |
| The `lifesteal` behavior is buried inside a 240-line hook function with many unrelated branches | One function named `lifesteal`, greppable instantly |
| `apply_on_attack` has the copy-paste bug `deflect_level = t_abilities.get("duelist")` (`abilities.py:33`) — easy to miss in a wall of similar `.get()` calls | Each ability is its own function; a bug like this can't span ability boundaries |
| Unit-testing one ability means standing up two `Monster` objects and calling `apply_on_hit` with 9 arguments | `lifesteal(HitCtx(...), lvl=3)` — directly testable |

The biggest qualitative shift: **the ability becomes the unit of code**, instead of being scattered shards of a system. Once that's true, all the meta-work (balancing, listing, validating, documenting) becomes "iterate the registry" instead of "remember to update four lists in lockstep."

---

## Appendix B — Preventing hard-coded string drift across the codebase

The root problem is that string keys are used as **distributed enums without an enum** — you can't typo `Color.RED` into `Color.RD` because `Color.RD` doesn't exist, but you can absolutely type `"RingWraith"` in one file while the creature data says `"Ringwraith"`. The same class of bug hits unit keys, faction names, stat names, ability names, synergy bonus keys, and damage types.

Three approaches, in order of cost-to-benefit:

### 1. Make the data the source of truth, then validate at startup (cheapest, biggest win)

The JSON files already *implicitly* define the universe of valid strings. Load them, then run a one-time validator that walks every other file and asserts every referenced string exists:

```python
# simwars/validate.py — runs at import time
KNOWN_UNITS    = set(cre_dict)                                # from creatures.json
KNOWN_FACTIONS = {v["aainherits"] for v in cre_dict.values()
                  if v.get("aainherits")}
KNOWN_STATS    = {"health","armor","accuracy","power","attacks","value"}

def validate_region(name, allowed, fights):
    bad = set(allowed) - KNOWN_FACTIONS
    if bad: raise ValueError(f"{name}: unknown factions {bad}")
    for stage in fights:
        bad = set(stage) - KNOWN_UNITS
        if bad: raise ValueError(f"{name}: unknown units {bad}")
```

Cost: ~50 lines. Catches every drift bug *the moment Python imports the module*, instead of mid-battle. This alone would have caught `RingWraithCaptain` vs `RingwraithCaptain`, `TrollCaptian` vs `TrollCaptain`, and missing ability-pricing entries like `deflect` instantly.

### 2. Replace the silent-default with a strict lookup (smallest change, kills one bug class)

The single most dangerous pattern in the codebase is `unit.synergies["lifesteal_multiplier_bonus"]` against a `defaultdict(int)` — typos return `0` and the bug is invisible. Switch synergies to a plain `dict` populated with all known keys at startup, so a typo raises `KeyError` immediately. Or use a small dataclass instead of a dict so attribute access is checked.

### 3. Generate constants from the data (one extra step)

A one-line script that emits `simwars/keys.py`:

```python
# auto-generated, do not edit
class Units:
    MordorOrcSword = "MordorOrcSword"
    BlackNumenoreanDreadKnight = "BlackNumenoreanDreadKnight"
    ...
class Factions: ...
class Stats: ...
```

Now `gamestages.py` writes `{Units.MordorOrcSword: 35}` and your editor autocompletes + flags typos. Cost: regenerate when you add a unit. This is what big games do, but it's overkill until the codebase grows another 2–3x.

### What I'd actually do here

**Just #1 and #2.** They're ~100 lines together, no new tooling, no codegen, and they convert "silent corruption mid-game" into "loud error at startup." #3 is only worth it once you're confident the JSON schema itself is stable — right now you'd be regenerating constantly.

A complementary move: when you do the **registry refactor** from Appendix A, the registry itself becomes the source of truth for ability names and synergy keys, so #1 falls out for free in that domain. The same shape applied to factions (one `factions.py` that declares them) and stats (one `Stat` enum) extends the protection without much extra work.

---

## Appendix C — Making the codebase testable

The codebase has roughly four testability blockers, ranked by how much they hurt:

### 1. `input()` and `print()` are interleaved with logic — the single biggest blocker

`Monster.__init__` calls `level_up` in a loop before the object is fully initialized, and `level_up` can call `input()`. **Constructing a level-5 Monster can prompt the user or read fields that do not exist yet.** Same problem in `game.py`, `chat_test.py`, `gamestages.py` (`input(text)` gates every stage), `battlesetup` (asks "Stats:" before showing). You cannot run any of this headlessly without stubbing stdin.

Fix: a hard rule — **logic functions never touch stdin/stdout**. They return data, raise exceptions, or call a callback. A thin UI shell at the top of the call stack does the printing and prompting. Concretely:

- `level_up(unit, ability_choice=None, on_choice=None)` — pass in the chosen ability, or a callable that picks one. Tests pass a deterministic stub.
- `battlesetup`, `run_stage`, etc. return result dicts; the campaign loop in `game.py` does the `input()`/`print()`.
- `team_ui` (the Textual app) is already isolated — keep it that way and never call it from non-UI code paths.

### 2. Randomness has no seam

Every `random.random()` / `random.choice()` / `random.sample()` call uses the global module RNG. You can `random.seed(42)` at the top of a test, but it's fragile (any code that runs between seed and assertion shifts the stream) and you can't isolate two parallel tests. Two options:

- **Minimal**: keep using the module RNG, but every test starts with `random.seed(N)` and asserts on a known-good snapshot. Good enough for golden/regression tests.
- **Proper**: thread an `rng: random.Random` through `simulate_battle` and its helpers. More work, but lets you test "what does crit do exactly?" without running a whole battle.

Start with the minimal version. Upgrade later if and when you actually need it.

### 3. Hidden global state survives across tests

- `last_kill_index` in `battle_narration.py` is a module global mutated every round — two tests in the same process produce different results depending on order.
- `LEVEL_UP_DEFAULTS = {}` accumulates user-saved defaults forever.
- `SIM_CACHE = {}` in the balancer.
- `cre_dict` is loaded at module import and then *reassigned* by `build_full_cre_dict(cre_dict)` — meaning the dict shape depends on import order, and any test that wants different creature data has to monkeypatch the module.

Fix: kill the module globals. `last_kill_index` belongs in the per-battle narration state (you already have `round_logs` — same idea). `cre_dict` should be returned by a `load_creatures(path)` function, not assigned at import. This is also a precondition for parallel test execution.

### 4. Nothing is testable at the unit level because there are no units

`simulate_battle` is a 500-line function with nested closures. There's nothing smaller to test. Conversely, once you do the **registry refactor from Appendix A**, every ability is a 10-line function with one parameter — those are unit tests you can write in 5 lines each:

```python
def test_lifesteal_heals_capped_at_max_health():
    ctx = HitCtx(attacker=make_orc(health=8, max_health=10),
                 target=make_orc(health=20), damage=10, ...)
    random.seed(0)
    lifesteal(ctx, lvl=3)
    assert ctx.attacker.health <= ctx.attacker.max_health
```

That's the real payoff of the registry refactor — testability falls out of it for free.

### What I'd actually do, in order

1. **Test fixtures first**: `make_unit(key, level=1, abilities={})` that constructs Monsters without ever prompting (i.e. fix `Monster.__init__` to not call `level_up`, or call a deterministic version of it).
2. **One golden test**: seed RNG, run a fixed battle, snapshot the result. Now any refactor has a tripwire. ~30 lines, catches 80% of accidental regressions.
3. **Move all `input()` out of `simwars/`** into `game.py` and the Textual UI. Logic becomes callable.
4. **Then the registry refactor** — and write a unit test per ability as you migrate it. By the time you're done, you have 30+ tests for free.
5. **Kill the module globals** opportunistically as you touch each file.

The shape this gives you: a `tests/unit/` for the ability hooks and pure helpers, a `tests/golden/` for seeded end-to-end battle snapshots, and the existing `tests/` folder gets renamed to `simwars/balance/` because none of it is actually tests.
