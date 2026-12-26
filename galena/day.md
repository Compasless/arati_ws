# The one-day loop: a short film of the morning makes the next model better

Written 2026-12-26 before any split or run. Measured by `galena/day.py`.

## The split: three pools, each cut by time

Pools no training picture comes from: the exam's three pools. Only `nhq_gate_flare` is one film, with frame numbers in its names. `arena` is ordered by its own image numbers, which look sequential but are not verified as time. `another_team` has no timeline in its names (they mix several sources), so it is ordered by the exam's scene clusters instead: that is a scene cut, not a time cut, and it is said so in every result. Only nhq is a true film; the other two are the best this machine has.

For each pool, its pictures in that order: the first 30 % is the morning film; the last 60 % is the run the new model is judged on; the middle 10 % is a gap that is in neither. Each pool takes its turn as the new pool (three folds). The other two pools are the forgetting check, and `empty_water` (no props) is the false-box check.

Murky water: no pool here is labelled murky, so none is claimed. Said plainly.

## The mark (set before the run)

On the run of the new pool, against the shipped model on the same pictures, with both seeds:
1. Misses of gate and flare at the distances the mission uses (gate to 8 m, flare to 6 m) fall by at least a third. Proxy: a prop whose box is under 0.1 of the picture's height is far (the bucket that judge.py uses); misses are props with no box at IoU 0.5.
2. False boxes do not rise: wrong boxes a picture (score 0.3 or more, on the run pictures and the empty water) are not above the shipped model's.
3. The other pools lose no more than the exam's own uncertainty: the drop in IoU 0.5 share on the other pools is at most the half-width of a bootstrap 95 % interval of the shipped model on those pools.

## Labels for the morning film

- the ceiling: the exam's own trusted boxes;
- our labels: the shipped detector at threshold 0.3, with a box marked UNSURE if its score is within 0.15 of the threshold, or if it is in a track that lasts one picture, or if SAM 2.1 tightening moves it by more than a 0.3 IoU; a person corrects only the unsure boxes (simulated by the trusted boxes), and the cost is the cost model of ledger 194, in minutes.

## Recipes

Start from the shipped weights. Replay: 150 pictures of the main pack chosen by colour statistics nearest the morning film, plus 50 of the empty water, never a picture from arati_sim (`simulator_` names). Frozen first 10 layers, SGD at 0.001, 10 passes, 640 px. Averaging: old and new weights at half and half, judged beside the new ones. Two seeds. Each training is timed; the card budget is 30 minutes for the day's training.

## What would falsify it

If the ceiling (perfect labels) does not pass the mark, the loop cannot pass with any labels: the reason is found before anything else is tried.

## Second mark: the person also draws the props the detector never proposed (written before any run)

After the first results (ledger 200): 196 of another team's 296 morning props have no detector box, so checking the unsure boxes cannot reach them.

The arm: the same morning labels as before (the detector's boxes, a person on the unsure ones), plus the person draws every true prop of the morning film that has no box after that check. Each drawn box costs 8 seconds in the cost model (ledger 194). The model trains as the base recipe does.

The mark, on another team's pool, against the perfect-label run of the same seed:
1. misses in the run (misses_other) are within 5 of the perfect-label run's, for seed 0 (perfect: 20) and seed 1 (perfect: 22): at most 25 and at most 27;
2. the minutes it costs for that morning film are written down beside the result, whatever they are.

If it holds, the deck instruction is "look for what is missing" as well as "check the unsure ones". If it does not, the instruction stays as written, and the perfect labels' gap is reported as what a person cannot yet close by checking.
