---
front: method
state: kept
where: sim
day: 2026-12-27
says: "Every simulated flight began with a wrong level: the hull was set level at once when lifted out, and its gyro never felt it"
moved:
- {title: "The board's own speed, off by, before arming", unit: m/s, better: lower, points: [['as every flight began', 0.77], ['the gyro feels the lift', 0.04]]}
- {title: 'Off the middle of the gate, the worst', unit: cm, better: lower, bar: 15, points: [['27 flights before', 43], ['8 flights after', 5]]}
---
**Asked.** One gate in five was passed 23 to 43 cm off its middle, and once the hull swerved a metre into the post. The owner: 43 cm is large, we win by tight margins. Why these and not the others?

**The board had the gate in the wrong place.** While the camera saw it, its place was right to 0 to 20 cm. From 1.8 m on a gate no longer fits in the picture; the board carries its place on by its own speed, and the place slid 0.5 to 0.9 m aside in the bad passes, 0.2 to 0.3 in the good ones. Arati's own map, fed by the same bottom camera, stayed right.

**The board's speed was wrong, and sure of it.** From the recorded wire: the camera sent it the right speed (off by 0.009 m/s, no bias, 1029 samples in 14 flights); the board used one that was 0.03 to 0.18 m/s off while it swam and 0.3 to 0.9 before it was armed, and said it knew it to 0.005.

**What it was not,** each by its own trial: the camera's noise; a hull turned by hand; one that waits in the hands; a board switched on while handled, or facing another way; the thrust model; the waves; the messages of a bad flight, played into a good board; steps of 2 ms; the pool's walls and props. The same firmware in the fast bench missed the middle by 1.8 cm.

**What it was.** Before every mission the hull is lifted out, carried to its start, stood still and lowered in. The simulator set it level at once. A hull that rocks in the hands was suddenly level, and its gyro had felt nothing; the board carries its level by the gyro, so from then on it was wrong by as much as the hull had leaned:

| lean when lifted | speed off after 10 to 20 s | after 45 to 60 s | with the gyro feeling it |
|---|---|---|---|
| 1.0 degree | 0.085 m/s | 0.032 | 0.006 |
| 1.4 | 0.134 | 0.043 | 0.007 |
| 1.7 | 0.134 | 0.063 | 0.006 |
| 2.6 | 0.194 | 0.088 | 0.007 |

**After it** (arati_sim #26), eight arenas, nothing given: 3, 4, 1, 1, 5, 2, 4 and 0 cm off the middle.

**So.** The firmware was right and nothing in it was tuned. Every number from a simulated flight that began with a lift, entries 184 to 206, was earned with this handicap: gates, first dives, legs and finals are flown again. And a bench that begins clean cannot show what a beginning does: when the bench and a flight disagree, compare first how each one starts.

**What it does not say:** anything about water. Real hands turn the hull and its gyro feels it. A real jump of the level, after a gyro that fell silent, would cost the same minute: the board took that long to unlearn it.

`arati_sim: board/hull.cpp, tests/test_on_the_side.py`; the tools and the recordings: `gate-slide-2026-12-27` in the data library.
