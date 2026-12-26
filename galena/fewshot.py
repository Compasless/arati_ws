#!/usr/bin/env python3
"""Check a few pictures of one film, learn from them, and see whether the rest of the film needs less human work.

    galena/fewshot.py run --n 20 --seed 0      # one training, its test on the film, and the forgetting check
    galena/fewshot.py run --n 0                # the shipped detector as it is (no training)
    galena/fewshot.py report                   # the table, from the results folder

Design and pass mark: galena/fewshot.md (written before the run). One film: the exam's nhq_gate_flare.
Results: $ARATI_DATA/galena/fewshot/results.json (every arm, both seeds).
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import random
import re
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'app'))

from common import DATA, RUNS  # noqa: E402
from study_labelling import key_of, match, summarise  # noqa: E402

OUT = DATA / 'galena/fewshot'
SHIPPED = DATA / 'build_follow/i/arati_vision/share/arati_vision/models/gate_flare_drum_ball_v8s_dec26.pt'
PACK = RUNS / 'packs/v3'
CLASSES = ['gate', 'flare', 'flare_orange', 'drum', 'ball']
GAP = 60
THRESHOLD = 0.3
EPOCHS = 30
PACK_PER_CHECKED = 2


SCENE: dict = {}                    # picture -> the exam's scene (near-duplicate cluster), for the test's "or a scene away" rule


def film_pictures() -> list:
    """(frame, path, truth) for the exam's one film, in frame order."""
    from exam import load
    _, pools = load(sealed=False)
    rows = []
    for path, truth, scene in pools['nhq_gate_flare']:
        frame = int(re.search(r'(\d+)', path.name).group(1))
        SCENE[str(path)] = scene
        rows.append((frame, str(path), [(key_of(n), tuple(b)) for n, b in truth if key_of(n)]))
    return sorted(rows, key=lambda r: (r[0], r[1]))


def other_pools() -> list:
    from exam import load
    _, pools = load(sealed=False)
    return [(str(p), [(key_of(n), tuple(b)) for n, b in t if key_of(n)]) for name in ('arena', 'another_team') for p, t, _ in pools[name]]


def split(film: list, n: int, seed: int) -> tuple:
    """N checked pictures spread evenly over the film's frames. A test picture is one at least GAP frames from every checked picture, or in another scene from it."""
    if n == 0:
        return [], film
    rng = random.Random(seed)
    stride = len(film) / n
    offset = rng.uniform(0, stride) if seed else 0.0
    idx = sorted({min(len(film) - 1, int(offset + k * stride)) for k in range(n)})
    checked = [film[i] for i in idx]
    frames = [c[0] for c in checked]
    test = [f for f in film if f not in checked and all(abs(f[0] - c[0]) >= GAP or SCENE[f[1]] != SCENE[c[1]] for c in checked)]
    return checked, test


def _write_label(path: pathlib.Path, truth) -> None:
    rows = []
    for kind, (x0, y0, x1, y1) in truth:
        if kind in CLASSES:
            rows.append(f'{CLASSES.index(kind)} {(x0 + x1) / 2:.6f} {(y0 + y1) / 2:.6f} {x1 - x0:.6f} {y1 - y0:.6f}')
    path.write_text(''.join(r + '\n' for r in rows))


def build_set(checked: list, seed: int, folder: pathlib.Path) -> pathlib.Path:
    """The checked pictures with their trusted boxes, and PACK_PER_CHECKED x N random main-pack pictures, as one training folder."""
    import cv2  # noqa: F401
    for part in ('train', 'val'):
        (folder / 'images' / part).mkdir(parents=True, exist_ok=True)
        (folder / 'labels' / part).mkdir(parents=True, exist_ok=True)
    for k, (_, path, truth) in enumerate(checked):
        stem = f'film_{k:03d}'
        os.symlink(path, folder / 'images/train' / f'{stem}.png') if not (folder / 'images/train' / f'{stem}.png').exists() else None
        _write_label(folder / 'labels/train' / f'{stem}.txt', truth)
    pack = sorted((PACK / 'images/train').glob('*.jpg'))
    random.Random(seed).shuffle(pack)
    for k, img in enumerate(pack[:PACK_PER_CHECKED * len(checked)]):
        lab = PACK / 'labels/train' / f'{img.stem}.txt'
        stem = f'pack_{k:04d}'
        os.symlink(img, folder / 'images/train' / f'{stem}.jpg')
        (folder / 'labels/train' / f'{stem}.txt').write_text(lab.read_text() if lab.exists() else '')
    # validation is the checked pictures themselves: nothing is selected by it (val=False), it only has to exist
    for p in (folder / 'images/train').iterdir():
        if p.name.startswith('film_'):
            os.symlink(p.resolve(), folder / 'images/val' / p.name)
            os.symlink((folder / 'labels/train' / p.stem).with_suffix('.txt').resolve(), folder / 'labels/val' / f'{p.stem}.txt')
    (folder / 'data.yaml').write_text(f'path: {folder}\ntrain: images/train\nval: images/val\nnames:\n' + ''.join(f'  {i}: {c}\n' for i, c in enumerate(CLASSES)))
    return folder / 'data.yaml'


def train(n: int, seed: int) -> pathlib.Path:
    from ultralytics import YOLO
    film = film_pictures()
    checked, _ = split(film, n, seed)
    folder = OUT / f'work/n{n}_s{seed}'
    if folder.exists():
        import shutil
        shutil.rmtree(folder)
    data = build_set(checked, seed, folder)
    net = YOLO(str(SHIPPED))
    net.train(data=str(data), epochs=EPOCHS, imgsz=640, batch=8, workers=2, freeze=10, optimizer='SGD', lr0=0.001, val=False,
              plots=False, project=str(folder / 'runs'), name='ft', exist_ok=True, seed=seed, verbose=False, amp=True, patience=0)
    return folder / 'runs/ft/weights/last.pt'


