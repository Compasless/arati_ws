# The finals mission, step by step

The SAUVC 2027 finals run is `sauvc_full`. The qualification run is `sauvc_qualification`. This page says what each does, in
order, what it does when a step fails, what has only been simulated, and what the code cannot do yet. The code is
`src/arati_planner/arati_planner/missions/sauvc_full.py`, `sauvc_navigation.py`, `sauvc_qualification.py`, and the constants in
`competition_config.py`. The rulebook is the one the constants cite, at https://sauvc.org/rulebook/.

**State: BUILT, NEVER FLOWN.** In the simulator, with nothing given (no radio, no dropper, a map as seen from
the deck), twenty arenas in a row, each flown once, gave 20 of 20 gates, 60 of 60 flares and the surfacing square 20 times (ledger 230). Points without the 60 for
an order nobody told: 112.6 in the middle, 105.8 to 118.2. One gate of the twenty was passed 52 cm off its middle, and its post touched. It has not been flown in water. Nothing newer than 2026-12-18 has flown in water.

**The picture is one simulated run.** The final below is the deck's own map of one run of `sauvc_full` on an arena nobody had flown: where the hull really was, and when each golf ball fell. The closest the hull came to the orange flare's middle was 0.97 m, outside its 0.65 m keep-off. No score is shown.

![One simulated final, from above: the way of the hull, the balls that fell, the orange flare and the surfacing square](../../../docs/assets/diagrams/finals-run.webp)

*simulated; no radio, no dropper, the map as seen from the deck; it came up 3 m beside the square*

## The plan it follows

The owner's plan for the finals, in order: **go through the gate, find all three flares, hit them in the order given, put a
ball in the blue drum on the green mat, and come up.** Coming back through the gate earns nothing in a final, so the mission goes to the
Surfacing Square instead.

## Points, from the rulebook as the mission states them

| what | points |
|---|---|
| the gate, passed | 15 |
| each flare whose golf ball drops, by contact or proximity | 20 (60 more when all three drop in the order given) |
| the blue drum, a ball in it | 30 |
| surfacing, and 20 more inside the floating Surfacing Square | 5 and 20 |
| time left: 0.03 for each second left of 900, once at least two tasks are done | 0.03 a second |

Only the best attempt counts. A new attempt starts again from the starting zone.

## The steps, in order

The numbers are from `competition_config.py`.

