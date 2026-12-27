"""The bench's helpers: carry the boxes of one picture to the next, mark a picture wrong in a check, export a set as a pack.

    carry(src, dst, boxes)        sparse optical flow (Lucas-Kanade) on each box's grid, the median shift and scale; CPU only
    mark(set, at, verdict, who)   one line in galena/checks/<set>.jsonl: ok or wrong, by whom, when
    export(set, name, who)        a pack folder of symlinks + label files + manifest.csv (who labelled, who checked, the verdict)

A carried box is a proposal: the person corrects it or presses on. Nothing carried is saved until the person saves.
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import re
import time

import numpy as np

import store

WIDTH = 640           # the carry works at this width: fast, and a box moves a few pixels between neighbours
GRID = 5              # points per side in a box


NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,59}')      # 1 to 60 characters: letters, digits, _ and -


def child(folder, name) -> pathlib.Path:
    """The path of `name` inside `folder`. Every path a request names goes through here, and only here.

    A name that is not letters, digits, _ or - (so no slash, no dot, no absolute path) is refused, and so is a path that does not
    stay inside `folder` once every link is followed: a link out of the folder is refused like a `..`. Both are ValueError, which the
    page answers with 400.
    """
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ValueError('a name of letters, digits, _ and -, at most 60 characters')
    root = os.path.realpath(folder)
    full = os.path.normpath(os.path.join(root, name))       # by its letters alone: nothing on the disk is asked before it is known to be inside
    if not full.startswith(root + os.sep):
        raise ValueError('a name that stays inside its folder')
    if os.path.realpath(full) != full:                      # and a link out of it is no way in
        raise ValueError('a name that stays inside its folder')
    return pathlib.Path(full)


def _gray(path: pathlib.Path):
    import cv2
    im = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise FileNotFoundError(str(path))
    h, w = im.shape
    scale = WIDTH / w
    return cv2.resize(im, (WIDTH, round(h * scale)), interpolation=cv2.INTER_AREA), scale


def carry(src_at: str, dst_at: str, boxes: list) -> dict:
    """Where each box of the source picture is in the destination picture. A box whose points were lost keeps its place and says so."""
    import cv2
    a, _ = _gray(store.find(src_at))
    b, _ = _gray(store.find(dst_at))
    h, w = a.shape
    out, lost = [], 0
    for c, x0, y0, x1, y1 in boxes:
        xs = np.linspace(x0, x1, GRID) * w
        ys = np.linspace(y0, y1, GRID) * h
        p0 = np.array([(x, y) for y in ys for x in xs], np.float32).reshape(-1, 1, 2)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None, winSize=(21, 21), maxLevel=3)
        ok = st.reshape(-1).astype(bool)
        if ok.sum() < 8:
            out.append([int(c), x0, y0, x1, y1, True])
            lost += 1
            continue
        q0, q1 = p0.reshape(-1, 2)[ok], p1.reshape(-1, 2)[ok]
        shift = np.median(q1 - q0, axis=0)
        spread0 = np.median(np.abs(q0 - q0.mean(axis=0)), axis=0) + 1e-6
        spread1 = np.median(np.abs(q1 - q1.mean(axis=0)), axis=0) + 1e-6
        k = np.clip(spread1 / spread0, 0.6, 1.6)
        cx, cy = (x0 + x1) / 2 * w + shift[0], (y0 + y1) / 2 * h + shift[1]
        bw, bh = (x1 - x0) * w * k[0] / 2, (y1 - y0) * h * k[1] / 2
        nx0, nx1 = max(0.0, (cx - bw) / w), min(1.0, (cx + bw) / w)
        ny0, ny1 = max(0.0, (cy - bh) / h), min(1.0, (cy + bh) / h)
        if nx1 - nx0 < .002 or ny1 - ny0 < .002:
            out.append([int(c), x0, y0, x1, y1, True])
            lost += 1
        else:
            out.append([int(c), float(nx0), float(ny0), float(nx1), float(ny1), False])
    return dict(boxes=out, lost=lost)


def mark(set_at: str, at: str, verdict: str, who: str) -> dict:
    """A check's verdict on one picture: 'ok' or 'wrong'. The set's file of checks is local, one line each."""
    if verdict not in ('ok', 'wrong'):
        raise ValueError('a verdict is ok or wrong')
    who = store.person(who)
    folder = store.DATA / 'galena/checks'
    folder.mkdir(parents=True, exist_ok=True)
    with child(folder, store.find(set_at).name).with_suffix('.jsonl').open('a') as f:
        f.write(json.dumps(dict(at=at, verdict=verdict, who=who, when=time.strftime('%Y-%m-%dT%H:%M:%S')), ensure_ascii=False) + '\n')
    store.who_did(who, f'checked {pathlib.Path(at).name}: {verdict}', at)
    return dict(marked=verdict)


def _last(path: pathlib.Path, key: str = 'at') -> dict:
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                out[row[key]] = row          # the last one wins: a person may change their mind
    return out


def export(set_at: str, name: str, who: str) -> dict:
    """A pack of the set: symlinks to its pictures, a copy of each label, and a manifest of who labelled and who checked each."""
    dest = child(store.DATA / 'galena/exports', name)          # refused before anything is written
    who = store.person(who)
    src = store.find(set_at)
    if dest.exists():
        raise ValueError(f'{name} is there already')
    (dest / 'images').mkdir(parents=True)
    (dest / 'labels').mkdir()
    checks = _last(child(store.DATA / 'galena/checks', src.name).with_suffix('.jsonl'))
    labellers = {}
    for row in store.who_log(limit=10 ** 6):          # newest first, so the newest save of a picture names its labeller
        if row['what'].startswith('put ') and row.get('at'):
            labellers.setdefault(row['at'], row['who'])
    rows = []
    files = store.listing(src)
    for f in files:
        f = pathlib.Path(f)
        at = store.address(f)
        (dest / 'images' / f.name).symlink_to(f)
        lab = store.label_of(f)
        if lab.exists():
            (dest / 'labels' / (f.stem + '.txt')).write_text(lab.read_text())
        ck = checks.get(at, {})
        boxes = len(store.boxes(lab)) if lab.exists() else 0
        # A label no person has saved is a proposal of a model: the manifest says so, rather than leaving the name empty.
        by = labellers.get(at) or ('our model, not put right by a person' if boxes else '')
        rows.append(dict(picture=f.name, labelled_by=by, checked_by=ck.get('who', ''), verdict=ck.get('verdict', ''), boxes=boxes))
    with (dest / 'manifest.csv').open('w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['picture', 'labelled_by', 'checked_by', 'verdict', 'boxes'])
        w.writeheader()
        w.writerows(rows)
    store.who_did(who, f'exported {name} from {src.name}: {len(rows)} pictures', set_at)
    by_a_person = sum(bool(r['labelled_by']) and not r['labelled_by'].startswith('our model') for r in rows)
    return dict(name=name, pictures=len(rows), with_boxes=sum(r['boxes'] > 0 for r in rows), put_right_by_a_person=by_a_person,
                checked=sum(bool(r['checked_by']) for r in rows), wrong=sum(r['verdict'] == 'wrong' for r in rows), folder=str(dest))
