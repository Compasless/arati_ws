---
front: eyes
state: tried
where: laptop
day: 2026-12-27
says: 'YOLOE with one visual prompt, one basket box on one picture, finds 12 of 14 scored baskets of the octagon clip, with 0.31 false boxes a picture'
moved:
- {title: "Orange baskets found, octagon clip, YOLOE-11s-seg, one visual prompt (the reference picture excluded), per picture, score 0.1", unit: share of baskets, better: higher, points: [["YOLOE, one visual prompt", 0.857], ["one SAM click a scene (ledger 211)", 1.0]], ref: 211}
- {title: "False boxes a picture, same run, score 0.1", unit: boxes a picture, better: lower, points: [["YOLOE, one visual prompt", 0.314], ["one SAM click a scene (ledger 211)", 0.056]], ref: 211}
---
**Asked.** For a prop no model knows, does one visual prompt (one box on one picture) carry to the other pictures of the same clip?

**How.** YOLOE-11s-seg from the earlier study's weights (`galena/label-study/weights/yoloe-11s-seg.pt`, nothing downloaded), the reference picture 0 with its truth basket box as the prompt, the other 35 usable truth pictures scored with IoU 0.5 (14 baskets). Score thresholds 0.05 to 0.5 are all reported, not one chosen.

**Found.** At 0.05 and 0.1: 12 of 14 baskets (0.857), with 0.6 and 0.31 false boxes a picture. At 0.25: 11 of 14, 0.17 false. At 0.5: 10 of 14, 0.06 false. The reference picture is excluded from the score, and its box is an exact truth box, which favours the prompt.

**So.** One visual prompt carries to the rest of this clip better than the detector's proposals did (ledger 210), at about the cost of one click, and worse than one SAM click a scene (ledger 211). A poor prompt, a second prompt from another picture and a larger model are not tried yet.
