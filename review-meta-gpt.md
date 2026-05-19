# Simulation Wars Review Synthesis

This document compares `REVIEW.md` and `review-gpt.md`, then synthesizes their recommendations into one practical refactor path.

## Executive Summary

The two reviews largely agree on the diagnosis: Simulation Wars has a strong data-driven game core, but combat rules, ability behavior, creature data, progression, narration, plotting, CLI prompts, balance scripts, and tests are too tightly coupled.

The best combined recommendation is not to begin with a large rewrite. Start by adding validation, deterministic test rails, and a few correctness fixes. Then migrate toward a cleaner architecture: ability registry, split model/data/progression modules, structured battle state, structured battle results, and side-effect-free combat logic.

In short:

1. Add guardrails first.
2. Fix known correctness bugs.
3. Make simulations reproducible.
4. Separate pure logic from input/output.
5. Refactor abilities and combat behind tests.

## Where The Reviews Agree

Both reviews identify the same major pressure points.

### Ability System

Both reviews see the `if`/`elif` style ability implementation as one of the highest-leverage refactors.

Current problem:

- Ability mechanics are spread across hook functions like `apply_on_attack`, `apply_on_hit`, `apply_on_kill`, and `apply_on_turn_start`.
- Ability metadata is spread across multiple places: descriptions, power values, synergies, and implementation.
- Small copy-paste bugs are easy to miss, such as `deflect` reading the `"duelist"` level.

Synthesized recommendation:

- Introduce an ability registry keyed by ability name.
- Keep hook concepts such as `on_attack`, `on_hit`, `on_kill`, and `on_turn_start`.
- Co-locate each ability's mechanics with structural metadata.
- Keep machine-tuned balance numbers in JSON or another data file that tools can safely rewrite.
- Validate that every data-defined ability has a registered implementation, and every registered ability has balance metadata.

### Battle Simulation

Both reviews agree that `simulate_battle()` is doing too much.

Current problem:

- It owns frontline management, turn order, melee/ranged loops, hit chance, damage, abilities, death cleanup, plotting, narration, sleeping, XP, and result formatting.
- Many helpers are nested or tightly coupled to local state.
- The current shape makes it difficult to test individual battle mechanics.

Synthesized recommendation:

- Keep `simulate_battle()` as the public entry point initially.
- Introduce a `BattleConfig` or `BattleOptions` object.
- Introduce explicit `BattleState`.
- Introduce structured `BattleResult`.
- Extract mechanics incrementally: frontlines, attack resolution, death cleanup, ability dispatch, XP, narration, and plotting.
- Move side effects such as sleeping, plotting, and printing outside the pure combat core.

### Data Validation

Both reviews strongly recommend validating data early.

Current problem:

- Creature IDs, campaign references, ability names, synergy keys, and damage types behave like distributed string enums.
- Typos such as `RingWraith` vs `Ringwraith`, `TrollCaptian`, or missing ability pricing can fail late or silently.
- `defaultdict(int)` for synergies can hide misspelled synergy keys by returning `0`.

Synthesized recommendation:

- Add startup or test-time validation for:
  - creature keys
  - parent/inheritance keys
  - required creature fields
  - campaign fight unit references
  - faction/tag references
  - ability names
  - ability pricing entries
  - synergy keys
  - damage types
- Replace silent synergy lookup with a strict dict or typed structure.

### Testability

Both reviews agree that the code needs a small safety net before major refactors.

Current problem:

- Logic can call `input()` or `print()` directly.
- Construction of a `Monster` can trigger leveling and prompts.
- Randomness uses the module-level RNG.
- Hidden globals can leak across tests.
- Some files under `tests/` are actually balance scripts.

Synthesized recommendation:

- Add deterministic smoke tests first.
- Add a seeded golden battle test.
- Make unit construction non-interactive.
- Thread an RNG through battle simulation, or at minimum centralize seeding.
- Move balance scripts out of `tests/`.
- Make data-writing tools require explicit output paths or `--write`.

### Duplicate Or Confused Ownership

Both reviews call out duplicated or misplaced responsibilities.

Examples:

- Multiple reward/XP implementations.
- Multiple team-building helpers.
- `jsonclasses.py` doing data loading, inheritance, `Monster`, leveling, ability picking, synergies, and tier derivation.
- Campaign region data living as Python code.
- Balance scripts duplicated across `simwars/` and `tests/`.

Synthesized recommendation:

- Keep one reward module.
- Keep one unit factory/team builder.
- Split `jsonclasses.py`.
- Move region definitions into JSON after validators exist.
- Move balance/dev scripts into `simwars/balance/` or `tools/`.

## Where The Reviews Differ

The reviews are complementary rather than contradictory.

### `REVIEW.md` Is Broader And More Operational

`REVIEW.md` gives a wider repo-level migration plan. It emphasizes:

- Ability registry.
- Duplicate balancer cleanup.
- Splitting `jsonclasses.py`.
- Moving `gamestages.py` data to JSON.
- Cleaning dead/confused state.
- Fixing `Monster.__init__` / `level_up` coupling.
- Preventing string drift.
- Moving prompt/print behavior out of logic.
- Consolidating reward systems.

