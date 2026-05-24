# Code Review — `simulation_wars`

Hi! This is a fun project — you clearly have a strong vision of how the
simulation should feel, and the breadth of mechanics (abilities, synergies,
nations, alignments, levels, regions, frontlines, narration, plotting) is
impressive. The shape of the codebase is good: data lives in JSON, runtime
state lives in `Monster` objects, and the combat loop has been factored into
its own package. That's the right kind of skeleton.

The review below is long because there's a lot to look at, not because the
code is bad. I've split it into:

1. **Big strategic things** — the few changes that, if you made them,
   would pay off everywhere else.
2. **Per-area feedback** — specific issues file by file.
3. **Python idioms to learn** — things that will make every future file
   you write cleaner.

Reading suggestion: skim section 1, pick **one** thing to try, and ignore
the rest until you've felt the difference.

---

## 1. Big strategic things

### 1a. Get rid of module-level mutable globals

This is the single thing I'd change first. Right now several modules keep
hidden state in module-level variables and *mutate shared data* when
functions are called:

- [simwars/model/nations.py:5-7](simwars/model/nations.py#L5-L7) — `nation`,
  `alignment`, `anti_alignment` are module globals, written through `global`
  inside `nation_buffs()` / `alignment_buffs()`.
- The same two functions **mutate the shared `cre_dict`**
  ([simwars/model/nations.py:15](simwars/model/nations.py#L15),
  [:29-30](simwars/model/nations.py#L29-L30)) — they permanently change every
  creature's `value`. Run them twice and the values get multiplied twice.
  Run them in a different order and you get different numbers. There's no
  way to undo it.
- [simwars/model/levels.py:11](simwars/model/levels.py#L11) — `LEVEL_UP_DEFAULTS`
  is a module-level dict that accumulates choices across the whole program.
- [simwars/combat/battle_narration.py:4](simwars/combat/battle_narration.py#L4)
  — `last_kill_index = 0` is module state that leaks between battles.
- [chat_test.py:103](chat_test.py#L103) — `SIM_CACHE` global with cache keys
  built from `id(full_base)`. Once the GC reclaims a dict, a new dict with
  the same id could quietly hit a stale entry.

**Why this matters:** the bugs that come from mutable globals are the
hardest to debug, because the misbehavior depends on the *order things
happened*, not on the arguments to a function. Two playthroughs from the
same save will diverge.

**What to do instead:** make `nation` and `alignment` properties of a
`Campaign` (or `GameState`) object you pass around. Compute value modifiers
on the fly — `unit.value_with_buffs(nation, alignment)` — instead of writing
them into the dict. If that feels too big, at minimum make `nation_buffs`
take and return a *copy* of `cre_dict` rather than editing in place.

### 1b. The Monster class loses data on save/load

[simwars/model/monster.py](simwars/model/monster.py) is the spine of the
game, so it's worth getting right.

- `is_hero` is *always* set to `False` in `__init__`
  ([line 27](simwars/model/monster.py#L27)) but is written out in
  `to_dict()` ([line 74](simwars/model/monster.py#L74)). **Heroes will lose
  their hero status when you save and reload.** Re-loading via `team_recover`
  passes the dict back through `Monster(data)`, which discards it.
- Same risk for `display_name`: written in `to_dict` but always recomputed
  to `self.name` in `__init__` ([line 28](simwars/model/monster.py#L28)).
- `synergies` is computed in `__init__` from current abilities, but heroes
  acquire abilities via `hero_powers`, so re-loading a level-15 hero
  reconstructs synergies from the *stored* abilities — which is correct,
  but only by luck. If you ever change the synergy table, old saves will be
  wrong without any warning.
- `__init__` blindly indexes a bunch of keys (`data["resist"]`, etc.). If
  the JSON ever lacks one, you get a `KeyError` with no context.
- The renamed keys (`aainherits` in JSON ↔ `self.inherits` on the object)
  mean you have two slightly different shapes floating around. Pick one.

**What to do:** consider `@dataclass` (it gives you `__init__`, `__repr__`,
and a starting point for serialization for free). Add a single
`Monster.from_dict` / `Monster.to_dict` pair that's a *complete* round-trip
— write a test that does `Monster.from_dict(m.to_dict()) == m`.

### 1c. `simulate_battle` is a 270-line god function

[simwars/combat/battlesim.py:26-306](simwars/combat/battlesim.py#L26-L306)
defines five nested helper functions (`damage`, `check_dead`,
`ranged_team_attack`, `melee_attack`, `attack`) inside `simulate_battle`,
then a giant `while war:` loop. It's hard to read and impossible to
unit-test any one piece.

Concrete suggestions:
- Move every nested function to the module level. They don't capture
  anything meaningful from the closure (most of what they "capture" is
  just the booleans `Sleep` and `Narration`, which can be parameters).
- Pull the surprise-attack block, the ranged-volley block, and the
  melee block into named functions: `_apply_surprise(...)`,
  `_ranged_volleys(...)`, `_melee_round(...)`.
- The return tuple has 7 elements
  ([line 306](simwars/combat/battlesim.py#L306)) and the callers index
  them as `r1, r2, *_`. Make this a `@dataclass BattleResult` so callers
  can write `result.winner_alive` and `result.rounds`.
- The mix of "set you should mutate" + "set you should return" in
  `attack()` is confusing — it returns `(damage, adset, ddset)` but
  *also* mutates them. Pick one convention.

### 1d. Stop passing mutated sets around

Many functions take a set, modify it, *and* return it. Examples:
- `attack(...)` — adset/ddset are added to and returned.
- `apply_on_hit / apply_on_attack / apply_on_kill` — mutate `ctx.atk_dead`
  and `ctx.tar_dead` and return them.
- `frontline(team, maxi, teamf=None)` — mutates `teamf` and returns it.

This is the *worst* convention because the caller can't tell from the
signature whether they're supposed to use the return value or trust the
side effect. Pick one rule for the whole codebase: **either** "mutate and
return None" (common in numpy etc.) **or** "don't mutate; return new". The
latter is friendlier here because your sets are small.

### 1e. Duplicated code that's almost the same

You have three near-identical copies of `build_full_cre_dict`:
- [simwars/model/real_creatures.py:32](simwars/model/real_creatures.py#L32)
- [chat_test.py:59](chat_test.py#L59)
- [chat_ranged_test.py:43](chat_ranged_test.py#L43)

…plus `tier2_maker` defined twice (in
[real_creatures.py:23](simwars/model/real_creatures.py#L23) and
[levels.py:111](simwars/model/levels.py#L111)) and `teamadd` defined twice
(in [crea_asbly.py:8](simwars/model/crea_asbly.py#L8) and *inside* the
function at [team_ui.py:57](simwars/ui/team_ui.py#L57)).

Worse, `hero_powers` is defined twice with identical bodies
([ability_progression.py:61](simwars/model/ability_progression.py#L61) and
[levels.py:120](simwars/model/levels.py#L120)) — `levels.py` then *imports
the other one anyway* ([line 5](simwars/model/levels.py#L5)) and uses its
local copy. Future-you will fix a bug in one and the other will still be
broken.

**Rule of thumb:** when you find yourself copy-pasting a function, that
function probably belongs in a `utils.py` or a shared module. Pick one
canonical home and delete the others.

### 1f. Top-level scripts run game logic on import

[game.py:188-213](game.py#L188-L213) has `input(...)` calls at module
top-level. That means **importing anything from `game.py` will start
running the game.** That's why basic_run.py and others can't reuse
anything from there.

Wrap the entry point:

```python
if __name__ == "__main__":
    main()
```

This applies to `basic_run.py`, `game.py`, and `ability_tester.py`. The
`chat_test.py` / `chat_ranged_test.py` files already do this correctly.

---

## 2. Per-area feedback

### `simwars/model/`

- [crea_asbly.py](simwars/model/crea_asbly.py) — the name "asbly" is hard
  to read; "assembly" would be obvious. Renaming is cheap with grep-and-replace.
- [crea_asbly.py:8](simwars/model/crea_asbly.py#L8) — `teamadd(team:set, cre_num:dict, ...)`
  mutates `team` and returns it. Most callers re-assign anyway. Either
  return a *new* set or make the side effect the only effect.
- [crea_asbly.py:45](simwars/model/crea_asbly.py#L45) — `print_creatures` has
  mutable default arguments `allowed:list=[], forbiden:list=[]`. (Also: it's
  spelled "forbidden".) Use `None` as the default and create the list inside.
- [crea_asbly.py:50-52](simwars/model/crea_asbly.py#L50-L52) — assigning to
  `tier2` shadows the *imported* `tier2`. The function reads from the
  module-level `tier2` if the caller passes neither `allowed` nor
  `forbiden`, but if they pass `forbiden`, the local rebinding silently
  filters from the *imported* `tier2`. Fragile.
- [crea_asbly.py:76](simwars/model/crea_asbly.py#L76) — `battlesetup` has 13
  parameters and three responsibilities (team-building UI, simulation, stats
  reporting). Splitting it would let you call simulation from places that
  don't want the UI.
- [real_creatures.py:23-30](simwars/model/real_creatures.py#L23-L30) —
  `tier2_maker` does `tier2.remove("HaradrimMumakil")` unconditionally. If
  that key is ever missing, it crashes. Use `discard()`.
- [real_creatures.py:7-21](simwars/model/real_creatures.py#L7-L21) — the
  `inherit` function builds an `inher` list, reverses it, then merges. You
  can replace the whole thing with `collections.ChainMap` (reverse order)
  or this:

  ```python
  def inherit(creature, data):
      chain = []
      cre = data[creature]
      while cre:
          chain.append(cre)
          cre = data.get(cre.get("aainherits")) if cre.get("aainherits") else None
      merged = {}
      for layer in reversed(chain):
          merged.update(layer)
      return merged
  ```

  Also, the `aainherits` field name (prefixed with `aa` so it sorts to the
  top alphabetically?) is mysterious. Just call it `parent` or `inherits`
  and let the JSON be unsorted.

- [levels.py:134](simwars/model/levels.py#L134) — this line is famously
  unreadable:

  ```python
  if unit.level in [4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44] if "Oliphaunt" not in unit.name else [2, 5, 8, 11, 14, 17, 20, 23, 26]:
  ```

  Python parses it as `if (X if Y else Z):` which technically works, but
  almost no reader will see it that way. Refactor:

  ```python
  oli = "Oliphaunt" in unit.name
  ability_levels = OLIPHAUNT_ABILITY_LEVELS if oli else NORMAL_ABILITY_LEVELS
  if unit.level in ability_levels:
      ...
  ```

  Promote those magic lists to module-level constants.

- [levels.py:138, 78, 85, 91](simwars/model/levels.py#L138) — `level_up`
  opens `faction_abilities.json`, `names.json`, `sirnames.json`, `titles.json`
  **every time a unit levels.** Load these once at module import (like you
  already do for `creatures.json`).

- [levels.py:30-54](simwars/model/levels.py#L30-L54) — `level_melee_unit`
  and `level_ranged_unit` are 90% the same code. Extract:

  ```python
  def _classify(unit, categories):
      scores = {name: 0 for name in categories}
      for name, (abilities, factions, faction_weight) in categories.items():
          scores[name] += sum(unit.abilities.get(a, 0) for a in abilities)
          scores[name] += faction_weight if unit.inherits in factions else 0
      return max(scores, key=scores.get)
  ```

- [monster.py:42-43](simwars/model/monster.py#L42-L43) — `if self.xp == 0:`
  then a loop calling `level_up(self, 1)` `(level - 1)` times. This is a
  recursion-by-construction: every new `Monster` created with `level > 1`
  fires off level-ups, which fire ability picks, which may open
  faction_abilities.json (see above), which may call `input()` if the unit
  is valuable enough. Constructing an enemy `Monster` should never prompt
  the user. Decouple "create a unit at level N" from "the player chose to
  level up".

- [ability_progression.py:46-58](simwars/model/ability_progression.py#L46-L58)
  — `get_synergy_bonus` uses `defaultdict(int)` for the result. Good. But
  it iterates `combinations(abilities, 2)` — if a unit has 6 abilities,
  that's 15 lookups. With caching keyed on `frozenset(abilities.items())`
  you'd never recompute.

### `simwars/combat/`

- [battlesim.py:62-80](simwars/combat/battlesim.py#L62-L80) — `ranged_team_attack`
  iterates `arange` *snapshot* but mutates `dteam` through `attack()`. The
  comment `# if tdead is None or atdead is None:` is left-over debug code.
- [battlesim.py:206-213](simwars/combat/battlesim.py#L206-L213) — the
  `[1 for x in team if ...]` pattern shows up a *lot*. Use `any(...)`:

  ```python
  team1_ranged = any(x.ranged for x in team1)
  ```

  This is faster (short-circuits) and reads correctly.

- [battlesim.py:138](simwars/combat/battlesim.py#L138) — `attack(...)` has
  10 positional parameters. Caller errors like swapping `adset` and `ddset`
  are silent. Group them into a small `AttackContext` dataclass (you
  already have `CombatContext` in abilities — re-use the same pattern).

- [battle_narration.py:101](simwars/combat/battle_narration.py#L101) —
  `last_kill_index = len(damage_events)` updates a module global. If two
  battles run in the same process (which they do in tournaments and
  `final_battle`), narration will skip events from the second battle until
  enough new ones accumulate. Make it state on a `Narrator` object.

- [battleplotting.py:120-147](simwars/combat/battleplotting.py#L120-L147)
  — `update_plots` and `final_plots` repeat the same 4-subplot pattern.
  Loop over `[("Health", "b1hc", "b2hc"), ...]` instead.

- [frontlines.py](simwars/combat/frontlines.py) — the math at lines 90-110
  is full of magic constants (`0.25`, `0.75`, `1.6`, `t2n * 7`, `t2n * 2.5`).
  Pulling these into named constants at the top would let you tweak balance
  without spelunking through the math.

### `simwars/abilities/abilities.py`

The decorator-based registration (`@on_hit("crit")` etc.) is the **best
piece of design in the codebase** — it's exactly how you'd want a plugin
system to look. Couple of polish items:

- [abilities.py:18](simwars/abilities/abilities.py#L18) — `ability_runner(attacker, ctx, dict, ...)`
  uses `dict` as a parameter name, shadowing the built-in. Rename to
  `handlers` or `registry`.
- [abilities.py:128](simwars/abilities/abilities.py#L128) — `unit.chained == False`
  is a *comparison*, not an assignment. The line does nothing. You probably
  meant `unit.chained = False`.
- [abilities.py:231](simwars/abilities/abilities.py#L231) — `if damage > 5:`
  but `damage` might be unbound if the `for x in ctx.friendly_team` loop
  didn't execute. Move the check inside the loop, or initialize.
- The `setup_ability` helper has two unrelated return shapes — `(attacker,
  target, level)` and `(unit, level)`. Splitting into two helpers
  (`_attacker_target_level`, `_unit_level`) would make every call site
  clearer.
- Many abilities re-read the level: `charge_level = attacker.abilities.get("charge")`
  on [line 249](simwars/abilities/abilities.py#L249) right after
  `setup_ability` already returned it. Drop the duplicates.

### `simwars/campaign/gamestages.py`

- [gamestages.py:69](simwars/campaign/gamestages.py#L69) — this line is a
  monster. Break the long `battlesetup(...)` call across multiple lines.
- [gamestages.py:146](simwars/campaign/gamestages.py#L146) — the
  battle-script text is full of typos: "Salron" → "Sauron", "defeted" →
  "defeated", "succseded" → "succeeded", "isildor" → "Isildur", "godor"
  → "Gondor", "wicth" → "which", "betten" → "beaten". I left these alone
  in the code review, but if these strings end up on screen for players,
  worth a pass.
- [gamestages.py:187](simwars/campaign/gamestages.py#L187) — this is a
  Python string statement that does nothing:

  ```python
  "input(""You will make an army for gondor, with access to ..."")"
  ```

  The outer quotes are Python literal quotes; the doubled `""` are an empty
  string. So this evaluates to one big string that's never used. The
  player misses a description.
- The `Mordor`, `Gondolin`, `Numenor`, `Khazad_dum`, etc. functions are all
  the same one-liner. Replace with a dict:

  ```python
  REGIONS = {name: lambda n=name: make_region(n, gamestages[n]["stages"],
                                              forbiden=gamestages[n]["forbidden"])
             for name in gamestages}
  ```

  (Note the `n=name` default trick — without it, every lambda captures the
  *same* `name` variable.)

### `simwars/ui/team_ui.py`

This is the most ambitious module — a full Textual app. The design works,
but it's grown to 800+ lines with classes-inside-functions and lots of
near-duplicate handlers (`action_buy_one/ten/hundred/max`).

- The whole `Team_Pick` class is defined inside `team_ui()`. That makes the
  closure logic confusing and prevents reuse. Define `Team_Pick` at module
  level; pass `tot_value` etc. to its constructor.
- [team_ui.py:284-345](simwars/ui/team_ui.py#L284-L345) — the four
  buy-button handlers are copies of each other with different numbers.
  One handler parameterized by quantity is cleaner:

  ```python
  def _buy(self, qty):
      if not self.buy_mode or not self.selected_shop_unit:
          return
      inp = self.query_one("#buy_input", Input)
      inp.value = str(self.max_able(max=qty))
      self.sub(Input.Submitted(input=inp, value=inp.value, validation_result=None))

  def action_buy_one(self): self._buy(1)
  def action_buy_ten(self): self._buy(10)
  ...
  ```

- [team_ui.py:51](simwars/ui/team_ui.py#L51) — `"Wizard"` appears twice in
  the color mapping dict — the second assignment silently wins.
- [team_ui.py:80](simwars/ui/team_ui.py#L80) — the fallback that scans
  `cre_dict` by name should not be needed; the comment says
  "shouldn't happen after fix". If it really can't happen, delete it; if
  it can, the fallback is the wrong place to handle the bug.
- The hidden `_result` dance with `on_unmount`/`on_shutdown`/`action_attack`
  to smuggle a return value out of a Textual app is hard to follow. Textual
  has a documented way: call `self.exit(value)`. You already use it in
  `action_attack` — make it the *only* way out.

### `simwars/ui/pick_abilities.py`

Solid. One issue: the loop says `while len(chosen) < 2`, but if you `break`
on `remaining <= 0` you can return with fewer than 2 chosen and never go
through the "ask again" path. That's probably intended, but the structure
suggests otherwise.

### Top-level scripts

- [basic_run.py:10](basic_run.py#L10) — `list = [...]` shadows the
  built-in `list`. Don't.
- [game.py:209](game.py#L209) — `re = int(input(...))` shadows the
  `re` module if you ever import it.
- [game.py:84](game.py#L84) — `min(sum([x.value for x in player_team])/25+len(player_team)*0.85, gold)`
  is hard to scan. Break the upkeep formula onto its own line and name the
  parts.
- [game.py:75-79](game.py#L75-L79) — `heal_army` has `return None` *inside*
  the for loop, so it only ever heals the first unit. Almost certainly a
  bug.
- [game.py:189](game.py#L189) — the `regiondict` and `battledict` should
  live with `gamestages.py` (next to the data they reference).
- [chat_test.py:222-280](chat_test.py#L222-L280) — the script renames
  `creatures.json` to `outdated_creatures.json` and writes a new one. If
  the script crashes between the two steps you lose your file. Write to a
  temp file and rename atomically, or just keep both.
- [ability_tester.py:99-139](ability_tester.py#L99-L139) — ~40 lines of
  commented-out code. Delete it; git keeps your history. (Same in
  `chat_ranged_test.py` and elsewhere.)

### `simwars/stat_modifiers/`

- The folder is named `stat_modifiers` but contains two unrelated one-off
  scripts. They're more like `tools/` than a runtime module.
- **The file `stat_ transferer.py` has a space in its filename.** Rename it
  to `stat_transferrer.py` (or `stat_transfer.py`). Files with spaces
  cause endless small problems with imports, command lines, and tooling.

### `simwars/__init__.py`

Empty. That's fine; it just marks the directory as a package. No change
needed.

---

## 3. Python idioms worth practicing

These are small habits that will make every file you write easier to read.

### Booleans
- `if x.ranged is True:` → `if x.ranged:`
- `if x.ranged == False:` → `if not x.ranged:`
- `if x.is_hero == True:` → `if x.is_hero:`

Comparing booleans to `True`/`False` is something Python beginners do, and
linters like `ruff`/`flake8` will flag it for you.

### Counting / existence
- `if [1 for x in team if x.ranged]:` → `if any(x.ranged for x in team):`
- `len([1 for x in team if x.name == n])` → `sum(1 for x in team if x.name == n)`

Both versions of the new form short-circuit when possible and don't build
a throwaway list.

### Mutable default arguments
Never write `def f(items=[]):` or `def f(d={}):`. Python evaluates the
default once at function definition, so every call shares the same list
or dict. Write:

```python
def f(items=None):
    if items is None:
        items = []
```

You have this bug in `print_creatures`, `crea_asbly.print_creatures`, and
`run_balancer` (`change_dict={}`).

### Type hints
You sometimes write `team:set, cre_num:dict`. Modern Python wants the
*element* type too:

```python
def teamadd(team: set[Monster], cre_num: dict[str, int]) -> set[Monster]:
```

That immediately documents what's in the set and what the dict maps.

### Don't shadow built-ins
You have `list`, `dict`, `type`, `re`, `exit` as variable / parameter
names in different places. Pick non-conflicting names — `units`, `handlers`,
`kind`, `choice`, `quit_game`. Editors will sometimes colour the shadowed
name differently, but the resulting bugs are unfun.

### `try / except` should be specific
- [team_recover.py:14](simwars/model/team_recover.py#L14) — good, catches
  `FileNotFoundError`.
- [chat_test.py:564](chat_test.py#L564) — `try: ... except:` (bare) hides
  every error including `KeyboardInterrupt`. Catch the specific exception
  you expect — usually `ValueError` here.
- [team_ui.py:182](simwars/ui/team_ui.py#L182) — `try: m = Monster(...)
  except: return "No Stats"`. Catching everything from Monster construction
  hides real bugs. Catch `KeyError` if that's what you expect.

### Loading data once
The `with open(...) as f: ... json.load(f)` pattern shouldn't appear inside
the inner loop of anything. Load once at module import (or once at app
startup) and pass the result around.

### Naming
- `imidiate_show` → `immediate_show`
- `forbiden` → `forbidden`
- `Salron` → `Sauron`
- `campain` → `campaign`
- `cre_asbly` → `crea_assembly`
- `anti_aligned` → `anti_alignment` (already used in nations.py)
- `aainherits` → just `inherits` or `parent`
- `Heros` → `HEROES` (it's a module-level constant and the plural is
  "heroes")

Pick a casing convention: Python uses `lower_snake_case` for variables and
functions, `UpperCamelCase` for classes, `UPPER_SNAKE_CASE` for constants.
You mix `BASELINES`, `TEST_SELECTION`, `Heros`, `LEVEL_UP_DEFAULTS`,
`Sleep`, `Narration`, `Surprise`, `Sup_team`, `Champion`, `Chokepoint`
within just a couple of files.

### Tests
You have a file called `test_levels.py`, but it's an interactive script,
not a test. Try writing a few `pytest`-style unit tests, even tiny ones:

```python
def test_inherit_merges_parents():
    data = {"a": {"aainherits": False, "health": 10},
            "b": {"aainherits": "a", "power": 3}}
    assert inherit("b", data) == {"aainherits": "a", "health": 10, "power": 3}
```

Tests are particularly valuable for:
- `inherit` — pure data transformation, easy to test.
- `Monster.to_dict` / `from_dict` round-trip.
- `frontnumbers` and `compute_frontlines` — pure math.
- Each ability hook on a fixed RNG seed.

Even ten of these would catch most refactoring mistakes.

### Logging vs print
The combat sim uses `print` for both gameplay text and diagnostic messages
("Error: Dead unit in frontline" at
[battlesim.py:59](simwars/combat/battlesim.py#L59)). Mixing them means you
can't silence one without the other. The standard library `logging` module
solves this — gameplay text stays as `print`, internal diagnostics become
`logger.debug(...)`.

### Tooling that will help a lot
Install these once and they'll save you on every future file:
- **`ruff`** — fast linter that catches most of the issues above
  automatically (`pip install ruff; ruff check .`).
- **`black`** — auto-formatter; you stop thinking about whitespace.
- **`mypy`** — type checker; catches "you passed a list where a set was
  expected" before runtime.

---

## Closing notes

The two highest-leverage things in this review are:

1. **Stop mutating global state** (`cre_dict`, `nation`, etc.). This will
   prevent a whole class of "why did the values change" bugs.
2. **Fix the `Monster` save/load round-trip.** Heroes silently losing
   their hero status is the kind of bug that ruins a 4-hour campaign.

Everything else is polish. The architecture of the project — JSON data,
inheritance chains, decorator-based ability hooks, separate combat /
campaign / UI packages — is genuinely good for a project this size. You
should be proud of how much works.

Have fun!
