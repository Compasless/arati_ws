---
front: eyes
state: kept
where: laptop
day: 2026-12-26
says: 'Every picture source is credited: 31 of 41 with a licence stated on its own page, 8 with none, 2 ours'
moved: []
---
**Asked.** Who made each set of pictures we train on, where it is, and under which licence? The owner asked for every source to be credited, with its team or account and a link.

**How.** galena/credit.py reads each set's own files on this machine: its Roboflow export README (the page, the licence the page states), or the SOURCE.md that fetch.py wrote when it took the set. A GitHub set takes its licence from the GitHub API (license null, read 2026-12-26). Nothing is typed in by hand, and no link is made up.

**Found.** 41 sources. 31 have a licence their page states (CC BY 4.0 for most, BY-NC-SA 4.0 for mecatron_2024 and rov, which are non-commercial). 8 are GitHub sources with no licence stated (the SAUVC_yolo repository, by kushagra77). 2 are ours (the simulator and our own films), with no licence claimed. The credits show on the Pictures page of Galena.

**So.** Anything that is trained on and shared later needs its licence read first: mecatron_2024 and rov are non-commercial, and the eight GitHub sources have no licence at all. The owner decides what is used.
