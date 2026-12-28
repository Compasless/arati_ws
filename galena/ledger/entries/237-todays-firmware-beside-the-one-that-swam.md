---
front: board
state: kept
where: sim
day: 2026-12-28
says: "In water fitted to the real pool, today's firmware swims the video's route better than the one that swam it"
moved:
- {title: 'Heading after the last turn, off, 95 of 100', unit: deg, better: lower, points: [['18 December', 4.13], ['today', 0.97]]}
- {title: 'Aside at the end of a leg by seconds, 95 of 100', unit: cm, better: lower, points: [['18 December', 36], ['today', 6]]}
- {title: 'Roll while it holds, 1 sigma', unit: deg, better: lower, points: [['18 December', 2.03], ['today', 0.45]]}
- {title: 'Off its line after ten seconds in the dark, 95 of 100', unit: cm, better: lower, points: [['this morning', 17.2], ['tonight', 12.7]]}
---
**Asked** by the owner: will it work in the water as it did on the 18th, and better?

**How.** `tools/as_it_swam.py` in arati_sim swims the route of the SAUVC video, 24 times with the bottom camera off as it was that day and 24 times with it on, then the first dive with one picture in four missing, then a line with ten seconds of no floor to see. The hull is the one of ledger 236. Once with the firmware of 18 December (f05edaf), once with today's (f5a46a8, revision 33).

**Found.** With the camera on, middle and 95 of 100: a turn ends 0.39 and 1.16 degrees off (1.22 and 3.86 with the old one), a leg's end is 1 and 6 cm aside (12 and 36), back at the start 0.31 and 0.47 m (0.73 and 2.05). The held point slides 6 and 26 cm in the first dive (43 and 68). Ten seconds in the dark: 4.7 and 12.7 cm; the old one does not have that. Depth is the same, a centimetre at most.

**Not better:** the heading's largest swing on a leg is 1.31 and 2.75 degrees with the camera on (2.26 and 4.61) and 1.41 and 2.60 with it off (1.98 and 3.51): better, and still more than a hull on a rail.

**So** no firmware is merged unless this check passes. It is a simulator: the water has the last word, at steps 1 and 2 of the pool day.
