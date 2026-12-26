---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'Boxes from our detector, SAM or a mix: none gets 70 in 100 right at IoU 0.7, so the touch bench stays'
moved:
- {title: Props with a box of IoU 0.7 or more, all kinds, on held-out pictures, unit: share of props, better: higher, bar: 0.7, points: [["our detector, threshold 0.3", 0.51], ["one touch at the true centre", 0.55], ["one touch, jittered", 0.57], ["the detector's boxes tightened by SAM", 0.56]], ref: 193}
---
**Asked.** Which way of proposing boxes saves the most human work on pictures no model learnt from: our detector (two versions), a touch with SAM 2.1, or the detector's boxes tightened by SAM? The mark, written before any number: IoU 0.7 for at least 70 props in 100, and IoU 0.5 for 85 in 100, wrong boxes at most 0.5 a picture, at most 1 s a picture on the RTX 2060, gates found in half.

**How.** The exam's judged pools (no sealed set), 104 pictures in a fixed stratified subset, the same pictures for every proposer. Each detector's threshold was chosen on one half of the pictures by the least human seconds per prop, and reported on the other half (52 pictures, 156 props). Touches were made at the true centre, and jittered by up to 15 % of the box, with a gate's touch on a post. Human seconds follow the cost model above. YOLOE and YOLO-World were not measured: the text encoder is a 572 MB download at about 140 KB/s, stopped.

**Found.** No proposer passes. The best, our second detector, gets 0.51 at IoU 0.7 and 0.66 at IoU 0.5. The touch at the centre gets 0.55 and 0.74; jittered 0.57 and 0.74; the mix 0.56 and 0.67. The mix made 0.78 wrong boxes a picture. The gate is the detector's strong kind (0.93 at IoU 0.7) and the touch's weak one (0.38 at the centre); drums are where a touch is best (0.69 to 0.72 at IoU 0.7). The reported half holds 52 pictures, so a gap of a few points is noise.

**So.** The default stays the touch and draw bench, as the mark said, and "Ask our model" stays the detector alone. Not measured: YOLOE, YOLO-World, Grounding DINO, and SAM 3 (it needs the owner's login).
