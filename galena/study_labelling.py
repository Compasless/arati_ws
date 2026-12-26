#!/usr/bin/env python3
"""How much labelling work each way of proposing boxes saves, measured on the exam (pictures no model of ours learnt from).

    galena/study_labelling.py                      # every proposer, the table, and the JSON beside it
    galena/study_labelling.py --only sam_touch     # one of them
    galena/study_labelling.py --self-test

For each proposer and each kind of prop (gate, flare, flare_orange, drum): the share of props with a box of IoU at
least 0.7 and at least 0.5, the wrong boxes per picture, the seconds per picture on this card, and the estimated
human seconds per prop (the costs are in galena/study-labelling.md, written before the run).

Proposers: our detectors (judge.Torch), SAM 2.1 from one touch at each prop's centre (eyes.Sam), and SAM 2.1 tightening
our detector's own boxes. Results go to $ARATI_DATA/galena/label-study/results.json; the pass mark is in study-labelling.md.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'app'))

from common import DATA, RUNS, coarse, orange  # noqa: E402

OUT = DATA / 'galena/label-study'
SCORE_MIN = 0.25                              # a prediction below this is not a box a person would be asked about
COST = dict(glance=1.0, adjust=3.0, draw=8.0, delete=2.0)     # seconds, see study-labelling.md
PROPOSERS = {
    'ours_v8s_dec26': dict(kind='model', weights=DATA / 'build_follow/i/arati_vision/share/arati_vision/models/gate_flare_drum_ball_v8s_dec26.pt'),
    'ours_v8s_v3': dict(kind='model', weights=RUNS / 'runs/v8s_v3/weights/best.pt'),
    'sam_touch': dict(kind='touch'),
    'mix_ours_sam': dict(kind='tighten', weights=DATA / 'build_follow/i/arati_vision/share/arati_vision/models/gate_flare_drum_ball_v8s_dec26.pt'),
}


def key_of(name: str):
    """gate, flare, flare_orange or drum; None for a kind the study does not score (a ball)."""
    k = coarse(name)
    if k == 'flare' and orange(name):
        return 'flare_orange'
    return k if k in ('gate', 'flare', 'drum') else None


def iou(a, b) -> float:
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    i = w * h
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def score_picture(preds: list, truth: list) -> list:
    """Greedy by score: each prediction takes the prop it overlaps most, a prop is taken once.
    Returns rows (kind, matched_iou or None) for every prop and every wrong prediction."""
    rows, taken = [], set()
    for name, s, box in sorted(preds, key=lambda p: -p[1]):
        kind = key_of(name)
        if kind is None or s < SCORE_MIN:
            continue
        best, at = 0.0, None
        for j, (tn, tb) in enumerate(truth):
            if j in taken or key_of(tn) != kind:
                continue
            v = iou(box, tb)
            if v > best:
                best, at = v, j
        if at is not None and best >= 0.5:
            taken.add(at)
            rows.append((kind, best, 'right'))
        else:
            rows.append((kind, None, 'wrong'))
    for j, (tn, _) in enumerate(truth):
        if j not in taken and key_of(tn):
            rows.append((key_of(tn), None, 'missed'))
    return rows


def run_proposer(name: str, spec: dict, pools: dict, size: int = 640) -> dict:
    import cv2
    from judge import Torch
    net = Torch(spec['weights'], size) if 'weights' in spec else None
    sam = None
    if spec['kind'] in ('touch', 'tighten'):
        from eyes import Sam
        sam = Sam()
    rows, pictures, seconds = [], 0, 0.0
    for pool in pools.values():
        for path, truth, _scene in pool:
            frame = cv2.imread(str(path))
            if frame is None:
                continue
            h, w = frame.shape[:2]
            pictures += 1
            t0 = time.perf_counter()
            if spec['kind'] == 'model':
                preds = [(n, s, np.asarray(b, float) / [w, h, w, h]) for n, s, b in net(frame)]
            elif spec['kind'] == 'touch':
                preds = []
                for tn, tb in truth:
                    if key_of(tn) is None:
                        continue
                    cx, cy = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2
                    got = sam({'picture': str(path), 'touch': [cx, cy]}).get('box')
                    if got:
                        preds.append((tn, 1.0, np.asarray(got, float)))
            else:                                         # tighten: ours' boxes, each one as a prompt for SAM
                preds = []
                ours = [(n, s, np.asarray(b, float) / [w, h, w, h]) for n, s, b in net(frame)]
                for n, s, b in ours:
                    if s < SCORE_MIN:
                        continue
                    got = sam({'picture': str(path), 'round': [float(v) for v in b]}).get('box')
                    preds.append((n, s, np.asarray(got if got else b, float)))
            seconds += time.perf_counter() - t0
            rows.extend(score_picture([(n, s, np.asarray(b, float)) for n, s, b in preds], truth))
    return dict(rows=rows, pictures=pictures, seconds=seconds)


def table(results: dict) -> dict:
    out = {}
    for name, r in results.items():
        per = {}
        for kind in ('gate', 'flare', 'flare_orange', 'drum', 'ALL'):
            rs = [x for x in r['rows'] if kind == 'ALL' or x[0] == kind]
            props = [x for x in rs if x[2] in ('right', 'missed')]
            right = [x for x in rs if x[2] == 'right']
            wrong = [x for x in rs if x[2] == 'wrong']
            n = len(props)
            by_iou = lambda t: sum(1 for x in right if x[1] >= t)                      # noqa: E731
            cost = sum(COST['glance'] if x[1] >= .7 else COST['adjust'] for x in right)
            cost += sum(COST['draw'] for x in rs if x[2] == 'missed') + COST['delete'] * len(wrong)
            per[kind] = dict(props=n, iou07=round(by_iou(.7) / n, 3) if n else None, iou05=round(by_iou(.5) / n, 3) if n else None,
                             wrong_per_picture=round(len(wrong) / r['pictures'], 3), s_per_picture=round(r['seconds'] / r['pictures'], 3),
                             human_s_per_prop=round(cost / n, 2) if n else None)
        out[name] = per
    return out


def markdown(tab: dict) -> str:
    lines = ['| proposer | prop | props | IoU 0.7 | IoU 0.5 | wrong a picture | s a picture | human s a prop |', '|---|---|---|---|---|---|---|---|']
    for name, per in tab.items():
        for kind, v in per.items():
            lines.append(f"| {name} | {kind} | {v['props']} | {v['iou07']} | {v['iou05']} | {v['wrong_per_picture']} | {v['s_per_picture']} | {v['human_s_per_prop']} |")
    return '\n'.join(lines)


def self_test() -> int:
    truth = [('flare_orange', (.1, .1, .3, .5)), ('gate', (.5, .5, .9, .9))]
    rows = score_picture([('flare_orange', .9, np.array([.1, .1, .3, .5])), ('drum', .8, np.array([0, 0, .1, .1]))], truth)
    ok = ('flare_orange', 1.0, 'right') in [(k, round(i, 1) if i else i, s) for k, i, s in rows] and ('gate', None, 'missed') in rows and ('drum', None, 'wrong') in rows
    ok = ok and round(iou([0, 0, 1, 1], [0, 0, .5, 1]), 3) == .5
    print('self-test', 'ok' if ok else f'FAIL {rows}')
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', action='append', default=[])
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    from exam import load
    exam, pools = load(sealed=False)
    names = a.only or list(PROPOSERS)
    results = {}
    for n in names:
        print(f'running {n} on {sum(len(p) for p in pools.values())} pictures', flush=True)
        results[n] = run_proposer(n, PROPOSERS[n], pools)
    tab = table(results)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'results.json').write_text(json.dumps(dict(exam=exam, table=tab, cost=COST, score_min=SCORE_MIN), indent=1))
    print(markdown(tab))
    return 0


if __name__ == '__main__':
    sys.exit(main())
