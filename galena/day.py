#!/usr/bin/env python3
"""The one-day loop: a short film of the morning makes the next model better, judged on the rest of that pool.

    galena/day.py experiment                  # every fold, both label kinds, both seeds, resumable (results.json)
    galena/day.py run --morning FOLDER --pack PACK --name NAME     # one day: labels from the detector, train, average, judge
    galena/day.py self-test

Design and mark: galena/day.md, written before any run. Real pools only; arati_sim pictures never enter the replay.
Results: $ARATI_DATA/galena/day/results.json. Weights: $ARATI_DATA/galena/day/<fold>_<labels>_s<seed>/.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import random
import re
import shutil
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'app'))

from common import DATA  # noqa: E402
from study_labelling import COST, key_of, match, summarise  # noqa: E402
from zero_shot import truth_kinds  # noqa: E402

OUT = DATA / 'galena/day'
SHIPPED = DATA / 'build_follow/i/arati_vision/share/arati_vision/models/gate_flare_drum_ball_v8s_dec26.pt'
PACK = DATA / 'training/packs/v3'
CLASSES = ['gate', 'flare', 'flare_orange', 'drum', 'ball']
POOLS = ['nhq_gate_flare', 'arena', 'another_team']
THRESHOLD = 0.3
REPLAY_MAIN = 150
REPLAY_EMPTY = 50
EPOCHS = 10
MORNING_SHARE, RUN_FROM = 0.3, 0.4           # the morning is the first 30 %; the run starts at 40 %: the 10 % between is in neither
UNSURE_MARGIN = 0.15
TRACK_MIN = 2
SAM_IOU = 0.7
RECIPES = {                                   # a recipe asks one question against the base: its results are kept under its name
    'base': dict(empty=50, epochs=10, lr=0.001),
    'empty150': dict(empty=150, epochs=10, lr=0.001),          # more empty water in the replay: the drum false boxes
    'gentle': dict(empty=150, epochs=5, lr=0.0005),            # a lower rate and fewer passes: keep the old skill
}


def natural(name: str) -> int:
    m = re.search(r'\d+', name)
    return int(m.group()) if m else 0


def frame_or_index(path: pathlib.Path) -> int:
    return natural(path.name)


def pools_in_time() -> dict:
    """{pool: [(picture, truth)]} in the order of time, for the three pools: the nhq film by its frame numbers, the others by their own numbering."""
    from exam import load
    _, pools = load(sealed=False)
    out = {}
    for name in POOLS:
        if name == 'another_team':     # its names mix several sources: no timeline in them, so the order is the exam's scene clusters
            key = lambda r: (r[2], natural(pathlib.Path(r[0]).name), r[0])     # noqa: E731
        else:
            key = lambda r: (natural(pathlib.Path(r[0]).name), r[0])           # noqa: E731
        rows = sorted(((str(p), truth_kinds(t), scene) for p, t, scene in pools[name]), key=key)
        out[name] = [(p, t) for p, t, _ in rows]
    return out


def empty_pictures() -> list:
    from exam import load
    _, pools = load(sealed=False)
    return [str(p) for p, _, _ in pools['empty_water']]


def cut(rows: list) -> tuple:
    n = len(rows)
    return rows[:int(MORNING_SHARE * n)], rows[int(RUN_FROM * n):]


# --- labels for the morning film ---------------------------------------------------------------------------------------------

def detect(net, paths: list) -> dict:
    import cv2
    out = {}
    for p in paths:
        frame = cv2.imread(p)
        h, w = frame.shape[:2]
        r = net.predict(frame, conf=0.05, imgsz=640, verbose=False)[0]
        out[p] = [(key_of(CLASSES[int(c)]) or CLASSES[int(c)], float(s), (np.asarray(b, float) / [w, h, w, h]).tolist())
                  for c, s, b in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.cpu().numpy())]
    return out


def unsure_boxes(seq: list, found: dict, sam) -> dict:
    """For each morning picture: its boxes at the threshold, each with the reasons it is unsure ([] when it is not)."""
    out = {}
    for i, (p, _) in enumerate(seq):
        neighbours = [seq[j][0] for j in (i - 1, i + 1) if 0 <= j < len(seq)]
        out[p] = []
        for kind, s, b in found[p]:
            if s < THRESHOLD:
                continue
            why = []
            if abs(s - THRESHOLD) < UNSURE_MARGIN:
                why.append(f'score {s:.2f} is near the threshold')
            partner = any(k == kind and iou(b, bb) >= 0.3 for q in neighbours for k, sc, bb in found[q] if sc >= THRESHOLD)
            if not partner:
                why.append('seen in one picture only')
            tight = sam({'picture': p, 'round': [float(v) for v in b]}).get('box')
            if tight and iou(b, tight) < SAM_IOU:
                why.append('SAM 2.1 would move the box a lot')
            out[p].append((kind, s, b, why))
    return out


def iou(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    i = w * h
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def own_labels(seq: list, found: dict, sam) -> tuple:
    """Our detector's labels with a person correcting only the unsure boxes (the truth stands in for the person).
    Returns (labels per picture, human seconds)."""
    flagged = unsure_boxes(seq, found, sam)
    labels, seconds = {}, 0.0
    for p, truth in seq:
        keep, touched = [], False
        for kind, s, b, why in flagged[p]:
            if not why:
                keep.append((kind, b))
                continue
            touched = True
            best = max(((iou(b, tb), tk, tb) for tk, tb in truth if tk == kind), default=(0.0, None, None))
            if best[0] >= 0.5:
                keep.append((kind, best[2]))
                seconds += COST['glance'] if best[0] >= 0.7 else COST['adjust']
            else:
                seconds += COST['delete']
        if touched:
            seconds += COST['glance']
        labels[p] = keep
    return labels, seconds


# --- replay: the main pack, chosen by colour statistics, never a simulator picture ----------------------------------------

def colour_of(path: str) -> np.ndarray:
    import cv2
    im = cv2.imread(path)
    if im is None:
        return np.zeros(6)
    small = cv2.resize(im, (16, 16), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(float)
    return np.concatenate([lab.mean(0), lab.std(0)])


def replay(morning: list, seed: int, empty_count: int = REPLAY_EMPTY) -> tuple:
    """150 real pictures of the main pack nearest in colour statistics to the morning film, and 50 of the empty water."""
    rng = random.Random(seed)
    pool = [p for p in (PACK / 'images/train').glob('*.jpg') if not p.name.startswith('simulator_')]
    empty = [p for p in pool if p.name.startswith('empty_')]
    mains = [p for p in pool if not p.name.startswith('empty_')]
    rng.shuffle(mains)
    mains = mains[:1500]
    rng.shuffle(empty)
    empty = empty[:max(400, empty_count)]
    target = np.mean([colour_of(p) for p in morning], axis=0)
    def near(cands, k):
        scored = sorted(cands, key=lambda p: float(np.linalg.norm(colour_of(str(p)) - target)))
        return scored[:k]
    return near(mains, REPLAY_MAIN), near(empty, empty_count)


# --- the training set and the training ----------------------------------------------------------------------------------

def build_set(morning: list, labels: dict, extra: list, folder: pathlib.Path) -> pathlib.Path:
    if folder.exists():
        shutil.rmtree(folder)
    for part in ('train', 'val'):
        (folder / 'images' / part).mkdir(parents=True)
        (folder / 'labels' / part).mkdir(parents=True)
    for k, (p, _) in enumerate(morning):
        stem = f'morning_{k:04d}'
        os.symlink(p, folder / 'images/train' / f'{stem}.png')
        (folder / 'labels/train' / f'{stem}.txt').write_text(''.join(
            f'{CLASSES.index(kind)} {(b[0] + b[2]) / 2:.6f} {(b[1] + b[3]) / 2:.6f} {b[2] - b[0]:.6f} {b[3] - b[1]:.6f}\n'
            for kind, b in labels[p] if kind in CLASSES))
    for k, img in enumerate(extra):
        stem = f'replay_{k:04d}'
        os.symlink(img, folder / 'images/train' / f'{stem}.jpg')
        lab = PACK / 'labels/train' / f'{img.stem}.txt'
        (folder / 'labels/train' / f'{stem}.txt').write_text(lab.read_text() if lab.exists() else '')
    for p in (folder / 'images/train').iterdir():                       # validation is not used to choose: it only has to exist
        os.symlink(p.resolve(), folder / 'images/val' / p.name)
        lab = folder / 'labels/train' / (p.stem + '.txt')
        os.symlink(lab.resolve(), folder / 'labels/val' / lab.name)
    data = folder / 'data.yaml'
    data.write_text(f'path: {folder}\ntrain: images/train\nval: images/val\nnames:\n' + ''.join(f'  {i}: {c}\n' for i, c in enumerate(CLASSES)))
    return data


def train(data: pathlib.Path, folder: pathlib.Path, seed: int, epochs: int = EPOCHS, lr: float = 0.001) -> tuple:
    import torch
    from ultralytics import YOLO
    began = time.perf_counter()
    net = YOLO(str(SHIPPED))
    net.add_callback('on_train_epoch_end', lambda _trainer: cool())     # the card cools between passes too
    from gpu import at_full_speed
    with at_full_speed():
        net.train(data=str(data), epochs=epochs, imgsz=640, batch=8, workers=2, freeze=10, optimizer='SGD', lr0=lr, val=False,
                  plots=False, cache=False, project=str(folder / 'runs'), name='ft', exist_ok=True, seed=seed, verbose=False, amp=True, patience=0)
    last = folder / 'runs/ft/weights/last.pt'
    seconds = time.perf_counter() - began
    averaged = folder / 'averaged.pt'
    new, old = torch.load(last, weights_only=False), torch.load(SHIPPED, weights_only=False)   # our own checkpoints, written here
    sd, so = new['model'].state_dict(), old['model'].state_dict()
    for k in sd:
        if sd[k].is_floating_point():
            sd[k] = 0.5 * (sd[k] + so[k])
    new['model'].load_state_dict(sd)
    torch.save(new, averaged)
    return last, averaged, seconds


# --- judging ------------------------------------------------------------------------------------------------------------

def predict(weights: pathlib.Path, paths: list) -> dict:
    import cv2
    from ultralytics import YOLO
    net = YOLO(str(weights))
    out = {}
    for p in paths:
        frame = cv2.imread(p)
        h, w = frame.shape[:2]
        r = net.predict(frame, conf=0.05, imgsz=640, verbose=False)[0]
        out[p] = [(key_of(CLASSES[int(c)]) or CLASSES[int(c)], float(s), (np.asarray(b, float) / [w, h, w, h]).tolist())
                  for c, s, b in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.cpu().numpy())]
    return out


def judge_rows(preds: dict, truths: dict) -> list:
    rows = []
    for p, plist in preds.items():
        pl = [(k, s, np.asarray(b)) for k, s, b in plist if s >= THRESHOLD and k]
        rows.extend(match(pl, truths.get(p, [])))
    return rows


def far_misses(preds: dict, truths: dict) -> dict:
    """Gates and flares that no box finds at IoU 0.5 at the threshold, split by distance: a box under 0.1 of the picture's height is far."""
    out = {'far': 0, 'other': 0}
    for p, t in truths.items():
        pl = sorted(((k, s, np.asarray(b)) for k, s, b in preds.get(p, []) if s >= THRESHOLD and k), key=lambda x: -x[1])
        taken = set()
        for kind, _s, b in pl:
            best, at = 0.0, None
            for j, (tk, tb) in enumerate(t):
                if j in taken or tk != kind:
                    continue
                v = iou(b, tb)
                if v > best:
                    best, at = v, j
            if at is not None and best >= 0.5:
                taken.add(at)
        for j, (tk, tb) in enumerate(t):
            if tk in ('gate', 'flare', 'flare_orange') and j not in taken:
                out['far' if (tb[3] - tb[1]) < 0.1 else 'other'] += 1
    return out


