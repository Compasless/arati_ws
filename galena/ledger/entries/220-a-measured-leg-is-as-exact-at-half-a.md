---
front: speed
state: kept
where: sim
day: 2026-12-27
says: "A measured leg is as exact at half a metre a second as at 0.3, in all four directions: 3 cm on 4 m, and 3 to 5 s sooner"
moved:
- {title: 'A 4 m leg, its end off along the way, the worst of 16', unit: cm, better: lower, bar: 10, points: [['0.3 m/s', 6.6], ['0.5 m/s', 5.9]]}
- {title: 'Time for it', unit: s, better: lower, points: [['0.3 m/s', 16.5], ['0.5 m/s', 11.4]]}
---
**Asked, since 18 December:** may the measured legs go faster, and what does it cost?

**How.** Hengla itself in the simulated pool (arati_sim `tools/fly_fast.py leg`), its bottom camera late, noisy and with a scale error as measured of Arati's own; current and swell drawn anew each run; 16 legs of 4 m each. The board refuses a measured leg above 0.5 m/s.

| off after 4 m, cm: middle (worst) | 0.3 m/s | 0.4 | 0.5 | seconds, 0.3 to 0.5 |
|---|---|---|---|---|
| ahead, along the way | 3.5 (6.1) | 2.5 (5.8) | 3.2 (5.9) | 16.5 to 13.2 |
| ahead, aside of it | 3.6 (6.6) | 3.8 (7.5) | 4.3 (7.6) | |
| astern, along | 2.8 (6.6) | | 2.8 (5.3) | 16.5 to 12.9 |
| astern, aside | 3.5 (6.4) | | 3.5 (6.2) | |
| to the right, along | 1.5 (3.4) | | 2.8 (5.2) | 16.3 to 11.3 |
| to the right, aside | 4.0 (7.5) | | 3.4 (8.4) | |
| to the left, along | 1.3 (3.4) | | 2.5 (3.6) | 16.3 to 11.4 |
| to the left, aside | 2.7 (5.7) | | 3.0 (6.3) | |

**So** half a metre a second is as safe as the slower speeds. Our missions stay at 0.4: ahead, 0.5 saves 0.7 s on a leg of 4 m, for most of the time goes into starting and stopping; sideways it saves more. **Not in it:** a floor that is hard to read (entry 219), and water.
