# Code Review — simulation_wars

*Reviewed by Claude (Fable 5), 2026-06-11. Scope: whole codebase on branch `review3`, focused on strategic refactorings, simplicity, and best practices.*

This is a fun, ambitious project — a working campaign game with a real-time TUI shop, an extensible ability system with synergies, plotted battle stats, and narration. The decorator-based ability registry (`on_hit`/`on_kill`/...) in `simwars/abilities/abilities.py` is genuinely good design: adding an ability is one decorated function. The review below is organized as (1) the big strategic refactorings, (2) bugs I found while reading — several are crashes or silent no-ops worth fixing first, and (3) smaller cleanups.

---

## Part 1: Strategic refactorings

### R1. The `Monster.abilities` property silently swallows writes — fix this first

`monster.py:87-99` makes `abilities` a computed property that returns a **new merged dict** every call. Any code that does `unit.abilities[x] += 1` mutates that temporary dict and the change is **silently thrown away**. I verified this:

```python
m = crereturn('HighElfSwords')
m.abilities['crit'] = 3
print(m.abilities)   # {} — the write vanished
```

This means several core features are currently no-ops:

- **All ability gains from leveling up** — `levels.py:210-214` and `levels.py:244-248` (`unit.abilities[can_choose] += 1`)
- **Hero powers** — `levels.py:167-169` (`hero.abilities[x] = 1`)
- **The testudo formation** — `team_functions.py:63-66` (deflect is never actually added)

The `@abilities.setter` (`monster.py:189-191`) makes it worse: `unit.abilities = {...}` writes to `base_abilities`, but `unit.abilities[k] = v` doesn't — two near-identical spellings with opposite outcomes.

**Recommendation:** remove the setter and add one explicit method, then route every mutation through it:

```python
def add_ability(self, name, levels=1, temporary=False):
    target = self.temp_abilities if temporary else self.base_abilities
    target[name] = target.get(name, 0) + levels
    self.synergies = get_synergy_bonus(self)
```

This also fixes a subtle inconsistency: today some call sites remember to refresh `synergies` after adding an ability and some don't (e.g. `levels.py:211` bumps a level without recomputing synergies; `army_bonuses.py` ability_adder never recomputes them). Centralizing the mutation makes that impossible to forget. `ability_adder` in `army_bonuses.py:4-8` and the enhance/unenhance pair in `ring_powers.py` then collapse into calls to this method.

### R2. Separate the simulation engine from the terminal I/O

`input()`, `print()`, and `time.sleep()` are woven through the core simulation:

- `battlesim.py:118` — `check_dead` calls `input(...)` as a debug assertion mid-battle
- `battlesim.py:451` — `input("WHAT!!!")` inside the round loop
- `battlestats.py:129,134` — `input("I'm Broken. l.128 battlestats.py")`
- `army_bonuses.py:158` — `input(f"You got the {bonus_name} army boost")` inside bonus application
- `levels.py` — `input()` prompts inside `level_up`, which is called from inside `attack()` (`battlesim.py:190`) — a battle can stop mid-swing to ask a question

This is the single highest-leverage structural change: make `simulate_battle` a pure function of (teams, config, rng) → result, with zero input/print/sleep. Benefits compound:

- You can run thousands of headless battles for balancing (which `battle_worker.py` and `chat_test.py` clearly want — they already pass `stats=False, sleep=False` and hope nothing prompts).
- Debug assertions become `assert` or `logging.warning` instead of stalls.
- The campaign layer (`game.py`, `gamestages.py`) becomes the only place that talks to the player.

A practical pattern: replace the `input(...)` debug traps with a module-level `logger`, and have `simulate_battle` *return* events (you already collect `round_logs` and `damage_events`) and let the caller decide whether to print, sleep, or plot. The plotting calls (`init_plot_state`/`update_plots`) could be a callback parameter (`on_round=None`) rather than baked-in flags.

### R3. Introduce an `Army` class (your todo.txt already wants this)

Campaign state is currently threaded as loose tuples through callbacks: `stage_func(player_team, gold, reward_player, difficulty, stopped, formation)` (`game.py:240`), and `run_stage`/`make_stage` pass six positional args along. Meanwhile `battlesetup` returns either 2 or 4 values depending on `want_gold` (`crea_asbly.py:119-121`) — a return-arity that changes based on a flag is a classic source of unpack bugs.

A small class makes most of this evaporate:

