# Arati Mission Cookbook

Recipes for the mission DSL as the shipped missions use it. Each recipe is a short piece of a file in
`src/arati_planner/arati_planner/missions/`. Every command is defined in [client-and-dsl-api.md](client-and-dsl-api.md). The
rules are in CLAUDE.md, section 8: a disarm path, a `finally` that surfaces, and no claim that a verb worked without seeing its
value.

This page replaces the earlier cookbook, which described the two-verb vision API and missions that are no longer in the code.

## 1. Start and finish every mission the same way

```python
def run(arati, log=None):
    arati.mission_reset()
    arati.use_budget(900, reserve_s=45)          # optional: ration the run by the clock
    try:
        arati.countdown(10)
        arati.arm()
        ...                                       # the run
    finally:
        try:
            arati.surface()
        finally:
            arati.disarm()
```

## 2. Go to a named thing, and say what it did

`go_to` finds a thing the cameras saw on this run, or where the map has it, and returns a `Went`. Branch on it.

```python
here = arati.go_to('gate', stop=2.0, way='sideways', search='look', seconds=40)
if not here:
    arati.note('gate', f'not reached: {here.why}', success=False)
```

Use `search=None` (the default) when a thing must already be known. A thing that was never seen and is not on the map is then
reported and not searched for. Use `search='look'` only where a search is acceptable.

## 3. Search, then act only when it is seen

```python
if arati.search('flare_red', how='look', seconds=30):      # True the moment it is seen; the hull then stands still
    arati.vision.touch('flare_red', search=None)
else:
    arati.note('flare_red', 'not seen in 30 s', success=False)
```

The moves inside an `until_seen` block stop the moment the thing is seen, and the moves after them in the block are not sent:

```python
with arati.until_seen('drum_blue'):
    arati.move_forward(8.0, gain=30)                      # stops early if the drum comes into view
```

## 4. Touch a pole, in a fixed order, and count what was touched

This is the finals' flare step (`sauvc_full.py`). Each flare is tried with the last place it was seen, then with a look. The
order is worth more than any one flare, so a flare is looked for before the next one is tried.

```python
def touch(arati, flare, how):
    res = arati.vision.touch(flare, search=how)
    arati.note(flare, 'gone into' if res else f'{res.reason}: not touched', success=bool(res))
    return bool(res)

hit = []
for flare in order:
    if touch(arati, flare, 'last_seen') or touch(arati, flare, 'look'):
        hit.append(flare)
```

`res.touched` says whether the board felt the hull stop at the pole. A stiff pole is felt. A light one may not be, so silence does
not prove a miss.

## 5. Pass a gate, with a fallback that has its own time

`sauvc_navigation.py` is the model. It tries four searches in turn, each with its own number of seconds, passes the gate when the
cameras say so, and swims the rest of the distance blind only when they never do. It notes which, and says so on the scoreboard.

```python
for how, seconds in [('left', 10), ('forward', 25), ('look', 40), ('forward', 10)]:
    if arati.search('final_gate', how=how, seconds=seconds) and arati.vision.through('final_gate', beyond=1.5):
        arati.note('gate', 'passed')
        break
else:
    arati.note('gate', 'never passed by sight', success=False)
```

## 6. Draw a line and swim it

```python
swum = arati.follow('warmup', speed=0.3, seconds=120)     # a way kept on the map under that name
if not swum:
    arati.note('warmup', 'the line was not swum to its end', success=False)
```

`follow` takes points as well. The limits, the bow and `avoid` are in [trajectories.md](trajectories.md).

## 7. Bound a step by time, and take the fallback when it runs out

```python
from arati_planner.client import TaskAbandoned

try:
    with arati.task('torpedo', deadline_s=90):
        arati.vision.align('hole', lat=0, yaw=0)
        arati.vision.move('hole', fwd=35)
except TaskAbandoned:
    arati.fire(TORPEDO_CHANNEL)                           # a blind shot, if the channel is assigned
```

`fire` refuses channel 0, which is unassigned. Set the channel in `competition_config.py` from the board's list; no mission names a
number of its own.

## 8. Decide a step from the clock, not in advance

```python
verdict = arati.worth_attempting('drum', points=30, worst_case_s=120, fallback_s=20, fallback_points=5, keep_s=60)
if verdict.attempt:
    ...                                                    # verdict.mode is 'full' or 'fallback'
```

Or declare the whole plan and let `run_plan` decide each step when its turn comes (`dsl_plan.py`).

## 9. Keep clear of what must not be touched

```python
from arati_planner.keep_clear import KeepClear

clear = KeepClear(arati, {'orange_flare': 0.15})          # class: the width it needs, in metres
clear.swim(4.0)                                           # forward, round what stands in the way
```

`swim` goes round what it knows stands in the way, and returns the metres it got and whether it was refused. `blocked(metres)`
and `beside(right_m)` answer whether a leg would touch something known, for a mission that wants to decide before it moves.

## 10. Use a mission's own constants, and no others

Every number a mission uses sits at the top of its file, or in `competition_config.py` for the SAUVC missions. A test refuses a
mission that hard-codes a payload channel or names a model no sidecar describes. Check a copy before a run:

```bash
mission wet_verbs --dry-run             # every command it would send; nothing is sent
```

## Things a recipe must not do

- Do not follow `surface` with a move. The host refuses it, and the hull comes back down.
- Do not call a vision verb at a depth it does not set. Set the depth first.
- Do not write a result as a success without the value that shows it. Read `res`, `Went`, `where().known` or `travel()`.
- Do not catch `ABORTED` or `PREEMPTED` and carry on. Let them propagate to the `finally`.
