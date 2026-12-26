#!/usr/bin/env python3
"""How much labelling work each way of proposing boxes saves, measured on the exam (pictures no model of ours learnt from).

    galena/study_labelling.py run        # every proposer on the fixed subset, raw answers cached
    galena/study_labelling.py table      # the table, from the cache: thresholds chosen on one half, reported on the other
    galena/study_labelling.py --self-test

Design (the pass mark was written before any number existed; the findings are ledger entry 193):
  * one fixed subset: 150 exam pictures, stratified by the kinds in the picture and how far off the nearest prop
    stands, drawn with a fixed seed; the same pictures for every proposer;
  * each model proposer's score threshold is chosen on half of the pictures (by a hash of the file name) and
    reported on the other half; touches have no threshold;
  * two touches per prop: at the true centre (optimistic), and jittered by 15 % of the box (and for a gate, on a
    post, not on the water between them); both are reported;
  * wrong boxes per picture, and human seconds per picture as well as per prop.

Proposers: our two detectors, YOLOE-11s-seg and YOLO-World-s with text prompts (Ultralytics official weights),
SAM 2.1 from a touch, and the mix (our detector's boxes, each tightened by SAM 2.1 from its own box).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
import sys
import time
import zlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'app'))

from common import DATA, RUNS, coarse, orange  # noqa: E402

OUT = DATA / 'galena/label-study'
SUBSET = 150
SEED = 0
THRESHOLDS = [round(x, 2) for x in np.arange(0.05, 0.96, 0.05)]
COST = dict(glance=1.0, adjust=3.0, draw=8.0, delete=2.0)          # seconds: the cost model of ledger entry 193
VOCAB = {'gate': 'gate', 'red flare': 'flare', 'yellow flare': 'flare', 'blue flare': 'flare', 'orange flare': 'flare_orange',
         'red drum': 'drum', 'blue drum': 'drum'}
WEIGHTS = DATA / 'galena/label-study/weights'
OURS = DATA / 'build_follow/i/arati_vision/share/arati_vision/models/gate_flare_drum_ball_v8s_dec26.pt'
PROPOSERS = ['ours_v8s_dec26', 'ours_v8s_v3', 'yoloe11s_text', 'yolo_world_s_text', 'sam_touch_centre', 'sam_touch_jitter', 'mix_ours_sam']


def key_of(name: str):
    """gate, flare, flare_orange or drum; None for a kind the study does not score (a ball)."""
    if name in VOCAB:
        return VOCAB[name]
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


def match(preds: list, truth: list) -> list:
    """preds: (kind, score, box shares) already thresholded. Greedy by score; a prop is taken once.
    Returns rows (kind, iou or None, 'right' | 'wrong' | 'missed')."""
    rows, taken = [], set()
    for kind, s, box in sorted(preds, key=lambda p: -p[1]):
        best, at = 0.0, None
        for j, (tk, tb) in enumerate(truth):
            if j in taken or tk != kind:
                continue
            v = iou(box, tb)
            if v > best:
                best, at = v, j
        if at is not None and best >= 0.5:
            taken.add(at)
            rows.append((kind, best, 'right'))
        else:
            rows.append((kind, None, 'wrong'))
    for j, (tk, _) in enumerate(truth):
        if j not in taken:
            rows.append((tk, None, 'missed'))
    return rows


def truth_of(label_truth: list) -> list:
    """(kind, box) for every prop of a kind the study scores."""
    return [(key_of(n), tuple(b)) for n, b in label_truth if key_of(n)]


def subset(pools: dict) -> list:
    """A fixed stratified sample of SUBSET pictures: strata are the kinds in a picture and how far its nearest prop stands."""
    rows = [(path, truth) for pool in pools.values() for path, truth, _ in pool]
    strata = {}
    for path, truth in rows:
        kinds = tuple(sorted({key_of(n) for n, _ in truth if key_of(n)}))
        tall = max([b[3] - b[1] for _, b in truth] or [0.0])
        far = 'far' if tall < .1 else 'middle' if tall < .3 else 'near'
        strata.setdefault((kinds, far), []).append((str(path), truth))
    rng = random.Random(SEED)
    per = max(1, SUBSET // max(1, len(strata)))
    out = []
    for key in sorted(strata, key=str):
        items = sorted(strata[key])
        rng.shuffle(items)
        out.extend(items[:per])
    rng.shuffle(out)
    return out[:SUBSET]


def half_of(path: str) -> int:
    return zlib.crc32(path.encode()) & 1


def jitter(box, rng, kind: str, gate_post: bool):
    """A touch a person might make: 15 % of the box's size off the centre; a gate's touch lands on a post."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == 'gate' and gate_post:
        return x0 + 0.1 * w, (y0 + y1) / 2
    return (x0 + x1) / 2 + rng.uniform(-.15, .15) * w, (y0 + y1) / 2 + rng.uniform(-.15, .15) * h


