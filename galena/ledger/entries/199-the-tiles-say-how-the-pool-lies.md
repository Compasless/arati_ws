---
front: place
state: kept
where: sim
day: 2026-12-27
says: "The pool's own tiles say which way it lies, to 0.2 degrees, so a hull put down crooked no longer turns its map"
moved:
- {title: 'Ends inside the Surfacing Square, on a map half a metre off and a hull laid 3.5 degrees crooked, on paper', unit: times in 100, better: higher, points: [['turned by the props it saw', 28], ['by the tiles', 41]]}
---
**Asked.** A final starts with a hull that hands put into the water, and hands are a few degrees off. A thing 28 m away is then looked for 3 m beside its place. Can something on board say which way the pool lies?

**The board's compass, taken on the deck: not shown.** After turns by hand its heading came back to a true edge within 3.5 degrees rms (measured-bars 109), as much as the error it would remove. It waits for the board.

**The tiles.** They are laid square to the walls, and the bottom camera reads their direction twice a second already. Together with the board's heading at the same instant that is the pool's direction, but for a quarter turn, and hands do know the quarter. Marks written first: of the directions said, 95 in 100 within 1 degree, none more than 3 off.

| hovering 5 s near the start, up to 10 degrees crooked | said | worst |
|---|---|---|
| tiles, five waters, two depths | 60 of 60 | 0.15 degrees |
| long bricks, even light | 12 of 12 | 0.17 |
| mosaic, from 1.0 m, even light | 5 of 5 | 0.01 |
| mosaic from 0.6 m, bricks or mosaic in hard sunlight | 0 of 39 | silent |
| creased sheets, crumpled cloth, a smooth sheet | 0 of 60 | silent |
| **by a lane line instead** | 1 of 96 | 3.2: not taken |

**On real pictures: only that it does not lie.** On our film from the bottom of the RoboSub 2026 pool, a floor without joints, it answered once in 334 looks, 1.4 degrees from the lane line beside it. A real floor with big tiles, seen by our own camera, is still to come.

**A mistake on the way.** The first run over four floors gave the same numbers for three of them, to the last digit: the simulator had kept the first floor. Only one process a floor is a test.

`arati_control/pool_direction.py`, scored by `tools/score_direction.py` of arati_sim, the square by `tools/studies/the_square_by_a_map_from_the_deck.py`.