def boot_halfwidth(rows_by_pic: dict, times: int = 1000, seed: int = 0) -> float:
    rng = random.Random(seed)
    keys = list(rows_by_pic)
    vals = []
    for _ in range(times):
        sample = [rng.choice(keys) for _ in keys]
        rows = [r for k in sample for r in rows_by_pic[k]]
        props = [r for r in rows if r[2] in ('right', 'missed')]
        right = [r for r in rows if r[2] == 'right' and r[1] >= 0.5]
        vals.append(len(right) / max(1, len(props)))
    return 1.96 * float(np.std(vals))


def judge(fold: str, weights: pathlib.Path, shipped_pred: dict, new_pool: dict, others: dict, empty: list) -> dict:
    """The mark: misses far and near, false boxes, and the other pools' IoU 0.5 against the shipped model's."""
    pred_new = predict(weights, list(new_pool))
    misses_new = far_misses(pred_new, new_pool)
    pred_empty = predict(weights, empty)
    empty_wrong = sum(1 for p in empty for k, s, b in pred_empty.get(p, []) if s >= THRESHOLD) / max(1, len(empty))
    new_wrong = sum(1 for p in new_pool for k, s, b in pred_new.get(p, []) if s >= THRESHOLD and not any(
        iou(b, tb) >= 0.5 and tk == k for tk, tb in new_pool[p])) / max(1, len(new_pool))
    pred_oth = predict(weights, list(others))
    oth_rows = judge_rows(pred_oth, others)
    oth = summarise(oth_rows, len(others), 0.0)['ALL']['iou05']
    return dict(misses_far=misses_new['far'], misses_other=misses_new['other'], wrong_per_picture_run=round(new_wrong, 4),
                wrong_per_picture_empty=round(empty_wrong, 4), other_iou05=oth)