def run(only: list) -> dict:
    import cv2
    from exam import load
    from judge import Torch
    exam, pools = load(sealed=False)
    picked = subset(pools)
    rng = random.Random(SEED + 1)
    cache, timing = {}, {}
    nets = {}
    sam = None

    def sam_(q):
        nonlocal sam
        if sam is None:
            from eyes import Sam
            sam = Sam()
        return sam(q)

    for name in only:
        cache[name], t_total = {}, 0.0
        print(f'running {name} on {len(picked)} pictures', flush=True)
        for path, truth in picked:
            tr = truth_of(truth)
            frame = cv2.imread(path)
            if frame is None:
                continue
            h, w = frame.shape[:2]
            t0 = time.perf_counter()
            if name in ('ours_v8s_dec26', 'ours_v8s_v3'):
                if name not in nets:
                    nets[name] = Torch(OURS if name.endswith('dec26') else RUNS / 'runs/v8s_v3/weights/best.pt', 640)
                preds = [(key_of(n), float(s), np.asarray(b, float) / [w, h, w, h]) for n, s, b in nets[name](frame)]
            elif name in ('yoloe11s_text', 'yolo_world_s_text'):
                if name not in nets:
                    from ultralytics import YOLOE, YOLOWorld
                    if name.startswith('yoloe'):
                        m = YOLOE(str(WEIGHTS / 'yoloe-11s-seg.pt'))
                    else:
                        m = YOLOWorld(str(WEIGHTS / 'yolov8s-world.pt'))
                    if name.startswith('yoloe'):
                        m.set_classes(list(VOCAB), m.get_text_pe(list(VOCAB)))
                    else:
                        m.set_classes(list(VOCAB))
                    nets[name] = m
                r = nets[name].predict(frame, conf=0.05, imgsz=640, verbose=False)[0]
                preds = [(VOCAB[list(VOCAB)[int(c)]], float(s), np.asarray(b, float) / [w, h, w, h]) for c, s, b in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.cpu().numpy())]
            elif name.startswith('sam_touch'):
                preds = []
                for kind, b in tr:
                    x, y = jitter(b, rng, kind, gate_post=True) if name.endswith('jitter') else ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
                    got = sam_({'picture': path, 'touch': [x, y]}).get('box')
                    preds.append((kind, 1.0, np.asarray(got if got else [0, 0, 0, 0], float)))
            else:                                               # mix: ours' boxes, each tightened by SAM from its own box
                if 'ours_v8s_dec26' not in nets:
                    nets['ours_v8s_dec26'] = Torch(OURS, 640)
                preds = []
                for n, s, b in nets['ours_v8s_dec26'](frame):
                    if s < .05:
                        continue
                    box = np.asarray(b, float) / [w, h, w, h]
                    got = sam_({'picture': path, 'round': [float(v) for v in box]}).get('box')
                    preds.append((key_of(n), float(s), np.asarray(got if got else box, float)))
            t_total += time.perf_counter() - t0
            cache[name][path] = dict(preds=[(k, s, [round(float(v), 5) for v in np.asarray(b).ravel()]) for k, s, b in preds if k],
                                     truth=[(k, [round(float(v), 5) for v in b]) for k, b in tr])
        timing[name] = t_total / max(1, len(picked))
    return dict(exam=exam, subset=len(picked), seconds_per_picture=timing, cache=cache)


def score(data: dict, name: str, half: int | None, threshold: float | None) -> dict:
    """Metrics for one proposer on one half of the subset (None: all), at a threshold (None: touches)."""
    rows, n_pics = [], 0
    for path, item in data['cache'][name].items():
        if half is not None and half_of(path) != half:
            continue
        n_pics += 1
        preds = [(k, s, np.asarray(b).reshape(-1, 4)[0]) for k, s, b in item['preds'] if threshold is None or s >= threshold]
        truth = [(k, tuple(b)) for k, b in item['truth']]
        rows.extend(match(preds, truth))
    return summarise(rows, n_pics, data['seconds_per_picture'][name])


