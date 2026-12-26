---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'A morning film with perfect labels does not pass the mark: far misses fall in one pool, and false boxes rise in two of three'
moved:
- {title: "Gates and flares missed far off (under a tenth of the picture high), new pool, the morning with perfect labels, shipped against after", unit: props, better: lower, points: [["shipped, another team's pool", 6], ["after the morning, two seeds", 5]], ref: 200}
- {title: "Wrong boxes in empty water, a picture, arena", unit: boxes, better: lower, bar: 0.4946, points: [["shipped", 0.4946], ["after the morning, two seeds", 0.5806]], ref: 200}
---
**Asked.** The ceiling of the one-day loop: train on a morning film's perfect labels, judge on the rest of that pool and on the others, against the mark written before the split (galena/day.md).

**How.** Three pools cut by time or, for one, by scene (its names carry no timeline; only nhq is one film). The morning is the first 30 % of each, the run from 40 %. Replay of the main pack by colour nearest the morning, never a simulator picture; 10 passes at 0.001, first ten layers frozen, two seeds, the averaged weights judged beside the new ones. Each training took 46 to 208 seconds on the laptop's card.

**Found.** Far misses are countable in one pool only: 6 in another team's run, 5 after the morning. The mark needs 4, and the mark is failed as written. It had almost nothing to count: the other two pools have no far miss in the shipped model, so a third of zero cannot fall. False boxes in empty water rose with perfect labels on arena (0.49 to 0.58), on another team's pool (0.49 to 0.62 and 0.56), and on nhq's first seed (0.49 to 0.52). Not all of them rose: the rest are in the table of all runs (galena/day-results.md).

**The cause is a hypothesis.** The morning films have almost no empty pictures: 0 of 22 on nhq, 0 of 72 on arena, 1 of 72 on another team. That fits every rise above. It does not fit that more empty water in the replay made arena worse, which is not explained.

**So.** The loop cannot pass the mark from these films. The fix to try next is in the wet-deck page: a few seconds of empty water at the start of every film; to be measured, not assumed.
