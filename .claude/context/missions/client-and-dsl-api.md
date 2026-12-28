# Mission DSL and client API

What a mission file may call, in plain words. Each command says what it answers and what happens when it fails. The code is
`src/arati_planner/arati_planner/` (`arati_dsl.py` and its `dsl_*.py` mixins, `vision_dsl.py`, `go_to_thing.py`). This page
names every command those files define, and a test holds it to that and runs every example here. The generated list of board verbs is
[commands.md](../reference/commands.md).

**Marked `new`:** came after 18 December 2026, the last day Arati was in water, so it has swum in the simulator and never in a pool. Nothing that worked that day was
taken away; what behaves otherwise is in [the table at the end](#what-behaves-otherwise-since-18-december-2026).

## A mission

A mission is one Python file with a `run(arati, log=None)` function, in `src/arati_planner/arati_planner/missions/`. Copy one to
the deck to change it (`mission --new my_route --from pool_route`). The rule every mission keeps: arm after the countdown,
and surface and disarm in a `finally`, so a failed step still brings the hull up.

```python
def run(arati, log=None):
    arati.mission_reset()                       # the barometer's zero, and an empty map of what is seen
    arati.countdown(10)                         # the tether window, on this host, before arming
    try:
        arati.arm()
        arati.set_depth(-0.7, seconds=30)       # depth is negative below the surface
        arati.move_forward(3.0, gain=40)
    finally:
        try:
            arati.surface()                     # always the last movement
        finally:
            arati.disarm()
```

`mission NAME --dry-run` prints every command the mission would send and sends nothing. It fails on a misspelt command, a
move before `arm`, a move after `surface`, a positive depth, and a mission that does not surface and disarm.

## One job, one command

| you want to | in a mission | from a terminal |
|---|---|---|
| look for a thing, one way and no other | `arati.search('gate', how='forward', seconds=25)` | |
| make your own moves until it is seen | `with arati.until_seen('gate'):` | |
| ask where a thing is, in the picture or remembered | `arati.where('flare_red')` | `arati around` |
| go near a thing by its name | `arati.go_to('gate', stop=4.0)` | `arati go_to_seen --target_class final_gate --axes ahead --target 4` |
| pass a gate | `arati.vision.through('gate')` | |
| bump a flare | `arati.vision.touch('flare_red')` | |
| stand over a drum | `arati.vision.over('drum_blue')` | |
| swim a line, flat or in depth | `arati.follow([(3, 0), (5, 2, -1.2)])` | `arati follow --way "3,0 5,2,-1.2"` |
| swim a way drawn on Batighor's map | `arati.follow('warmup')` | `arati follow --way warmup` |
| know how far it went | `arati.travel()` | `arati travel --phase read` |
| keep clear of a thing, always | `arati.never_touch(['orange_flare'])` | |
| say where the hull was put down | `arati.start_at(0, 0)` | `arati start_at --x_m 0 --y_m 0 --target 0` |

A search that says how it looks, and stops the moment the thing is there:

```python
if not arati.search('gate', how='forward', seconds=25):      # True the moment it is seen; the hull then stands still
    arati.search('gate', how='look')                         # on the spot, to both sides and round
arati.vision.through('gate', beyond=1.5)                     # one move of the board: into line, and on through it
```

Your own moves, which stop by themselves:

```python
with arati.until_seen('drum_blue'):
    arati.move_distance(3.0, target_name='surge')
    arati.yaw_right(60)                                      # not sent when the drum was seen on the way
```

What the run remembers, asked for before anything is swum:

```python
flare = arati.where('flare_red')
if flare.known:                                              # seen at any time in this run
    arati.note('red', f'{flare.range_m:.1f} m, {flare.bearing_deg:+.0f} deg, seen {flare.ago_s:.0f} s ago')
went = arati.go_to('flare_red', stop=2.0, speed=0.4, seconds=60, tries=2, search='look')
if not went:
    arati.note('red', went.why, success=False)
```

A line with a dive in it, and the way back:

```python
start = arati.travel()
arati.follow([(3, 0, -0.6), (5, 2, -1.2), (8, 2, -0.6)], speed=0.3, bow='along')
arati.follow([(-8, -2)], bow='hold')
leg = arati.travel().since(start)                            # metres from where it began: what is missing to nought is the error
arati.note('loop', f'{leg.distance_m:.2f} m off')
```

## The board's own moves

These are one `SROT_MOVE` each, braked and held by the board. They hold depth and heading on the board, so they need a healthy
barometer. An unhealthy one refuses every one of them, and the hull arms and does not move.

| command | what it does | when it fails |
|---|---|---|
| `arm(seconds=15, required=True)` | arms the board | raises, unless `required=False` |
| `disarm(seconds=20)` | disarms | raises |
| `set_mode(name, seconds=8)` | sets a mode (`DEPTH_HOLD`, `POS_HOLD`, ...) and checks it took | raises |
| `set_depth(m, seconds=0, settle=0)` | goes to depth `m` and holds it | the refusal is raised as `MoveFailed` or `MoveRejected` |
| `move_forward(seconds, gain=80)` · `move_back(…)` · `move_left(…)` · `move_right(…)` | a push by the clock, at `gain` percent. While the floor is in sight the board keeps it on the line it began on | the board's refusal is raised |
| `move_forward(metres=2.5)` · `move_left(cm=15)` and the other two, `speed=` `new` | to a place that far away, by the bottom camera, the bow where it is. True when it stands there: `.went_m`, `.left_m`, `.by` | false when the floor was not to be seen: the rest is done by the clock, or not at all with `arati.without_floor = 'stop'` |
| `move_arc(s, yaw_rate_deg_s)` | a timed forward arc that ends on s x rate degrees; positive turns right | raises |
| `turn(deg)` | turns to an absolute heading `deg` (0 to 360) by the short way | raises when the board does not reach it |
| `yaw_left(deg)` · `yaw_right(deg)` | turns by `deg` | raises |
| `style_roll(flips=1)` | rolls `flips` full turns | raises |
| `pause(s)` | holds still for `s` seconds; `require_xy=True` fails unless flow holds the place | raises |
| `stop()` | stays at depth and stops moving | never refused |
| `surface(seconds=60)` | comes up, waiting up to `seconds` for the depth to read about zero. Nothing may follow it except `disarm` | raises when refused |
| `head()` · `held_heading()` `new` | the heading now, and the heading the board holds | `NaN` when none came back: check it |
| `fire(channel)` | activates a board payload channel, 1 to 16 | refused for channel 0, which is unassigned, and for a channel the payload is not wired to |
| `mission_reset()` | clears the map of the run and zeroes the barometer | never |

How near a move by metres or cm ends, simulated, 10 each way for each (2026-12-28): 0.1 to 1 m, 2 cm in the middle and 5 at worst but few; 3 m, 3.5 and 7; 5 m, 6 and 12. The longer
ones grow by what the camera's scale is off (2 percent is assumed); a leg against a tape at the pool takes that out.

Time is said in one word, `seconds`, in every command. `timeout`, `duration`, `deadline_s` and `total_s` are still understood, so a mission kept on the deck goes on flying.

**Warning:** `surface()` is the last movement. A cleanup that ends in `surface(); stop()` is wrong, and the host refuses
anything after `surface`.

## Seeing

The forward camera is the default (`use_camera`). Each sighting is a class name from the model's list.

| command | what it answers | when it fails |
|---|---|---|
| `detected(cls, camera=None, stale_after=1.0)` | `True` when `cls` was seen in the last `stale_after` seconds | `False` |
| `wait_for(cls, seconds=10)` | the older `search(cls, how='wait')`: one picture is enough for it, and the hull is not held | `False` |
| `where(cls)` | `'left'`, `'center'`, `'right'` (or `'unknown'`) in the picture now, as a string, and more: `.known` (seen now or on the map), `.told` (on the course's map, never seen), `.range_m`, `.bearing_deg` (right positive), `.sure_m` (how well known), `.ago_s`, `.pictures` | a string that is `'unknown'` and `.known` `False` |
| `can_see(camera=None, seconds=1)` | whether the camera can see at all: `'ok'`, a reason it cannot, or `None` if it is not known | `None` |
| `side_on(symbol, structure='gate')` | left, right or centre of a gate's own middle, not the frame's | `'unknown'` when it cannot tell |
| `where_offset(cls)` | the sideways offset in the picture, from -1 to +1 | the offset of the last sighting, or `None` when there is none |
| `outline(cls)` | the largest outline in the latest contours, or `None` | `None` |
| `save_evidence(camera=None, tag='evidence')` | saves the next picture, boxes drawn, into the run folder | nothing is saved when no picture comes in 2 s |

`where()` is a string, so `if arati.where('gate') == 'left':` works. The other fields come with it.

**Warning:** a box at the edge of the picture is not a place. `where()` returns `unknown` when the picture cuts a thing off, and
`turn_until_whole` brings it into view.

## What stands around the hull

The run's map: everything the cameras have seen since `mission_reset`, placed from the hull's own motion, and what the course
file says.

| command | what it answers |
|---|---|
| `around(name='', marked='')` `new` | the things that surely stand there, nearest first. `marked=''` leaves out what is marked done or avoid. `[]` when there are none |
| `remembered(name)` `new` | where `name` stands by the best there is: the run's map, then the place the board keeps. Nearest first |
| `told(name)` `new` | where the course file says `name` stands: put there from the deck, not seen |
| `around_now()` `new` | the map as it last came, without waiting. `{}` when it is old |
| `mark(thing, what)` `new` | writes what became of a thing: `'done'`, `'tried'`, `'avoid'`, or `''` |
| `never_touch(names)` `new` | says to the manager, and by it to the board, the things to bow round on any line |

Each item has `name`, `ahead_m`, `right_m`, `range_m`, `bearing_deg`, `sd_m` (how well its place is known, in metres), `ago_s`,
`hits` (pictures that showed it) and `mark`.

## Moves to a seen thing

![A seen thing: each sighting narrows the place the board keeps, until the hull is on it](../../../docs/assets/diagrams/place-kept.webp)

Simulated, not water: one run of the flare job, the board's own kept place from its `TGT_REC` report, against the flare's true place.
The error falls from 52 cm to 3.6 cm over the run.

### `vision.align`, `vision.move`, `vision.through`, `vision.touch`, `vision.over`

These are the vision verbs. Each one is one goal to the manager and returns a `VisionResult`. The result is truthy only when the
goal was reached. Read `res.reason` (for example `ALIGNED`, `LOST`, `TIMEOUT`, `ABORTED`) and `res.committed` before choosing
the next step.

| verb | what it does | gives back |
|---|---|---|
| `vision.align(target, lat=…, yaw=…, seconds=20)` | holds the target at a pixel offset on the chosen axes; `hold` and `fire` for a shot. The depth is not moved | `ok` when centred |
| `vision.move(target, fwd=…, seconds=20)` | drives forward until the box fills the fraction asked for | `ok` when the fill is reached |
| `vision.through(target, beyond=1.0, search=None)` `new` | one move of the board's: sideways into line with a gate and on through it, `beyond` metres past | `ok` (or `ESTIMATED_CROSSING`), and `committed` |
| `vision.touch(target, push=0.4, back=0.8, search=None)` `new` | runs the bow into a pole, keeps it on the pole, pushes `push` metres past, then backs off `back` metres | `touched` when the board felt the hull stop at the pole |
| `vision.over(target, search=None)` `new` | brings the downward camera above something on the floor that the forward one sees | `ok` when the board reached the place |

`align` and `move` show what a mission decides. Everything else (`err`, `gain`, `brake`, `lock_on`, `fwd_mode`, `settle` and so on) has its value in `VISION_ALIGN` and
`VISION_MOVE` of `missions/competition_config.py`, the one file that is changed at the pool, and can still be given in the call by its name. A whole set of them has a
name too: `like='shot'` holds one hole of several, creeps, and fires while it still holds. A misspelt setting is refused, and the right one named.

The `search` argument: `None` never searches, and vision commands never search unless told. `'look'`, `'forward'`, `'left'`,
`'right'` and `'last_seen'` search the way those words say.

**Warning:** the vision verbs never command depth. Set depth first.

## Looking for something

| command | what it does | when it is not found |
|---|---|---|
| `search(name, how='look', seconds=30)` `new` | looks one way and no other: `'look'` on the spot to both sides and round, `'wait'` standing still, `'forward'`, `'left'`, `'right'`, or `'last_seen'`, where the map has it. `True` the moment it is seen, and the hull stands still | `False` after `seconds` |
| `until_seen(name)` `new` | a `with` block round your own moves: they stop the moment the thing is seen, and those after them in the block are not sent | the block runs to its end |
| `flare_order(seconds=0)` | the order of the flares the shore sent over the radio on this run, such as `('red', 'yellow', 'blue')` | `None` |

What each way of looking does, metre by metre, is in the [command reference](command-reference.md).

## Going to a thing, by its name

`go_to(name, stop=1.0, speed=0.4, seconds=60, tries=2, search=None, metres=None, way='straight')` goes to a thing the cameras
saw on this run, in the picture or not, or else to where the map has it. A plain name is enough: `gate` is what the detector calls
`final_gate`, and the log says so. `flare` is nobody's name when there are three of them, and never the orange one. The board flies there in one move, from the place it
keeps, so a late or missing picture does not move the hull.

| option | meaning |
|---|---|
| `stop` | metres left before it, from the middle of the hull. 0 is at it. A gate no longer fits the picture nearer than 2.5 m, and a hull that stood there was told it is lost: to pass it, `arati.vision.through` |
| `speed` | metres a second |
| `seconds` | the time allowed; then it gives up |
| `tries` | how often it sets off again, when it loses it on the way |
| `search` | `None`: it never searches. Otherwise `'look'`, `'forward'`, `'left'`, `'right'` or `'last_seen'` |
| `metres` | swim this far at the most, and answer `False` when that was not enough |
| `way` | `'straight'`: turn to it and swim. `'sideways'`: keep the bow and slide. `'curve'`: set off along the bow and arc round to it |

It returns a `Went`: `True` when the hull stands there. `.why` says what came of it, `.left_m` how far off it still is, and the
log says the same. A thing it was never told to search for, and never saw, is "never seen, and not on the map": it does not move.

`go_to(x, y)` with numbers is different: it drives to a point of the pool on the localization estimate. It is refused before any
thrust when localization is not usable, or when the estimate is not within `tolerance` of the point. Plan a fix from a prop about
every 10 m, because the estimate's error grows with the distance travelled since the last one.

`go_to_prop(prop, standoff=1.0)` drives to `standoff` metres short of a course prop, along the line from here.

## Lines

`follow(way, speed=0.3, seconds=120, depth=None, bow='along', avoid=False)` swims a line of points, or a way kept on the map,
as one smooth curve. It returns `True` when the line was swum to its end. The points, the limits and what the board does are in
[trajectories.md](trajectories.md).

## Where the hull is

| command | what it answers |
|---|---|
| `travel(seconds=1)` `new` | how far and how fast, by the downward camera: `.forward_m`, `.right_m`, `.distance_m`. `None` when nothing publishes it |
| `travel().since(start)` `new` | the leg from an earlier `travel()`. `None` if the path restarted |
| `calc_distance('start')` · `calc_distance('stop')` | a leg between the two, in metres along the way it took. It pauses both detectors meanwhile. Older: `travel()` says the same and more, and pauses nothing | raises when the camera could not follow |
| `bearing_to(cls)` | the bearing in the pool of a prop in the picture, degrees | `None` |
| `range_to(cls)` | how far a prop in the picture is, and one sigma of it, metres | `None` |
| `floor_range(cls, plane_below_m=…, pitch_deg=…)` | how far a thing is that stands on a floor of known depth, by its foot. No mission uses it yet | `None` |
| `travel_at(t)` `new` | the travel nearest to time `t`, without waiting |
| `pose(seconds=2)` | `(x_m, y_m, depth_m, yaw_deg)` where the filter thinks the hull is, or `None` |
| `localization(seconds=1)` | the localization state, or `None` when it does not publish |
| `motion(seconds=1)` | whether the hull moves the way it is told to |
| `floor_height(max_age_s=1)` | the height above the floor from the floor's own tiles, or `None` |
| `fix_position(props=None)` | a position in the pool from bearings to props in view |
| `fix_from_prop(prop)` | a position from one surveyed prop: range and bearing together |
| `place_prop(prop, samples=8, commit=False)` | where a prop actually is, from repeated sightings |
| `use_course(name)` | loads the pool's file: where each prop is, or may be | raises for a course nobody made |
| `start_at(x, y, target=0, tolerance=0.3)` `new` | says where the hull was put down, before any prop is seen |
| `anchor_on(prop)` · `anchor_heading(bearing_deg=…)` | sets the heading from a prop whose place is known |
| `absolute_heading()` · `absolute_to_relative(deg)` | the heading in the pool's terms, and the number to give `turn()` |

## Cameras and models

| command | what it does |
|---|---|
| `use_camera(name)` | the camera every vision verb uses from now on |
| `use_both_cameras()` | both detectors run at once, until the next `use_camera` |
| `camera_usable(name, task=…)` · `camera_available(name)` | whether a task may run on the camera, and whether its detector is on the graph |
| `set_model(name, camera=None, confirm_s=0)` | switches the detector model. Its `.yaml` sidecar names the classes it emits |
| `use(model, classes=None)` | a model and its class filter in one call |
| `set_classes(classes)` | the class filter, without restarting the node |
| `set_conf(value)` | the confidence threshold, from the next frame |
| `model_classes(camera)` | the classes the running model can emit, or `None` |
| `lock_class(target)` | aims the continuity lock at a class. `True` when it took |
| `pause_detector(camera)` · `resume_detector(camera)` | pauses or resumes inference |
| `set_detector(**params)` · `set_node(kind, **params)` · `set_vision_param(name, value)` | the escape hatch: any parameter, live. Not a shortcut |

A model is one file set with one stem: `<stem>.hef` (for the chip), `<stem>.pt`, and `<stem>.yaml` (the sidecar). Without the
sidecar the allowlist is empty and every frame reads `[]`, with every node looking healthy. Check it with `vision_check`
before a run.

## Plans, clocks and notes

| command | what it does |
|---|---|
| `use_budget(seconds=900, reserve_s=45)` | rations the run by the clock. Nothing is rationed until this is called |
| `task(name, seconds=None)` | a `with` block bounded by time. When the deadline passes, the goal in flight is cancelled and `TaskAbandoned` is raised out of the block, so the mission takes its fallback |
| `worth_attempting(name, points=…, worst_case_s=…)` | `attempt`, `mode` (`'full'`, `'fallback'` or `'skip'`), and the reason and time left |
| `step(name, points=…, worst_case_s=…, run=…, fallback=…)` · `run_plan(steps)` | a declared plan: each step decided from the live clock, when it comes |
| `note(name, msg, success=True)` | puts a fact on the scoreboard that no verb reports, for example "gate passed" |
| `countdown(seconds=10)` | the tether-removal window, on this host, before `arm()` |
| `log_scoreboard(json_path=None)` | prints a summary of every verb, its outcome and its time |

A budget with a task: the block's deadline is what the budget has left. A nested task keeps the earlier deadline. `stop`,
`surface`, `disarm` and `pause` are never blocked by a passed deadline.

```python
try:
    with arati.task('flares', seconds=300):
        ...
except TaskAbandoned:
    arati.note('flares', 'ran out of time: the fallback is next')
```

## Keeping clear

`keep_clear` is a list of things the hull must not touch, with the width each one needs. The SAUVC missions read it from
`SAUVC_KEEP_CLEAR` in `competition_config.py` (the orange flare, 0.15 m). `KeepClear` answers `blocked(metres)` and
`beside(right_m)`, and `swim(metres)` goes round what stands in the way. `never_touch(names)` sends the same list to the board.

## What behaves otherwise since 18 December 2026

| what | until then | now | since |
|---|---|---|---|
| the vision commands | could not look for a thing that is not there yet | look for it when told, `search='look'`, and never otherwise | [#895](https://github.com/Compasless/arati_ws/pull/895) |
| a plain name, `'gate'` | found nothing when the model says `final_gate` | is what the running detector calls it, said once in the log | [#970](https://github.com/Compasless/arati_ws/pull/970) |
| `follow('name')` with no fresh speed | turned down for good | asks again for 3 s | [#980](https://github.com/Compasless/arati_ws/pull/980) |
| `calc_distance` with one bad picture | void | goes on by the path driven, and says so; its axis is the leg's own | [#973](https://github.com/Compasless/arati_ws/pull/973), [#976](https://github.com/Compasless/arati_ws/pull/976) |
| `arati vision_align` typed by hand | steered by a sleeping detector | wakes it | [#975](https://github.com/Compasless/arati_ws/pull/975) |
| `move_arc` | 45 degrees asked, 18 to 40 turned | 44 to 48 (simulated) | [srot #292](https://github.com/Compasless/srot-control-board/pull/292) |
| turning on the spot | drifted 0.5 m in the middle over a look round | holds its place: 0.11 m (simulated) | [srot #293](https://github.com/Compasless/srot-control-board/pull/293) |
| the search for thin poles beside the detector | on | off: it cried flare in empty water | [#977](https://github.com/Compasless/arati_ws/pull/977) |

## The client underneath

`AratiMission` talks to the manager through `AratiClient` (`client.py`): one action goal per verb (`/arati/move`), with a
`MoveFailed` or `MoveRejected` when it is not done. `dry_run.py` replaces the client for `--dry-run`, so a mission's commands
can be read without a vehicle.

| exception | meaning |
|---|---|
| `MoveFailed` | the goal ran and did not reach its end. `.code_name` and `.result` say why |
| `MoveRejected` | the manager refused the goal before it started |
| `TaskAbandoned` | a `task` deadline passed |
| `ABORTED`, `PREEMPTED` | a stop was asked for. Let it propagate, and let the `finally` surface and disarm |
