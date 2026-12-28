# Galena: Arati's ledger, and where its eyes are made

Named after Jagadish Chandra Bose's galena detector (গ্যালেনা, patent filed in 1901, granted in 1904): a crystal of lead sulphide, the first
semiconductor to sense what no eye can, which he called an artificial retina.

Galena holds what Arati is known to do: every measurement from the light in a camera to the water behind a thruster, with what became of it, and the workshop in which
its detectors are made.

```bash
galena/app/serve.py --tailnet          # http://localhost:8792, and this machine's Tailscale address from anywhere
```

| page | what it answers |
|---|---|
| Overview | the fronts in the order a run uses them, each with its question and its number; the stack before beside this one |
| A front | how it works, why this way, how it moved, what is not known yet, everything measured there |
| The ledger | every entry in one sentence, by front, by what became of it, by where it was measured; any word finds it |
| Firmware | what each revision of Hengla taught the board |
| Defects | what was wrong in Arati's code and what put it right |
| What it sees | what the vehicle's model sees, from how far, how often it makes something up; a pool film with its boxes |
| Any film | any of the library's films through any model; one button makes a labelled set of its different moments |
| Pictures | every set. The bench: touch a prop and SAM 2.1 draws its box, ask our own model, carry the boxes to the next picture, or draw |
| Training | start, stop and compare runs; train on a set that was labelled here |
| Models | every model since 2023. One model's page: how far it sees each prop, in which water, what it makes up, what it missed, what it learnt from, beside any other |
| The exam | real pools no model has learnt from, picture by picture; any model asked on the spot |
| The chip | the Hailo-8: rates, contexts, what 8 bits cost, does it fit |
| Holding on | the lock, XFeat, trackers and flow: what each rung holds and costs |
| YOLO to Hailo | every step with its command, its gain and its trap |

**How to use it, in order of what people want to do:** [.claude/context/galena-guide.md](../.claude/context/galena-guide.md), also under **How to use** in the app.

How a box is best made was measured on 60 props of each kind of the exam (2026-12-26): a touch in the middle gives a good box (IoU over 0.7) for 73 % of the drums, 70 % of the
flares, 55 % of the orange flares and 33 % of the gates, in 30 ms. A gate's middle is water: there our own model proposes, and a hand draws what it missed.

It runs on the machine that has the data and shows it to the owner's own devices only. Nothing is sent anywhere. A public page is another thing, and each item on
it is approved first. The app reads what the tools below leave; it has no memory of its own. No library, no build: `app/web` is what the browser gets.

# The ledger

```bash
galena/ledger.py                                         # how many entries, by front and state
galena/ledger.py new speed "What was found, in one sentence"     # the next number's file, with its questions
galena/ledger.py --check                                 # what is wrong with it, in words
```

| file | what it holds |
|---|---|
| `ledger/fronts.yaml` | the fourteen fronts: the question, how it works, why, how it moved, what is open |
| `ledger/first.yaml` | entries 1 to 182 in one line each; their text is `measured-bars.md`, which is closed |
| `ledger/entries/NNN-*.md` | every entry from 183 on: front, state, where, day, the sentence, `moved` for its picture, then the text |
| `ledger/firmware.yaml` | the revisions of Hengla in plain words |
| `ledger/stacks.yaml` | the stack before beside this one, only what was measured or can be counted |

An entry says one of five things of itself: in use, not taken, taken back, replaced, open. What was wrong stays.

# From a film of the pool to a detector on the chip

Everything that makes a detector is in this folder. Each step is one file, runs by itself, and has a
`--self-test`. The data never goes into git: it is under `$ARATI_DATA` (default `~/arati_data`).

```
 films, public sets ──► label.py ──► review.py ──► pack.py ──► fill.py ──► train.py ──► judge.py ──► chip.py ──► vehicle
                        boxes from    a person      one small   props a      one recipe   pools no     the same    hailo_compile.sh
                        two models    answers the   set, no     set forgot   after        model has    pools in
                        and a track   doubtful      copies      to mark      another      seen         8 bits
                                                                              └── app/serve.py: watch it in a browser
```

## The day's own pool, the same day

The footage of this morning is worth more than any public set. From the film to a model:

