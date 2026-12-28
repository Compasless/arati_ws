# Physics and filters: how the vehicle's motion is estimated

![Twelve runs of one way with the bottom camera away for ten seconds, and where each ends](../../../docs/assets/diagrams/blind-way.webp)

Twelve times the same way, simulated. For ten seconds (amber) the bottom camera sees no floor, and the hull goes on by what it feels and by what it has learnt of its own thrust and drag. With the camera's metre
right the ends lie 7 cm off in the median; with a metre up to a few per cent out, as before a pool is taped, 16.

An estimate is **predicted** on every inertial step and **corrected** whenever a measurement arrives: between corrections its doubt grows, and each correction shrinks it by as much as the measurement is worth.

## Which of them speaks, and when

Nothing here is switched on by a mission. On the board the bottom camera leads for as long as it sees; what follows it, and for how long, is this, in the order it happens:

| seconds without a picture of the floor | what carries the hull | good for |
|---|---|---|
| 0 to 0.25 | the leg's own filter (`velocity_estimator.h`): it predicts every control tick from the accelerometer, and each picture corrects it at the instant it was taken | always |
| on, once the camera was there for 15 s in all | the navigator that never stops (`inertial_way.h`): accelerometer, the learnt thrust and drag, and the slow errors of both, each known | a line (`follow`): up to 15 s. A measured leg or a held place: 3 s |
| on, when only the thrust model is trusted | thrust from the motors' speeds against the drag (`velocity_model.h`) | the same |
| on, when nothing is learnt yet | the accelerometer alone | 1 s |
| past that | nothing: the move ends and says so, `PATH lost` or `HOLD lost flow`, and depth and heading go on | |

What becomes of a place while the floor is dark, on the whole firmware, simulated (24 lines each, srot #298, `tools/site/carry.py`): with the floor always in sight a line of 10 m ends 3.6 cm off in the middle and 6.5 at 95 of 100;
with 5 s in the dark 5.0 and 8.7, with 10 s 9.2 and 17.4. The mark is 10. After 15 s the line is given up.

| filter | where | how often | hears | tells |
|---|---|---|---|---|
| attitude | board, ESP32 | 500 a second | gyro and accelerometer (ICM), pulled to the BNO085 | roll, pitch, heading |
| depth | board | 500 a second | Bar30 at 20 a second, ICM | depth and climb (`DEPTH_EST_W`) |
| the hull's physics model | board | 500 a second | motors' speeds, demand, the camera's speed | thrust, drag and current of this hull, learnt afresh on every run |
| the navigator | board | 500 a second | accelerometer, gyro, that model, the camera | speed over the floor, and how sure |
| a move's filter | board | 500 a second | camera, accelerometer, the two above | way swum, and when it is no longer known |
| the places of seen things | board | 500 a second | sightings from the cameras, the way swum | where the gate or a flare is, in the picture or not |
| flow | companion | as fast as the camera, 100 a second and more | bottom camera, the board's rates and depth, the tiles | speed over the floor |
| the path and the map | companion | with each flow sample | flow, heading, every detector's boxes | `arati.travel()`, `arati.where()`, `arati.around()` |
| the invariant filter | companion | with each inertial sample | all of the above | the place in the pool, `arati.pose()` |

**The model is a grey box**: the physics is written down, thrust against drag, and its numbers are not. The board learns them in the first seconds of a run from the camera, believes them only after they
have foretold the camera 32 times running, and forgets them at power-off, because a new trim or a fouled propeller is another hull.

### Seeing it at the pool

```bash
ros2 run arati_planner arati travel --phase read     # the way swum, the camera's speed beside the board's, and for how long it was blind
ros2 topic echo /arati/board_velocity/status         # the board's speed and its doubt, carried or not and by what, the current it feels
```

A line that ends early says why in the log (`PATH lost: camera gap, 210 cm left`). Two filters on two computers work on the same motion:

## The companion: the right-invariant filter

`src/arati_localization/arati_localization/inekf.py` keeps the pose and the world-frame velocity on SE₂(3). Its module says why:
the error of such a filter does not depend on the current estimate, so a bad start still converges. The velocity is kept **in the
world frame**, because a body-frame velocity would lose that property silently.

| measurement | method | what it corrects |
|---|---|---|
| IMU, every step | `predict(gyro, accel, dt)` | attitude, velocity and position, from the body's rates and accelerations |
| downward camera flow | `update_body_velocity_xy` | the body's speed over the floor |
| no motion | `update_zero_velocity` | velocity to exactly zero when the hull is stationary |
| Bar30 depth | `update_depth` | the depth, negative below the surface |
| a landmark's heading | `update_yaw` | the absolute yaw, from a surveyed prop |
| a pool fix from a prop | `update_position` | the world x and y, from props whose places are known |
| the board's own attitude | `update_attitude` | the attitude, when the board's fused estimate is used instead |
| no inertial data | `coast` | constant velocity for the time that has passed |

## The board: a model of the hull's own motion

The board runs a physics model of its own, in `control/velocity_model.h` and `control/dead_reckoning.h`. From the firmware's
revision text (`docs/REVISIONS.txt`, revisions 21 and 31):

- the **thrust** on each body axis comes from each thruster's measured speed (RPM), through the frame and the mixer's demand;
- the **drag** is linear and quadratic, both learnt;
- the model learns from the downward camera alone, and is **trusted only when it predicts the camera before seeing it**;
- a camera gap is carried by the navigator (`control/inertial_way.h`, revision 33), and before it has watched the camera for 15 s by the thrust model alone.

The companion sends the camera's speed to the board on the velocity uplink, so the board's model and the companion's filter
hear the same flow.

## Where it is checked

| claim | how it was checked | state |
|---|---|---|
| the companion's filter converges from a bad start | the module's own argument, against the Potokar et al. result it cites | simulated |
| the camera's speed over the floor | three 30 cm slides, worst error 1.09 cm, height 0.72 / 0.69 / 0.70 m against a 0.72 m tape (README, localization) | measured; the setup is not stated there |
| the board carries a camera gap | 96 lines the settings never saw, the camera gone for 5 and 10 s (ledger 183) | simulated |
| the move's filter is the one in the book | the same filter written again in Octave from the equations, on the same 40 s: 1.4e-7 m/s apart; a picture 60 ms late costs it 1.5 mm/s (arati_sim `octave/`) | checked |
| the hull's speed in water, and all of the model | `mission bottom_track` against a tape | **not yet: nothing of it has been in water** |

**Key point:** the simulator's physics is not the water's. The board's model is learnt on the hull, so a new hull or a new current
changes its numbers; a figure from the simulator is a bound to be checked, not a result.

Related: [the trajectories page](../missions/trajectories.md) (what a line needs from this filter), and the firmware's
[estimates page](https://github.com/Compasless/srot-control-board/blob/main/docs/estimators.md).