```python
@dataclass
class Army:
    units: set[Monster]
    gold: int = 0
    nation: str = "None"
    formation_bonus: float = 1.0
    tension: float = 1.0

    @property
    def value(self): return sum(u.value for u in self.units)
    def heal(self, regain): ...
    def save(self, path): ...
```

Then `store_team`, `healC` (defined twice — `game.py:39` and `gamestages.py:11`, with different regain values!), `test_team`, `heal_army`, and `update_team` become methods, and the stage functions take `(army, difficulty)` and return the mutated army. `TeamState` in `battlesim.py` stays as the battle-scoped wrapper, but could be constructed *from* an Army.

### R4. Stop mutating shared global state, especially `cre_dict`

Several systems work by permanently editing the global creature dictionary in place:

- `nations.py:29-61` — `nation_buffs`/`alignment_buffs` multiply `cre_dict[...]["value"]` in place. Calling them twice compounds the discount; there is no way to undo or re-derive the base values. Note `campaign()` calls `nation_buffs` *and then* `align()` which calls `alignment_buffs` — both stack onto the same shared dict for the rest of the process.
- `gamestages.py:207` and `nations.py:64` — `Mirkwood()` and `goblin_buffs` hard-set `cre_dict["GoblinFanatic"]["value"] = 20`.
- Module-level globals as hidden state: `nations.nation`/`alignment`/`anti_alignment`, `ring_powers.enhanced` (`ring_powers.py:4`), `battle_narration.last_kill_index` (`battle_narration.py:4` — never reset between battles, so kill-streak detection is wrong from the second battle on), `levels.LEVEL_UP_DEFAULTS`.

**Recommendation:** keep `cre_dict` immutable after load, and compute price modifiers at point of use:

```python
def unit_cost(key, ctx):   # ctx holds nation, alignment
    return round(cre_dict[key]["value"] * ctx.price_multiplier(key), -1)
```

A single small `CampaignContext` (or the `Army` class from R3) can own nation/alignment/ring state. This eliminates a whole category of "value drifted because some function ran twice" bugs, and makes `chat_test.py`-style batch experiments trustworthy (right now any test that touches nations contaminates every later test in the same process).

### R5. Deduplicate — the same logic exists in 2-4 places

Each of these is one extraction away from disappearing:

| Logic | Copies |
|---|---|
| `remove_accents` | `monster.py:30`, `levels.py:11` |
| `healC` | `game.py:39` (regain 1), `gamestages.py:11` (regain 0.4) — same name, different behavior |
| `teamadd` + Mumakil-baby rule | `crea_asbly.py:16`, `team_ui.py:60`, plus a third inline copy at `crea_asbly.py:83-88` |
| `crereturn` | `crea_asbly.py:29`, `team_ui.py:83` |
| `formation_dict` | `game.py:294`, `crea_asbly.py:9` |
| Damage randomize/resist/weak/stun logic | `battlesim.py:95-106` (`damage`) and `abilities.py:10-23` (`damage_num`) — already drifted: one rounds resist, the other doesn't |
| Melee hit-chance roll | `battlesim.py:141-144` and again inside `cleave` (`abilities.py:743-745`) with slightly different constants |
| The four `action_buy_*` methods | `team_ui.py:329-382` — identical except the cap; parametrize: `def _buy(self, cap)` |
| Six `level_*_melee/ranged` functions | `levels.py:267-391` — same shape, different constants; see R7 |
| Ten region functions | `gamestages.py:144-228` — all are `make_region(name, gamestages[name]["stages"], forbidden=...)`; replace with `def region(name): return make_region(name, **gamestages[name])` and the `regiondict` in `game.py` becomes `{1: "Goblin town", ...}` |
| Elite-sorting key `u.level * 120 * u.value / 150 + u.value` | `game.py:53`, `ring_powers.py:64` |

The drifted `healC` pair is the cautionary tale: duplication here isn't just verbosity, it's already producing behavior differences nobody chose deliberately.

### R6. Tame the giant signatures with result/config objects

- `battlesetup` (`crea_asbly.py:48-70`) takes **20 parameters**, four of which are formation/army-bonus flags added recently. `simulate_battle` returns a 7-tuple that callers unpack as `team1, team2, team1f, rond, team1fh, team2fh, team2f`.
- Returning a `BattleResult` dataclass (`winner`, `survivors`, `rounds`, `starting_teams`, `starting_health`, ...) makes every call site clearer and lets you add fields without breaking unpacking.
- Likewise group the battle options: `BattleOptions(narration=..., plots=..., sleep=..., xp=..., chokepoint=..., formations=(1,1))`. Most callers set 2-3 of these; the rest default.
- Fix `want_gold` changing the return arity (see R3) — always return the same shape.

