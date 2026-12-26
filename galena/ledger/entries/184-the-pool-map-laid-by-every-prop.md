---
front: place
state: open
where: sim
day: 2026-12-26
says: 'A pool map laid by every prop seen puts the surfacing square within 70 cm in 86 of 100, by the last prop alone in 59'
moved: 
- {title: 'The square''s place within 70 cm', unit: 'of 100 drawn finals', better: higher, points: [[by the last prop, 59], [by all of them, 86]]}
---
After the flares and the drums a final swims about 22 m to the Surfacing Square, which nothing on board can see: by the map alone. In eight finals the hull ended 38, 38, 53, 83, 90, 94, 99 and 105 cm from its middle, and the two
furthest got nothing for it. The map was shifted onto the one measured prop seen last, never turned and never stretched, so a bow one degree off at the start or a metre 2 % out is half a metre there.

`arati_control/pool_fit.py` lays it by all of them: shift, turn and stretch together, each prop as sure as its tape and its sighting (and the way swum since) make it, with a start known to 2 degrees and a metre to 3 %. One prop alone still only shifts it.
A prop more than three sigma from what the others say has no word.

| the square's place when the hull gets there, 4000 drawn finals | median | 95 % | within 70 cm |
|---|---|---|---|
| props taped to 5 cm: by the last prop | 61 cm | 141 | 59 % |
| by all of them | **40** | 86 | **86 %** |
| taped to 15 cm: by the last prop | 66 | 145 | 55 % |
| by all of them | **49** | 100 | **76 %** |
| taped to 30 cm: by the last prop | 78 | 168 | 43 % |
| by all of them | **63** | 132 | **57 %** |

Drawn with a bow 1.2 degrees off (1 sigma), a metre 2 % out, a path that wanders 1 % of what is swum. **So tape the props well:** 5 cm instead of 30 is worth as much as the better arithmetic.

**Tried on the same day and taken out:** letting the board aim 10 to 30 cm past zero in SURFACE, because a hull whose sensor was zeroed 3 cm deep ended 2 mm short of showing its back. It brought the hull up 2 mm more with the cascade, 7 mm with the single loop.

**Not shown in flight.** This is a study on drawn finals. In whole simulated finals the square's place was not measurably better.
