---
front: hold
state: kept
where: sim
day: 2026-12-28
says: "A way drawn on the map with a depth at each point is swum from the page: 9 cm beside it at the most, and 21 cm late in depth on a steep climb where it was 42"
moved:
- {title: 'Depth, at its worst on a climb of 0.63 m over 1.2 m of way, whole stack', unit: cm, better: lower, bar: 5, points: [['the line asks for 0.15 m/s', 42], ['for what the hull goes at', 21]]}
- {title: 'The same line, the firmware alone, worst of four waters', unit: cm, better: lower, bar: 5, points: [['before', 40], ['after', 15]]}
---
**Asked** by the owner: a trajectory in the plane and in depth, drawn on Batighor's map, swum from its button and watched.

**How.** In a real browser against the simulated pool: one stroke, three of its points dragged to a depth (0.59, 1.22 and 0.74 m), Swim it pressed twice. Three tries. The hull's true track against the curve the board swims, after the first metre.

**Found.**

| try | beside the line, worst | depth, worst | |
|---|---|---|---|
| 1 | | | not swum: at that moment no fresh speed or heading, and the page said only "sent" |
| 2 | 5 cm | 42 cm | the line asked for 0.15 m/s, the depth target goes at 0.10 |
| 3 | 9 cm | 21 cm | the line slowed to 0.08 on a slope, its depth fed forward |

**So** three things were mended: `follow` asks again for 3 s, the map says what became of a swim (arati_ws #980), and a line climbs no faster than the hull (srot #295). The mark of 5 cm in depth is not met on so steep a climb; draw a gentler one where it counts. One line and one swim each: not a spread.

`arc/climb1.py` of the session made the firmware's numbers; no test in the repository holds them yet.
