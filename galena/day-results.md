# The one-day loop: all runs

Generated from the results file of the runs (not in git) by a short script on 2026-12-26. One row per run and arm: `new` (the trained model) and `averaged` (old and new weights at half and half). The shipped model is on the same run pictures, one row per pool. Misses: props with no box at IoU 0.5 at threshold 0.3; far = a box under a tenth of the picture high. Wrong boxes a picture: score 0.3 or more, on the run pictures and on the empty water. Other pools: IoU 0.5 share on the two pools not trained on. Human seconds: the cost model of ledger 194 for the morning film. Training seconds: on the laptop card.

Labels: `ceiling` = perfect labels; `ours` = detector with a person on the unsure boxes; `draw` = `ours`, and the person also draws every prop with no box (8 s each).

| fold | labels | recipe | seed | arm | far misses | other misses | wrong a run picture | wrong a empty picture | other pools IoU 0.5 | human s | training s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| another_team | ceiling | base | 0 | new | 5 | 20 | 0.3889 | 0.6237 | 0.995 | 0.0 | 47.0 |
| another_team | ceiling | base | 0 | averaged | 5 | 43 | 0.3194 | 0.5054 | 0.959 | 0.0 | 47.0 |
| another_team | ceiling | base | 1 | new | 4 | 22 | 0.4236 | 0.5591 | 0.993 | 0.0 | 49.4 |
| another_team | ceiling | base | 1 | averaged | 5 | 43 | 0.375 | 0.5269 | 0.961 | 0.0 | 49.4 |
| another_team | draw | base | 0 | new | 5 | 19 | 0.3958 | 0.5914 | 0.995 | 1805.0 | 228.6 |
| another_team | draw | base | 0 | averaged | 5 | 43 | 0.3681 | 0.5054 | 0.954 | 1805.0 | 228.6 |
| another_team | draw | base | 1 | new | 5 | 19 | 0.4653 | 0.5914 | 0.993 | 1805.0 | 163.7 |
| another_team | draw | base | 1 | averaged | 5 | 44 | 0.3889 | 0.5161 | 0.951 | 1805.0 | 163.7 |
| another_team | ours | base | 0 | new | 5 | 51 | 0.1875 | 0.4624 | 0.939 | 237.0 | 76.8 |
| another_team | ours | base | 0 | averaged | 5 | 53 | 0.3333 | 0.4946 | 0.913 | 237.0 | 76.8 |
| another_team | ours | empty150 | 0 | new | 5 | 50 | 0.1597 | 0.4731 | 0.92 | 237.0 | 153.3 |
| another_team | ours | empty150 | 0 | averaged | 5 | 53 | 0.3194 | 0.4839 | 0.898 | 237.0 | 153.3 |
| another_team | ours | gentle | 0 | new | 5 | 55 | 0.3611 | 0.5806 | 0.932 | 237.0 | 174.6 |
| another_team | ours | gentle | 0 | averaged | 6 | 57 | 0.4792 | 0.5591 | 0.9 | 237.0 | 174.6 |
| another_team | ours | base | 1 | new | 5 | 53 | 0.1597 | 0.4731 | 0.891 | 237.0 | 132.3 |
| another_team | ours | base | 1 | averaged | 5 | 53 | 0.3194 | 0.4839 | 0.888 | 237.0 | 132.3 |
| another_team | ours | empty150 | 1 | new | 5 | 53 | 0.1597 | 0.4839 | 0.898 | 237.0 | 152.6 |
| another_team | ours | empty150 | 1 | averaged | 5 | 54 | 0.2917 | 0.4839 | 0.893 | 237.0 | 152.6 |
| another_team | ours | gentle | 1 | new | 5 | 53 | 0.3264 | 0.5054 | 0.925 | 237.0 | 190.9 |
| another_team | ours | gentle | 1 | averaged | 5 | 58 | 0.4583 | 0.5376 | 0.898 | 237.0 | 190.9 |
| arena | ceiling | base | 0 | new | 0 | 1 | 0.1517 | 0.5806 | 0.536 | 0.0 | 70.4 |
| arena | ceiling | base | 0 | averaged | 0 | 1 | 0.1379 | 0.5161 | 0.522 | 0.0 | 70.4 |
| arena | ceiling | base | 1 | new | 0 | 0 | 0.1379 | 0.5376 | 0.528 | 0.0 | 45.6 |
| arena | ceiling | base | 1 | averaged | 0 | 1 | 0.1379 | 0.5054 | 0.522 | 0.0 | 45.6 |
| arena | draw | base | 0 | new | 0 | 0 | 0.1517 | 0.6344 | 0.536 | 279.0 | 167.8 |
| arena | draw | base | 0 | averaged | 0 | 1 | 0.1448 | 0.5591 | 0.526 | 279.0 | 167.8 |
| arena | draw | base | 1 | new | 0 | 1 | 0.1379 | 0.6022 | 0.52 | 279.0 | 198.5 |
| arena | draw | base | 1 | averaged | 0 | 1 | 0.1448 | 0.5376 | 0.524 | 279.0 | 198.5 |
| arena | ours | base | 0 | new | 0 | 0 | 0.1379 | 0.5806 | 0.536 | 183.0 | 84.9 |
| arena | ours | base | 0 | averaged | 0 | 1 | 0.1379 | 0.5054 | 0.524 | 183.0 | 84.9 |
| arena | ours | empty150 | 0 | new | 0 | 0 | 0.1241 | 0.6882 | 0.536 | 183.0 | 106.4 |
| arena | ours | empty150 | 0 | averaged | 0 | 1 | 0.1379 | 0.5806 | 0.522 | 183.0 | 106.4 |
| arena | ours | gentle | 0 | new | 0 | 1 | 0.1655 | 0.7097 | 0.52 | 183.0 | 203.0 |
| arena | ours | gentle | 0 | averaged | 0 | 1 | 0.1586 | 0.6237 | 0.514 | 183.0 | 203.0 |
| arena | ours | base | 1 | new | 0 | 1 | 0.1034 | 0.5269 | 0.516 | 183.0 | 80.9 |
| arena | ours | base | 1 | averaged | 0 | 1 | 0.131 | 0.5054 | 0.52 | 183.0 | 80.9 |
| arena | ours | empty150 | 1 | new | 0 | 0 | 0.1172 | 0.6129 | 0.526 | 183.0 | 189.1 |
| arena | ours | empty150 | 1 | averaged | 0 | 1 | 0.1379 | 0.5699 | 0.52 | 183.0 | 189.1 |
| arena | ours | gentle | 1 | new | 0 | 1 | 0.1862 | 0.7312 | 0.526 | 183.0 | 208.0 |
| arena | ours | gentle | 1 | averaged | 0 | 1 | 0.1724 | 0.6237 | 0.516 | 183.0 | 208.0 |
| nhq_gate_flare | ceiling | base | 0 | new | 0 | 0 | 0.0889 | 0.5161 | 0.643 | 0.0 | 46.2 |
| nhq_gate_flare | ceiling | base | 0 | averaged | 0 | 0 | 0.1333 | 0.5161 | 0.648 | 0.0 | 46.2 |
| nhq_gate_flare | ceiling | base | 1 | new | 0 | 0 | 0.0889 | 0.4516 | 0.648 | 0.0 | 53.2 |
| nhq_gate_flare | ceiling | base | 1 | averaged | 0 | 0 | 0.1333 | 0.4731 | 0.648 | 0.0 | 53.2 |
| nhq_gate_flare | draw | base | 0 | new | 0 | 0 | 0.0889 | 0.5269 | 0.646 | 82.0 | 102.6 |
| nhq_gate_flare | draw | base | 0 | averaged | 0 | 0 | 0.1333 | 0.5161 | 0.648 | 82.0 | 102.6 |
| nhq_gate_flare | draw | base | 1 | new | 0 | 0 | 0.0889 | 0.4516 | 0.649 | 82.0 | 202.9 |
| nhq_gate_flare | draw | base | 1 | averaged | 0 | 0 | 0.1333 | 0.4731 | 0.648 | 82.0 | 202.9 |
| nhq_gate_flare | ours | base | 0 | new | 0 | 0 | 0.0889 | 0.4409 | 0.641 | 50.0 | 49.8 |
| nhq_gate_flare | ours | base | 0 | averaged | 0 | 1 | 0.1333 | 0.4624 | 0.646 | 50.0 | 49.8 |
| nhq_gate_flare | ours | empty150 | 0 | new | 0 | 1 | 0.0889 | 0.3656 | 0.646 | 50.0 | 96.1 |
| nhq_gate_flare | ours | empty150 | 0 | averaged | 0 | 1 | 0.1333 | 0.4624 | 0.646 | 50.0 | 96.1 |
| nhq_gate_flare | ours | gentle | 0 | new | 0 | 1 | 0.1333 | 0.6667 | 0.652 | 50.0 | 136.9 |
| nhq_gate_flare | ours | gentle | 0 | averaged | 0 | 1 | 0.1333 | 0.5914 | 0.649 | 50.0 | 136.9 |
| nhq_gate_flare | ours | base | 1 | new | 0 | 1 | 0.0889 | 0.3763 | 0.646 | 50.0 | 60.4 |
| nhq_gate_flare | ours | base | 1 | averaged | 0 | 1 | 0.1333 | 0.4516 | 0.647 | 50.0 | 60.4 |
| nhq_gate_flare | ours | empty150 | 1 | new | 0 | 1 | 0.0889 | 0.3333 | 0.647 | 50.0 | 83.3 |
| nhq_gate_flare | ours | empty150 | 1 | averaged | 0 | 1 | 0.1333 | 0.4409 | 0.647 | 50.0 | 83.3 |
| nhq_gate_flare | ours | gentle | 1 | new | 0 | 1 | 0.1333 | 0.6989 | 0.659 | 50.0 | 126.2 |
| nhq_gate_flare | ours | gentle | 1 | averaged | 0 | 1 | 0.1333 | 0.5806 | 0.65 | 50.0 | 126.2 |

Shipped model, same run pictures (one row per pool):

| fold | far misses | other misses | wrong a run picture | wrong a empty picture | other pools IoU 0.5 |
|---|---|---|---|---|---|
| another_team | 6 | 61 | 0.5278 | 0.4946 | 0.883 |
| arena | 0 | 1 | 0.1448 | 0.4946 | 0.506 |
| nhq_gate_flare | 0 | 1 | 0.1556 | 0.4946 | 0.642 |
