---
front: hull
state: kept
where: sim
day: 2026-12-28
says: "The simulated hull holds its legs as the real one did, once it was fitted to the motors' record of 13 real legs"
moved:
- {title: 'Heading on a leg, degrees, 1 sigma (pool 0.162)', unit: deg, better: lower, points: [['before', 0.67], ['now', 0.194]]}
- {title: 'Restlessness of the sideways motors (pool 0.010)', unit: '', better: lower, points: [['before', 0.034], ['now', 0.012]]}
- {title: 'Nose up on a leg, degrees (pool 2.2)', unit: deg, better: higher, points: [['before', 1.0], ['now', 1.8]]}
---
**Asked** by the owner: water that acts on the hull like water, not only looks like it.

**How.** The board traced every motor on 18 December 2026. 13 straight legs of it were set beside 40 simulated ones, flown with that day's firmware: what each motor held, how far the heading and the nose moved. `tools/fit_legs.py` in arati_sim does it from any log. The holds between the legs were not used, so they could say whether it helped.

**Found.** The real pusher pulls the bow aside for as long as it runs, and the sideways pair holds 0.078 of its push against it; here it held 0.010. The hull wandered four times too far and kept its nose too low. Three terms put it right: the push acts 0.15 m aside of the middle, going ahead steadies the yaw, and the long waves the hull feels are 0.4 of what the camera sees. The pull is now -0.072. The holds came nearer too: roll 2.15 to 1.54 degrees (0.9 in the pool), pitch 1.44 to 1.28 (0.7).

**Tried and left out.** The bent jet of a tunnel in a stream and the lift of a hull that goes a little aside, both from papers: at 0.3 m/s neither shows beside the pool's numbers.

**So** the firmware got a term for that pull (`XC_FWD2YAW`, -0.14, rev 33, srot-control-board #300), judged in this water. One evening, one hull, one speed: legs at 40 % were not in the log, and the hull's weight is still a guess.