```bash
galena/from_run.py RUN_FOLDER --out ~/arati_data/datasets/runs/today          # a recorded run as pictures with everything known at each
galena/label.py film.mkv --out ~/arati_data/datasets/labelled/today --model BEST.pt      # boxes and tracks
galena/review.py ~/arati_data/datasets/labelled/today                                    # localhost:8790, one key a prop
galena/pack.py --out ~/arati_data/training/packs/today --day ~/arati_data/datasets/labelled/today
galena/train.py day --pack ~/arati_data/training/packs/today --set weights=BEST.pt       # on top of our best model
galena/judge.py ~/arati_data/training/runs/day_today/weights/best.pt                     # no worse in the other pools
```

`label.py` keeps a prop only when it is followed through the film, so one bad frame makes no label. What it
cannot decide goes to `review.py`, where a person judges each prop once, not once a picture.

## The files

| file | what it does |
|---|---|
| `fetch.py`, `open_sets.txt` | the public sets, by name. Needs a Roboflow key; a signed-in browser does as well |
| `mix.yaml` | every source, and what its own class names mean here. Decided by looking: "flare" is the orange flare in most sets, and the glare of a car lamp in one |
| `pack.py` | one training set out of all of them, 640 px, no near-copies, nothing that looks like an exam picture |
| `fill.py` | a set that marks only the blue drum teaches that the red one is water: finds what was not marked, or takes the picture out |
| `recipes.yaml`, `train.py` | the settings, each recipe asking one question; one training after another |
| `gpu.py` | the one way onto the card: one job at a time, and the laptop cooled while it runs. A script of one's own: `python3 galena/gpu.py python3 mine.py` |
| `water.py` | the same picture in another pool's water, for a recipe that asks for it |
| `sets.yaml`, `judge.py` | the exam: real pools no model saw. AP, props found, false boxes a picture, the orange flare told from the others |
| `exam.py`, `audit.py` | the exam's lock, and a page of every label the models dispute, to be settled by looking |
| `trial.py`, `trials/` | a fair comparison of two settings, or none |
| `chip.py` | the exam in the Hailo-8's 8 bits, on this machine, with no chip |
| `hue.py` | which colour a flare or a drum is. The detector only finds it |
| `from_run.py` | a recorded run (Recording tab: `training`) as pictures, each with depth, lean, turn rates, motors, speeds, boxes, the map and the mission's line at that instant |
| `label.py`, `review.py` | boxes for a new film, and a page to put them right |
| `card.py` | a card for every model: its props, the pictures and boxes of each, where they came from, who drew the boxes, the water. Nothing in a weights file is run |
| `app/` | Galena's own pages, above |

## What to believe

The curve of a run is measured on pictures like the ones it learnt from, and flatters it. Only `judge.py`
compares models. An exam set is never trained on, not even a copy of one of its pictures from another
team's set; the packer checks. When a model is chosen, a last run may take the exam sets in as well: it
cannot be judged any more, and should be the better for them.

## Rules, each broken once

These cost results in December 2026. `trial.py` and `judge.py` refuse most of them now; `--self-test` breaks each and sees it refused.

| what happened | the rule |
|---|---|
| YOLO26 was "compared" with a YOLOv8 that had a head start of five passes | one difference an arm, the same start, the same passes, two seeds, the arms taking turns |
| `optimizer: auto` took AdamW for one length of run and MuSGD for another | nothing is left on `auto` |
| 123 exam pictures wore the labels of other pictures, and every score was wrong | the exam is audited by looking (`audit.py`), then locked (`exam.lock`): a score says which exam it was sat on |
| 0.01 AP was called better | a score has a range: whole scenes are drawn again, not pictures, and models are compared on the same scenes |
| the "best" weights were judged, picked by pictures out of the films it learnt from | the last weights are judged |
| one picture in ten called empty held a prop | a set is gone through by `fill.py` before anything learns from it, and what it cannot settle is left out |

**The first trial by these rules** (`trials/family.yaml`, exam 88402235ff): YOLO26s is worse than YOLOv8s by 0.029 AP (0.010 to 0.049), by the same amount with both seeds.
Until then it had looked like a tie. 
On the exam that counts now (aceefad127) it is 0.857 and 0.847 against 0.857 and 0.879.
A better answer is a new trial, not a feeling.

A trial: write the question and the arms in `trials/NAME.yaml`, then

```bash
galena/trial.py NAME --check        # is it fair?
galena/trial.py NAME                # hours; it can be stopped and goes on where it was
galena/trial.py NAME --verdict
```

Two habits that cost a day each: check what a class **shows** before mapping its name, and check that a
label file holds boxes: teams mix boxes and outlines, and an outline read as a box is a wrong box.
