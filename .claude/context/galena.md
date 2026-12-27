# Galena: Arati's ledger

Galena is the record of what Arati is known to do. It holds every measurement from the light in a camera to the water behind a
thruster, with what became of each one: kept, not taken, taken back, replaced or still open. It also holds the workshop in which
the vehicle's detectors are made, from the films of the pool to the chip. The name is Bose's: the galena crystal of 1901, the first
semiconductor to sense what no eye can.

The folder is `galena/` at the top of the repository. Its own page is [galena/README.md](../../galena/README.md). This chapter says what is
there, and how to read, write and use it. It does not repeat the numbers. Each number is in the ledger, with its entry.

## What it is, in one sentence each

- **The ledger** (`galena/ledger/`): 224 entries, as `ledger.py` counts them. Entries 1 to 182 are indexed in `first.yaml` (224 rows), with their text in
  `measured-bars.md`. Entries from 183 on are files in `ledger/entries/`.
- **The fronts** (`ledger/fronts.yaml`): fourteen fronts, in the order a run uses them, each with its question, how it works, why it
  is this way, how it moved, and what is still open.
- **The firmware** (`ledger/firmware.yaml`): what each revision of the board's firmware taught it.
- **The stacks** (`ledger/stacks.yaml`): the stack before this one, beside this one, only what was measured or can be counted.
- **The workshop** (`galena/*.py`): the scripts that make a detector from a film, one file a step, each with a `--self-test`.
- **The app** (`galena/app/`): the pages a browser reads. It has no memory of its own: it shows what the tools above leave.

## The fourteen fronts

The fronts are the questions Arati answers on the way from light to thrust. The order is the order of a run.

| key | front | the question it answers |
|---|---|---|
| `light` | Cameras and light | what reaches the glass, and when |
| `eyes` | Knowing a prop | what is in the picture, and from how far it is known |
| `hold` | Not losing it | what happens in the second when the detector sees nothing |
| `chip` | The computer | is there time for all of it at once |
| `speed` | How fast it swims | how the hull's speed is known |
| `place` | Where it is | where the hull is in the pool |
| `mission` | The mission | what the mission decides, and in what order |
| `link` | The wire and the clock | when things happened, and how the wire carries them |
| `board` | The board and its firmware | what the board does with a command |
| `push` | Thrusters and power | what the thrusters push, and on what power |
| `hull` | The hull | what the body does in the water |
| `water` | In the water | what the water changes |
| `show` | Seeing it work | what was seen working, and where |
| `method` | How we know | the rules every measurement follows |

## Its pages

| page | what it answers |
|---|---|
| Overview | the fronts in order, each with its question and its number; the stack before beside this one |
| A front | how it works, why this way, how it moved, what is not known yet, everything measured there |
| The ledger | every entry in a sentence, by front, by state, by where it was measured; any word finds it |
| Firmware | what each revision of the board taught it |
| Defects | what was wrong in the code, and what put it right |
| What it sees | what the vehicle's model sees, from how far, how often it makes something up |
| Any film | any film of the library through any model |
| Pictures | every set. The bench: touch a prop and SAM 2.1 draws its box, or ask our own model |
| Training | start, stop and compare runs; train on a set that was labelled here |
| Models | every model since 2023, one page each: how far it sees each prop, in which water, what it makes up |
| The exam | real pools no model has learnt from, picture by picture |
| The chip | the Hailo-8: rates, contexts, what 8 bits cost, whether it fits |
| Holding on | the lock, XFeat, trackers and flow: what each rung holds and costs |
| YOLO to Hailo | every step from a model to the chip, with its command, its gain and its trap |

## How to open it

```bash
galena/app/serve.py                  # http://localhost:8792 on this machine
galena/app/serve.py --tailnet        # also on this machine's Tailscale address, for your own devices only
```

Galena reads the data where it is: `$ARATI_DATA`, which defaults to `~/arati_data`. Nothing is sent anywhere. The public copy of its
pages is a separate thing: each item is approved before it is published, and the folder `docs/galena/` is that copy.

## How an entry is written

```bash
galena/ledger.py                                          # how many entries, by front and state
galena/ledger.py new speed "What was found, in one sentence"   # the next number's file, with its questions
galena/ledger.py --check                                  # what is wrong with it, in words
```

