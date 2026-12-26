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

## Design changes made after the pass mark, before any number

The first run was stopped before it printed anything, so no number informed these:
- the subset is fixed and stratified (kinds in the picture by distance band), 104 pictures, not 150: the strata are small. The same 104 for every proposer;
- each model's score threshold is chosen on half the pictures (by a hash of the file name) and reported on the other half. Touches have no threshold;
- two touches: at the true centre, and jittered by up to 15 % of the box, with a gate's touch on a post;
- wrong boxes and human seconds are reported per picture as well as per prop.

The pass mark applies to the reported half, over ALL props.

## Results (2026-12-26, the reported half: about 52 pictures, 156 props)

Run `galena/study_labelling.py run` then `table`; numbers from `$ARATI_DATA/galena/label-study/table.json`.

| proposer | thr (half A) | prop | props | IoU 0.7 | IoU 0.5 | wrong a picture | human s a prop | human s a picture | s a picture |
|---|---|---|---|---|---|---|---|---|---|
| ours_v8s_dec26 | 0.3 | gate | 29 | 0.862 | 0.931 | 0.086 | 1.97 | 0.98 | 0.069 |
| ours_v8s_dec26 | 0.3 | flare | 36 | 0.5 | 0.694 | 0.172 | 4.08 | 2.53 | 0.069 |
| ours_v8s_dec26 | 0.3 | flare_orange | 19 | 0.211 | 0.684 | 0.19 | 5.32 | 1.74 | 0.069 |
| ours_v8s_dec26 | 0.3 | drum | 72 | 0.403 | 0.472 | 0.19 | 5.14 | 6.38 | 0.069 |
| ours_v8s_dec26 | 0.3 | ALL | 156 | 0.487 | 0.635 | 0.638 | 4.33 | 11.64 | 0.069 |
| ours_v8s_v3 | 0.3 | gate | 29 | 0.931 | 0.931 | 0.086 | 1.83 | 0.91 | 0.023 |
| ours_v8s_v3 | 0.3 | flare | 36 | 0.472 | 0.722 | 0.207 | 4.11 | 2.55 | 0.023 |
| ours_v8s_v3 | 0.3 | flare_orange | 19 | 0.211 | 0.632 | 0.224 | 5.79 | 1.9 | 0.023 |
| ours_v8s_v3 | 0.3 | drum | 72 | 0.431 | 0.528 | 0.172 | 4.78 | 5.93 | 0.023 |
| ours_v8s_v3 | 0.3 | ALL | 156 | 0.506 | 0.66 | 0.69 | 4.2 | 11.29 | 0.023 |
| sam_touch_centre | none | gate | 29 | 0.379 | 0.448 | 0.276 | 6.1 | 3.05 | 0.447 |
| sam_touch_centre | none | flare | 36 | 0.5 | 0.694 | 0.19 | 4.14 | 2.57 | 0.447 |
| sam_touch_centre | none | flare_orange | 19 | 0.316 | 0.737 | 0.086 | 4.21 | 1.38 | 0.447 |
| sam_touch_centre | none | drum | 72 | 0.694 | 0.889 | 0.138 | 2.39 | 2.97 | 0.447 |
| sam_touch_centre | none | ALL | 156 | 0.545 | 0.744 | 0.69 | 3.71 | 9.97 | 0.447 |
| sam_touch_jitter | none | gate | 29 | 0.483 | 0.483 | 0.259 | 5.66 | 2.83 | 0.892 |
| sam_touch_jitter | none | flare | 36 | 0.472 | 0.667 | 0.207 | 4.39 | 2.72 | 0.892 |
| sam_touch_jitter | none | flare_orange | 19 | 0.316 | 0.684 | 0.103 | 4.58 | 1.5 | 0.892 |
| sam_touch_jitter | none | drum | 72 | 0.722 | 0.903 | 0.121 | 2.24 | 2.78 | 0.892 |
| sam_touch_jitter | none | ALL | 156 | 0.571 | 0.744 | 0.69 | 3.65 | 9.83 | 0.892 |
| mix_ours_sam | 0.2 | gate | 29 | 0.759 | 0.862 | 0.121 | 2.66 | 1.33 | 1.308 |
| mix_ours_sam | 0.2 | flare | 36 | 0.611 | 0.778 | 0.276 | 3.78 | 2.34 | 1.308 |
| mix_ours_sam | 0.2 | flare_orange | 19 | 0.579 | 0.947 | 0.121 | 2.84 | 0.93 | 1.308 |
| mix_ours_sam | 0.2 | drum | 72 | 0.458 | 0.472 | 0.259 | 5.14 | 6.38 | 1.308 |
| mix_ours_sam | 0.2 | ALL | 156 | 0.564 | 0.673 | 0.776 | 4.08 | 10.98 | 1.308 |

Not measured in this table: YOLOE-11s-seg and YOLO-World-s with text prompts (the CLIP package is installed with no dependencies; the text encoder download was still running). Grounding DINO, DINOv2, the film-wise test (checked pictures of one film, 1/5/20/50), fine-tuning on a film's own pictures, SAM 2 video propagation, and uncertainty ordering are not measured.

## Pass mark result

No proposer passes. Our best detector's share of props at IoU 0.7 is 0.51 (required 0.70). Touch at the centre reaches 0.55 and the mix 0.56. So the default stays the touch and draw bench, as the pass mark says. "Ask our model" keeps its previous behaviour (no mix).

Sample size: 52 pictures and 156 props in the reported half. Differences of a few points between proposers are inside the noise of this sample.

## Smoke test of the training path (not a quality result)

A film (library/2025/raw_videos/practice-may/gate_flare/videos/NHQ_25_05_07/2025-05-07_13.48.44.mkv) was run through our detector, every 30th frame, 60 pictures harvested. 12 pictures were checked by one person (the owner's rule: checked means looked at) by keeping the gate boxes and removing the flare boxes, which sit on a thin stick between the posts: in several pictures the same stick is there with no box, so it could not be called a flare. 29 pictures stayed unchecked. Training through the app's path (set alone, 2 passes, yolov8n): 9 training pictures, 2 held out by time, 1 kept out within 60 frames. Result: 2 passes in 58 s, exam score 0.000. The exam score says nothing at this size; the run shows the path works.
