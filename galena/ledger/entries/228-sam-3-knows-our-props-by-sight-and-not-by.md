---
front: eyes
state: tried
where: footage
day: 2026-12-27
says: "SAM 3 told only words finds 37 % of our gates where our detector finds 97; shown one box it follows a thin flare without a miss, and so does the small SAM 2.1"
moved:
- {title: 'Gates found on 410 real pictures', unit: '%', better: higher, points: [['SAM 3, by words', 37], ['our detector', 97]]}
- {title: 'A flare followed from one box, two unseen clips, 259 pictures', unit: '%', better: higher, points: [['our detector, each picture alone', 83], ['SAM 2.1 small', 100], ['SAM 3', 100]]}
---
**Asked** by the owner, once Meta let us have SAM 3: is it what our labelling lacked?

**By words.** Three wordings a prop were tried on 75 training pictures, the best taken to the exam's real pools once: "goal frame standing on the pool floor", "vertical pipe standing on the pool floor", "round tub on the pool floor". At 0.4, share found and made up in 100 pictures:

| | SAM 3 | our detector (entry 223) |
|---|---|---|
| gate | 37 %, 4 | 97 %, 2 |
| flare | 74 %, 127 | 89 %, 6 |
| drum | 5 %, 0 | 25 %, 6 |

"Gate" and "drum" alone find nothing at all. 1.2 s a picture and 2.4 GB on the laptop's card.

**By one box.** Two clips of a pool film no model of ours learnt from, eight pictures a second: one flare swum at from afar, one seen through a gate. One box on the first picture, then followed. Of the 259 pictures our detector has the flare once in 215, twice in 4 and misses it in 40. SAM 3, SAM 2.1 large and SAM 2.1 small have it in all the 215 and in the 40 as well; every one of those 40 and the 4 was looked at, for the small one: the box is on the flare, 259 of 259.

| | s a picture | memory |
|---|---|---|
| SAM 3 | 0.5 to 0.7 | 2.0 GB |
| SAM 2.1 large | 0.3 to 1.2 | 1.9 GB |
| **SAM 2.1 small** | **0.14 to 0.20** | 1.5 GB |

**What it corrects.** Entry 216 found 1 of 8 thin flares and Galena left flares to be drawn by hand. That film's header said 1000 pictures a second (entry 223).

**So** SAM 3 is left out: nothing it does here is better than the small SAM 2.1, which Galena has. Flares are followed from one click like everything else, in pictures of 960 for 640. Not tried: SAM 3 shown one example and asked for all like it in other films.
