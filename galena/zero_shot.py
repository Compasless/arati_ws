#!/usr/bin/env python3
"""Open-vocabulary proposers, measured on the same pictures as galena/study_labelling.py, into the same cache.

    galena/zero_shot.py gdino            # Grounding DINO tiny, text prompts (run with the transformers environment)
    galena/zero_shot.py yoloe_visual     # YOLOE-11s-seg, one checked picture per pool as the visual prompt (training environment)
    galena/zero_shot.py yoloe_text       # YOLOE-11s-seg, text prompts (training environment, needs its CLIP text encoder)

The prompt words are fixed here before any run and are not tuned. The exemplar for a visual prompt is one picture of the
same pool that is not in the measured subset, taken with its trusted boxes: one per pool, its first box of each kind.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'app'))

from common import DATA  # noqa: E402
from study_labelling import key_of, subset  # noqa: E402

WEIGHTS = DATA / 'galena/label-study/weights'
CACHE = DATA / 'galena/label-study/cache.json'
GDINO_TEXT = 'a gate. a red flare. a yellow flare. a blue flare. an orange flare. a red drum. a blue drum.'
KINDS = ['gate', 'flare', 'flare_orange', 'drum']
TEXT_KIND = {'gate': 'gate', 'red flare': 'flare', 'yellow flare': 'flare', 'blue flare': 'flare', 'orange flare': 'flare_orange',
             'red drum': 'drum', 'blue drum': 'drum'}


def load_cache() -> dict:
    f = CACHE
    return json.loads(f.read_text()) if f.exists() else dict(cache={}, seconds_per_picture={}, exam=None, subset=0)


def save(name: str, rows: dict, seconds: float, n: int) -> None:
    data = load_cache()
    data['cache'][name] = rows
    data['seconds_per_picture'][name] = seconds / max(1, n)
    CACHE.write_text(json.dumps(data))


def pool_pictures() -> tuple:
    """The measured subset (path, truth), the pool of each picture, and one exemplar per pool: a picture of that pool outside the
    subset, with its trusted boxes as (kind, box) pairs."""
    from exam import load
    _, pools = load(sealed=False)
    picked = subset(pools)
    chosen = {p for p, _ in picked}
    pool_of, exemplars = {}, {}
    for name, pool in pools.items():
        for path, truth, _ in pool:
            pool_of[str(path)] = name
            if str(path) not in chosen and name not in exemplars and any(key_of(n) for n, _ in truth):
                exemplars[name] = (str(path), [(key_of(n), tuple(b)) for n, b in truth if key_of(n)])
    return picked, pool_of, exemplars


def gdino() -> None:
    import cv2
    import torch
    from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor
    picked, _, _ = pool_pictures()
    path = WEIGHTS / 'gdino'
    proc = AutoProcessor.from_pretrained(path)
    model = AutoModelForZeroShotObjectDetection.from_pretrained(path).eval()
    rows, t = {}, 0.0
    for pic, truth in picked:
        frame = cv2.imread(pic)
        h, w = frame.shape[:2]
        t0 = time.perf_counter()
        inputs = proc(images=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), text=GDINO_TEXT, return_tensors='pt')
        with torch.inference_mode():
            out = model(**inputs)
        res = proc.post_process_grounded_object_detection(out, inputs.input_ids, threshold=0.05, text_threshold=0.05, target_sizes=[(h, w)])[0]
        t += time.perf_counter() - t0
        preds = []
        for box, s, lab in zip(res['boxes'].tolist(), res['scores'].tolist(), res['labels']):
            kind = TEXT_KIND.get(str(lab).strip().lower())
            if kind:
                preds.append((kind, float(s), [v / d for v, d in zip(box, [w, h, w, h])]))
        rows[pic] = dict(preds=[(k, s, [round(v, 5) for v in b]) for k, s, b in preds],
                         truth=[(k, [round(float(v), 5) for v in b]) for k, b in truth])
    save('gdino_tiny_text', rows, t, len(picked))
    print('gdino_tiny_text', len(rows), 'pictures', round(t / max(1, len(picked)), 3), 's a picture', flush=True)


def yoloe(visual: bool) -> None:
    import cv2
    from ultralytics import YOLOE
    picked, pool_of, exemplars = pool_pictures()
    model = YOLOE(str(WEIGHTS / 'yoloe-11s-seg.pt'))
    if not visual:
        raise SystemExit('yoloe_text: run it in the training environment after the text encoder is in place')
    from ultralytics.models.yolo.yoloe import YOLOEVPDetectPredictor
    prompts = {}
    for pool, (ref, boxes_truth) in exemplars.items():
        rh, rw = cv2.imread(ref).shape[:2]
        prompts[pool] = dict(bboxes=np.array([[b[0] * rw, b[1] * rh, b[2] * rw, b[3] * rh] for _, b in boxes_truth], float),
                             cls=np.array([KINDS.index(k) for k, _ in boxes_truth]))
    rows, t = {}, 0.0
    for pic, truth in picked:
        frame = cv2.imread(pic)
        h, w = frame.shape[:2]
        vp = prompts.get(pool_of[pic])
        if vp is None:
            continue
        t0 = time.perf_counter()
        r = model.predict(frame, visual_prompts=vp, predictor=YOLOEVPDetectPredictor, conf=0.05, verbose=False)[0]
        t += time.perf_counter() - t0
        preds = [(KINDS[int(c)], float(s), [float(v) / d for v, d in zip(b, [w, h, w, h])]) for c, s, b in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.cpu().numpy())]
        rows[pic] = dict(preds=[(k, s, [round(v, 5) for v in b]) for k, s, b in preds],
                         truth=[(k, [round(float(v), 5) for v in b]) for k, b in truth])
    save('yoloe11s_visual', rows, t, len(rows))
    print('yoloe11s_visual', len(rows), 'pictures', flush=True)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'gdino':
        gdino()
    elif mode in ('yoloe_visual', 'yoloe_text'):
        yoloe(mode == 'yoloe_visual')
    else:
        raise SystemExit(__doc__)