def summarise(rows: list, pictures: int, seconds: float) -> dict:
    out = {}
    for kind in ('gate', 'flare', 'flare_orange', 'drum', 'ALL'):
        rs = [x for x in rows if kind == 'ALL' or x[0] == kind]
        props = [x for x in rs if x[2] in ('right', 'missed')]
        right = [x for x in rs if x[2] == 'right']
        wrong = [x for x in rs if x[2] == 'wrong']
        n = len(props)
        cost = sum(COST['glance'] if x[1] >= .7 else COST['adjust'] for x in right)
        cost += sum(COST['draw'] for x in rs if x[2] == 'missed') + COST['delete'] * len(wrong)
        out[kind] = dict(props=n,
                         iou07=round(sum(x[1] >= .7 for x in right) / n, 3) if n else None,
                         iou05=round(len(right) / n, 3) if n else None,
                         wrong_per_picture=round(len(wrong) / max(1, pictures), 3),
                         human_s_per_prop=round(cost / n, 2) if n else None,
                         human_s_per_picture=round(cost / max(1, pictures), 2),
                         s_per_picture=round(seconds, 3))
    return out


def choose(data: dict, name: str) -> float | None:
    """The threshold that gives the least human seconds per prop on half A (the other half is for reporting)."""
    if name.startswith('sam_touch'):
        return None
    best, arg = None, THRESHOLDS[0]
    for t in THRESHOLDS:
        v = score(data, name, 0, t)['ALL']['human_s_per_prop']
        if v is not None and (best is None or v < best):
            best, arg = v, t
    return arg


def table(data: dict) -> dict:
    out = {}
    for name in data['cache']:
        t = choose(data, name)
        out[name] = dict(threshold_from_half_a=t, report=score(data, name, 1, t))
    return out


def markdown(tab: dict) -> str:
    lines = ['| proposer | thr (half A) | prop | props | IoU 0.7 | IoU 0.5 | wrong a picture | human s a prop | human s a picture | s a picture |', '|---|---|---|---|---|---|---|---|---|---|']
    for name, v in tab.items():
        for kind, m in v['report'].items():
            if kind == 'flare_orange' and m['props'] == 0:
                continue
            lines.append(f"| {name} | {v['threshold_from_half_a']} | {kind} | {m['props']} | {m['iou07']} | {m['iou05']} | {m['wrong_per_picture']} | {m['human_s_per_prop']} | {m['human_s_per_picture']} | {m['s_per_picture']} |")
    return '\n'.join(lines)


def self_test() -> int:
    truth = [('flare_orange', (.1, .1, .3, .5)), ('gate', (.5, .5, .9, .9))]
    rows = match([('flare_orange', .9, np.array([.1, .1, .3, .5])), ('drum', .8, np.array([0, 0, .1, .1]))], truth)
    ok = ('flare_orange', 1.0, 'right') in [(k, round(i, 1) if i else i, s) for k, i, s in rows] and ('gate', None, 'missed') in rows and ('drum', None, 'wrong') in rows
    ok = ok and round(iou([0, 0, 1, 1], [0, 0, .5, 1]), 3) == .5
    ok = ok and half_of('a') in (0, 1)
    print('self-test', 'ok' if ok else f'FAIL {rows}')
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', nargs='?', choices=['run', 'table'])
    ap.add_argument('--only', action='append', default=[])
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    OUT.mkdir(parents=True, exist_ok=True)
    cache_file = OUT / 'cache.json'
    if a.mode == 'run':
        names = a.only or PROPOSERS
        data = run(names)
        old = json.loads(cache_file.read_text()) if cache_file.exists() else dict(cache={}, seconds_per_picture={})
        old['cache'].update(data['cache'])
        old['seconds_per_picture'].update(data['seconds_per_picture'])
        old['exam'], old['subset'] = data['exam'], data['subset']
        cache_file.write_text(json.dumps(old))
        print('cached', sorted(data['cache']), flush=True)
    else:
        data = json.loads(cache_file.read_text())
        tab = table(data)
        (OUT / 'table.json').write_text(json.dumps(dict(exam=data['exam'], subset=data['subset'], table=tab), indent=1))
        print(markdown(tab))
    return 0


if __name__ == '__main__':
    sys.exit(main())
