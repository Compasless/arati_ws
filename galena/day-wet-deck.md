# The morning's film becomes the next model: one page for the pool deck

For a day at the pool, on the laptop. The GPU is the laptop's RTX 2060 (its own card, not Homie's). Stop the training if the card goes above 87 C.

## Before the swim

1. The morning's film, as pictures in one folder (one picture every two seconds: a film of 60 to 120 seconds gives 30 to 60):
   `ffmpeg -i morning.mkv -vf fps=1/2 ~/arati_data/morning/pictures/%04d.jpg`
2. Nothing else. The training uses the shipped model and the main pack.

## After the swim: label the morning

```
galena/train.py day label --morning ~/arati_data/morning/pictures --name today
```

It prints how many boxes the detector gave, how many are unsure, and how many pictures are waiting for a person. It takes about a minute.

## Check the unsure pictures, then look for what is missing

The detector's boxes are not enough on their own: on another team's morning film 196 of 296 props had no box at all, and a box check cannot add one (ledger 201). So the check has two parts. First the unsure pictures. Then a look through the film for a prop with no box, drawn in: measured, this closes the gap in the misses to perfect labels (ledger 203), and costs about 30 minutes for a film of 72 pictures. It does not make the model safer in empty water: expect false boxes to need their own check, and treat a model that fires on empty floor as not ready.

```
galena/review.py ~/arati_data/galena/day/today     # opens in the browser: one key a prop
```

The pictures to check are listed first in the queue (`proposed.txt`). Put each box right, or delete it, and save: a saved picture is checked. Then go through the rest and draw every prop that has no box. The time it took is in `~/arati_data/galena/day/today/label.json` (`estimated_minutes`).

## Train

When the check is done:

```
galena/train.py day train --name today
```

This is the plain recipe. More empty water in the mix and a gentler rate were tried and were worse (ledger 202).

It leaves out any picture still waiting, says how many it left out, trains about 10 passes (a few minutes), and writes the averaged model to `~/arati_data/galena/day/today/averaged.pt`.

## Before it goes anywhere

Judge it on the exam and on the empty water, not on its training curve: `galena/judge.py` on the averaged weights. The curve is measured on the pictures it learnt from.

## Stop lines

- The card above 87 C: the training waits by itself between passes; if it does not come down, stop it.
- It does not pass its own mark yet (ledger 200 to 203): a model of the day flies only if the exam and the empty water say it is no worse than the one that ships.
- A picture still in the waiting queue is never trained on, whatever the command says.
