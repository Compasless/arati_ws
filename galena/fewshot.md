# Check a few, learn, and propose the rest: does it halve the work?

Written 2026-12-26 before any run. Measured by `galena/fewshot.py`.

## Question

If a person checks N pictures of one film, does fine-tuning our shipped detector on them (with a little of the main pack, so nothing is forgotten) make the rest of that film need less human work?

## Films: what is available, honestly

Only one set on this machine is one film with frame numbers and audited boxes: the exam's `nhq_gate_flare` (74 pictures, our pool, May 2025, frames 1 to 239). The four other judged sets are other teams' pools or too small to be a film (`arena`, `another_team`: scenes, not films; `practice_2026`: 3 pictures). So the test is ONE film. Four to six films were asked for; this is what exists.

## Arms (each with 2 seeds, except the shipped model)

| arm | what it is |
|---|---|
| shipped | our detector as it is |
| ft5, ft20, ft50 | shipped, fine-tuned on N checked pictures of the film, plus 2N random pictures of the main pack (v3), 30 epochs, first 10 layers frozen, 640 px, SGD lr 0.001 |
| sam_carry20 | ft20's boxes, each tightened by SAM 2.1 from its own box (the mix, on ft20) |
| carry20 | the checked boxes of the nearest checked picture, tightened by SAM 2.1 from that box (no video tracking: SAM 2 image prompts, not propagation) |

N checked pictures are spread evenly over the film's frames. Test pictures are the rest that, for every checked picture, lie at least 60 frames from it OR in another scene (the exam's near-duplicate cluster). The 60-frame rule alone left 2 test pictures at N=5 and N=20 and none at N=50, because the film is 239 frames long; the coordinator's "or a scene away" alternative is used, and this change was made before any training.

## Measures

On the test pictures: share of props with a box of IoU at least 0.7 and at least 0.5; wrong boxes a picture (score 0.3 or more); human seconds per finished picture by the cost model of study-labelling.md (glance 1 s; adjust 3 s; draw 8 s; delete 2 s per wrong box). Threshold 0.3 for every model arm, fixed before the run, not tuned.

Forgetting: the same IoU 0.5 share on the other judged pools (arena and another_team, which were not used for training), shipped against ft20.

## Pass mark (before the run)

With 20 checked pictures, human seconds per finished picture on the test pictures is at most half of the shipped model's, on both seeds. And forgetting: the IoU 0.5 share on arena and another_team falls by at most 0.05 against shipped.

If the test set has fewer than 20 pictures at N=20, the result is reported as too small to judge, and the pass mark is not applied.

## Caveats

- The exam's nhq pictures are used here for training and for testing. Any exam score that includes nhq is contaminated by this experiment and is not reported as an exam score.
- One film, one day. A pass here is not a claim about another pool.
