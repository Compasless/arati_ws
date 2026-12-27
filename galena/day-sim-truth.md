# The simulator as the truth: marks, written before the run

Written 2026-12-27, before the labelling of the simulated film and before any training on it.

## The film
A simulated swim past the sauvc arena, forward camera, 480 pictures at 8 a second (60 s), north at 0.35 m/s,
depth 0.8 m, east -6 m. Truth: the simulator's own boxes (the mesh of each prop projected through the lens;
the scorer's rule). The film has the red flare (in 235 pictures) and red and blue drums (583 boxes). The gate and
the yellow and blue flares are not in this path: this film does not test them, and the entry says so.

## The arms
- (a) our labels: one click a scene, SAM 2.1 both ways, as in ledger 211 (the reviewer's click is the truth box on
  the first picture of each chunk that holds a prop). Each picture gets the tracks that survived the 8-picture rule.
- (b) perfect labels: the simulator's boxes on every picture.
- (c) simulator only, perfect labels, real pictures: the same recipe trained on simulator films only, judged on the real exam.

## The recipe
YOLOv8n from the public ultralytics weights already on disk, 640 pixels, 30 epochs, batch 16, Adam default,
seeds 0 and 1. The same for every arm. Judged by galena/judge.py on the same pictures.

## The marks (before the run)
1. On the simulated film: (a) recall at the scorer's overlap (IoU 0.5; thin flares, the smaller box) is within 0.02
   of the perfect labels' recall, and (a)'s wrong boxes a picture are at most 0.02 more than the perfect labels'.
2. On another simulated arena (seed 2, not in any training): (a) is within 0.02 of (b) on the mean precision at 0.5.
3. On the real exam (galena/judge.py): (a) within 0.02 of (b). (c) is reported as it is; no mark is set for (c).
4. Clicks and seconds are reported beside each result: a person's seconds a minute of film (1 s a scene, 2 s a click,
   2 s a delete), from the cost model of ledger 194.

## What would falsify it
If (a) differs from (b) by more than 0.02 on the simulated film, one click a scene does not give the labels a model
needs, and the labelling step must be changed. Two seeds; one seed is not a result.
