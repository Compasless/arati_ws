---
front: place
state: kept
where: sim
day: 2026-12-27
says: "One qualification in five hit the gate on the way back: the simulated accelerometer never felt the wall the hull was pressed to; ten of ten since"
moved:
- {title: 'Off the middle of the gate on the way back, the worst of the runs', unit: cm, better: lower, points: [['before', 55], ['after', 11]]}
- {title: 'Qualifications passed, of a hundred', unit: '%', better: higher, points: [['before', 80], ['after', 100]]}
---
**Asked.** The qualification, on today's Arati and Hengla: five runs, four passed, and one touched the gate on its way back. Out, all five were within 8 cm of the middle; back, 34, 8, 17, 9 and 55 cm.

**Seen.** In the turn behind the gate the bottom camera had the speed right to 2 cm/s all the way. The board had it wrong by 0.7 m/s, was sure of it to 0.007, and its map moved by almost a metre. In eleven flights of the final's arena the same turns were right to 0.03 m/s. So the qualification begins in some other way: pressed to the wall by hand.

**Why.** The simulator stopped a hull at a wall by setting its place and speed, and read the accelerometer before that. Pressed to the wall and lying still it felt the hand and no wall: 4.9 m/s2, half of gravity. The board took that for a movement and learnt a level that was wrong for the rest of the run. Real walls push back; this one does now (arati_sim #28): 0.001 m/s2 off over six seconds of swell, as in open water.

**After.** Ten runs, the five and five new ones: **ten passed**, in 80 to 94 s. Twenty passes of the gate: nineteen within 6 cm of the middle, the worst 11.

**Not the firmware's fault, and not changed there.** My first explanation, that the accelerometer's bias is booked as an error of level until the first turn, was tested natively and was wrong: 0.02 m/s in the first turn as in the fourth.
