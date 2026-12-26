---
front: board
state: open
where: sim
day: 2026-12-26
says: 'SURFACE stopped just under the water when the depth zero was 12 cm too deep. Aiming past zero ends at the surface 10 times in 10'
moved: 
- {title: Surfaced, unit: of 10, better: higher, points: [[aiming at zero, 3], [aiming past it, 10]]}
---
**Asked.** A final gives points for surfacing, and the simulated hull sometimes stayed just below. The depth zero is taken at arming and can be off by the hull's own height.

**How.** The whole firmware on the simulated hull, the zero set 12 cm too deep, ten times each. The firmware now aims 15 cm past zero and stops when the hull rises no further.

**Found.** 3 of 10 before, 10 of 10 after. The firmware's own desk test fails without the change.

**Open:** revision 33 is on the firmware's main and not on a board. In water the first thing to watch is that the thrusters do not suck air.
