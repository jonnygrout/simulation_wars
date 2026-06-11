# Code Review — simulation_wars (learning edition)

*Reviewed by Claude (Fable 5), 2026-06-11. Scope: whole codebase on branch `review3`.*

First: this is a genuinely impressive project. A working campaign game with a TUI shop,
an extensible ability system with synergies, live battle plots, and narration. The
decorator-based ability registry in `simwars/abilities/abilities.py` (`@on_hit`,
`@on_kill`, ...) is real software design: adding an ability is one decorated function.
Keep that.

This review is written as a set of **exercises**, not a list of patches. Each item tells
you what's wrong and why it matters, gives you a hint (sometimes a tiny demo you can try
in the Python REPL), and tells you how to check your fix. It does *not* hand you the
code — figuring out the last step is where the learning is.

**How to work through it:**

1. **Reproduce first.** Before fixing anything, write 3 lines that *show* the bug
   (a REPL session or a tiny script). If you can't see it broken, you can't see it fixed.
2. **One fix per commit.** You're already using git — use it. Small commits make it
   easy to undo a fix that made things worse.
3. **Verify after.** Re-run your 3-line reproduction and watch it behave correctly.

Difficulty markers: 🟢 = one sitting · 🟡 = an afternoon · 🔴 = a multi-day project, plan it.

---

## Part 1: The big design problems (strategic refactorings)

These are the items that will make *everything else* easier. Read all of them before
starting any of them — they overlap.

### R1. 🟡 The `abilities` property silently throws away changes

**The bug class:** `monster.py:87-99` defines `abilities` as a `@property` that builds
and returns a **brand-new dict** every time you read it. So this line, which appears all
over the codebase:

```python
unit.abilities["crit"] += 1
```

...modifies the *temporary copy* and then throws it away. Nothing is saved. Try this
generic demo in a REPL to feel the problem:

```python
class Bag:
    def __init__(self):
        self._items = {"gold": 5}
    @property
    def items(self):
        return dict(self._items)        # builds a NEW dict on every access

b = Bag()
b.items["gold"] += 100
print(b.items)            # still {'gold': 5} — where did the 100 go?
print(b.items is b.items) # False! two reads give two different objects
```

I confirmed this is live in your game: `crereturn('HighElfSwords').abilities['crit'] = 3`
changes nothing. Which means these features are currently **doing nothing at all**:

- ability gains on level-up — `levels.py:210-214` and `levels.py:244-248`
- hero powers — `levels.py:167-169`
- the testudo formation's deflect bonus — `team_functions.py:63-66`

**Why it's tricky:** there IS a setter (`monster.py:189-191`), but it only fires on
`unit.abilities = whole_new_dict`. `unit.abilities["x"] = 1` calls the *getter* and then
mutates the copy. Two nearly identical spellings, opposite outcomes — that's a trap you
set for your future self.

**The exercise:**

1. Decide on ONE official way to change a unit's abilities. Hint: a method on `Monster`,
   something like `def add_ability(self, name, levels=1, temporary=False):` that writes
   to `base_abilities` or `temp_abilities` directly.
2. Notice that some call sites remember to refresh `unit.synergies` after adding an
   ability and some forget (compare `levels.py:211` with `levels.py:214`). If the method
   is the only door in, where should the synergy refresh live so it can *never* be
   forgotten?
3. Find every mutation site and route it through your method. `grep -rn '\.abilities\['`
   is your friend. Don't forget `ability_adder` in `army_bonuses.py:4-8` and the
   enhance/unenhance pair in `ring_powers.py` — should they still exist afterward?
4. Delete the `@abilities.setter`. If something breaks, that something was part of the
   problem.

**Verify:** the REPL demo above, but with your `Monster`. Then play a few level-ups and
confirm the chosen ability actually appears on the unit.

### R2. 🔴 Untangle the game engine from the keyboard and screen

**The smell:** `input()`, `print()`, and `time.sleep()` live *inside* the battle
simulation, not just around it:

- `battlesim.py:118` — `check_dead` stops the battle with `input(...)` as a debug check
- `battlesim.py:451` — `input("WHAT!!!")` in the round loop
- `battlestats.py:129,134` — `input("I'm Broken. l.128 battlestats.py")`
- `army_bonuses.py:158` — `input(...)` inside bonus application
- `levels.py` — level-up prompts can fire from inside `attack()` (`battlesim.py:190`),
  so a battle can freeze mid-swing to ask a question

