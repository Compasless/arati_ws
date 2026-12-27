---
front: mission
state: kept
where: sim
day: 2026-12-27
says: "A flare was there to be hit when it filled the picture just before the bow: true of 45 hits in 45, and of neither place where none stood"
moved:
- {title: 'Tallest the flare stood in the picture in the last 5 seconds', unit: share of its height, better: higher, bar: 0.8, points: [['the least of 45 true hits', 0.9], ['a place with no flare', 0.65], ['another', 0.0]], compare: true}
---
**Asked.** The board feels a flare on a light foot in 1 of 24 hits (entry 197). Once the mission went on content from a place 9.6 m from the flare. Is there one sure sign that costs no time?

**Tried first, and not taken: many small signs weighed together.** The bearing of the last box, the bump, the turn, the drop in speed: sure of 4 true hits in 43.

**The sign.** A pole of 0.8 m, 1 m before the lens, fills 0.82 of our picture's height. In the recordings of 16 finals 45 flares were truly gone into, 42 of 43 with their middle within 8 cm of the hull's: every one had filled at least 0.90 in the last five seconds. At the two places where nothing stood it was 0.65 and nothing.

**So** `vision.touch` is true only when the thing filled 0.8 of the picture on the way in. Else the place is struck off the map, the board forgets it, and the flare is looked for again. When it was there, nothing is lost: no look back, no second pass.

**What it does not say:** that the ball fell. In every simulated hit it did. And two false places are few: the mark comes from the size of the pole, not from them. A detector that goes blind close up would cost a second pass, not the points.

`arati_control/seen.py` `tallest`, `vision_dsl.BEFORE_THE_BOW`.
