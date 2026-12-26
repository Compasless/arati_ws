---
front: eyes
state: kept
where: laptop
day: 2026-12-27
says: 'A detector that never saw our simulator is as good on real pools, and in the simulator it loses the flares beyond 6 m'
moved:
- {title: 'Flares found from 6 to 14 m in the simulator, red, yellow and blue together', unit: times in 100, better: higher, points: [['learnt partly from the simulator', 93], ['never saw it', 36]], ref: 204}
- {title: 'Average precision on real pools neither has seen', unit: AP, better: higher, points: [['learnt partly from the simulator', 0.857], ['never saw it', 0.862]], ref: 204}
---
**Asked.** Every simulated final was flown by a detector that had learnt from pictures of that same simulator. How much of the scores is that?

**How.** One training repeated with one thing different: `family__v8s__0` (a quarter of the main pack, 6 passes, seed 0) without its 891 simulator pictures of 17,096. Both judged on the exam's real pools, and on simulated arenas neither has seen, in five waters (`tools/score_detector.py` of arati_sim, seed 92).

| found in the simulator | never saw it | its twin |
|---|---|---|
| gate, 4 to 14 m | 33 of 36 | 34 of 36 |
| drums, 4 to 14 m | 203 of 209 | 208 of 209 |
| red, yellow, blue flare, to 6 m | 32 of 34 | 33 of 34 |
| red, yellow, blue flare, 6 to 14 m | 20 of 55 | 51 of 55 |
| qualification gate, 4 to 14 m | 23 of 54 | 49 of 54 |

**Found.** On real pools they are the same: AP 0.862 (0.839 to 0.890) and 0.857 (0.839 to 0.877). The simulator's gate and drums look enough like real ones to be known at sight. Its thin flares far off and its thin qualification gate do not, or they are truly that hard: on the exam's real pictures, too, both find 22 in 100 of the props that are small in the picture.

**So.** The finals of entry 198 were too kind to flares beyond 6 m. The next ones are flown by this detector too, and the lower score of the two is the one to believe. The simulator's pictures bring nothing for real pools, and are needed only for what no real picture shows: the Surfacing Square.

**Not settled.** One seed. A quarter of the pictures and 6 passes, so both are weaker than the model that ships.
