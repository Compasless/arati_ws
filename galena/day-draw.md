# The person also draws what is missing: does it close the gap to perfect labels?

Mark written 2026-12-26, before the run. Run on the laptop's card after the detector that never saw the simulator (or when the card is free). Code: the `draw` arm of `galena/day.py`.

## Why

On another team's morning film, 196 of 296 true props have no detector box at all, so checking the unsure boxes cannot reach them (ledger 201). Perfect labels gave 20 misses in the run; our labels gave 51.

## The arm

The same morning labels as before (the detector's boxes, a person on the unsure ones), plus the person draws every true prop of the morning film that has no box after that check. Each drawn box costs 8 seconds in the cost model (ledger 194). The model trains as the base recipe does, on the same pictures and replay as the other arms.

## The mark (before any run)

On another team's pool, against the perfect-label run of the same seed:
1. misses in the run (misses_other) are within 5 of the perfect-label run's: for seed 0 (perfect: 20), at most 25; for seed 1 (perfect: 22), at most 27.
2. the minutes this costs on the morning film are reported beside the result, whatever they are.

## What the result changes

If the mark holds, the deck instruction becomes "look for what is missing" as well as "check the unsure ones". If it does not, the instruction stays as written, and the gap to perfect labels is reported as what a person cannot yet close by drawing.
