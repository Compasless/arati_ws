---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'Our labels, with a person checking only the unsure boxes, miss most of a morning film: the detector never proposed two thirds of its props'
moved:
- {title: "Props of a morning film with no box after the check, another team's pool", unit: props of 296, better: lower, points: [["perfect labels", 0], ["our labels, after the check", 196]], ref: 201}
- {title: "Misses in the run, another team's pool, the same pictures (both seeds)", unit: props missed, better: lower, points: [["perfect labels", 20], ["our labels, base recipe", 51]], ref: 201}
---
**Asked.** Can a person correct only the unsure boxes of the detector's labels on a morning film, and still train a model near the one trained on perfect labels?

**How.** The shipped detector labels each morning picture; a box is unsure if its score is within 0.15 of the threshold, if no neighbouring picture has its box, or if SAM 2.1 would move it by more than 0.3 IoU. The person is simulated by the trusted boxes: an unsure box is replaced by the true box it overlaps, or deleted. A prop the detector never proposed is never added, because nothing marks it unsure. Minutes follow the cost model: 1 s to glance, 3 s to adjust, 2 s to delete.

**Found.** No, not close. On another team's morning film, 196 of its 296 true props have no detector box at all: the check cannot correct a box that is not there. Misses in the run were 20 with perfect labels and 51 with ours (53 with a second seed). Wrong boxes a run picture were 0.39 and 0.42 with perfect labels, and 0.19 with ours. The fewer wrong boxes come from proposing fewer props: a model that proposes less is wrong less often. On the nhq film the same happens at a smaller scale: 4 of its 29 props have no box.

**So.** Cause confirmed: props the detector never proposed. A person must look for what is missing, not only check what is unsure. The person who also draws the missing props is the next experiment; it has not been run yet.
