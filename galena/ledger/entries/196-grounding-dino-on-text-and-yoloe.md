---
front: eyes
state: tried
where: laptop
day: 2026-12-26
says: 'Grounding DINO on text, and YOLOE on one checked picture per pool, find almost none of our props at the right place'
moved:
- {title: Props with a box of IoU 0.5 or more, the same 104 pictures and 156 props, unit: share of props, better: higher, bar: 0.85, points: [["Grounding DINO tiny, text, best threshold", 0.127], ["YOLOE-11s, one exemplar per pool, best threshold", 0.103], ["our detector, threshold 0.3", 0.66]], ref: 196}
---
**Asked.** Do the open-vocabulary models find what our detector misses, on the same pictures as the proposer comparison (entry 194)? Grounding DINO tiny with a fixed prompt set (a gate, a red flare, a yellow flare, a blue flare, an orange flare, a red drum, a blue drum), from its official repository (Apache-2.0, safetensors). YOLOE-11s-seg with a visual prompt: one picture per pool outside the measured subset, its trusted boxes as the prompt, the picture given as the reference image.

**How.** The same cost model, the same halves, the threshold chosen on one half. Grounding DINO ran on the GPU at 0.6 s a picture; YOLOE at 0.1 s a picture. Two bugs were found and fixed on the way, and both runs were repeated: Grounding DINO's labels are phrases such as "a gate", and the visual prompt has to name the exemplar as its reference image. Without that, the exemplar's boxes land on the wrong frame.

**Found.** Grounding DINO gets 0.13 at IoU 0.5 at its best threshold (0.05), and then 81 wrong boxes a picture; above 0.1 it finds almost nothing. YOLOE with its visual prompt gets 0.10 at IoU 0.5 at threshold 0.1, with 0.7 wrong boxes a picture. Our detector gets 0.66. Neither finds the props that fill the picture or the far flares better than our detector does: they are worse on all of them in this measurement.

**So.** Neither is a proposer for Galena. One exemplar per pool does not carry across a pool. Not measured yet: YOLO-World, Grounding DINO with more prompts, and SAM 3, which waits for the owner's approval on its Hugging Face page.
