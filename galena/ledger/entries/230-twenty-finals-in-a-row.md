---
front: method
state: kept
where: sim
day: 2026-12-28
says: "Twenty finals in a row, each on an arena never flown with this code: every gate, all sixty flares and every surfacing square; one of them clipped the gate's post"
moved:
- {title: 'Finals with the gate, all three flares and the square', unit: 'of 20', better: higher, bar: 20, points: [['this series', 20]]}
- {title: 'Gates crossed within 0.15 m of the middle', unit: 'of 20', better: higher, bar: 19, points: [['this series', 19]]}
---
**Asked** by the owner: finals in a row, nothing given. No radio, so nobody tells the order of the flares; no dropper; a map as good as somebody's eye from the deck.

**How.** `sauvc_full` on arenas 180 to 199, one attempt each, none left out. Arati with the pole reader off (entry 229), the firmware whose turns hold their point (srot #293), the detectors `gate_flare_drum_ball_v8s_dec26` and, for the square, `..._square_v8s_dec27`. The simulated referee scores; the true track says how near things were.

**Found.**

| | |
|---|---|
| points, without the 60 for an order nobody told | middle 112.6, least 105.8, most 118.2 |
| time | middle 486 s of 900, most 647 s |
| off the gate's middle | 19 of 20 within 9 cm; arena 193: **52 cm, and the post was touched** |
| nearest to the orange flare's middle | 0.69 m, never touched |
| turns on the spot, how far off | worst 0.27 m, for 0.49 in the series before |

In arena 193 the board took itself to be 1 cm off the middle: it kept its line, and the place it had of the gate was wrong. The gate was met 30 degrees aside, where its range reads short (an open task).

**What it does not say.** This is simulated water. The surfacing square was learnt from drawn pictures alone and no camera has seen a real one. Three of the twenty hit the flares in the order drawn by luck; those 60 points are in no number here. The drums earn nothing without a dropper.
