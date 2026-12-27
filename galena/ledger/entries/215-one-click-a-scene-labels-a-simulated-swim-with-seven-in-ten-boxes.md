---
front: eyes
state: tried
where: sim
day: 2026-12-27
says: 'One click a scene on a simulated swim past the arena finds 585 of 818 perfect boxes, with 0.14 drifted boxes a picture and no false tracks'
moved:
- {title: "Perfect boxes found at IoU 0.5 (thin flares: the smaller box), simulated swim, 480 pictures, one click a scene, SAM 2.1 small both ways", unit: share of boxes, better: higher, points: [["one click a scene", 0.715], ["perfect labels", 1.0]], ref: 214}
- {title: "Boxes a picture that drift off their prop inside a kept track, same run", unit: boxes a picture, better: lower, points: [["one click a scene", 0.144]], ref: 214}
- {title: "Person's seconds a minute of film, one click a scene (6 scenes, 8 clicks, 0 deletes)", unit: seconds a minute, better: lower, points: [["one click a scene", 22]], ref: 214}
---
**Asked.** Does one click a scene, followed by SAM 2.1 both ways, give labels a detector can learn from, on a film whose truth is exact?

**How.** The simulator's own boxes (the scorer's rule) on every picture of a 60 s swim past the sauvc arena, forward camera, 8 pictures a second. The red flare is in view in 235 pictures and red and blue drums in 583 boxes; the gate and the yellow and blue flares are off this path. Scenes start where the change is in the top 1 % of the film's own changes (6 scenes). The reviewer's click is the perfect box on the first picture of each chunk that holds a prop.

**Found.** 585 of 818 boxes found (0.715). Every kept track matched a true prop. The 69 drifted boxes are inside correct tracks (0.14 a picture). The seconds figure in the first version of this run (160) counted each drifted box as a delete; the corrected figure counts deletes per track (0).

**So.** The labels are about 70 % complete and clean. How much a model learns from them is the next entry (ledger 216 onward, when written): training arms on these labels and on the perfect ones.
