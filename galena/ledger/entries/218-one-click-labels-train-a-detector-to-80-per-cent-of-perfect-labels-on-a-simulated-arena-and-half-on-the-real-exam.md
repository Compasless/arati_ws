---
front: eyes
state: tried
where: sim
day: 2026-12-27
says: 'Models trained on one-click labels of a simulated swim score 0.36 precision and 0.055 exam AP, against 0.38 and 0.110 for perfect labels, two seeds each'
moved:
- {title: "Mean precision on the other simulated arena (seed 2, 480 pictures), two seeds each, IoU 0.5", unit: precision, better: higher, bar: 0.02, points: [["one click a scene", 0.360], ["perfect labels", 0.382], ["simulator only, two films, perfect labels", 0.363]], ref: 217}
- {title: "Mean recall on the other simulated arena, two seeds each", unit: recall, better: higher, points: [["one click a scene", 0.142], ["perfect labels", 0.215], ["simulator only, two films", 0.312]], ref: 217}
- {title: "Mean AP on the real exam (galena/judge.py), two seeds each", unit: AP, better: higher, bar: 0.02, points: [["one click a scene", 0.055], ["perfect labels", 0.110], ["simulator only, two films", 0.127]], ref: 217}
---
**Asked.** Does a detector trained on one-click labels learn as well as one trained on perfect labels, and does the simulator alone teach real pictures?

**Marks, written before the run** (`galena/day-sim-truth.md`): (1) the one-click labels recall within 0.02 of perfect, and wrong boxes within 0.02 of perfect; (2) on the other arena, precision within 0.02 of perfect labels; (3) on the real exam, within 0.02 of perfect labels. (c) has no mark.

**How.** Film 1: a 60 s simulated swim (480 pictures, 8 a second), the same swim labelled three ways: one click a scene with SAM 2.1 (ledger 215) and the perfect boxes. Arm (c) trains on film 1 and film 3, perfect boxes, no real picture. The recipe for every arm: YOLOv8n from the public weights, 30 epochs, 640 pixels, batch 16, no validation split. Two seeds each. Judged on film 2 (another arena, 480 pictures, seed 2) by precision and recall at IoU 0.5, and on the exam with `galena/judge.py`. Trainings ran on the GTX 1660 SUPER, 4.5 min for 480 pictures and about 9 min for the 960 of arm (c).

**Found.**
- Mark 1 fails: one click a scene found 585 of 818 boxes (0.715), and 0.14 drifted boxes a picture (ledger 215).
- Mark 2 fails by 0.002 on the mean: precision 0.360 (seeds 0.444 and 0.275) against 0.382 (0.423 and 0.340). Recall 0.142 against 0.215. The two seeds of one arm differ by as much as the arms do.
- Mark 3 fails: exam AP 0.055 (0.048 and 0.061) against 0.110 (0.090 and 0.130), a gap of 0.055. No arm finds a gate on the exam: no training film has one, so the gate class is never learned.
- Simulator only, two films (c): exam AP 0.127 (0.122 and 0.131), above the perfect-label arm of one film. Its recall on the other arena is 0.312, the best of the three. This is confounded with the amount of data (960 pictures against 480).

**So.** One click a scene does not give labels that train a model as well as perfect ones; the gap is about 0.02 of precision on a simulated film and 0.055 of AP on the real exam. Marks 1 to 3 fail as written. The simulator is not the limit: arm (c) trained on the simulator alone does well on real pictures, which the owner's wish asks for. Not done: more films per class, a click on each flare, and a second recipe. Note: the exam judge appends to the shared scores file, as it always does.