| # | step | what it does | when it fails |
|---|---|---|---|
| 0 | `mission_reset`, `use_budget(900, reserve_s=45)` | zeroes the barometer, clears the map, starts the clock on the first arm | not applicable |
| 1 | `start` | `use_camera('forward')`, `set_model('gate_flare_drum_ball_v8s_dec26')`, the classes, a 10 s countdown (the tether is pulled), arm, set depth to **-1.0 m** (the gate's pass depth), hold still 3 s, set up the keep-clear list (orange flare, 0.15 m) | arm refused: the run stops. The `finally` surfaces and disarms |
| 2 | `gate` | taped on the map, it is swum to by the map. Seen from the deck only, the hull goes there first, looking on the way (40 s). Then it searches in turn: forward (25 s), look (40 s), forward (10 s). A first search to the left or right for 10 s is run only when `SAUVC_GATE_SIDE` names a side. When the gate is found it gets in front of it (`in_front`), then `vision.through('final_gate', beyond=1.5)`. It counts as passed only when the gate was seen to stand somewhere; a gate glimpsed and lost is looked for again | if the cameras never see it, it swims on blind until it is about 14 m from the start, and notes "never passed by sight" |
| 3 | `travel()` | takes the place the hull is at, for later steps | `None` when no camera publishes travel: the later steps still run |
| 4 | `flares`, inside a task of **480 s** | sets depth to **-1.23 m** (the tops of the poles are 1.1 to 1.2 m down) and the three flare classes. Then, three times, it turns to the course and swims 0, 3 and 3 m, searching for each flare not yet known (`last_seen` if it was seen before, else `look`). Then it takes the order from the radio (`flare_order`, one second), or uses the fixed order red, yellow, blue. The next flare in that order is touched with `vision.touch`, `search='last_seen'`, and with `search='look'` when that fails. After the order, each flare not yet touched is tried with `look`, 20 points each, in any order. **A flare counts only when it filled the picture from top to bottom just before the bow** (0.8 of its height): else nothing stood there, the place is given up, and it is looked for again | a flare not touched is noted with its reason. The task's deadline ends the step with the time it has left, and the mission goes on to the next step |
| 5 | `sauvc_target_acquisition`, only when `possible()` | drops a ball into the blue drum. It needs a dropper on a payload channel and the downward camera | **skipped.** `DROPPER_1_CHANNEL` is 0 (unassigned), so `possible()` is false, and the step is not run |
| 6 | `to_the_square` | when the Surfacing Square is on the pool's map, taped or only seen from the deck: switches the forward camera to the model that knows it (`SAUVC_SQUARE_MODEL`), rises to **-0.7 m**, and goes with `vision.over('surfacing_square')`, the camera putting its place right from about 20 to 3 m. Then up to **-0.15 m** with its place held over the floor | the model was not started: noted, and it goes by the map alone. `over` failed and it was never seen: one look round (20 s) and once more. Else it turns to the square and swims the measured way. When it is not on the map it does nothing |
| 7 | `surface`, then `disarm` in a `finally` | comes up inside the square where it could, and disarms even if surfacing raises | surfacing raises: the disarm still runs |

**Warning:** every depth above is shallower than the mission's floor guard, `SAUVC_MAX_DEPTH_M` (-1.35 m). The pool's
`shield_max_depth_m` must be at least 1.35 m for the flares, because a dive overshoots by 0.12 m (see the pool-day runbook).
Without it no dive mission starts.

## What the mission writes down

Every step writes a `note` with what happened: `passed`, `never passed by sight`, `gone into, and it was felt`, `gone into, nothing
felt`, or the vision verb's reason (`LOST`, `TIMEOUT`, `ABORTED` and so on). The scoreboard (`log_scoreboard`) prints them. Read it
after the run before changing anything.

## The qualification run

`sauvc_qualification` is its own run. It starts touching the wall, with a 10 s countdown.

1. Arms, sets depth to **-0.5 m**, holds still, and takes its heading as "out".
2. Goes out 12.5 m, then through the qualification gate (`qual_gate`), 2.5 m past it. Passing by sight scores 1. When the gate
   is not seen, it swims 2.5 m on blind and notes it.
3. Turns 180 degrees, clockwise, and goes back through the gate for 2 × 2.5 m. Both passes score 2 in all.
4. Surfaces, and disarms in a `finally`.

Touching any side of the gate fails the run. The gate hangs from the surface and is about 1 m deep. The floor limit for this
lane is **-1.0 m** (`SAUVC_QUAL_MAX_DEPTH_M`). The top 15 teams reach the finals.

## What has been measured, and only in simulation

| what | result | where it is written |
|---|---|---|
| the finals run, nothing given | arenas 108 to 114, each flown once: 91 to 101 points, once 154 with 60 of them by luck. The six arenas before them: 78, 98, 5, 0, 95 and -27, each low one a mistake since mended. Every score before was withdrawn, for the hull swam through the flares | ledger 197, 198 |
| whether the board feels a flare it hits | 1 of 24 when the flare's foot is light, 22 of 24 when it is heavy; the ball fell each time | ledger 197 |
| the drum: a ball over it, from 5 to 14 m away by the forward camera alone | ends over it in 23.5 s, 51 cm off in the median | measured-bars section 173 |
| one touch on a prop, for labelling | a good box for a drum 73 times in 100, a flare 70, a gate 33 | ledger 186 |
| the surfacing square, laid on a taped map by every prop seen | within 70 cm in 86 of 100; by the last prop alone 59 | ledger 184 |
| the same, on a map only seen from the deck | on paper inside it 29 times in 100; flown, once in seven. Seeing the square itself is being taught | ledger 198 |
| the finals' detector, on pictures of pools it never learnt from | AP 0.864 after the exam was cleaned | ledger 185 |

These are simulated, one run per arena, by a detector that learnt partly from this simulator's own pictures. How often a run holds is not known. None of it is in water.

## What it cannot do yet

- **The drop.** No payload channel is assigned (`DROPPER_1_CHANNEL` is 0), so the drum step is skipped. The channel is set in
  `competition_config.py` from the board's own list, once the dropper is wired to a switch channel. Until then no drum is scored.
- **The radio order.** `flare_order` reads the order the shore sends over LoRa. Until that works, the fixed order red, yellow,
  blue is used, and that is the drawn order one time in six.
- **Picking a ball up again.** No mission reloads a dropper or fetches a second ball. Nothing is planned for it.
- **The drum set on the green mat.** Only the blue drum is targeted (`SAUVC_DRUM_CLASS`), by the forward camera, at 7 m ahead of
  the gate. Its place on the day is unsurveyed (`SAUVC_DRUM_RIGHT_M` is 0).

## Before the run

Start the vision with both detectors, or the last leg goes by the map alone:

```bash
ros2 launch arati_manager bringup.launch.py vision:=true \
  fwd_models:=gate_flare_drum_ball_v8s_dec26,gate_flare_drum_ball_square_v8s_dec27 fwd_active:=gate_flare_drum_ball_v8s_dec26
```

**Warning:** that model knows the square from simulated pictures alone, and found a real floating frame, RoboSub's octagon, in 2 of 178 pictures. Put the square on the map with care: in
real water it may be all the hull has.

The square's model has no `.hef` yet, so on Kutum it cannot run beside the other until it is compiled (`tools/bench/hailo_compile.sh`).

Check on the day, in order, and write each result down: the gate's place from the deck (`SAUVC_GATE_SIDE`), the flares' place,
the square on the pool's map, the shield limit, and the board's revision (32 or later for `follow` and `go_to_seen`). The mission
does not check them for you.