def predict(weights, paths: list) -> dict:
    import cv2
    from ultralytics import YOLO
    net = YOLO(str(weights))
    out = {}
    for path in paths:
        frame = cv2.imread(path)
        if frame is None:
            continue
        h, w = frame.shape[:2]
        r = net.predict(frame, conf=0.05, imgsz=640, verbose=False)[0]
        out[path] = [(CLASSES[int(c)], float(s), [float(v) for v in (np.asarray(b, float) / [w, h, w, h])]) for c, s, b in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.cpu().numpy())]
    return out


def score_arm(preds: dict, truth_of: dict, seconds: float) -> dict:
    rows = []
    for path, plist in preds.items():
        pl = [(key_of(n) or n, s, np.asarray(b)) for n, s, b in plist if s >= THRESHOLD and key_of(n)]
        rows.extend(match(pl, truth_of[path]))
    return summarise(rows, len(preds), seconds)


def run(n: int, seed: int) -> dict:
    film = film_pictures()
    checked, test = split(film, n, seed)
    truth_of = {p: t for _, p, t in film}
    weights = SHIPPED if n == 0 else train(n, seed)
    t0 = time.perf_counter()
    test_preds = predict(weights, [p for _, p, _ in test])
    secs = (time.perf_counter() - t0) / max(1, len(test))
    tests = {p: t for _, p, t in test}
    film_score = score_arm(test_preds, tests, secs) if test else None
    forget = None
    if n in (0, 5, 20, 50):
        other = other_pools()
        op = predict(weights, [p for p, _ in other])
        ot = {p: t for p, t in other}
        forget = score_arm(op, ot, 0.0)['ALL']
    return dict(n=n, seed=seed, checked=len(checked), test=len(test), film=film_score, forgetting=forget, weights=str(weights))


def sam_arms(n: int, seed: int) -> dict:
    """Two arms that use SAM 2.1 on the test pictures: `carry` takes the nearest checked picture's trusted boxes as prompts;
    `sam_ft` tightens the fine-tuned model's own boxes. Both are image prompts, not video propagation."""
    import cv2
    from eyes import Sam
    film = film_pictures()
    checked, test = split(film, n, seed)
    sam = Sam()
    weights = OUT / f'work/n{n}_s{seed}/runs/ft/weights/last.pt'
    own = predict(weights, [p for _, p, _ in test])
    carry, tighten = {}, {}
    for frame, path, _ in test:
        h, w = cv2.imread(path).shape[:2]
        near = min(checked, key=lambda c: (abs(c[0] - frame), c[1]))
        boxes = [(k, b) for k, b in near[2]]
        preds = []
        for kind, b in boxes:
            got = sam({'picture': path, 'round': list(b)}).get('box')
            preds.append((kind, 1.0, np.asarray(got if got else b, float)))
        carry[path] = [(k, s_, list(map(float, b))) for k, s_, b in preds]
        mine = []
        for name, s_, b in own[path]:
            if s_ < THRESHOLD:
                continue
            got = sam({'picture': path, 'round': b}).get('box')
            mine.append((name, s_, list(got if got else b)))
        tighten[path] = mine
    truth_of = {p: t for _, p, t in test}
    secs = 0.0
    return dict(carry=score_arm({p: [(k, s_, b) for k, s_, b in v] for p, v in carry.items()}, truth_of, secs),
                sam_ft=score_arm(tighten, truth_of, secs))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['run', 'report', 'sam', 'base'])
    ap.add_argument('--n', type=int, default=0)
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    res_file = OUT / 'results.json'
    if a.mode == 'run':
        res = json.loads(res_file.read_text()) if res_file.exists() else {}
        r = run(a.n, a.seed)
        res[f'n{a.n}_s{a.seed}'] = r
        res_file.write_text(json.dumps(res, indent=1))
        print(json.dumps({k: r[k] for k in ('n', 'seed', 'checked', 'test')}), (r['film'] or {}).get('ALL'), r['forgetting'])
    elif a.mode == 'base':
        res = json.loads(res_file.read_text())
        film = film_pictures()
        _, test = split(film, a.n, a.seed)
        preds = predict(SHIPPED, [p for _, p, _ in test])
        res[f'n{a.n}_s{a.seed}']['shipped_same_test'] = score_arm(preds, {p: t for _, p, t in test}, 0.0)['ALL']
        res_file.write_text(json.dumps(res, indent=1))
        print('base', a.n, a.seed, res[f'n{a.n}_s{a.seed}']['shipped_same_test'])
    elif a.mode == 'sam':
        res = json.loads(res_file.read_text())
        res[f'n{a.n}_s{a.seed}'].update(sam_arms(a.n, a.seed))
        res_file.write_text(json.dumps(res, indent=1))
        print('sam', a.n, a.seed, {k: res[f'n{a.n}_s{a.seed}'][k]['ALL'] for k in ('carry', 'sam_ft')})
    else:
        res = json.loads(res_file.read_text())
        for k, r in res.items():
            f = r['film']['ALL'] if r['film'] else {}
            print(k, 'checked', r['checked'], 'test', r['test'], 'iou07', f.get('iou07'), 'iou05', f.get('iou05'),
                  'wrong/pic', f.get('wrong_per_picture'), 'human s/pic', f.get('human_s_per_picture'), 'forget05', (r['forgetting'] or {}).get('iou05'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
