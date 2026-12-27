# Labels by following a prop through the film: the marks (written before the full run)

Written 2026-12-27, before the full measurement of SAM 2.1 video propagation. Measured by
the scripts under `~/arati_data/labels-2026-12-27/prop/` (private; the film is private).

## The film and the judge

The arena film, `finetune1_raw`: 690 pictures, in the order of their numbers. Consecutive
pictures differ by 5.7 grey levels on average (max 36), which fits a film; it is not proven
to be one. Its boxes (perfect labels) are the judge. Arena is an exam pool, so nothing here
is trained on: this measures the labels, not a model.

## The method

A person draws every prop of the first picture (one box each). The video predictor SAM 2.1
small (`sam2.1_s.pt`) follows each one forward through the film. Where a true prop is then
missed (no box at IoU 0.5 on a picture), the person draws it again on that picture, and the
film is followed from there. Every draw is a click. The person is simulated by the true
boxes, as in ledger 201.

## The marks

1. Recall: at least 0.90 of all true boxes on the 690 pictures are found at IoU 0.5 after the
   clicks; at least 0.80 of the far ones (box under 0.1 of the picture's height).
2. Clicks: at most 60 for this film (about 690 pictures of one film of 69 s at 10 fps; per
   3-minute film, at 3 s a click, that is about 3 minutes of clicks).
3. False boxes: at most 0.2 extra masks a picture that match no true box at IoU 0.5 (the
   film has props only, so every extra mask is false or a second box on one prop).

## What would falsify it

If recall after the first draw alone (no clicks on later pictures) is below 0.5, following a
prop is not enough and the clicks on later pictures are the method, not a free extra. If the
film is not a film (pictures in a different order), recall will fall at the cut points, and
that is reported as the cause.
