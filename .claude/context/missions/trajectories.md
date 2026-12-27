# Swimming a line: `arati.follow`

![The line check on the pool's start, to scale: a loop of 9.6 m that must end where it began](../../../docs/assets/diagrams/pool-line-check.webp)

The picture is the line check (`mission line_check`), drawn to scale on the start. Its loop is the mission's own, and it has not been swum in water.

A line is a list of points in the pool. The board draws one smooth curve through them and swims it. This page says what to
write, what the board does with it, what a mission gets back, and what has only been simulated. It is written against
`src/arati_planner/arati_planner/dsl_position.py` (`follow`), `src/arati_control/arati_control/line.py` (the points) and the
firmware's own description in `docs/TRAJECTORY.md`.

**State: BUILT, NEVER FLOWN.** The board side is firmware revision 32 (`SROT_MOVE` type 12); revision 33 on the firmware's main branch adds the gap filter. Nothing on it has run in water.
Every number below is from the simulator or a bench, with its ledger entry.

## The three ways to write it

```python
arati.follow('warmup')                              # a way drawn on the pool map and kept by that name ('drawn' is the last one drawn)
arati.follow([(3, 0), (5, 2), (8, 2)])             # points, in metres from where the hull is when the line starts
arati.follow([(3, 0, -1.5), (5, 2)], speed=0.2)    # with a depth (negative is below the surface), and a slower speed
```

From the command line, the same line as text (`ahead,right`, then `,depth`, `,heading` and `@speed` when wanted):

```bash
arati follow --way "3,0 5,2 8,2,-1.5@0.2"
arati follow --way drawn --bow hold --avoid true
```

A point is `(ahead, right, depth, heading, speed)`. Only the first two are needed.

| part | what it means |
|---|---|
| `ahead` | metres ahead of the hull, on the heading it has when the line starts |
| `right` | metres to the right. Left is negative |
| `depth` | negative below the surface. NaN, or left out, means as deep as the point before. `depth=` on the call sets it for the whole line |
| `heading` | degrees from the heading at the start, plus to the right. Only used with `bow='points'` |
| `speed` | metres a second at most on the way to that point. 0 is the line's own speed |

**Warning:** the points are checked on the host before anything is sent. A line is refused, and the mission is told why, when
it has no point, more than 32 points, a point above the surface, a speed above 10 m/s, a point with no place, two points
less than 5 cm apart, or more than 100 m of line. A wrong point is the mission's mistake, not the board's.

## What the call answers

`arati.follow(...)` returns `True` when the hull swam the line to its end. It returns `False`, and writes a `[LINE ]` warning
to the log, when the board ends the line early or refuses it. The reason is on the board's status text. An abort or a
pre-emption is raised, not returned: a mission must not carry on past those.

| argument | default | what it does |
|---|---|---|
| `speed` | 0.3 | metres a second along the line, as the line's own speed |
| `seconds` | 120 | the time allowed. The board ends the line when it runs out |
| `depth` | none | one depth for the whole line |
| `bow` | `'along'` | `'along'`: the bow follows the line. `'hold'`: the bow keeps the heading it has now. `'points'`: each point's own heading |
| `avoid` | `False` | `True`: go round what must not be touched (see below) |

## How the board draws it

From the firmware's `docs/TRAJECTORY.md`:

- **The curve** is a centripetal Catmull-Rom spline. It goes through every point, with no loops or cusps between them. A
  monotone Hermite spline was tried on 300 random lines and was worse: it left the straight pieces by 19 cm, against 15 cm for
  this one, and bent less evenly.
- **The speed is settled before the line starts**, for the whole line: at most 0.10 m/s² sideways in a bend, 0.5 rad/s of turn
  when the bow follows the line, 0.15 m/s of sink, each braked in time, and gentle over the last 1.5 m.
- **The hull is held on a point that runs along the curve.** The loop that holds it still is fed the point's own speed from
  0.55 s ahead, so thrust and floor speed arrive late, not early. A current does not bend the line. When the hull falls behind,
  the point waits. It is a line, not a timetable.
- **The bow** is held, follows the line, or turns to each point's heading, as `bow` says.
- **It ends** `REACHED`, or `VELOCITY_LOST` with the reason and the way it was left, in a status text.

**What the board needs** (firmware revision 32, `LINE_MIN_BEHAVIOUR_REV` in `srot_protocol.py`): a build with
`SROT_FUSED_DISTANCE`, `FRAME_CLASS` 3 or 4, DEPTH_HOLD or POS_HOLD, and fresh downward flow (the CLI help says so). The host
refuses `follow` before sending anything when the board reports a revision below 32. A line that loses the floor speed is
ended by the board. Revision 33, merged on the firmware's main branch on 2026-12-26 (srot #280), carries a line through a camera gap:
see [firmware-revisions.md](../platform/firmware-revisions.md).

## Keeping clear

`avoid=True` makes the board bow round what the mission has said must not be touched, with `arati.never_touch(names)`. The
board takes the things marked with a `target_num` of 200 or more, keeps 0.8 m from middle to middle, and comes back to the line.
Without `avoid` the line is swum as drawn, whatever stands on it. The SAUVC missions list their keep-clear things in
`SAUVC_KEEP_CLEAR` (`keep_clear.py`).

## Drawing a way on the pool map (Batighor)

![A curve is drawn on the pool map, Swim it is pressed, and the hull swims it, simulated](../../../docs/films/drawn-and-swum.webp)

Tried in a real browser against the simulated pool on 27 December 2026: 9 m, 8 cm off the line in the middle, 10 at the most (ledger 225). The page must stay
open while the hull swims: what a closed or silent page started is cancelled after 3 seconds.

Open the **Map** view of Batighor. Under the map are the tools:

1. **Draw the way** (or press it again to stop drawing). Draw from the start with one stroke. The first point is left out when
   the hull is already there; the rest is thinned to the points that make the shape.
2. **Set its depth**: under the map the way is drawn from the side, and each of its points is a handle. Drag one up or down; the first
   depth you give is the whole way's, and after that each point has its own. Never given, the way is swum as deep as the hull is when it starts.
3. **Clear the way** takes the drawn way off.
4. **Keep it as**: write a name in the box beside it (letters, digits, `-` and `_`, a letter first, not `drawn`), then press it.
   The way is written into the course file under `ways:`, so `follow('name')` finds it. Until it is kept, it is `'drawn'`.
5. **Swim it**: press it once, and again within 4 seconds to confirm. It sends the same `follow` a mission would.

![The way on the pool map and, under it, the same way from the side: six points with their depths, the depth stop in amber, the floor in grey](../../../docs/assets/diagrams/way-from-the-side.webp)

The curve from the side is the one the board swims, so it can go deeper between two points than at either: the page says so when it passes the
depth stop. A handle stops 0.1 m short of the stop or the floor, and the course file refuses a depth above the water or past them. 

![A way drawn on the pool map, three of its points dragged to a depth, Swim it pressed twice, and the hull swims it, simulated](../../../docs/films/drawn-in-depth.webp)

Swum from the page on 28 December 2026 in the simulated pool: 9 m in 35 s, at most 5 cm beside the line. In depth it was up to 42 cm late on the steep climb,
0.63 m up over 1.2 m of way: the line asked for more than the depth loop goes at. The board slows on such a slope since (firmware docs/TRAJECTORY.md): 9 to 15 cm
late there, measured on the firmware alone and not from the page again. The map says what became of a line under **the swim**: being swum, swum to its end, or not swum and why.

A way is placed in the pool's own metres. It is only swum when the hull knows where it is: the board's line starts from where
the hull is held, and the mission refuses a named way when the hull's place is not known yet ("where the hull is now is not
known yet").

## The line check

`mission line_check` swims a loop of about 9.7 m (its points are in the file) that should end where it began, then a way of the map, then surfaces. A tape on the
pool's edge and a weight on the floor under the start say how far off it is, with no camera to be believed.

```bash
mission line_check --dry-run                # the commands it would send
mission line_check --countdown 0            # on the tether, on the day
```

Its bar is 5 cm for every 8 m. Swim it once with the bow along the line and once held. Then swim a straight line along a
taped 5 m, which measures the camera's metre itself. The check is **not yet run in water**.

## What has been measured, and only in simulation

| what | result | source |
|---|---|---|
| off the line, 60 random lines, simple hull, currents to 10 cm/s (unit test of the path) | median 0.9 cm, 95 % 3.0 cm | `test/native/test_path_leg.cpp`, TRAJECTORY.md |
| the whole firmware on the simulated hull, camera's metre right | median 2.0 cm, 95 % 5.9 cm | arati_sim `tools/fly_path.py` |
| the same with the camera's metre 2 % out | median 2.8 cm, 95 % 15.5 cm | TRAJECTORY.md |
| a drawn line, camera's metre right, with the loop of the line check | 5.6 cm | ledger 182 (sim) |
| the end of a line after 5 s with no camera (firmware 32, 24 lines) | median 14.3 cm, 95 % 19.9 cm | ledger 183 |
| the same after 10 s with no camera (firmware 32) | median 31.8 cm, 95 % 46.6 cm | ledger 183 |

**Warning:** the last two rows are on firmware 32. Ledger 183 also has firmware 33, which brings the 10 s figure to 13 cm in 95
of 100 in the simulator. The bar is 10 cm. On firmware 32 a line that loses the camera for 10 s misses the bar. Revision 33 is on the
firmware's main branch; these figures are simulated, not water. Keep the camera on the whole line.

The bar the props set is 5 cm off the line in 95 of 100 runs with the camera. Nothing above has been measured in water.

![Ten seconds without the bottom camera: twelve runs of one way, and where each ends](../../../docs/assets/diagrams/blind-way.webp)

Simulated, not water, firmware revision 33: the same seven-point way twelve times, the bottom camera off from 8 s to 18 s (amber). As swum,
the ends lie 16 cm from the drawn end at the median and 42 cm at worst, and up to 72 cm apart. The simulator draws the camera's metre up to
a few per cent out, as before a pool is taped. With each track's metre taken out, the ends lie 7.3 cm from the drawn end at the median and
19 cm at worst, and 32 cm apart. The ledger's entry 183 gives 6.3 cm (median) and 13.0 cm (95 %) for ten seconds with the metre right, over 96
lines of 3 to 6 points, so these twelve are not the same sample. The 10 cm bar is to scale in the zoom.

## Heading along a line

`bow='along'` turns the hull to follow the curve. `bow='hold'` keeps the heading it has when the line starts, for a line that is
swum sideways. `bow='points'` takes each point's heading, in degrees from the start, as its `heading` field says.

## Depth in the line

A depth on a point is only a target for that point and the next. `depth=` for the whole line is the usual choice. Every depth
must be below the surface and shallower than the pool's limit, `shield_max_depth_m` (see the pool-day runbook).

## What to do when it does not work

| you see | it means | do |
|---|---|---|
| `[LINE ] not swum to its end` with `VELOCITY_LOST` | the board lost floor speed on the way | look at the camera and the flow. Fix the cause before a second line |
| refused before anything moves: "points" or "metres of line" | the line is not one the board takes | shorten it, or split it into two lines |
| refused: "board is below revision 32" | the board's firmware is older | flash the current build (see the pool-day runbook) |
| `follow('name')` says there is no way by that name | the way was never kept under that name | draw it, press **Keep it as**, and check `ways:` in the course file |
| the line passes a thing that must not be touched | `avoid` was not asked for | `arati.never_touch(names)` and `avoid=True` |

## Where this is used

- `missions/line_check.py`: the line check above.
- `go_to` with `way='curve'` (`go_to_thing.py`): it swims a curve through `follow` before the last approach.
- The course file's `ways:` ([course-file.md](course-file.md)).
- The firmware's own page: `docs/TRAJECTORY.md` in the firmware repository.