An entry is a file in `ledger/entries/`, named with its number: `NNN-short-words.md`. Its header holds `front`, `state`, `where`
(measured on `footage`, `laptop`, `sim`, `bench`, `kutum` or `paper`, as the entries use them), `day`, the one sentence in `says`, and `moved`: the list of the
numbers that moved, each with its unit, which way is better, and its bar. Its text follows the header.

The state words in `ledger.py` are **in use**, **not taken**, **taken back**, **replaced** and **open**. The first 182 entries use the
short forms `kept`, `tried`, `back`, `old` and `open`, which mean the same things. What was wrong stays in the ledger, marked as taken back
or replaced. Nothing is deleted.

**Rule:** a number without a reference, either a ledger entry or a page of this repository, is not allowed. `test/test_the_ledger_is_whole.py`
refuses one.

A simulated result is written with `where: sim`, and a result from footage with `where: footage`. The entries keep that split.

## From a film of the pool to a detector on the chip

Everything that makes a detector is in `galena/`. Each step is one file and has a `--self-test`. The data never goes into git: it is under
`$ARATI_DATA`.

```bash
galena/from_run.py RUN_FOLDER --out ~/arati_data/datasets/runs/today         # a recorded run as pictures, each with what was known then
galena/label.py film.mkv --out ~/arati_data/datasets/labelled/today --model BEST.pt   # boxes and tracks
galena/review.py ~/arati_data/datasets/labelled/today                        # a page on localhost:8790: one key a prop
galena/pack.py --out ~/arati_data/training/packs/today --day ~/arati_data/datasets/labelled/today
galena/train.py day --pack ~/arati_data/training/packs/today --set weights=BEST.pt   # on top of our best model
galena/judge.py ~/arati_data/training/runs/day_today/weights/best.pt         # is it no worse in the other pools?
galena/chip.py ~/arati_data/training/runs/day_today/weights/best.pt --names NAME.yaml   # the same exam in 8 bits
```

- `label.py` keeps a prop only when it is followed through the film, so one bad frame makes no label. What it cannot decide goes to
  `review.py`, where a person judges each prop once, not once a picture.
- `pack.py` makes one training set from all the sources, with no near-copies, and nothing that looks like an exam picture.
- `train.py` runs a recipe from `recipes.yaml`. `--set KEY=VALUE` changes one setting for a trial. The recipe `day` is the one for a
  day's own footage.
- `judge.py` is the only place models are compared. An exam set is never trained on. Its last run may take the exam sets in only once
  a model has been chosen, because after that it cannot be judged.
- `chip.py` runs the exam in the chip's 8-bit arithmetic, on this machine, without the chip.

The steps that run for a long time are in `trial.py`: write the question and its arms in `trials/NAME.yaml`, then `trial.py NAME --check`
(is it fair?), `trial.py NAME` (it takes hours, and can be stopped and resumed), and `trial.py NAME --verdict`.

## The rules, each one broken once

These are in `galena/README.md`. Each cost a result in December 2026.

| what happened | the rule now |
|---|---|
| a new model was compared with an older one that had a head start | one difference an arm, the same start, the same passes, two seeds, the arms taking turns |
| an optimiser setting took one choice for one length of run and another for the next | no setting is left on `auto` |
| exam pictures wore the labels of other pictures, so every score was wrong | the exam is audited by looking, then locked; a score says which exam it was sat on |
| a difference of 0.01 AP was called better | a score has a range, and models are compared on the same scenes |
| the "best" weights were judged on pictures they had learnt from | the last weights are judged |
| a picture called empty held a prop | a set is gone through by `fill.py` before anything learns from it |

The first trial by these rules (`trials/family.yaml`) found no gain for YOLO26s over YOLOv8s at the same size: AP 0.857 and 0.879 against 0.857 and 0.847, two seeds each, their ranges over one another.

## Where the models are

A model is one file set with one stem: `<stem>.pt` for development, `<stem>.hef` for the chip, and `<stem>.yaml` beside them. The sidecar
names the classes the model emits, and carries an `about:` line that says what it was trained on. A model without its sidecar reads as
an empty allowlist. The shipped weights are development harnesses. The finals' detector is `gate_flare_drum_ball_v8s_dec26`, which
`measured-bars` section 178 knew as `sauvc_v8s` until 2026-12-26. Names say what a model finds, and models carry their own record.

To put a model on the vehicle, see [perception/model-pipeline.md](perception/model-pipeline.md).

## The main site

The front page of the site links to Galena in one paragraph, and the Galena folder is published at
https://compasless.github.io/arati_ws/galena/. The public copy is a snapshot: the tools above are the source.
