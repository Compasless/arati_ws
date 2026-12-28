---
front: eyes
state: tried
where: footage
day: 2026-12-28
says: "One detector for the gate, the flares, the drums and the square sees the square well and loses flares, so the finals keep two"
moved:
- {title: 'Surfacing square, AP50, drawn', unit: AP, better: higher, points: [['the second detector', 0.965], ['one for all', 0.983]]}
- {title: 'Flares in a real pool (NHQ), AP50', unit: AP, better: higher, points: [['the finals'' detector', 0.701], ['one for all', 0.575]]}
- {title: 'Flares in the arena, AP50', unit: AP, better: higher, points: [['the finals'' detector', 0.956], ['one for all', 0.927]]}
---
**Asked** by the owner: why a second detector? The finals fly one for the gate, the flares and the drums, and change to another for the square after the last flare.

**How.** The square's outputs were put into the finals' detector and trained on 842 squares and the old pictures together: once the last layers alone, once all of it at a small rate. The bar was written first: no real pool's flares down by more than 0.02, squares at 0.945 or better.

**Found.** The last layers alone never learnt the square well enough (0.772). All of it did (0.983), and lost flares: 0.029 in the arena, 0.126 in the one real pool with thin poles. Three flares are 60 points and the square is 20.

**So** two stay, one at a time: the change costs one switch after the last flare. One seed, and squares that are all drawn.
