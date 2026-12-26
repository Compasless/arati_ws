---
front: method
state: back
where: sim
day: 2026-12-26
says: 'The simulator could build one board out of two firmwares, and nobody could see it. An evening of comparisons was void'
moved: []
---
**What happened.** The build decides by the dates of files. Changing from one firmware folder to another left old parts standing, so the simulated board flew a mixture of revisions 32 and 33.
One run crashed; the others looked like results.

**So** a build now carries the fingerprint of everything it was made of, and starts anew when that changes (arati_sim #18). Every comparison of the two revisions made before 20:56 that evening
is void, the good ones too. And two flights never share the computer: that happened as well.
