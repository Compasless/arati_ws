---
front: eyes
state: tried
where: laptop
day: 2026-12-27
says: 'One click on the first picture of each scene with a basket, followed by SAM 2.1 both ways, finds all 15 orange baskets of the octagon clip, with 2 false tracks'
moved:
- {title: "Orange baskets found, octagon clip, 36 usable pictures, one click a scene (10 clicks), SAM 2.1 small followed both ways", unit: share of baskets, better: higher, bar: 0.9, points: [["proposals followed (ledger 210)", 0.067], ["one click a scene", 1.0]], ref: 210}
- {title: "False tracks a picture, same run", unit: boxes a picture, better: lower, points: [["proposals followed (ledger 210)", 0.528], ["one click a scene", 0.056]], ref: 210}
- {title: "Person's seconds a minute of film, one click a scene, 1 s a scene, 2 s a click or delete", unit: seconds a minute, better: lower, points: [["one click a scene", 13.1], ["proposals followed (ledger 210)", 21.7]], ref: 210}
---
**Asked.** For a prop no model knows, is one click on a scene, followed through it by SAM 2.1 both ways, enough?

**Mark.** As ledger 210: 0.9 recall. Written after the run, as the mark of 209 was. The test chooses the picture to click from the truth (the first picture of each scene that has a basket), so it is the best case for one click; a real person chooses the picture by looking.

**How.** As ledger 210: the same clip, scenes, chunks of 120, SAM 2.1 small on the laptop card, the same 36 usable pictures and 15 baskets. The clicks are the baskets on the chosen picture; the tracks run forward and backward within the chunk.

**Found.** 15 of 15 baskets found (1.00). 2 false tracks over the 36 pictures (0.056 a picture). 10 clicks, one per scene with a basket. 2 deletes. Person time 13.1 s a minute of film at 1 s a scene, 2 s a click, 2 s a delete. Three attempts on the Homie card for this variant were killed when the GPU host restarted its container; none finished, so only the laptop numbers exist.

**So.** One click a scene reaches the mark on this clip, and it costs far less than drawing. Not yet: one clip, one prop, boxes from the truth as clicks (a person's boxes are rougher), and the octagon is not known to be the prop the owner means. The next steps are a second clip and a person's own clicks.
