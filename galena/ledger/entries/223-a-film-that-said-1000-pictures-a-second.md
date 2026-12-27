---
front: eyes
state: kept
where: footage
day: 2026-12-27
says: "Our detector labels 97 % of the gates in real pools it never saw; a film that lied about its rate had hidden every flare from the labeller"
moved:
- {title: 'Flares labelled in one unseen pool film', unit: boxes, better: higher, points: [['before (209)', 0], ['after', 66]]}
- {title: 'Gates labelled in the same film', unit: boxes, better: higher, points: [['before (209)', 34], ['after', 118]]}
---
**Asked** by the owner: label gates, flares and drums with what the public pool pictures taught us, and check it on films nobody has seen.

**The detector as the labeller,** `gate_flare_drum_ball_v8s_dec26` on the exam's real pools, none of them in its training (410 pictures; the simulator's part left out). Marks set before: gate and drum 95 % found with at most 2 false in 100 pictures, flare 90 % with at most 3.

| | sure from 0.25 | from 0.4 | mark |
|---|---|---|---|
| gate (214) | 97 %, 4 false | **97 %, 2 false** | passed |
| flare (179) | 96 %, 17 false | 89 %, 6 false | not passed |
| drum taller than a tenth of the picture (31) | 100 % | | too few to say |
| drum smaller than that (488) | 23 % | | not passed |

**Two whole films,** NHQ, 7 May 2025, 87 pictures looked at one by one: 53 of 57 gates boxed (the four were cut off by the edge, close by), 23 of 24 flares. Wrong: 13 boxes, 8 of them the gate's own red post called a flare, 3 a flare boxed twice.

**Why entry 209 found no flare in this film.** Its header says 1000 pictures a second. The labeller believed it and looked at one picture in four seconds, and a flare seen once is a glint, not a track. The app had known this since B-114; the labeller and the click tool had their own copy of the question. One function answers it now. A pole along a gate's side is no longer a flare, and a pole boxed twice is one pole.

**After.** 118 gates and 66 flares in the first film, 41 and 51 in the second, with nobody helping. In 40 pictures spread over both, 3 wrong boxes. The pictures it doubts are left for a person, least sure first.

**A test thrown away.** One click a scene with SAM 2.1 on the public sets gave 57 % of gates, 37 % of flares and 25 % of drums, and says nothing: the sets are mirrored and turned copies in mixed order, so there is no film to follow; one "drum" set is a tub in a classroom; and the click went into the open water between the posts, where the tool asks for a box.

**So** the detector labels first, a person takes away what is wrong, and far drums are drawn by hand.
