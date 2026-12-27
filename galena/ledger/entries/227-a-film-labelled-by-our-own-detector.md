---
front: eyes
state: kept
where: footage
day: 2026-12-27
says: "A film of a pool, labelled by our own detector with nobody helping, and 20 minutes of training: in that pool 93 % of the flares are found where it was 64"
moved:
- {title: 'Flares found in that pool, at 0.4', unit: '%', better: higher, points: [['as it flies', 64], ['trained without the film', 57], ['with it', 93]]}
- {title: 'Flares made up there, in 100 pictures', unit: boxes, better: lower, points: [['as it flies', 8], ['without', 5], ['with it', 4]]}
---
**Asked** by the owner: label pool videos nobody has labelled, and see whether a detector trained from them is better in that pool.

**How.** One film of 141 s (NHQ, 7 May 2025) through `galena/label.py`, unaided: 190 pictures, 118 gates and 66 flares (entry 223). Two trainings of the flying detector, equal in all but one thing: 2 000 pictures of the pack, and either the film's 190 taken three times, or 570 more of the pack. Six passes, rate 0.0005, about 20 minutes each on the laptop's card.

**On the exam's 74 pictures of that pool,** labelled by people; none is like any picture of the film (the nearest differs in a tenth of its fingerprint or more):

| flares | score | found at 0.4 | made up in 100 |
|---|---|---|---|
| as it flies | 0.701 | 64 % | 8 |
| trained, without the film | 0.722 | 57 % | 5 |
| trained, with the film | **0.885** | **93 %** | **4** |

Gates there were perfect before and are after.

**What it costs elsewhere.** On another team's pool nothing that counts (gate 0.967 for 0.969, flare 0.921 for 0.935). On the simulated arena a little: gate 0.969 for 0.987, drum 0.915 for 0.939. Over the whole exam +0.016, too little to tell from luck (-0.001 to 0.034).

**So** a model for the day at that pool, and not a better one for all pools. The day loop of entries 200 to 203 failed on made-up boxes; its labels came from single pictures, these from tracks, and a gate's post is no flare any more. One seed and one pool.

**Again with the pool's other film**, by the one command that came of this (`galena/pool.py FILM --name today`): 91 pictures with 41 gates and 51 flares,
21 minutes from the film to the judged model on the laptop. In that pool 86 % of the flares for 64 and 1 made up in 100 for 8 (score 0.824 for 0.701);
on the simulated arena gate 0.960 for 0.987 and drum 0.906 for 0.939; over the whole exam no difference. So it is the film, and not that one film.
