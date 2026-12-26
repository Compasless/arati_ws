# Empty water first: does 20 seconds of empty floor and wall at the start of a morning film fix the false boxes?

Written 2026-12-26 while the simulator-free detector trains. Not yet run. The laptop runs nothing heavy until the detector is done.

## Why

In the one-day experiment (ledger 199 to 201), the morning film of arena had no empty water at all: all 72 of its pictures had a prop. The model was never shown a negative from that film, and the gate false boxes rose on arena (7 to 12 in the empty water). The fix proposed on the wet-deck page is to film a few seconds of the empty pool before the swim. This experiment says whether it works, before anyone relies on it.

## What is filmed (the wet deck)

- The first 20 seconds of each morning film, before the first prop comes into view: empty floor and wall, the camera held as on the run.
- One film per pool, so the same three pools as the one-day experiment (nhq, arena, another team), each with its own empty stretch.
- Pictures: the film at 2 frames a second, so the empty stretch gives about 40 pictures.

## The arms

For each pool (as the new pool, three folds), two seeds, the same recipe as the base of the one-day experiment (base: 50 empty pictures in the replay, 10 passes, 0.001, first ten layers frozen, averaged weights judged beside the new ones):

1. `morning` (control): the morning film as in the one-day experiment: prop pictures only, plus the replay.
2. `morning + empty`: the same, with the 40 pictures of the empty stretch added as labelled negatives (empty label files), and the replay as before.

The labels of the morning are our detector's with a person on the unsure boxes (the one-day experiment's labels). The empty stretch is labelled empty by construction: the picture is looked at once, which is the check the wet deck asks for.

## The mark (set now, before any run)

Compared with the control, on the same run pictures:
1. wrong boxes in the empty water fall: the average over the three folds is at most 0.40 a picture, and on arena it is no higher than the shipped model's 0.49 (the one-day experiment's shipped figure);
2. far misses of gates and flares do not rise, in any pool;
3. the other pools lose no more than the exam's own uncertainty, as in the one-day experiment.

## What would falsify it

If the control already has no false boxes on arena, the empty stretch changes nothing and the cause is elsewhere. If the empty stretch raises false boxes instead of lowering them, the stretch itself is teaching the wrong thing (for example, the pool's light changes during the first seconds), and the wet-deck page must say so.

## Cost

Filming: 20 seconds. Labelling: the empty pictures are checked once, about 40 seconds of a person. Training: the same as the one-day loop, a few minutes per run on the card.

## Where it runs

`galena/day.py experiment --labels ours --recipe empty-first` once the arms are added to `RECIPES` and the empty stretch is cut from each pool's first frames (the nhq film has frames from 1; arena and another team have no timeline, so their first pictures are taken as the empty stretch and said so). Write the results to `~/arati_data/galena/day/`, and the ledger entry after the run, failures included.
