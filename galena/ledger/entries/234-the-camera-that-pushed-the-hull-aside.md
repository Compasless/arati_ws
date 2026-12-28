---
front: speed
state: kept
where: sim
day: 2026-12-28
says: "The firmware is at least as good as the one that swam on 18 December: two of our own changes had made it worse with the bottom camera on"
moved:
- {title: 'Aside at the end of a 7 s leg, 95 of 100, metres', unit: m, better: lower, points: [['the day before, camera on', 0.78], ['mended', 0.23], ['mended, 40 other routes', 0.29]]}
- {title: 'End of a line after 10 s without the floor, cm', unit: cm, better: lower, points: [['the day before', 13.2], ['mended', 7.2]]}
- {title: 'Off its heading after the last of four turns, 95 of 100, degrees', unit: deg, better: lower, points: [['firmware of 18 December', 4.3], ['today, camera off', 2.1], ['today, camera on', 1.6]]}
---
**Asked** by the owner: will it swim as it did on 18 December? The firmware of that day (srot f05edaf, with the hull's stored settings) and that of today flew the same route, that of the qualification video, in the same simulated water: 24 runs, the bottom camera off as it was then, and on as it will be.

**Found, two faults of our own.** Timed legs leaned on the push the last hold had (srot #256). After a hold of a second or two that is the brake's push and not a current's, and it went on for the whole leg: 0.78 m aside in 7 s at 95 of 100, for 0.35 with no camera at all. In a real current of 5 cm/s it bought nothing after a short hold and 5 cm after a long one, so it is gone (#298). And #289, which stopped a held point from jumping, also stopped the returning pictures from taking the drift back; the two errors are now linked by what they share (#297).

**A false alarm on the way.** Turns looked worse with the camera on, 81 to 94 degrees for 88 to 92. They were measured by how far the hull turned. Since #265 a turn begun 4 degrees off its heading turns 94 and ends right. Judged by where the bow should point, today's is about twice as good as that of 18 December.

**So it stays found:** `tools/as_it_swam.py` in arati_sim flies all of it in one command before a firmware change is merged. It passes srot #298 and fails the day before on these two faults. Nothing of this has been in water.
