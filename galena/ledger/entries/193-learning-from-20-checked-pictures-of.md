---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'Learning from 20 checked pictures of one film cut the human work by 4 to 6 %, not the half the mark asked for'
moved:
- {title: Human seconds a finished picture, on the same test pictures, shipped against after 20 checks, unit: s a picture, better: lower, points: [["shipped, split 0", 2.14], ["after 20 checks, split 0", 2.02], ["shipped, split 1", 2.23], ["after 20 checks, split 1", 2.15]], ref: 193}
---
**Asked.** Does checking a few pictures of a film, and learning from them, make the rest of that film need less human work? The owner asked for it with the pictures on disk and no downloads.

**How.** One film: the exam's nhq_gate_flare, 74 pictures of one pool on one day (2025-05), frames 1 to 239. It is the only set here that is one film with audited boxes. 20 pictures spread evenly over the film were used for training, with 40 pictures of the main pack, from the shipped detector, 30 epochs, first 10 layers frozen, 640 px, two splits. The test pictures are the rest, each at least 60 frames from every checked picture or in another scene. Boxes count right at IoU 0.7 and 0.5; human seconds follow the cost model in galena/fewshot.md (glance 1 s, adjust 3 s, draw 8 s, delete 2 s a wrong box). The shipped model is scored on the same test pictures. The mark, set before the run: human seconds a finished picture at most half of shipped, and no forgetting.

**Found.** The mark failed. Human seconds a picture fell from 2.14 to 2.02 and from 2.23 to 2.15, a 4 to 6 % cut. At IoU 0.5 the film improved from 0.92 to 0.94 in one split and from 0.91 to 0.93 in the other. The other judged pools (arena and another team, not trained on) did not fall: IoU 0.5 was 0.63 and 0.62, against 0.61 shipped. Five checked pictures changed little: 2.04 and 1.94 human seconds a picture, against 2.03 and 2.00 shipped. The shipped model already needs about 2 seconds a picture on this film, so half of that was a large cut to ask for.

**So.** The loop "check 20, learn, propose the rest" is not built; the bench stays as it is. What it bought is no forgetting and a small gain on the film. Not measured: 50 checked pictures (only 11 to 12 would be left to test), and a second film, which this machine does not have as one film with audited boxes.