### R7. Make the numeric design data, not code

A large share of the code is hand-tuned constants embedded in arithmetic (`levels.py` paths, `frontlines.py` scaling, `carryover_elite`, every ability formula). You're clearly iterating on balance (recent commits: "rebalencing units", "balencing, fixing"). Two targeted moves:

1. **Level paths as tables.** The six `level_*` functions differ only in growth rates and caps:
   ```python
   PATHS = {
     "tough_melee": dict(hp_pct=0.13, hp_cap=10, pow_pct=0.04, pow_cap=3,
                         armor_every=2, armor_max=26, attacks_every=7, acc_every=5),
     ...
   }
   ```
   One `apply_level(unit, PATHS[path])` function replaces ~125 lines, and balance tweaks become data edits — eventually movable into JSON next to `creatures.json`.

2. **Simple abilities as data.** Many ON_HIT abilities are exactly "with chance f(level): multiply or add to ctx.value / debuff a stat" (`crit`, `block`, `slow`, `cripple`, `stun`, `fear`...). A small table of `(trigger_chance, effect)` entries plus a generic runner would shrink `abilities.py` substantially, while complex ones (cleave, splash, reincarnate) stay as functions. Optional — the current registry is fine — but it would pull the balance knobs into one visible place alongside `abilities_powerfulness.py`.

Also: `levels.py:185` re-opens and re-parses `faction_abilities.json` from disk on **every** ability-gaining level-up — load it once at module level like `names.json`.

### R8. Project layout and entry points

- **`game.py` runs the game at import time** (`game.py:303` onward is module-level `input()` calls). Anything that imports it launches the game. Wrap in `def main():` + `if __name__ == "__main__":`, and consider moving it to `simwars/__main__.py` so `python -m simwars` works.
- **Tests live in `tests/__pycache__/`** — `test_levels.py` and `ability_tester.py` are inside a `__pycache__` directory, which pytest ignores by default and most tools treat as disposable. Move them to `tests/`.
- `requirements.txt` duplicates `pyproject.toml` dependencies (you have `uv.lock`; drop requirements.txt).
- `Outdated/` and `simwars/data/outdated_creatures.json` — git history already preserves these; delete.
- The `# /// script` PEP-723 headers on `battlesim.py`, `team_ui.py`, `battleplotting.py` claim `requires-python = ">=3.9"` while the package requires 3.14, and these files aren't run as standalone scripts anymore — remove the headers.
- `chat_test.py` / `chat_ranged_test.py` / `basic_run.py` are balancing harnesses at the repo root — a `scripts/` or `tools/` folder would mark them as such. `stat_transferer.py` writes to `skilltester.json` at *import* time; make it a `main()`.

### R9. Inject randomness for testability

Every module calls the global `random` directly, so no battle is reproducible. Thread a single `random.Random` instance through (or set it on `CombatStatus`): `simulate_battle(..., rng=random.Random(seed))`. Then balancing runs become repeatable, flaky-looking behavior becomes debuggable ("seed 1234 reproduces the crash"), and you can write real assertions in tests instead of eyeballing. This pairs with R2 — a pure, seeded engine is the foundation the rest of the wishlist (stat prediction in todo.txt) builds on.

---

## Part 2: Bugs found while reading

These are ordered roughly by impact. Several are guaranteed crashes on code paths you'll hit in a normal campaign.

### Crashes

1. **`gamestages.py:466`** — `ls.level_up(x, 2, False)` levels up the *loop index* (an int), not the unit. Should be `_z`. Crashes with `AttributeError` at final-battle stage 4+ (when `round(x/5) >= 1`). Also note this loop calls `level_up` once per unit per iteration but never uses `_z`.
2. **`team_functions.py:27`** — `len(cre_dict[x.inherits]["aainherits"] for x in team)` calls `len()` on a generator → `TypeError` every time `tribes_tension` runs (end of every region).
3. **`ring_powers.py:65`** — `random.randint(len(sort_team)*0.75, len(sort_team))` passes a float → raises. Also `randint(..., len(sort_team))` can return `len(sort_team)`, and after `- 1`... but if `corrupt_level` ends up `len-1` it's fine — the float is the crash.
4. **`ring_powers.py:11`** — at late stages the computed range inverts: stage 10 gives `randint(9, 8)` → `ValueError`; stage 8-9 can yield index 8 into an 8-element list → `IndexError`. Clamp with `min(..., len(powers)-1)` and ensure low ≤ high.
5. **`ring_powers.py:69`** — `corrupt` passes a single `Monster` as `team2` to `battlesetup`, which expects a set; `simulate_battle` will iterate the Monster. Wrap it: `{corrupted}`.
6. **`ring_powers.py:73-78`** — `unenhance` checks `"fear" in x.abilities` (merged view) but decrements `x.temp_abilities["fear"]` → `KeyError` for any unit whose fear is a *base* ability.
7. **`team_functions.py:37-38`** — `random.sample(list(team), tension_level)` raises `ValueError` whenever tension exceeds team size (small army, high tension).
8. **`abilities.py:639`** — warcry: `ctx.round % (4 - unit.synergies["command_bonus"])` — `command_bonus` can make the modulus 0 or negative; same pattern in `banner` (`8 - banner_level`) and `fortify` (`9 - fortify_level`). Guard the denominators.
9. **`abilities.py:649`** — warcry references loop variable `i` after the loop; `NameError` if `friendly_team` is empty (and `if i != 0` is also wrong when the loop breaks at i=0).
10. **`abilities.py:563`** — assassinate: `max([x.value for x in ctx.enemy_front])` → `ValueError` on an empty frontline.

