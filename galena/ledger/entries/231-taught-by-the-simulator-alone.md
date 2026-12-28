---
front: eyes
state: tried
where: footage
day: 2026-12-28
says: "A detector that saw only the simulator finds a real gate about as often as not, and thin flares hardly at all; as many real pictures teach far more"
moved:
- {title: "Gates in another team's pool", unit: AP, better: higher, points: [['the old simulator', 0.380], ['the new one', 0.423], ['real pictures', 0.930]]}
- {title: "Flares in another team's pool", unit: AP, better: higher, points: [['the old simulator', 0.222], ['the new one', 0.173], ['real pictures', 0.781]]}
---
**Asked** by the owner: train in the simulator, test on real pictures. And was the work on its realism worth it? The mark, set before: the new pictures teach more than the old by 0.03 on real gates or flares.

**How.** Three trainings alike in all but the pictures: YOLOv8s from COCO, 3 300 pictures, 15 passes, one seed. Only the simulator before its realism work, only the one after, only real pools. Then the exam's real pools.

| real pool | prop | old | new | real |
|---|---|---|---|---|
| another team | gate | 0.380 | 0.423 | 0.930 |
| | flare | 0.222 | 0.173 | 0.781 |
| | drum | 0.144 | 0.105 | 0.307 |
| NHQ | gate | 0.833 | 0.957 | 0.999 |
| | flare | 0.620 | **0.030** | 0.733 |

**Found, with one seed.** Gates pass the mark, flares go the other way. The new set holds 800 flares and the old 1 388, 2 058 drums for 4 128, so whether it is the look or the number nobody can tell from this; and it is one seed.

**Again with as many flares in both sets** (28 December, two seeds: 1 900 pictures and 700 flares each, gates 799 and 718, drums 1 700 and 1 185; 25 passes). AP of the thin
flares and the gates on real pools, seed 0 and seed 1. The mark, set before: worse or better by 0.05 in both seeds.

| real pool | prop | old | new |
|---|---|---|---|
| another team | flare | 0.253, 0.249 | **0.404, 0.316** |
| | gate | 0.577, 0.374 | 0.384, 0.529 |
| NHQ, 14 flares in all | flare | **0.365, 0.633** | 0.163, 0.178 |
| | gate | 0.958, 0.915 | 0.875, 0.716 |

One pool says the new look teaches flares better and the other says worse, each in both seeds, so which look is better nobody can tell from two pools; and a seed alone moves a gate
by 0.2. What the first part said of the flares, that the realism work went the other way, does not stand as a general thing. What does stand, in every one of the six trainings on the simulator: far below as many real pictures.

**So** the simulator is for flying, and for a prop nobody has filmed. A detector for real water is taught by real pictures. What this says of the surfacing square, known from drawn pictures only: count on it less than its simulated score, until a real 2 x 2 m frame has been filmed.
