---
front: eyes
state: tried
where: footage
day: 2026-12-27
says: 'On a real pool clip one click a scene finds all 18 gates but only 1 of 8 yellow flares, with no false tracks'
moved:
- {title: "Yellow flares found, real pool clip (NHQ, 7 May 2025, 113 s), 30 pictures held out, one click a scene, SAM 2.1 small both ways", unit: share of flares, better: higher, points: [["one click a scene", 0.125]], ref: 215}
- {title: "Gates found, same clip and pictures", unit: share of gates, better: higher, points: [["one click a scene", 1.0]], ref: 215}
---
**Asked.** Does the one-click method label a real flare, a thin prop that wins points?

**How.** Real clip: `2025-05-07_13.48.44.mkv` from the 2025 practice-may archive, cut to 150 s starting at 30 s, sampled at 8 pictures a second. Thirty pictures spread over the clip, truth drawn by hand on grid sheets (yellow flares and gates), not from any model. The held-out clip is not in any training set. Scored on the 30 pictures: 8 yellow-flare boxes (in pictures 0 to 5 and 9 and 12, of about three distinct flares) and 18 gates. Clicks: one per scene on the chunk's first picture that holds a prop.

**Found.** 19 of 26 boxes found (0.73): all 18 gates, 1 of 8 yellow flares. No false tracks. Eight clicks, three missed props. Person time 14 seconds a minute. The one found flare is the same prop seen in picture 0 and picture 12, not eight separate ones.

**So.** The method does not label the flare the rules score. This is the failure to fix before any flare model is trained from one-click labels. Not tried: a click on each flare separately, a larger SAM, a box instead of a click.
