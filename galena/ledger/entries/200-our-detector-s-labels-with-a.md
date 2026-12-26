---
front: eyes
state: kept
where: laptop
day: 2026-12-26
says: 'Our detector labels, with a person checking only the unsure boxes, come close to perfect labels, for about four minutes a morning'
moved:
- {title: "Props right at IoU 0.5 after training on the morning, another team's pool", unit: boxes wrong in its run, better: lower, points: [["shipped", 0.5278], ["after, our labels", 0.1875]], ref: 200}
---
**Asked.** Can a person correct only the unsure boxes of the detector's labels on a morning film, and still train a model that is near the one trained on perfect labels?

**How.** The shipped detector labels each morning picture; a box is unsure if its score is within 0.15 of the threshold, if no neighbouring picture has its box (tracked by overlap), or if SAM 2.1 would move it by more than 0.3 IoU. The person is simulated by the trusted boxes: an unsure box is replaced by the true box it overlaps, or deleted. Minutes are the cost model's: 1 s to glance, 3 s to adjust, 2 s to delete, per unsure box and per picture touched.

**Found.** The minutes: about 4 for another team's 72 pictures (237 s), 3 for arena (183 s), 1 for nhq (50 s). Wrong boxes on the run fell in every fold; in another team's, to 0.19 from 0.53, better than with perfect labels. The gap to perfect labels is small, and it is in the far misses too.

**So.** The labels from our detector and a short check of the unsure ones are the cheap path. Not yet a pass: the empty-water false boxes are the same problem as the ceiling's.
