---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'Showing the trainer more props from very near made the model worse everywhere else'
moved: 
- {title: The whole score, two seeds, unit: AP, better: higher, points: [[as it is, 0.858], [with close props, 0.846]]}
---
**Why it was tried.** A prop that fills the picture is missed 9 times in 50, and the last metre is where a flare is hit.

**The mark, set before:** near props up by 3 points in both of two seeds, the whole score not below its range, no more boxes in empty water (`galena/trials/near.yaml`).

**Found.** The whole score fell in both seeds, by 0.012 each (-0.024 to -0.001). Near props rose from 0.914 to 0.944 in the first seed, but props that fill the picture did not: 41 of 50 either way.

**So** it is not used. What is missing are real films of the last metre, not cut-outs of far ones.
