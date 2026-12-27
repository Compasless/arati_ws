---
front: speed
state: kept
where: sim
day: 2026-12-27
says: "Over a floor that slopes a measured leg is 0.20 m off instead of 0.36: the surveyed floor is laid in pieces, not as one plane"
moved:
- {title: 'A 4 m leg over the shallow end, off by', unit: m, better: lower, bar: 0.1, points: [['one plane', 1.37], ['in pieces', 0.42]]}
- {title: 'All five legs, the mean', unit: m, better: lower, bar: 0.1, points: [['one plane', 0.36], ['in pieces', 0.20]]}
---
**Asked.** The bottom camera turns pixels into metres by its height over the floor. SAUVC's pool falls from 1.2 to 1.6 m and more; a floor laid as one plane between the surveyed depths is wrong where the slope bends. The mark, set before: 0.10 m on each 4 m leg.

**How.** The surveyed depths span triangles, each with its own slope (`flow_math.floor_depth_at`); the hull's place on it comes from the manager's map, and tiles read last carry over by the survey. Ten simulated flights from a clean start (entry 207), five arenas with it and the same five without: five legs of 4 m along the pool into the shallow end, at flare depth.

**Found,** the true metres of each leg, the mean of how far off:

| leg | 1 | 2 | 3 | 4 | 5, 0.35 to 0.5 m over the floor |
|---|---|---|---|---|---|
| in pieces | 0.03 | 0.10 | 0.04 | 0.38 | 0.42 (worst 0.75) |
| one plane | 0.09 | 0.12 | 0.05 | 0.16 | 1.37 (worst 1.86) |

**So** it is kept, and the mark is not met: legs 4 and 5 stay open. There the hull is so near the floor that the camera refuses 67 to 77 of 100 pictures, with too few points that both pictures share. Swimming higher over the shallow end costs nothing; `course-file.md` says so.

`arati_vision/flow/flow_floor.py`, `flow_math.py`; `test_floor_depth_follows_the_slope.py`.
