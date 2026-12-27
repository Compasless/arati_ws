---
front: eyes
state: tried
where: laptop
day: 2026-12-27
says: 'The shipped detector, run through the film labeller on the nhq film, labels 34 gates and no flares; its flare tracks sit inside gate frames on open water'
moved:
- {title: "Film labeller on the nhq film (practice-may gate_flare.mp4, 1,790 pictures, 55 s), shipped detector v8s_v4_long at 8 pictures a second: pictures looked at and believed tracks", unit: tracks, better: higher, points: [["tracks found", 19], ["believed", 1]], ref: 208}
---
**Asked.** What does the current labelling path give on a real continuous film with no labels of its own: the film labeller (`galena/label.py`, detector at a low score, tracks through the film) with the shipped detector?

**How.** `galena/label.py` on `gate_flare.mp4` (640 by 480, 32 frames a second, 55 s), 8 pictures a second, CPU, the detector `v8s_v4_long/best.pt`. The contact sheet of the 12 first tracks was looked at picture by picture (`contact_tracks_nhq.jpg`, private).

**Found.** 215 pictures looked at, 34 labelled (all gate), 77 in doubt, 19 tracks, 1 believed. No flare was labelled. The flare tracks (18 of the 19) sit inside the frame of a gate, on open water, in the pictures looked at. The one believed track is a gate. Separately: the labelled set `gate_flare_labelled` does not line up with this film by index (its pictures are not the film's frames at the same number), and its best matches are film frames 489 to 498 at a correlation of 0.85 to 0.87, so those labels are not used as truth here.

**So.** On this film the shipped detector's flares are false boxes, and the labeller is right to leave them unlabelled. This is the baseline for the next steps; no mark was set for it. The SAM 2.1 follow of these proposals needs the Homie card, which is held until the coordinator's f1 job is DONE.
