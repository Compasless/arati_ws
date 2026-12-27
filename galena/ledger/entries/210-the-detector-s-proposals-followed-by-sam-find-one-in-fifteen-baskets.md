---
front: eyes
state: tried
where: laptop
day: 2026-12-27
says: 'The detector proposals, followed through each scene by SAM 2.1 from one reviewed picture, find 1 of 15 orange baskets on the octagon film, with 19 false tracks'
moved:
- {title: "Orange baskets found, octagon clip (RoboSub 2025, 183 s), 36 usable pictures of 40 (15 with a basket), proposals at score 0.05 followed by SAM 2.1 small", unit: share of baskets, better: higher, bar: 0.9, points: [["proposals followed", 0.067], ["mark", 0.9]], ref: 209}
- {title: "False tracks a picture on the 36 pictures, same run", unit: boxes a picture, better: lower, points: [["proposals followed", 0.528]], ref: 209}
---
**Asked.** Can the detector's low-score proposals, followed by SAM 2.1 video within each scene from one reviewed picture, label a prop the detector was not trained on (an orange basket)?

**Mark.** Written after this run, not before: the mark used is the same 0.9 recall as ledger 208, which was not set for baskets. The run is kept as a baseline, not as a pass or fail.

**How.** The octagon clip from RoboSub 2025 (640 by 480, 30 frames a second, 183 s), sampled at 8 pictures a second. Proposals from the shipped detector (`v8s_v4_long`) at score 0.05 and above. Scenes start where the change between pictures is in the top 1 % of the film's own changes (cut at 40.1 grey levels, 16 scenes). Each scene is run in chunks of 120 pictures; the middle picture's proposals (de-duplicated) prompt SAM 2.1 small forward and backward. A track of fewer than 8 pictures is dropped. The truth is 40 pictures spread over the film, read by eye on grid sheets and refined with SAM 2.1 from the eye boxes, checked on overlays: 15 with an orange basket, 21 with none, 4 skipped as close-ups where the basket fills the picture. Scored on the 36 usable pictures with the exam's overlap (IoU 0.5).

**Found.** 1 of 15 baskets found (0.067). 19 kept tracks match no basket on the usable pictures (0.53 a picture). Clicks needed by a person, one per missed prop per scene: 6. Person time at 1 s a scene, 2 s a click or delete: 21.7 s a minute of film. The detector has no basket class, so its proposals cannot find baskets; the run is the baseline the one-click variant is compared with (ledger 211). The same run on the Homie card gave the same numbers.

**So.** For a prop the detector does not know, proposals are not the way to start. Ledger 211 is the one-click test on the same film.
