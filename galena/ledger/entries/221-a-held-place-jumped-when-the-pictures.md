---
front: place
state: kept
where: sim
day: 2026-12-27
says: "A held place jumped by up to a metre when the bottom camera's pictures came back; one link cut in the estimator halves a first dive's slide"
moved:
- {title: 'A first dive with 1 picture in 10 missing slides, the middle of 30', unit: m, better: lower, points: [['before', 0.11], ['after', 0.05]]}
- {title: 'The same, the worst of 30', unit: m, better: lower, points: [['before', 0.60], ['after', 0.27]]}
---
**Asked.** From a clean start (entry 207) one first dive in eight still slid 0.58 m aside, with the bottom camera right all the way. Why does a hull that holds its point drift?

**It did not drift, it swam.** The board knew its speed to a centimetre a second, said its place was known to 0.000 m, and pushed the hull aside at exactly 0.2 m/s: the speed at which a hold may go back to its point. Its own idea of where that point was had jumped.

**Why.** Near the surface pictures are refused, for a third of a second at a time. Meanwhile the leg's estimator takes the speed of the board's inertial filter, with that filter's small doubt. The link it keeps between the speed's error and the place's was left as it was, a thousand times too strong beside the new doubt, so the first pictures after the gap moved the place.

**Thirty first dives each,** the board's own code in the simulated pool:

| pictures skipped | middle | 90 of 100 | worst |
|---|---|---|---|
| none | 0.05 m, as before | 0.20 | 0.32 |
| 1 in 10 | 0.11 to 0.05 | 0.27 to 0.17 | 0.60 to 0.27 |
| 1 in 4 | 0.13 to 0.07 | 0.35 to 0.23 | 1.19 to 0.45 |

**Tried, and no difference:** not carrying the accelerometer's bias over from a leg that ended in doubt; keeping the old point when unsure of it, instead of taking one where the hull is; cutting the link to the bias too.

**So** Hengla #289. Still open: with every picture there, 1 dive in 10 slides 0.20 m.
