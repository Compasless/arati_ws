---
front: eyes
state: tried
where: laptop
day: 2026-12-27
says: 'One box per prop, followed by SAM 2.1 through the arena pictures, finds 18 % of boxes; they are not one film, so this measures cuts'
moved:
- {title: "True boxes found at IoU 0.5 on the arena film, 690 pictures, drawn on picture 1 only, SAM 2.1 small followed forward", unit: share of boxes, better: higher, bar: 0.9, points: [["drawn on picture 1 only", 0.18], ["mark", 0.9]], ref: 207}
- {title: "Far boxes (under a tenth of the picture high) found in the same run", unit: share of boxes, better: higher, bar: 0.8, points: [["drawn on picture 1 only", 0.0]], ref: 207}
---
**Asked, and the mark set before the run (galena/day-propagation.md):** does one box per prop on the first picture, followed through the film by SAM 2.1 video propagation, find at least 90 % of the true boxes, and at least 80 % of the far ones?

**How.** The arena set, `finetune1_raw`, 690 pictures named img_0001 to img_0690 (no numbers missing). Its own boxes are the judge; arena is an exam pool, so nothing is trained on it. Two props on the first picture were drawn from the true boxes, and `sam2.1_s.pt` followed them through all 690 pictures on the card of Homie, 114 seconds. Recall is a true box found by a propagated mask's box at IoU 0.5.

**What the arena set really is.** Not a film. Neighbouring pictures differ by 6.9 grey levels at the median, but the runs between large jumps are short: at a jump of 15 there are 40 runs (median 2 pictures, longest 388), at 20 there are 20 runs (median 8), at 25 there are 5 runs (median 52). Pictures of several clips and sets are mixed. So the tracker was asked to follow props across cuts, and the recall measures the cuts.

**Found.** The mark fails. Of 1,639 true boxes, 295 were found (0.18): 0 of 480 far, 0.22 of 730 middle, 0.31 of 429 near. The film has 2.4 true boxes a picture on average, so two clicks on picture 1 are far too few. Masks outside the true boxes were 0.055 a picture.

**So.** The mark is not tested by this entry: SAM 2.1 was not given a continuous film. The honest number is only that restarts at each cut are needed. The test on a real film (the nhq film, `practice-may/gate_flare.mp4`, 1,790 pictures, 55 s) is the next entry. Also seen: the nhq labelled set (`gate_flare_labelled`) does not line up with that film by index, and its pictures match film frames 489 to 498 only at a correlation of 0.85 to 0.87, so its labels are not used as truth until that is settled.
