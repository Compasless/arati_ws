---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'No recipe for the one-day loop passes the mark: more empty water and a gentler rate do not stop false boxes rising'
moved:
- {title: "Wrong boxes in empty water, a picture, arena", unit: boxes, better: lower, bar: 0.4946, points: [["shipped", 0.4946], ["base recipe", 0.5806], ["more empty water", 0.6882]], ref: 201}
---
**Asked.** Which recipe makes the one-day loop pass the mark? Three recipes on our labels, all three pools, two seeds, averaged weights judged beside the new ones: the base (50 empty pictures in the replay), more empty water (150), and a gentler rate with fewer passes (0.0005, 5 passes, 150 empty).

**How.** As in the ceiling and our-labels runs; the replay has never included a simulator picture (the names are checked). All 24 runs, with both arms, are in galena/day-results.md.

**Found.** No recipe passes in every fold. Far misses fall by a third in no fold: the count is 6 in one pool and 0 in the other two. False boxes in empty water rise on arena under every recipe. More empty water made arena worse, not better, and that is not explained yet: the empty pictures of the pack carry poles that look like flares, which may be what the model learns. The gentle rate fails on more folds than the base.

**So.** The base with our own labels is the best of the three, and it still fails. No day model is taken into Galena. The laptop's card pauses between passes above 85 C, which made the runs slow.