**Why it matters:** your own balancing scripts (`chat_test.py`, `battle_worker.py`)
already pass `stats=False, sleep=False` and *hope* nothing prompts. The todo.txt goal
"predict what stats matter" needs thousands of unattended battles. The test is simple:
**can you run 100 battles in a `for` loop, walk away, and come back to results?**
Today, no.

A function that only computes — same inputs, same outputs, no talking to the user, no
sleeping — is called *pure*, and pure functions are the easiest things in programming to
test, reuse, and trust.

**Hints, in increasing order of ambition:**

1. The `input(...)` debug traps aren't questions — they're alarms. Python has two
   purpose-built tools for alarms: `assert` and the `logging` module. Pick per case:
   should the battle *stop* (assert) or *note it and continue* (logging)?
2. `simulate_battle` already collects `round_logs` and `damage_events`. What if it just
   *returned* them, and the **caller** decided whether to print, sleep, or plot? Who is
   the caller, and what does it already know?
3. The plotting calls (`init_plot_state`/`update_plots`) are hardwired in. Look up the
   idea of a *callback*: `simulate_battle(..., on_round=None)` where the campaign passes
   in a function to call after each round. The engine stops knowing plotext exists.
4. The level-up prompt firing mid-battle is the hardest one. Idea to explore: during a
   battle, only *record* that a unit leveled; ask the player about ability choices
   *after* the battle ends. (Game designers call this "deferring" a decision.)

**Verify:** write the 100-battles loop. When it runs to completion untouched, you're done.

### R3. 🟡 Make an `Army` class (your todo.txt already asks for this)

**The smell:** campaign state travels as loose variables through long chains:
`stage_func(player_team, gold, reward_player, difficulty, stopped, formation)`
(`game.py:240`). When data always travels together, it wants to be one object.

There's also a sharp edge hiding here: `battlesetup` returns **2 or 4 values depending
on a flag** (`want_gold`, `crea_asbly.py:119-121`). Callers must remember which mode
they called it in or their unpacking silently grabs the wrong things. A function should
always return the same *shape*.

**The exercise:** design a class that owns what travels together. Questions to answer
on paper before coding:

- What belongs in it? (units? gold? nation? formation? tension?)
- Which existing free functions become methods? Candidates: `store_team` (`game.py:21`),
  `test_team` (`crea_asbly.py:36`), `heal_army` (`game.py:98`), and the two different
  `healC`s — see R5 for why those two are a warning sign.
- What's a `@property` vs a stored field? (Hint: can total army value ever get out of
  sync with the units if you *store* it? What if you *compute* it?)

You already know the pattern — `Monster` is a `@dataclass`, and `TeamState` in
`battlesim.py` is the same idea at battle scope. This is the campaign-scope sibling.

### R4. 🟡 Stop editing the global creature catalog in place

**The smell:** several features work by permanently modifying `cre_dict` — the shared
master data — at runtime:

- `nations.py:29-61` — `nation_buffs` / `alignment_buffs` multiply `value` in place
- `gamestages.py:207` and `nations.py:64` — hardcode `GoblinFanatic` value to 20

**Why it's dangerous — run this:**

```python
price = 100
price = round(price * 0.9)   # nation discount → 90
price = round(price * 0.9)   # oops, ran again → 81, and you can't get 100 back
```

There's no undo. `campaign()` calls `nation_buffs` *and then* `alignment_buffs` — both
stack onto the same shared dict for the rest of the program. Any balancing script that
touches nations contaminates every battle after it in the same run.

