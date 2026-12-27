---
front: eyes
state: tried
where: laptop
day: 2026-12-27
says: 'DINOv2-small features of one basket box, matched in each picture, find 1 of 14 baskets at the lowest threshold and none above it'
moved:
- {title: "Orange baskets found, octagon clip, DINOv2-small patch features, mean of the reference box, largest blob, cosine above 0.5", unit: share of baskets, better: higher, points: [["DINOv2 matching, threshold 0.5", 0.071], ["YOLOE, one visual prompt (ledger 212)", 0.857]], ref: 212}
---
**Asked.** Does a DINOv2 feature of one box, matched by cosine in the other pictures, find the same prop?

**How.** DINOv2-small (`dinov2_vits14`, local weights already in the torch cache), 448 pixels, 32 by 32 patches. Prototype: the mean of the patches inside the reference box (117 patches). Each picture: patches above cosine 0.5, 0.6, 0.7; the largest connected blob gives one box. Same 35 pictures, 14 baskets.

**Found.** 1 of 14 at 0.5 (0.07), with 0.6 false boxes a picture; none found at 0.6 or 0.7. A basket's box is half basket and half water, so the mean prototype is blurred.

**So.** Not a method in this form. A better prototype (only the basket's patches, a prototype per part) is not tried, and it would have to be tuned on the same pictures: not done.
