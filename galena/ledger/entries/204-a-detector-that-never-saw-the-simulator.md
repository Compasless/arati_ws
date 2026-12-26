---
front: eyes
state: kept
where: laptop
day: 2026-12-27
says: 'A detector that never saw our simulator knows its gate and drums at sight, and loses half of the flares beyond 6 m'
moved:
- {title: 'Flares found from 6 to 14 m in the simulator, two seeds together', unit: times in 100, better: higher, points: [['learnt partly from the simulator', 89], ['never saw it', 46]], ref: 204}
- {title: 'Average precision on real pools neither has seen, seed 0 and seed 1', unit: AP, better: higher, points: [['with its pictures, seed 0', 0.857], ['seed 1', 0.879], ['without, seed 0', 0.862], ['seed 1', 0.863]], ref: 204}
---
**Asked.** Every simulated final was flown by a detector that had learnt from pictures of that same simulator. How much of the scores is that?

**How.** Two trainings repeated with one thing different: `family__v8s`, seeds 0 and 1 (a quarter of the main pack, 6 passes), without its 891 simulator pictures of 17,096. All judged on the exam's real pools, and on simulated arenas none has seen, in five waters (`tools/score_detector.py` of arati_sim, seed 92).

| found in the simulator, both seeds | never saw it | the twins |
|---|---|---|
| gate, 4 to 14 m | 66 of 72 | 68 of 72 |
| drums, 4 to 14 m | 392 of 418 | 416 of 418 |
| red, yellow, blue flare, to 6 m | 64 of 68 | 66 of 68 |
| red, yellow, blue flare, 6 to 14 m | 51 of 110 | 98 of 110 |
| qualification gate, 4 to 14 m | 34 of 108 | 100 of 108 |

**Found.** The simulator's gate and drums look enough like real ones to be known at sight. Its thin flares far off and its thin qualification gate do not, or they are truly that hard: on the exam's real pictures all four find 22 to 26 in 100 of the props that are small in the picture.

**On real pools nobody can tell.** AP 0.862 and 0.863 without the simulator's pictures, 0.857 and 0.879 with them; the ranges lie over one another. After the first seed alone this entry said they bring nothing. The second does not bear that out: at the same rate of made-up boxes the twins found more flares there, 65 and 82 in 100 against 73 and 60. So they stay in the pack.

**So.** The finals of entry 198 were too kind to flares beyond 6 m. The next ones are flown by this detector too, and the lower score of the two is the one to believe.

**Not settled.** A quarter of the pictures and 6 passes, so all four are weaker than the model that ships. The reader that names a flare's colour was not trained anew.