The same disease in smaller bodies — module-level variables holding game state:
`nations.nation/alignment/anti_alignment`, `ring_powers.enhanced` (`ring_powers.py:4`),
`battle_narration.last_kill_index` (`battle_narration.py:4` — never reset between
battles, see bug #23), `levels.LEVEL_UP_DEFAULTS`.

**The principle:** treat loaded data as *read-only*; compute adjustments at the moment
you need them. Sketch of the idea (not the whole solution):

```python
def unit_cost(key, ctx):
    # ctx knows the player's nation/alignment; cre_dict is never touched
    return round(cre_dict[key]["value"] * ctx.price_multiplier(key), -1)
```

Where should `ctx` live? Look at R3 — you may already be building its home.

**Verify:** call your cost function twice; same answer both times. Then run two
campaigns in one process (or two battles in a script) and confirm the second isn't
secretly discounted.

### R5. 🟢→🟡 The same code exists in 2-4 places — and it's already drifting

Every copy of a piece of logic is a place a future fix can *miss*. Your codebase already
has proof: there are two functions named `healC` — `game.py:39` heals with regain `1`,
`gamestages.py:11` with regain `0.4`. Same name, different behavior. Did anyone choose
that on purpose?

The full duplication list — each row is one "extract a shared function" exercise:

| Logic | Copies |
|---|---|
| `remove_accents` | `monster.py:30`, `levels.py:11` |
| `healC` | `game.py:39`, `gamestages.py:11` — **already drifted** |
| `teamadd` + the Mumakil-baby rule | `crea_asbly.py:16`, `team_ui.py:60`, inline again at `crea_asbly.py:83-88` |
| `crereturn` | `crea_asbly.py:29`, `team_ui.py:83` |
| `formation_dict` | `game.py:294`, `crea_asbly.py:9` |
| randomize/resist/weak/stun damage math | `battlesim.py:95-106` and `abilities.py:10-23` — **already drifted** (one rounds resistance, the other doesn't — find it) |
| melee hit-chance roll | `battlesim.py:141-144` and inside `cleave` (`abilities.py:743-745`), slightly different constants — intentional? |
| four `action_buy_*` methods | `team_ui.py:329-382` — identical except one number. Hint: one method with a parameter, four one-line wrappers |
| six `level_*_melee/ranged` functions | `levels.py:267-391` — see R7 |
| ten region functions | `gamestages.py:144-228` — every one is `make_region(name, gamestages[name][...], ...)`. Could a single function taking `name` replace all ten? What happens to `regiondict` in `game.py:274` then? |
| the elite-sorting formula | `game.py:53`, `ring_powers.py:64` |

**A good habit while extracting:** when two copies differ (the `healC`s, the hit rolls),
don't silently pick one — decide which behavior is *right*, and write a comment saying
why, because clearly it was ambiguous enough to fork once already.

### R6. 🟡 Functions with 20 parameters and 7-value returns

`battlesetup` (`crea_asbly.py:48-70`) takes **20 parameters**. `simulate_battle` returns
a 7-tuple that callers unpack as `team1, team2, team1f, rond, team1fh, team2fh, team2f` —
quick quiz: without looking, which position is the round count? That's the problem.

**The tool:** you already use `@dataclass` for `Monster`. The same tool fixes both ends
of a function. Generic shape:

```python
@dataclass
class BattleResult:
    survivors_1: set
    survivors_2: set
    rounds: int
    # ... you decide the rest; name them what they ARE

result = simulate_battle(...)
print(result.rounds)        # impossible to grab the wrong position
```

Do the same thinking for the *inputs*: which of those 20 parameters are really one
group? (`narration/plots/sleep/xp/chokepoint/formations` all describe "how to run a
battle"...) And fix `want_gold` while you're in there — see R3 for why a return shape
should never depend on a flag.

### R7. 🟡 Balance numbers are buried inside code

You're actively rebalancing (commits: "rebalencing units", "balencing, fixing"), but the
knobs live inside arithmetic spread across many functions. Two targeted ideas:

**1. Level paths as a table.** Look at `level_tough_melee` vs `level_damaging_melee`
(`levels.py:288-325`). Cover one with your hand and read the other — same skeleton,
different numbers. When only the *data* differs, separate the data:

```python
PATHS = {
    "tough_melee": {"hp_pct": 0.13, "hp_cap": 10, "armor_every": 2, "armor_max": 26, ...},
    # ... five more rows
}
```

...and ONE function that applies a row to a unit. Six functions (~125 lines) become one
function plus a table you can read at a glance — and later move into a JSON file next to
`creatures.json` if you want.

**2. (Optional, harder)** Many ON_HIT abilities follow one pattern: *with chance f(level),
multiply or add to something* (`crit`, `block`, `slow`, `cripple`, `stun`, `fear`...).
Could those become table entries too, keeping only the genuinely complex ones (cleave,
reincarnate, splash) as functions? Don't force it — the current registry is good — but
notice how the table would put all the balance knobs on one screen.

**Also, a freebie:** `levels.py:185` re-opens and re-parses `faction_abilities.json`
from disk on *every* ability-gaining level-up. You already load `names.json` once at
module level (`levels.py:34`) — do the same here.

### R8. 🟢 Project layout: a handful of quick wins

- **`game.py` starts the game the moment anything imports it** — lines 303+ are
  top-level `input()` calls. Look up the `if __name__ == "__main__":` idiom and the
  standard `def main():` wrapper. (Bonus: research `simwars/__main__.py` and what
  `python -m simwars` does.)
- **Your tests live inside `tests/__pycache__/`** — `test_levels.py` and
  `ability_tester.py` are in a folder that Python uses for disposable compiled files and
  test runners ignore. Move them up one level into `tests/`. Then try `pytest` and see
  what happens.
- `requirements.txt` duplicates `pyproject.toml` (and you have `uv.lock`). One source of
  truth; delete the other.
- `Outdated/` and `outdated_creatures.json` — git history already remembers everything.
  Delete with confidence; that's what version control is *for*.
- The `# /// script` headers atop `battlesim.py`, `team_ui.py`, `battleplotting.py` say
  `requires-python = ">=3.9"` while the project requires 3.14 — leftovers from when these
  were standalone scripts. Remove them.
- `chat_test.py`, `chat_ranged_test.py`, `basic_run.py` are balancing tools, not the
  game — a `scripts/` or `tools/` folder makes that obvious. Watch out:
  `stat_transferer.py` *rewrites a JSON file at import time* — same `main()` fix as game.py.

### R9. 🟡 Make battles repeatable: seed the randomness

Every module calls the global `random` directly, so no battle can ever be re-run. When
something weird happens, it's gone forever.

**The idea:** `random.Random(seed)` creates a *private* random generator. Same seed,
same sequence, forever:

```python
import random
rng = random.Random(42)
print([rng.randint(1, 6) for _ in range(3)])   # run this twice — identical
```

The exercise is plumbing: `simulate_battle` accepts an `rng`, stores it somewhere every
ability and frontline function can reach (hint: they all already receive
`CombatStatus`...), and everything battle-related calls `rng.randint`/`rng.random`
instead of `random.randint`/`random.random`.

**Payoff:** "seed 1234 reproduces the crash" turns debugging from luck into procedure,
and your balancing runs become science instead of anecdotes. Pairs perfectly with R2.

---

## Part 2: Bugs found while reading

Real bugs, found by reading the code — several will crash a normal campaign. Treat each
as an exercise: **reproduce → diagnose → fix → verify**. The hints point at the cause;
the fix is yours.

### Crashes (these raise exceptions)

**B1. 🟢 `gamestages.py:466` — final battle crashes at stage 4+**
Inside `final_battle`'s nested loops: `ls.level_up(x, 2, False)`. Question: at that
point, what is `x` and what is `_z`? Add `print(type(x))` just above and run it.
Then ask: why is the loop variable named `_z` with an underscore, and what does that
convention *promise* that this code breaks?

**B2. 🟢 `team_functions.py:27` — tension crashes at the end of every region**
`len(cre_dict[x.inherits]["aainherits"] for x in team)`. REPL demo:

```python
len(x * 2 for x in [1, 2, 3])   # TypeError — generators have no length
```

Two-part exercise: (a) make it not crash; (b) harder and more interesting — what was
this line *trying to count*? Write that down as a comment before you fix it, because
the fix depends on the intent.

**B3. 🟢 `ring_powers.py:65` — corrupt power crashes**
`random.randint(len(sort_team)*0.75, len(sort_team))`. What type is
`len(sort_team)*0.75`? What does `random.randint` require? (Check
`help(random.randint)` — and while there, meet its cousin that *does* take floats.)

**B4. 🟡 `ring_powers.py:11` — ring powers crash in late regions**
`ring_power = random.randint(round(max(stage*1.1-2, 0)), round(min(stage*1.1+2, len(powers))))`
Make a table by hand (or tiny loop) of the low and high values for stage = 1..10.
Two distinct problems appear: what happens at stage 10 when low > high, and what
happens when the result equals `len(powers)` and you index `powers[ring_power]`?
Remember: a list of 8 items has indexes 0-7.

**B5. 🟢 `ring_powers.py:69` — corrupt passes one Monster where a team goes**
`ca.battlesetup(team, 0, corrupted, 0, ...)` — `corrupted` is a single `Monster`, but
every other caller passes a *set* of monsters. What happens when downstream code
iterates over it? One character fixes this — but first predict the symptom, then test
your prediction.

**B6. 🟢 `ring_powers.py:73-78` — unenhance KeyError**
The check is `"fear" in x.abilities` (the *merged* base+temp view), but the decrement is
on `x.temp_abilities["fear"]`. Construct the unit that crashes this: which dict does its
fear live in? (If you've done R1, ask whether this function should exist at all.)

**B7. 🟢 `team_functions.py:37-38` — small army + high tension crashes**
`random.sample(list(team), tension_level)` — read the `ValueError` rule in
`help(random.sample)`, then make tension_level exceed the team size on paper.

**B8. 🟡 `abilities.py:639, 694, 684` — three time bombs with the same shape**
warcry: `ctx.round % (4 - unit.synergies["command_bonus"])`; banner:
`% round(8 - banner_level)`; fortify: `% round(9 - fortify_level)`. What does `x % 0`
do in Python? Now ask, for each: can the subtraction reach zero? (Check what
`command_bonus` can be in `synergies.py`, and how high ability levels can climb in
`levels.py:199`.) One of the three is currently impossible — knowing *why* it's
impossible is part of the exercise.

**B9. 🟢 `abilities.py:649` — warcry's loop variable escapes**
`if i != 0:` appears *after* the `for i, x in enumerate(...)` loop. Two questions:
what is `i` if `friendly_team` was empty (try it in a REPL), and is `i != 0` even the
right check for "did I buff anyone"? Consider counting explicitly.

**B10. 🟢 `abilities.py:563` — assassinate on an empty frontline**
`max([x.value for x in ctx.enemy_front])` — what does `max([])` raise? When can the
enemy frontline be empty while an attack is still resolving? (Think: who died this round?)

### Silent wrong behavior (no crash — worse!)

**B11. 🟡 `battlesim.py:164-173` — resistances do nothing against most units**
This is the most important bug in the game's balance. Follow the value with your finger:
line 164 computes `tdamage = damage(attacker, defender)` — randomized, with
resist/weak/stun applied. Two lines later, if anyone has abilities, what's the third
argument passed to `apply_on_hit`? And what does `apply_on_hit` return as its first
value? So what happened to `tdamage`? Fix it, then watch a fire-resistant unit actually
resist fire. (Expect balance to shift after this fix — that's correct behavior returning.)

**B12. 🟢 `game.py:11-19` — the attack-order feature is a complete no-op**
Three separate mistakes hide in 9 lines. Hunt them with these questions:
(a) `creatures = {x.name for x in team}` — what's *in* that set, units or strings?
(b) `value = input(...)` — what type does `input()` always return? So when is
`isinstance(value, int)` ever true? (c) given (a), what object is `x.front_first = ...`
being set on? Sketch the corrected flow in comments before rewriting.

**B13. 🟢 `game.py:98-103` — heal_army heals exactly one unit**
Where exactly does the `return None` sit relative to the `for` loop body? Classic demo:

```python
def greet_all(names):
    for n in names:
        print("hi", n)
        return            # ← how many greetings happen?
```

**B14. 🟢 `game.py:204` — the Mirkwood goblin check is always True**
`all(True for x in player_team if cond)`. Two facts to chew on, in a REPL:

```python
all(True for x in [1, 2, 3] if x > 100)   # True!  (empty → all() is True)
all(True for x in [1, 2, 3] if x > 0)     # True   (everything yielded is literally True)
```

The pattern that actually asks "does every unit satisfy cond?" puts the condition
*before* the `for`, not in the `if`. Rewrite it.

**B15. 🟢 `game.py:173-178` — the ring question, asked twice**
`ring = True if ring == "y" else False` and then `if ring == "y":` — after the first
line, can `ring` ever equal `"y"`? Three of these five lines can simply go. (Style
bonus: `x == "y"` is already a bool — `True if b else False` is just `b`.)

**B16. 🟢 `battlesim.py:423-424` — copy-paste: team2's count reads team1**
`t1fl = team1.teamfn` / `t2fl = team1.teamfn`. Spot it? This is why reviewers fear
copy-paste. Downstream, what decision (lines 440-442) does the wrong number poison?

**B17. 🟢 `crea_asbly.py:97` — team2's formation buffs team1**
Compare line 89 with line 97 character by character. Same copy-paste family as B16.

**B18. 🟡 `crea_asbly.py:79-82` — army bonuses stack onto the whole army every shop visit**
The variable is named `new_units`, but look at what `team_ui` actually returns
(`team_ui.py:824-827`): the *old team plus purchases*. So `apply_army_bonuses(new_units)`
re-buffs veterans every time you shop, permanently. Decide the intended rule first —
"bonuses apply once to newly purchased units" vs "recomputed for the whole army" — then
make the code say that. (The `total_team_army_bonus` flag nearby suggests the author was
already wrestling with this distinction.)

**B19. 🟡 `abilities.py:296-308` — terror reads the wrong unit's level**
Terror is registered as `defender:terror` — it fires when the *dying* unit has it. But
`setup_ability(ctx, "terror")` without `defender=True` reads the level from the
**attacker**. Compare with how `reincarnate` (`abilities.py:283`) calls `setup_ability`.
Since attackers rarely have terror, what is `terror_level` almost always, and what does
that do to `max_targets` and the stun duration math?

**B20. 🟢 `abilities.py:323,337` — explode's narration can never fire**
`dam_count = 0` ... `if dam_count > 15:`. Search the function for anything that changes
`dam_count`. What did the author probably *mean* to count?

**B21. 🟡 `monster.py` — Monster equality breaks the rules sets depend on**
Background you need (worth 10 minutes of reading): Python's rule is *if `a == b` then
`hash(a)` must equal `hash(b)`* — sets and dicts silently misbehave when it's violated.
Now the situation: `@dataclass` auto-generates an `__eq__` that compares all fields, and
`monster.py:156` adds a custom `__hash__` based on `id(self)`. So two freshly spawned
identical orcs are `==` but hash differently. Experiment to run:

```python
a = crereturn("MordorOrcSword"); b = crereturn("MordorOrcSword")
print(a == b, hash(a) == hash(b))   # what do you get? what SHOULD a set do with these?
```

You want *identity* semantics — each orc is itself, even if its stats match its twin.
Read the `@dataclass(eq=...)` option in the dataclasses docs; the fix is tiny and lets
you delete the manual `__hash__` too.

**B22. 🟢 `battle_narration.py:93-96` — removing from a list while looping over it**
The classic. Demo it:

```python
nums = [1, 2, 2, 3]
for n in nums:
    if n == 2:
        nums.remove(n)
print(nums)        # a 2 survives — the loop skipped it
```

The intent of those lines is "move `!!` events to the end". Python's `sort` with a `key`
function can express "falses first, trues last" in one line — look up how `sorted`
treats booleans.

**B23. 🟡 `battle_narration.py:4,113` — leftover state from the last battle**
`last_kill_index` is a module-level global: it's never reset between battles, and
`damage_events` restarts every round anyway (`battlesim.py:411`), so the index it
remembers points into a list that no longer exists. Trace one full battle, then a second
one, and write down what `damage_events[last_kill_index:]` actually slices each time.
Then decide where this counter should *live* so each battle starts fresh (hint: a
freshly-created-per-battle object already exists — you're holding it in `battle`).

**B24. 🟢 `frontlines.py:24` — a parenthesis in the wrong place**
`max(round(melee_num + ranged_num) / 4, 10*team.formation_bonus)`. Why would anyone
`round()` a sum of two ints? Compare in a REPL:

```python
round(7 + 2) / 4    # 2.25
round((7 + 2) / 4)  # 2
```

Which did the author mean? (Look at the other branches of the same `if` for a vote.)

**B25. 🟢 `levels.py:126` — a condition checked twice, a different one checked never**
`unit.name not in HEROES and unit.name not in HEROES` — both sides are identical. Look
at lines 132-133 for what the second check was probably meant to be.

**B26. 🟢 `game.py:76-95` — parameters accepted, then ignored**
`spend_gold` takes `allowed` and `nation` but read the body: is `allowed` used anywhere?
And on line 87, is it `nation` or `ns.nation` being passed on? Unused parameters are
lies the function tells its callers.

**B27. 🟢 `battlesim.py` — type hints that mislead**
`check_dead` declares `-> tuple[set, set]` but returns `None`. `attack` declares
`-> tuple[int, set, set]` but returns an `int`. `melee_attack` declares a 5-tuple,
returns a bool. A wrong hint is worse than no hint — the reader trusts it and gets
burned. Audit each: fix the hint or fix the return, but make them agree.

**B28. 🟡 `battlesim.py:409` — battles that can never end**
The loop only exits when a team is empty. Two all-ranged armies attack only when
`round_num % 4 == 1`... and the stalemate detector is commented out
(`battlesim.py:463-466`). Design exercise: pick a guard (max rounds? N rounds with no
deaths?), decide what the function should *return* in that case, and make every caller
handle the new outcome. That last part is the real work — search for everyone who
unpacks the result.

---

## Part 3: Smaller style notes (quick, satisfying fixes)

- **Names tell the reader what things are — these don't:** `fred` (`nations.py:45`) holds
  value multipliers; `hi` (`team_ui.py:811`) is the app; `crea_asbly` is creature
  assembly; `healC`... heals C? `rond` is a round number. Renaming is the cheapest
  readability win there is (your editor's rename-symbol does it safely).
- **`Chokepoint` (parameter) is capitalized like a class** — Python convention:
  `lowercase_with_underscores` for variables/parameters, `CapWords` for classes. It
  matters because readers use the capitalization as a *signal*.
- **`ability_runner(..., dict, ...)`** (`abilities.py:65`) — a parameter named `dict`
  shadows the builtin. Try calling `dict()` inside that function and watch the confusion.
- **`setup_ability`** (`abilities.py:53-62`) returns a 2-tuple OR a 3-tuple depending on
  kwargs — every caller must know which mode it's in (notice how many discard a value
  with `_`). Two small single-purpose functions beat one shape-shifting one.
- **`TeamState`** (`battlesim.py:31-44`) is a `@dataclass` that *also* hand-writes
  `__init__` — the decorator's whole job, done twice. Read about
  `field(default_factory=list)` (already used in `Monster`!) and delete the manual one.
- **`team_ui.py:256-273`** — class-level attributes (`team`, `tot`, `cur`, `selected`...)
  that `__init__` immediately shadows. Ruff flags these too. Learn the difference between
  class attributes and instance attributes — it bites every Python programmer exactly once.
- **Dead code rots:** the duplicated `battledict` (`game.py:286`), commented-out plot
  panels (`battleplotting.py:115-123`), unused `team_num_to_round_print`
  (`battlesim.py:58`), the unused bottom half of `UNIT_TAGS` (`army_bonuses.py:113-139`).
  Delete it; git remembers.
- **`prioritized_targets`** (`abilities.py:6-8`) — `front.copy()` *inside* a generator
  expression runs again for every element. Copy once, before the loop. (Also ask: why
  copy at all? What mutation is it defending against?)
- **`tagger`** (`monster.py:7`) calls `unit.base_name.lower()` eight times — compute it
  once. Then squint: the whole function is data pretending to be code. A list of
  `("spear", "spearman")` pairs and one loop would let you add tags without writing ifs.
  (Its body is also indented 8 spaces — reformat.)
- **`from_dict`/`to_dict`** (`monster.py:126-220`) are long mechanical mirror images
  that can drift apart (notice `to_dict` hardcodes `"xp": 1` — bug or intent? Document
  whichever it is). A shared field-name mapping used by both halves keeps them honest.
- **Type hints:** `dict[str:int]` (`crea_asbly.py:16`) — that's a *slice*, not a type;
  the comma form is correct. `test_team` says `-> Monster` but returns a number.
- **Ruff:** `ruff check .` reports 11 findings, 2 auto-fixable. You already run it by
  hand (commit "ruff") — look up *pre-commit hooks* to make it automatic.

---

## Suggested order of attack

1. **Part 2 crashes (B1-B10)** — small, each is a 15-60 minute exercise, immediate payoff.
2. **B11 and R1** — the two silent balance-breakers (resistances bypassed; ability writes
   vanishing). Do these *before* any rebalancing pass, because fixing them changes the
   game's real numbers.
3. **R5 + R8** — deduplication and layout. Low-risk deletions; the codebase shrinks ~15%
   and everything afterward gets easier.
4. **R2 + R9** — pure engine + seeded randomness. The big one; schedule it. It unlocks
   the todo.txt dream of predicting which stats matter.
5. **R3 / R4 / R6** — do them opportunistically whenever you're already touching
   campaign code.
6. **R7** — when balance tweaking starts to feel painful, that's the signal.

One last meta-tip: nearly every bug in Part 2 would have been caught by a 5-line test.
Each time you fix one, write the test you wish had existed (in `tests/`, once they've
escaped `__pycache__`). Future-you will high-five present-you.
