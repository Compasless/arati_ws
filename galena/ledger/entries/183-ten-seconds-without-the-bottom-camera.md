---
front: speed
state: open
where: sim
day: 2026-12-26
says: 'After ten seconds without the bottom camera a drawn line ends within 13 cm, 95 times in 100. The mark is 10'
moved: 
- {title: Where a drawn line ends after ten seconds without the camera, unit: 'cm off, 95 of 100 runs', better: lower, bar: 10, points: [[firmware 32, 46.6], [firmware 33, 13.0]]}
- {title: The same after five seconds, unit: 'cm off, 95 of 100 runs', better: lower, bar: 10, points: [[firmware 32, 19.9], [firmware 33, 7.3]]}
---
Asked for by the owner, from the size of the props: 10 cm at the most, in 95 of 100. Lines of 3 to 6 points on the whole firmware, the camera gone 8 s after the start, its metre right, a current of 3 cm/s (arati_sim `tools/fly_path.py --blind-at 8`).

| the end of the line is off | 5 s without: median, 95 % | 10 s without |
|---|---|---|
| firmware 32 (24 lines) | 14.3, 19.9 cm | 31.8, 46.6 cm |
| firmware 33, first settings (96 lines) | 4.1, 8.1 | 8.9, 18.2 |
| **firmware 33 as it is (the same 96 lines, none of them used for tuning)** | **3.7, 7.3** | **6.3, 13.0** |

**5 s are inside the bar, 10 s are not yet.** On the 32 lines it was tuned on, 10 s read 5.5 and 9.3, which would have passed: only lines the tuning never saw can say.

**What it was.** The accelerometer feels the eddies that no thrust model can, and its own error is a wrong idea of level. The ICM's attitude is pulled to the BNO's with a time constant of 2 s, and its gyro bias with 60 s; the BNO's level wanders by 0.3 degrees,
which is 0.03 m/s2 of acceleration that is not there, another one every ten seconds. Navigation now takes both back out. More of the hull's physics did not help: the propellers' loss in moving water, cross-flow and the turning terms left the blind seconds as they were.

**The filter** (firmware `control/inertial_way.h`): speed, level error, accelerometer bias and gyro drift (both fixed to the hull), the eddy of the moment; driven by the accelerometer, corrected by each camera sample at the instant it was taken and by what the thrust
model says the hull should be gaining. Settings by a rule set beforehand, on seeds 100 to 131: thrust model 0.015 m/s2, eddies 0.06, level walk 3.5e-4. Differences of 2 to 3 cm at the 95th percentile between runs of 32 are chance.
Sampling the accelerometer 100 times a second for the study folded vibration into it and read three times too noisy; the board sums at 500.