It is stronger as a practical roadmap.

### `review-gpt.md` Is More Combat-Architecture Focused

`review-gpt.md` gives a stronger target shape for battle internals. It emphasizes:

- A small combat domain core.
- Explicit `BattleState`.
- Structured `BattleResult`.
- Injectable randomness.
- Identity-aware teams or a `Team` wrapper.
- Stable `creature_id` on `Monster`.
- Typed combat events.
- Narration as a pure renderer over combat events.

It is stronger as a target architecture for combat.

## Recommended Unified Order

This order combines the safer sequencing from `REVIEW.md` with the cleaner combat architecture from `review-gpt.md`.

### 1. Add Import Safety And Data Validation

Do this before moving code around.

- Add `if __name__ == "__main__"` guards where needed.
- Validate creature IDs, parent IDs, required fields, ability names, synergy keys, and campaign unit references.
- Make validation available as both a startup check and a test.
- Catch known drift before larger refactors hide it.

### 2. Fix Known Correctness Bugs

Small visible fixes should come early.

- Fix `deflect` reading `"duelist"`.
- Fix invalid campaign unit names and casing drift.
- Remove or localize obvious global state such as narration cursors.
- Stop unsafe default writes from balance scripts.

### 3. Add Deterministic Test Rails

Create a small safety net before architecture work.

- Add seedable RNG to `simulate_battle()`.
- Add one seeded golden battle test.
- Add creature-load and campaign-reference validation tests.
- Add a no-prompt unit construction path for tests and balance scripts.

### 4. Separate Logic From User Input

Make core code callable without blocking.

- Stop `Monster.__init__` from prompting indirectly through `level_up`.
- Move ability choice prompts to CLI/Textual/UI layers.
- Let model/progression code accept a chooser callback or deterministic default.
- Keep `input()` and `print()` out of `simwars/` logic modules where possible.

### 5. Consolidate Duplicate Ownership

Clean up before deeper refactors.

- Keep one XP/reward implementation.
- Keep one unit factory/team builder.
- Move balance tools out of `tests/`.
- Make data-writing tools explicit and safe.
- Avoid broad spelling renames until validation and tests are in place.

### 6. Introduce The Ability Registry

This is the biggest design win.

- Add a registry and hook decorators.
- Migrate abilities one hook or one ability at a time.
- Add unit tests as each ability moves.
- Keep mechanics in Python and balance numbers in data.
- Validate registry/data consistency.

### 7. Split `jsonclasses.py`

Once construction, prompting, and ability metadata are cleaner, split the module.

Possible split:

- `model/creature_data.py`: loading, inheritance, defaults, validation, tier derivation.
- `model/monster.py`: `Monster` only.
- `progression/leveling.py`: XP, level-up, hero/oliphaunt progression, ability choices.
- `abilities/` or `data/abilities`: ability registry and metadata.

### 8. Move Campaign Data To JSON

Do this after validators exist.

- Move region stages, multipliers, and allowed/forbidden tags out of Python.
- Keep `gamestages.py` focused on running stages.
- Validate region JSON against creature IDs and tags.

### 9. Decompose Combat Around Battle State

This is the larger combat refactor, made safer by previous steps.

- Add `BattleOptions` / `BattleConfig`.
- Add `BattleState`.
- Add `BattleResult`.
- Extract frontline logic.
- Extract attack resolution.
- Extract death cleanup.
- Move XP, plotting, narration, and sleeping out of the core loop.
- Preserve the old tuple-style API temporarily if callers still depend on it.

### 10. Add Typed Combat Events And Pure Narration

Once combat has a clearer state object, make logs structured.

- Emit `CombatEvent` records from combat.
- Make narration render from `list[CombatEvent]`.
- Keep narration state per battle.
- Stop relying on module-level narration globals.

## Priority Matrix

### Do First

- Validation.
- Import safety.
- Fix `deflect`.
- Seeded battle smoke test.
- Non-interactive unit construction.

### Do Next

- Move balance scripts out of `tests/`.
- Consolidate reward logic.
- Add ability registry.
- Split user input away from leveling.

### Do Later

- Split `jsonclasses.py`.
- Move campaign data to JSON.
- Introduce `BattleState` and `BattleResult`.
- Replace set-based teams with list/team-wrapper semantics.
- Add stable `creature_id`.

### Avoid Starting With

- Broad spelling renames.
- Full combat rewrite.
- Moving all campaign data before validators exist.
- Reorganizing every module at once.

Those changes are worthwhile, but they cross too many surfaces to be safe as first moves.

## Final Take

`REVIEW.md` has the stronger migration order. `review-gpt.md` has the stronger combat-domain target. The best path is to combine them:

1. Use `REVIEW.md` for sequencing.
2. Use `review-gpt.md` for the desired battle architecture.
3. Start with validation, determinism, and tests.
4. Then refactor abilities and combat incrementally.

The strategic goal is to turn Simulation Wars from an organically grown simulator into a small set of reliable domains:

- data loading and validation
- unit construction
- progression
- abilities
- combat simulation
- narration/rendering
- campaign/UI shell
- balance tooling

Once those boundaries exist, future balancing and feature work should become much less fragile.
