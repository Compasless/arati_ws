# Physics and filters: how the vehicle's motion is estimated

![Twelve runs of one way with the bottom camera away for ten seconds, and where each ends](../../../docs/assets/diagrams/blind-way.webp)

Twelve times the same way, simulated. For ten seconds (amber) the bottom camera sees no floor, and the hull goes on by what it feels and by what it has learnt of its own thrust and drag. With the camera's metre
right the ends lie 7 cm off in the median; with a metre up to a few per cent out, as before a pool is taped, 16.

An estimate is **predicted** on every inertial step and **corrected** whenever a measurement arrives: between corrections its doubt grows, and each correction shrinks it by as much as the measurement is worth.

Two filters work on the same motion, one on the board and one on the companion.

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
- a camera gap is carried by the model: up to 3 s in revision 21, and for much longer by the one filter that never stops
  in revision 33 (merged on the firmware's main branch; its figures are simulated).

The companion sends the camera's speed to the board on the velocity uplink, so the board's model and the companion's filter
hear the same flow.

## Where it is checked

| claim | how it was checked | state |
|---|---|---|
| the companion's filter converges from a bad start | the module's own argument, against the Potokar et al. result it cites | simulated |
| the camera's speed over the floor | three 30 cm slides, worst error 1.09 cm, height 0.72 / 0.69 / 0.70 m against a 0.72 m tape (README, localization) | measured; the setup is not stated there |
| the board carries a camera gap | the simulator, with the camera's metre right and taken away after a few seconds | simulated |
| the hull's speed in water | the bottom-tracking run on the pool | not yet measured in water |

**Key point:** the simulator's physics is not the water's. The board's model is learnt on the hull, so a new hull or a new current
changes its numbers; a figure from the simulator is a bound to be checked, not a result.

Related: [the trajectories page](../missions/trajectories.md) (what a line needs from this filter), and the firmware's
[estimates page](https://github.com/Compasless/srot-control-board/blob/main/docs/estimators.md).