### Silent wrong behavior

11. **`battlesim.py:166-173`** — in `attack()`, when the defender has any ability, the carefully computed `tdamage` (randomized + resist/weak/stun adjusted) is **discarded** and replaced by `apply_on_hit(..., attacker.power, ...)` — raw power goes in as the damage base. Resistances and weaknesses currently do nothing against ability-holding units. Pass `tdamage` instead of `attacker.power`.
12. **`game.py:11-19`** — `set_attack_order` iterates a set of *name strings*, checks `isinstance(value, int)` on an `input()` result (always `str`), and sets `front_first` on the string. The whole feature is a no-op. It needs to iterate units matching the chosen name and `int(value)` the input.
13. **`game.py:98-103`** — `heal_army` has `return None` *inside* the for loop: only one arbitrary unit ever gets healed.
14. **`game.py:204`** — `all(True for x in player_team if ...)` is always `True` (it's a generator of `True`s). The goblin check should be `all("Goblin" in x.base_name or x.is_hero for x in player_team)`.
15. **`game.py:173-178`** — `ring = True if ring == "y" else False` followed by `if ring == "y":` — the second check compares a bool to `"y"`, dead code. (Lines 175-178 can be deleted entirely.)
16. **`battlesim.py:423-424`** — `t1fl = team1.teamfn; t2fl = team1.teamfn` — copy-paste: team2's pre-volley frontline count is read from team1, so the post-volley `fix_fronts` trigger is wrong.
17. **`crea_asbly.py:97`** — team2's formation is applied to **team1**: `formation_dict.get(...)(team1)` in the team2 branch.
18. **`crea_asbly.py:79-82`** — when `army_bonuses=True`, `apply_army_bonuses(new_units)` is called on the value returned by `team_ui`, but `team_ui` returns *old team + purchases* (`team_ui.py:824-827`), so "new unit" bonuses re-apply to the whole existing army every shop visit, permanently stacking stats.
19. **`abilities.py:296-308`** — terror is registered as `defender:terror` (triggers when the *dying* unit has it) but `setup_ability(ctx, "terror")` without `defender=True` reads the terror level from the **attacker**. Same call also stuns `ctx.friendly_team` starting from arbitrary set order. Also compare `dread`/`terror`: both write `stunned_duration` unconditionally — `terror_level` read from the wrong unit is usually 0, so terror as designed almost never scales.
20. **`abilities.py:323,337`** — explode: `dam_count` is initialized, never incremented, so the narration condition `dam_count > 15` never fires.
21. **`monster.py:156` + dataclass default `eq`** — `Monster` defines `__hash__ = id(self)` but keeps the dataclass-generated `__eq__`, which compares all fields. Two freshly-spawned identical orcs are `==` but hash differently — that violates the hash/eq contract and makes set/dict behavior subtly undefined. Use `@dataclass(eq=False)` (identity semantics for both) and delete the manual `__hash__`.
22. **`battle_narration.py:93-96`** — `events.remove(x)` inside `for x in events:` mutates the list being iterated; with multiple `!!` events, some get skipped. Use `events.sort(key=lambda e: "!!" in e)` to achieve "abilities last".
23. **`battle_narration.py:4,113`** — module-global `last_kill_index` persists across battles; second battle's kill streaks are computed against a stale index (and `damage_events` is rebuilt per round when narration is on, so the index is wrong within a battle too).
24. **`frontlines.py:24`** — `max(round(melee_num + ranged_num) / 4, 10*team.formation_bonus)`: the `round()` wraps the sum, not the division (parenthesis slip), and the branch returns a float where others return ints.
25. **`levels.py:126`** — `unit.name not in HEROES and unit.name not in HEROES` — duplicated condition; one was probably meant to check `base_name`.
26. **`game.py:76-95`** — `spend_gold`'s `allowed` parameter is accepted and ignored; it filters `tier2` by `anti_aligned` but then passes `nation=ns.nation` ignoring its own `nation` parameter.
27. **`battlesim.py:109-121`** — `check_dead` is annotated `-> tuple[set, set]` but returns `None`; `attack` annotated `-> tuple[int, set, set]` returns `int`; `melee_attack` annotated as a 5-tuple returns `bool`. The annotations actively mislead here — fix or drop them.
28. **`simulate_battle` can loop forever** — the war only ends when a team is empty. Two all-ranged teams attack only on rounds `% 4 == 1`, and the stalemate detector is commented out (`battlesim.py:463-466`). Worth a max-round cap returning a draw.

---

## Part 3: Smaller cleanups

- **Naming:** `crea_asbly` → `creatures` or `assembly`; `healC` → `heal_team`; `fred` (`nations.py:45`) → `value_multipliers`; `hi = Team_Pick(...)` (`team_ui.py:811`) → `app`; `Chokepoint` (parameter) → `chokepoint`; `ability_runner(..., dict, ...)` shadows the builtin `dict` (`abilities.py:65`); `rond` → `round_num`; `tagger`'s body is indented 8 spaces (`monster.py:7`).
- **`setup_ability`** (`abilities.py:53-62`) returns a 2-tuple or 3-tuple depending on kwargs — split into `get_unit_level(unit, ability)` and let each ability fetch from attacker or target explicitly. Half the ability functions discard one element of the tuple with `_` already.
- **`TeamState`** (`battlesim.py:31-44`) is a `@dataclass` *and* defines a manual `__init__` that duplicates the fields — delete the `__init__`; `field(default_factory=list)` already handles `damages`.
- **`team_ui.py:256-273`** — class-level attributes (`team`, `tot`, `cur`, `rem`, `selected`...) are evaluated at class-creation time and then shadowed in `__init__`; delete the class-level versions (ruff flags these as mutable class attrs too).
- **Dead code:** `battledict` duplicated logic in `game.py:286`; commented-out plot panels (`battleplotting.py:115-123`); `team_num_to_round_print` (`battlesim.py:58`) is unused; `prioritized_targets` copies sets three times per call (`abilities.py:6-8` — `front.copy()` inside the generator is re-evaluated per element); `UNIT_TAGS`'s bottom half (`army_bonuses.py:113-139`) is aspirational and unused.
- **`tagger`** (`monster.py:7`) lowercases `base_name` eight times; compute `name = unit.base_name.lower()` once, and consider a data-driven `TAG_RULES = [("spear", "spearman"), ...]` list.
- **`from_dict`/`to_dict`** (`monster.py:126-220`) — the field-by-field mapping is mostly mechanical renames (`aainherits`→`inherits`, `abilities`→`base_abilities`). A small `FIELD_MAP` dict plus dict comprehension halves it, and guarantees the two stay in sync (today `to_dict` hardcodes `"xp": 1` and resets `attacked`, which looks intentional-ish but is undocumented).
- **Type hints:** `dict[str:int]` (`crea_asbly.py:16`) should be `dict[str, int]`; `test_team` is annotated `-> Monster` but returns an int.
- **Ruff:** 11 outstanding findings (`ruff check .`), mostly the mutable-class-attribute issue above plus two auto-fixables — worth wiring into a pre-commit hook since you already run ruff by hand (commit "ruff").

---

## Suggested order of attack

1. **Fix the silent no-ops and crashes** (Part 2, items 1-11 especially) — small diffs, immediate gameplay impact. Item 11 (resistances bypassed) and R1 (ability writes vanish) will noticeably change balance once fixed, so do them before any rebalancing pass.
2. **R1** (`add_ability`) — small, mechanical, removes a footgun forever.
3. **R5 dedup + R8 layout** — low-risk deletions that shrink the codebase ~15% and make everything after easier.
4. **R2 + R9** (pure engine + seeded RNG) — the big one; do it when you next touch the battle loop. It unlocks the todo.txt goals (stat prediction, mass balancing).
5. **R3/R4/R6** opportunistically as you touch campaign code.
6. **R7** when balance iteration gets painful.