def cool(limit: int = 85) -> None:
    """Wait while the card is above `limit` C: the laptop's card was at 87 C once, and that is the stop line."""
    import subprocess
    while True:
        out = subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()
        try:
            hot = float(out.splitlines()[0])
        except (ValueError, IndexError):
            return
        if hot <= limit:
            return
        print(f'GPU at {hot:.0f} C: waiting', flush=True)
        time.sleep(30)


def run_fold(fold: str, labels: str, seed: int, results: dict, recipe: str = 'base') -> None:
    """One fold: the new pool is `fold`; the morning labelled `labels` ('ceiling' or 'ours'); two seeds handled by the caller."""
    from ultralytics import YOLO
    cfg = RECIPES[recipe]
    key = f'{fold}_{labels}_s{seed}' + ('' if recipe == 'base' else f'_{recipe}')
    if key in results:
        return
    cool()
    pools = pools_in_time()
    morning, run = cut(pools[fold])
    others = {p: t for q in POOLS if q != fold for p, t in cut(pools[q])[1]}
    empty = empty_pictures()
    folder = OUT / key
    folder.mkdir(parents=True, exist_ok=True)
    if labels == 'ceiling':
        lab = {p: t for p, t in morning}
        seconds = 0.0
    else:
        net = YOLO(str(SHIPPED))
        from eyes import Sam
        sam_net = Sam()
        found = detect(net, [p for p, _ in morning])
        lab, seconds = own_labels(morning, found, sam_net)
        if labels == 'draw':                       # the person also draws every prop that has no box after the check (8 s each)
            for p, t in morning:
                for tk, tb in t:
                    if not any(k == tk and iou(b, tb) >= 0.5 for k, b in lab[p]):
                        lab[p].append((tk, tb))
                        seconds += COST['draw']
    picks_main, picks_empty = replay([p for p, _ in morning], seed, cfg['empty'])
    data = build_set(morning, lab, picks_main + picks_empty, folder)
    last, averaged, train_s = train(data, folder, seed, cfg['epochs'], cfg['lr'])
    base = predict(SHIPPED, [p for p, _ in run])
    res = dict(fold=fold, labels=labels, seed=seed, recipe=recipe, morning=len(morning), run=len(run), human_s=round(seconds, 1),
               train_s=round(train_s, 1), shipped=judge(fold, SHIPPED, base, dict(run), others, empty))
    res['new'] = judge(fold, last, base, dict(run), others, empty)
    res['averaged'] = judge(fold, averaged, base, dict(run), others, empty)
    results[key] = res
    (OUT / 'results.json').write_text(json.dumps(results, indent=1, default=float))


