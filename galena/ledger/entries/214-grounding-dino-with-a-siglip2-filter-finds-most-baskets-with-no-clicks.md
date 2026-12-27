---
front: eyes
state: tried
where: laptop
day: 2026-12-27
says: 'Grounding DINO tiny on the words orange basket, filtered by SigLIP2 crops, finds 13 of 15 baskets of the octagon clip with no clicks, at 0.14 false boxes a picture'
moved:
- {title: "Orange baskets found, octagon clip, 36 usable pictures, Grounding DINO tiny (text only) then SigLIP2 filter, score 0.1", unit: share of baskets, better: higher, points: [["Grounding DINO + SigLIP2 filter, score 0.1", 0.867], ["one SAM click a scene (ledger 211)", 1.0], ["YOLOE one visual prompt (ledger 212)", 0.857]], ref: 213}
- {title: "False boxes a picture, same run", unit: boxes a picture, better: lower, points: [["Grounding DINO + SigLIP2 filter, score 0.1", 0.139], ["Grounding DINO alone, score 0.1", 6.667]], ref: 213}
---
**Asked.** Can an open-vocabulary detector, with a second model as a filter, find a basket with no clicks at all?

**How.** Grounding DINO tiny from the earlier study's local weights, prompt `orange basket.`, run in the venv with transformers. Each raw box is cropped and scored by SigLIP2 (`ViT-B-32-SigLIP2-256`, cached): positive phrases "an orange plastic basket" and "an orange laundry basket with holes" against seven named negatives (water, pool floor, black mesh, bottle, pink tube, white pipe, shadow). A box is kept at SigLIP2 score 0.5 or more. Thresholds 0.05, 0.1, 0.2 all reported. The same 36 pictures and 15 baskets as ledger 210 and 210.

**Found.** Grounding DINO alone finds 15 of 15 at every threshold, and 2.5 to 15.6 false boxes a picture: its main false boxes are orange bottles. With the filter: 13 of 15 at 0.05 and 0.1 (0.87), 12 of 15 at 0.2, and 0.11 to 0.22 false boxes a picture. The contact sheet (`step3/octagon/sheet_gdino_raw.jpg`, private) was looked at: the bottles are the look-alike the filter has to remove.

**Caveat.** The negative names and the thresholds were chosen after looking at this clip, on the pictures they are scored on. This is not a held-out measurement, and only one clip has been tested.

**So.** The strongest automatic option so far on this clip: no clicks, 13 of 15, and 0.14 false a picture. It is below one SAM click a scene (ledger 211) and needs a held-out clip before it can be called a proposer.
