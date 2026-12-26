---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'A morning film with perfect labels does not pass the mark: far misses fall in one pool of three, and false boxes rise in another'
moved:
- {title: "Gates and flares missed far off (under a tenth of the picture high), new pool, the morning with perfect labels, shipped against after", unit: props, better: lower, points: [["shipped, another team's pool", 6], ["after the morning, two seeds", 5]], ref: 199}
- {title: "Wrong boxes in empty water, a picture, arena", unit: boxes, better: lower, bar: 0.4946, points: [["shipped", 0.4946], ["after the morning, two seeds", 0.5806]], ref: 199}
---
**Asked.** The ceiling of the one-day loop: train on a morning film's perfect labels, judge on the rest of that pool and on the others, against the mark written before the split (galena/day.md).

**How.** Three pools cut by time or, for one, by scene (its names carry no timeline; only nhq is one film). The morning is the first 30 % of each, the run from 40 %. Replay of the main pack by colour nearest the morning, never a simulator picture; 10 passes at 0.001, first ten layers frozen, two seeds, the averaged weights judged beside the new ones. Each training took 46 to 208 seconds on the laptop's card.

**Found.** Far misses are countable in one pool only: 6 in another team's run, 5 after the morning. The mark needs 4. In the other two pools the shipped model already has no far miss, so a third of zero cannot fall. False boxes in empty water rose on arena (0.49 to 0.58) and nowhere else. The cause on arena: its morning film has no empty water at all, every one of its 72 pictures has a prop, so the model is never shown a negative from that film.

**So.** The loop cannot pass the mark from these films. The fix to try next is in the wet-deck page: a few seconds of empty water at the start of every film; to be measured, not assumed.
