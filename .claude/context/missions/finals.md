# The finals mission, step by step

**The picture is the plan.** Arati's finals run is `sauvc_full`. The map below is the run in order. It is drawn from the
rulebook's rules and the mission's code. It has no scale, and no score: the simulator's results were withdrawn (see
below).

![The finals run as a plan, in order](../../../docs/assets/diagrams/finals-plan.svg)

**State: BUILT, NEVER FLOWN.** Nothing newer than 2026-12-18 has flown in water.

**Withdrawn, 2026-12-26.** Until 2026-12-26 the simulator let the hull pass through a flare: the pole never tipped, and points
were given for a touch. Every simulated score from it is withdrawn and none is quoted here. The finals run is being flown again.

## What the rulebook pays, and what that means today

Source: the SAUVC 2027 rulebook (sauvc.org/rulebook). Read the whole rulebook before changing a point of the run.

| what | rule | points |
|---|---|---|
| gate | pass through the navigation gate | 15 |
| flares | the ball drops from a flare, by contact or proximity | 20 each |
| all three in the order told | the ball drops from all three in the specified order (in addition to the above) | 60 |
| blue drum | the ball drops into the blue drum (the first ball only) | 30 |
| surfacing | surface, and the surfacing bonus | 5 |
| surfacing square | surface inside the square without touching any side | 20 |
| time | 0.03 for each second under 900, once two tasks are done | 0.03 a second |

**Warning:** flares pay only when a ball drops. A flare touched by the hull and no ball released scores nothing. Arati has
no dropper wired to a payload channel (`DROPPER_1_CHANNEL` is 0), so **today the flares score 0**. The reachable plan today is the
gate (15), surfacing (5, and 20 more inside the square), and the time bonus once two tasks are done. The ordered 60 is out of
reach until a dropper drops.

**The order is told only after the gate**, and it may change between attempts. The mission's own order (red, yellow, blue) is a
fallback. Between attempts the order, the gate's place, the flares' places and the drums' order and pinger may all change.

## The steps the code takes

The numbers are from `competition_config.py`.

| # | step | what it does | when it fails |
|---|---|---|---|
| 0 | `mission_reset`, `use_budget(900, reserve_s=45)` | zeroes the barometer, clears the map, starts the clock on the first arm | not applicable |
| 1 | `start` | camera and model set, the classes, a 10 s countdown, arm, depth to **-1.0 m** (the gate's pass depth), hold still 3 s, keep-clear list (orange flare, 0.15 m) | arm refused: the run stops; the `finally` surfaces and disarms |
| 2 | `gate` | searches: forward (25 s), look (40 s), forward (10 s); a left or right search runs only when `SAUVC_GATE_SIDE` names a side. Then `vision.through('final_gate', beyond=1.5)` | if never seen, it swims on blind to about 14 m and notes "never passed by sight" |
| 3 | `travel()` | the place the hull is at, for later steps | `None` when no camera publishes travel: later steps still run |
| 4 | `flares`, in a task of **480 s** | depth **-1.23 m**; the three flare classes; searches each flare; takes the order from the radio (`flare_order`, one second) or the fixed order; touches each flare in turn | noted with its reason; the deadline ends the step |
| 5 | `sauvc_target_acquisition`, only when `possible()` | drops a ball into the blue drum; needs a dropper on a payload channel and the downward camera | **skipped**: no dropper channel |
| 6 | `to_the_square` | when the square is on the map and known to under 1 m, `vision.over('surfacing_square')`; otherwise nothing | noted; the mission still surfaces |
| 7 | `surface`, then `disarm` in a `finally` | comes up, and disarms even if surfacing raises | the disarm still runs |

**Warning, code against rulebook:** step 4 scores a flare by *touching* it (`vision.touch`), which the rulebook does not pay. The
`sauvc_full` docstring still lists points per touched flare. Both must change to the ball-drop rule before the run is trusted; that
is a code change, not a documentation one.

**Warning:** every depth above is shallower than `SAUVC_MAX_DEPTH_M` (-1.35 m). The shield limit must be at least 1.35 m for the
flares, because a dive overshoots by 0.12 m.

## What the run cannot do yet

- **The drop.** No payload channel is assigned, so no ball is dropped and no flare or drum pays.
- **The radio order.** The order comes from `flare_order`; without a working underwater radio the fixed fallback order is used.
- **The return through the gate.** `sauvc_full` does not come back through the gate. The rulebook gives the return no points in the
  final, so this is not a loss of points; it is in the owner's plan only for the second pass.
- **Picking a ball up again.** Nothing reloads a dropper or fetches a second ball. The rulebook scores only the first ball.
- **The surfacing square.** The mission goes to the square only when it is on the map; the whole hull must be inside it and touch no
  side for the 20 points.

## Before the run

Check on the day, in order, and write each result down: the gate's place from the deck, the flares' places, the square on the
map, the shield limit, and the board's revision (32 or later for `follow`, 30 for `over`). The mission does not check them.