def experiment(kinds=('ceiling', 'ours'), recipe: str = 'base') -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / 'results.json'
    results = json.loads(path.read_text()) if path.exists() else {}
    for fold in POOLS:
        for labels in kinds:
            for seed in (0, 1):
                run_fold(fold, labels, seed, results, recipe)
                path.write_text(json.dumps(results, indent=1, default=float))
                print('done', fold, labels, seed, flush=True)
    return 0


# --- the command for a real morning: label, check the unsure ones, train ----------------------------------------------------

def label_morning(folder: pathlib.Path, name: str) -> dict:
    """The morning's pictures in `folder`, labelled by our detector. Each picture with an unsure box is queued in proposed.txt for a person
    (review.py opens the folder: the same layout and queue as Galena's). Returns the counts and the minutes the unsure boxes cost by the cost model."""
    from ultralytics import YOLO
    from eyes import Sam
    paths = sorted(str(p) for p in folder.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png'))
    out = OUT / name
    (out / 'images').mkdir(parents=True, exist_ok=True)
    (out / 'labels').mkdir(parents=True, exist_ok=True)
    for p in paths:
        link = out / 'images' / pathlib.Path(p).name
        if not link.exists():
            os.symlink(p, link)
    seq = [(p, []) for p in paths]
    found = detect(YOLO(str(SHIPPED)), paths)
    flagged = unsure_boxes(seq, found, Sam())
    queue, boxes_total, unsure_total = [], 0, 0
    for p in paths:
        rows, unsure = [], False
        for kind, s, b, why in flagged[p]:
            boxes_total += 1
            rows.append(f'{CLASSES.index(kind)} {(b[0] + b[2]) / 2:.6f} {(b[1] + b[3]) / 2:.6f} {b[2] - b[0]:.6f} {b[3] - b[1]:.6f}')
            if why:
                unsure = True
                unsure_total += 1
        (out / 'labels' / (pathlib.Path(p).stem + '.txt')).write_text(''.join(r + '\n' for r in rows))
        if unsure:
            queue.append(pathlib.Path(p).name)
    (out / 'proposed.txt').write_text(''.join(f'{n}\n' for n in queue))
    (out / 'data.yaml').write_text('names:\n' + ''.join(f'  {i}: {c}\n' for i, c in enumerate(CLASSES)))
    summary = dict(pictures=len(paths), boxes=boxes_total, unsure_boxes=unsure_total, waiting_pictures=len(queue),
                   estimated_minutes=round(sum(COST['glance'] + COST['adjust'] for _ in range(unsure_total)) / 60, 1))
    (out / 'label.json').write_text(json.dumps(summary, indent=1))
    return summary


def train_morning(name: str, recipe: str = 'empty150') -> dict:
    """Trains on the morning's labels as a person left them. Pictures still waiting in proposed.txt are left out and counted."""
    out = OUT / name
    waiting = set((out / 'proposed.txt').read_text().split()) if (out / 'proposed.txt').exists() else set()
    names = sorted(p for p in (out / 'images').iterdir() if p.name not in waiting)
    if not names:
        raise ValueError('no picture is checked yet: check the unsure ones (review.py) first')
    cfg = RECIPES[recipe]
    morning, labels = [], {}
    for img in names:
        path = str(img.resolve())
        morning.append((path, []))
        rows = []
        for line in (out / 'labels' / (img.stem + '.txt')).read_text().splitlines():
            if not line.strip():
                continue
            c, x, y, w, h = line.split()
            rows.append((CLASSES[int(c)], (float(x) - float(w) / 2, float(y) - float(h) / 2, float(x) + float(w) / 2, float(y) + float(h) / 2)))
        labels[path] = rows
    picks_main, picks_empty = replay([p for p, _ in morning], 0, cfg['empty'])
    data = build_set(morning, labels, picks_main + picks_empty, out / 'train')
    last, averaged, seconds = train(data, out / 'train', 0, cfg['epochs'], cfg['lr'])
    result = dict(name=name, recipe=recipe, checked=len(morning), left_out_waiting=len(waiting), train_s=round(seconds, 1),
                  weights=str(averaged), raw=str(last))
    (out / 'day.json').write_text(json.dumps(result, indent=1))
    return result


def self_test() -> int:
    rows = [(str(k), []) for k in range(10)]
    m, r = cut(rows)
    ok = len(m) == 3 and r[0][0] == '4' and iou([0, 0, 1, 1], [0, 0, 1, 1]) == 1.0
    print('self-test', 'ok' if ok else 'FAIL')
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['experiment', 'self-test', 'label', 'train'])
    ap.add_argument('--morning', type=pathlib.Path, help='a folder of the morning film\'s pictures')
    ap.add_argument('--name', default='today')
    ap.add_argument('--labels', default='ceiling,ours', help='ceiling, ours, or both')
    ap.add_argument('--recipe', default='base', choices=sorted(RECIPES))
    a = ap.parse_args(argv)
    if a.mode == 'experiment':
        return experiment(tuple(a.labels.split(',')), a.recipe)
    if a.mode == 'label':
        print(json.dumps(label_morning(a.morning.expanduser(), a.name)))
        return 0
    if a.mode == 'train':
        print(json.dumps(train_morning(a.name, a.recipe)))
        return 0
    return self_test()


if __name__ == '__main__':
    sys.exit(main())
