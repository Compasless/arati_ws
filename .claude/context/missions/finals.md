# The finals mission, step by step

**The picture is the plan.** Arati's finals run is `sauvc_full`. The map below is the run in order. It is drawn from the
rulebook's rules and the mission's code. It has no scale, and no score: the simulator's results were withdrawn (see
below).

![The finals run as a plan, in order](../../../docs/assets/diagrams/finals-plan.svg)

**State: BUILT, NEVER FLOWN.** Nothing newer than 2026-12-18 has flown in water.

**Withdrawn, 2026-12-26.** Until 2026-12-26 the simulator let the hull pass through a flare: the pole never tipped, and points
were given for a touch. Every simulated score from it is withdrawn and none is quoted here. The finals run is being flown again.

## What the rulebook pays, and what that means today

Source: the SAUVC 2027 rulebook, section "Points" (sauvc.org/rulebook). Read the whole rulebook before changing a point of the run.

| what | rule | points | reachable today |
|---|---|---|---|
| gate | pass through the navigation gate | 15 | yes |
| flares | bump a flare: the golf ball resting on top of it drops (by contact or proximity) | 20 each | yes |
| all three flares in the order told | the balls drop from all three in the specified order, in addition to the above | 60 | only by chance (see below) |
| surfacing | surface (surfacing ends the attempt) | 5 | yes |
| surfacing square | surface inside the 2 m square without touching any side, after navigation | 20 | yes |
| time | (900 − run time in seconds) × 0.03, when at least two tasks are done | 0.03 a second | yes |
| blue drum | drop the vehicle's own ball into the blue drum | 30 | no: no dropper |
| red drum with the pinger, other red drum | the same, 50 and 10 | 50 and 10 | no: no dropper |
| picking the ball up again | pick up the dropped ball and hold it to the end | 60 | no: no dropper |

The 10-point size bonus and the 10-point weight bonus count only if the team passes the qualifying round.

**The flares need no dropper.** Each flare is an 80 cm pole with a golf ball resting on top of it, put there by the organisers.
Bumping the pole makes the ball fall. The dropper is for the drums only: the ball the vehicle carries itself.

**The order is told only after the gate**, and it may change between attempts. The vehicle has no working underwater radio, so it cannot
be told the order. A bump in a random order hits the specified order one time in six. The mission's own fallback order (red,
yellow, blue) is the only order it can use today.

**Reachable today, in one attempt:** the gate (15), three flares (60), surfacing (5), the square (20), and the time bonus once two
tasks are done. Not reachable: the drum's ball (30, 50 or 10), the pick-up (60), and the ordered 60 except by chance.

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

**Note:** step 4 scores a flare by bumping it (`vision.touch`). That is what the rulebook pays: the golf ball falls. The simulator
paid for the touch and never let the ball fall; that is why the simulated scores are withdrawn, and not a fault in the mission.

**Warning:** every depth above is shallower than `SAUVC_MAX_DEPTH_M` (-1.35 m). The shield limit must be at least 1.35 m for the
flares, because a dive overshoots by 0.12 m.

## What the run cannot do yet

- **The drum.** No dropper is wired to a payload channel (`DROPPER_1_CHANNEL` is 0), so the vehicle cannot drop its ball. The drum's 30,
  50 and 10 points are out of reach until it can.
- **The pick-up.** The 60 for picking the dropped ball up again needs the drum first. Nothing reloads a dropper or fetches a second ball.
- **The order.** Without a working underwater radio, the order cannot be heard; the fallback order is used, and the ordered 60 is by chance.
- **The return through the gate.** `sauvc_full` does not come back through the gate. The rulebook gives no points for it in the final.
- **The surfacing square.** The mission goes to the square only when it is on the map. The whole hull must be inside it and touch no side.

## Before the run

Check on the day, in order, and write each result down: the gate's place from the deck, the flares' places, the square on the
map, the shield limit, and the board's revision (32 or later for `follow`, 30 for `over`). The mission does not check them.
