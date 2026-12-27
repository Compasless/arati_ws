---
front: eyes
state: tried
where: footage
day: 2026-12-27
says: "One model for everything, taught sixteen passes on pack v5, scores 0.843 on the exam where the flying one has 0.864: left out"
moved:
- {title: 'Exam score, average precision', unit: AP, better: higher, points: [['flying (dec26)', 0.864], ['v8s_v5_long', 0.843]]}
---
**Asked.** One detector that knows the Surfacing Square as well, in place of two on the chip. YOLOv8s, pack v5 (72 094 pictures), sixteen passes, twelve hours on the laptop's card.

**Result** on the exam (651 pictures, none of their pools learnt from): **0.843 against 0.864**, worse by 0.021 (0.005 to 0.040). Gates as good; thin flares of the real pool film 36 % found where the flying one finds 50.

Its own validation went the other way: it rose at every pass, to 0.951. That set comes from the pools it learnt from, and says how well it knows them.

**So** the flying model stays, and the square keeps a model of its own for the last leg. One seed: how much is luck is not known.
