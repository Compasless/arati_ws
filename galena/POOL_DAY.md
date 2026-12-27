# The pool day, one page: film, click, check, train, judge, chip

Measured on 27 December 2026 with the scripts named here. Times are as measured on the GTX 1660 SUPER of the training PC
and the laptop's CPU; person times are the cost model of ledger 194 (1 s to look at a picture, 2 s a click or delete).
Read the ledger numbers before trusting any row: 215 to 216 measured the click, 217 onward the training.

**First, the short way: one command, nobody labelling.** It labels the film with the flying detector, teaches that detector further and judges it:

```bash
galena/pool.py FILM.mkv --name today --stop labels     # 1. label; then look: galena/review.py ~/arati_data/galena/pools/today/labels
galena/pool.py FILM.mkv --name today                   # 2. train and judge, 19 minutes on the laptop's card
tools/bench/hailo_compile.sh NAME --calib-pictures ~/arati_data/training/packs/v5 --nms-score-th 0.05     # 3. the chip's file, 15 minutes
```

On two films of one pool the flares found there went from 64 to 93 and 86 in 100, with half as many made up or fewer (ledger 227). It is the model for that pool on that
day: elsewhere it lost a little both times.
The long way below is for props the detector does not know yet: one click a scene, followed.

| step | what the person does | what the machine does | measured |
|---|---|---|---|
| 1. film | copy the morning film to the work folder | nothing | 0 min |
| 2. scenes | look at the one-picture-per-scene sheet (`sheet.jpg`) | cut the film at its own top 1 % of changes (`click_once.py scenes`) | 1 s a scene; 6 scenes in a 60 s film |
| 3. click | write one box per prop on the scene's picture into `clicks.json` | nothing | 2 s a click; 14 s a minute of film on a real flare clip, 22 s a minute on a simulated swim, 27 s a minute on a real gate clip |
| 4. follow | nothing | SAM 2.1 small carries every click forward and back within its scene (`click_once.py follow`) | 80 s for a 60 s film, 97 s for a 150 s clip, 29 s for a 27 s clip (GPU) |
| 5. check | look at the pictures with the fewest boxes first (`review.json`), delete a wrong track, add a missed prop | export the YOLO labels (`click_once.py export`) | not timed yet; the check is where false boxes are removed |
| 6. train | nothing | YOLOv8n from the public weights, 30 epochs, 640 pixels, batch 16 (timed with the study's own small script; the command here is `galena/train.py`, whose recipe is longer) | 4.5 min for 480 pictures, 9 min for 960 |
| 7. judge | nothing | precision and recall on a held-out film (the study's own script; `galena/judge.py` gives the exam) and the exam (`galena/judge.py`) | held-out film about 1 min on the CPU; the exam about 12 min on the CPU |
| 8. chip | nothing | the Hailo compile (`tools/bench/hailo_compile.sh`) | not measured in this run |

## In the app, tried once (27 December 2026)
The same four stages are the page "Click a scene" (`/clickscene`). One real gate clip from the library, 120 s, 970 pictures at 8 a
second, 11 scenes. Measured on the laptop, whose card was training (so the follow ran on its processor, with the machine shared):

| step | in the app | measured |
|---|---|---|
| cut | "Cut into scenes" | 45 s for the 120 s clip, 970 pictures written |
| click | one box on the prop, its class by key, Enter to the next scene, `n` for no prop | the five scenes that had a prop were drawn by a script (about 40 s of presses, not a person's time); a person costs the cost model above |
| follow | "Follow the clicks through the film", a job; progress and Stop on the page | not finished: 32 minutes on the processor for the 120 s clip, then stopped. A 28-picture clip with one click finished in 279 s |
| make | "Make pictures of it": proposals, least sure first | 2 s for 28 pictures (21 with proposals) |
| check and export | the existing Pictures page: second person, export | not timed in this run |
| train, judge, chip | not in the page | not run |

The GPU was not used: the card trains until evening, and Homie has no model library (its page says so before the button).
So the follow's time on the card, which the 80 s above measured, is not repeated here.

## What it gives, and what it does not
- Gates: one click a scene found 29 of 30 held-out gates, no false tracks (ledger 217).
- Thin flares: one box, followed, was right in 259 of 259 pictures of two clips no model had seen, 40 of them missed by our detector (ledger 228). The older 1 of 8 (ledger 216) came from a film whose header lied about its rate. Look at the pictures where it leaves.
- Training from one-click labels on the simulated film: on the other simulated arena, mean precision 0.36 against 0.38 for perfect labels (two seeds each; the gap is 0.021), and recall 0.14 against 0.22. The seeds of one arm differ by as much as the arms do. Ledger 218 holds the numbers.
- Judging: always two seeds, and always the same recipe for every arm.

## Not there yet
- The four stages run in the app's "Click a scene" page as well as from the command line; the follow on the processor is too slow for a whole film.
- The way from these labels to the Hailo chip in one go was never timed.

## Files
- `galena/click_once.py`: the four stages (scenes, click, follow, export). Tested on the scene stage and the export stage; the follow stage is the one run in ledgers 215 to 216.
- `galena/day.py`, `galena/judge.py`: the existing day loop and the exam (unchanged).
