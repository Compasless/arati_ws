# Galena: how to use it

This page is for the person who sits down with Galena and wants one thing done. The pages are described in
[galena.md](galena.md); this is the way through them. The same text is in the app under **How to use**.

## Open it

```bash
galena/app/serve.py                    # this machine only: http://localhost:8792
galena/app/serve.py --tailnet          # also on the owner's Tailscale address
galena/app/serve.py --lan              # also on the local network address, for the team in the room
```

The team's copy runs on the team's PC, always on. Run `galena/homie.sh status`: it prints the address to open, the Tailscale one
first. The address is not written in this guide, because the guide is public. Nothing answers from the open internet: each request is
checked for its address before it is read. The local-network address needs a firewall rule on the team's PC; `homie.sh status` says
whether that port is open.

**Which machine can do what.** The laptop has the model library and the card: it can look at a film, make pictures of it, train and
judge. The team's PC has none of that yet (no torch): the page says so before a button is pressed, and then the team's PC does the rest: the ledger,
jobs, checks, the export, the log, and the bench on pictures that are already in a set. The page shows a line in red when a button
cannot run on the machine you are on.
The public copy is https://compasless.github.io/arati_ws/galena/ and holds only what the repository already shows.

## What each page is for

| page | for |
|---|---|
| Overview | where Arati is, in the order a run uses it |
| The ledger | a measured number, with its entry; any word finds it |
| Firmware, Defects | what the board's revisions taught, and what was wrong in the code |
| What it sees | how far the model sees each prop, and how often it makes one up |
| Any film | one film through one model; a set of its different moments |
| Holding on, The chip | the lock and trackers; the Hailo-8's rates and what 8 bits cost |
| Pictures | every set, the bench where boxes are put right, and the jobs given to people |
| Training | start, follow, stop and compare trainings |
| Models | one card per model: its props, its water, its exam result |
| The exam | real pools no model learnt from, picture by picture |
| YOLO to Hailo | every step from a trained model to the chip |

## Twelve things people want to do

1. **See how a model does.** Models: open its card. Lit cells say how far each prop is seen, a metre a cell. The exam
   then shows its misses for the same model.
2. **Compare two.** Models: two cards, judged on the same exam. Training: tick up to four runs. The exam decides, not the curve.
3. **Find the pictures it gets wrong.** The exam: *Missed* (a prop it did not see) or *Made up* (a box over nothing).
   Narrow by prop, by distance, by pool. Press a picture to ask any model about it.
4. **Label a film.** Any film: choose the film and a model, *Look at it*. When it is done, *Make pictures of it*. The set
   appears under Pictures with the model's boxes as proposals.
5. **Give a labelling job to a person and check it.** Pictures: type your name in *you are*, then under *jobs* a person's
   name and *Give this set*. Progress shows as labelled pictures out of all. Another person opens the job and presses
   *I checked it*. The person who labelled cannot check their own work; the name is compared without its capitals.
6. **Start and follow a training.** Training: *Train a model*, choose the recipe and the pictures, name the run, and write
   your name. The curve moves every few seconds. Stop takes two presses; the last weights stay.
7. **Check a set, as a second person.** Pictures: type your name in *you are*, open the set and press *Check this set*. Every
   picture is in a strip with its boxes: arrows move, `o` says it is right, `w` says a box is wrong. Each verdict is kept with your
   name. You cannot check a job you labelled yourself, but you can check the set.
8. **Export a set as a pack.** Pictures: open the set, type a name for the pack and press *Export as a pack*. The pack is a folder
   under `galena/exports` with links to the pictures, a copy of each label, and `manifest.csv`: who labelled each picture, who checked
   it, and the verdict. Nothing is copied from the library.
9. **Look up a measurement.** The ledger: a few words, such as *exposure* or *caustics*. Press an entry for its whole text.
10. **Add one.** In the repository: `galena/ledger.py new FRONT "the sentence"`. FRONT is one of the keys below. It makes the next numbered
    file. Fill its header and its text, then `galena/ledger.py --check`. A number needs a reference, or the guard refuses it.
    Keys: `light` cameras and light, `eyes` knowing a prop, `hold` not losing it, `chip` the computer, `speed` how fast it swims,
    `place` where it is, `mission` the mission, `link` the wire and the clock, `board` the board and its firmware, `push` thrusters and
    power, `hull` the hull, `water` in the water, `show` seeing it work, `method` how we know.
11. **Run a model on a clip.** Any film: pick the model and the clip, *Look at it*.
12. **See what the chip does.** The chip: the measured rates, and what the 8-bit version costs, each with where it is written down.

## The bench, keys first

Pictures, then a set, then a picture opens the bench.

| key | does |
|---|---|
| 1 to 9 | pick a prop |
| drag | draw a box (always) |
| Tab | the next box; x takes the selected one away; z goes back |
| Left, Right | the picture before or after; the boxes are saved on the way, without waiting |
| t, b, q, c | touch (SAM draws what is under the point), draw, ask our model, carry the boxes of the picture before |
| s | save now |
| Escape | save and close |

An unlabelled picture after a labelled one starts with the boxes of the one before, carried by optical flow (CPU, a few milliseconds). They are proposals: move what moved, delete what is gone, draw what is new, then save.

A save is sent and the next picture opens at once. The server answered in about 200 ms per save in our measurement, so the
wait between pictures went from about 220 ms to about 40 ms (30 real pictures, median, server side). That is not a
measurement of a person's seconds per picture: that needs someone at the bench with a watch.

## What protects it, and what does not

- Only this machine, the local network and the Tailscale network get an answer. Anything else is refused before it is read.
- A change needs the page's key, which another site open in the same browser cannot read.
- A training needs a person's name and is logged under it, because it holds the card for hours.
- Every save, job, check and training is a line in `who.jsonl` with the name and the time. The file is local.
- The app deletes nothing. It can stop a training, and it can overwrite a label, keeping the old one dated under
  `before_galena`.
- **Not protected:** the name is typed, not proved. Anyone allowed onto the network can put a wrong name on a label, start a
  training or stop one. The log says who was typed, not who was there.

## Where the data is

Galena reads `$ARATI_DATA` (default `~/arati_data`). Its own log, jobs and runs are under `galena/`. Nothing is sent
anywhere. On the team's PC the data stays on it.
