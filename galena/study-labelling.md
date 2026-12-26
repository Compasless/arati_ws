# How much labelling work each way of proposing boxes saves

Written 2026-12-26, before any run. Measured by `galena/study_labelling.py`. Every number below comes from that script's output, with its conditions.

## Question

Which proposer (or mix) gives the most right boxes per second of a person's time, on pictures none of our models learnt from?

## Pictures

The exam of `galena/sets.yaml` (the sets marked as judged, not sealed): arena, another_team, nhq_gate_flare, practice_2026, mirpur_gate and empty_water. Their boxes were settled by looking (`audit.py`) and locked (`exam.lock`). The sealed set (arena_day_two) is not used here.

Exam id and picture counts are written into the results file by the script.

## Proposers

| name | what it is |
|---|---|
| ours_v8s_dec26 | our shipped detector, `gate_flare_drum_ball_v8s_dec26.pt` (build_follow share) |
| ours_v8s_v3 | our best trained detector, `training/runs/v8s_v3/weights/best.pt` |
| sam_touch | SAM 2.1 small, one touch at the centre of each prop. Optimistic: the touch is placed at the true centre, and the prop's kind is taken from the picture (a person sets it with one key) |
| mix_ours_sam | ours, each box tightened by SAM 2.1 from ours' own box as a prompt |

## Pass mark (set before the run)

A proposer is a default candidate only if, over all props in the exam:

1. share of props with a box of IoU at least 0.7 is at least 0.70;
2. share with IoU at least 0.5 is at least 0.85;
3. wrong boxes (predictions of score 0.25 or more matching no prop at IoU 0.5) per picture is at most 0.5;
4. it takes at most 1.0 s per picture on the RTX 2060 (6 GB), not counting reading the picture from disk;
5. it finds gates: share of gates with IoU at least 0.5 is at least 0.5.

Among candidates the default is the one with the least estimated human seconds per prop. If none passes, the default stays the touch and draw bench as it is now, and the result says so.

## Human cost (assumed, stated so it can be argued with)

| event | seconds |
|---|---|
| prop with a box of IoU at least 0.7: one glance | 1 |
| prop with its best box between 0.5 and 0.7: adjust the box | 3 |
| prop with no box of IoU at least 0.5: delete the wrong box (if any) and draw it | 8 |
| each wrong box beyond the props' own (score 0.25 or more): delete | 2 |

Seconds per prop = total of those events over the exam divided by props.

## What would falsify the ranking

If a proposer that passes on the exam is worse than the touch bench on pictures from a film no one of ours has seen, the exam is not the job. The next check is a fresh film, labelled by hand, not a new argument.

## Results

(filled in by the run below)
