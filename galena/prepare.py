#!/usr/bin/env python3
"""Make the folder a training reads, out of a set labelled here (a film made into pictures by "Make pictures of it").

    galena/prepare.py SET --out ~/arati_data/training/sets/NAME               # the set alone
    galena/prepare.py SET --out ... --with ~/arati_data/training/packs/v1     # and the main pack too: nothing is forgotten
    galena/prepare.py SET --out ... --unchecked                               # the pictures no person has checked, as well

What a training may learn from, and what it is judged on:
  * a picture a model proposed and no person has checked (listed in `proposed.txt`) is left out, and the count
    is said. `--unchecked` puts them in, and the count says that too.
  * validation is held out by time. The film is cut into blocks of frames; every fifth block is validation, and
    no training picture lies within GAP frames of one, so a picture and its neighbour never sit on both sides.
  * the set's own class names are mapped onto the pack's when mixed; a name the pack lacks is refused, not guessed.

Images are symlinks and labels are written here: the set and the pack are not changed. Writes images/{train,val},
labels/{train,val} and data.yaml, and prepare.json (the counts). `--self-test` builds a small one and checks it.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys

import yaml

from common import label_of, pictures

GAP = 60                 # frames of the film either side of a validation picture that no training picture may come from
BLOCK = 300              # frames in a block of the film, the unit that is held out whole
HOLD_EVERY = 5           # every fifth block is validation: a fifth of the film
FRAME = re.compile(r'_(\d{6})\.[A-Za-z0-9]+$')


def names_of(data: dict) -> list:
    names = data.get('names')
    if isinstance(names, dict):
        return [names[k] for k in sorted(names)]
    return list(names or [])


def frame_of(path: pathlib.Path):
    m = FRAME.search(path.name)
    return int(m.group(1)) if m else None


def time_split(items: list) -> tuple:
    """items: (path, frame) sorted by frame. Returns (train, val, held_back): every val picture's neighbours within GAP are
    held back from training, and nothing is counted as training that lies that close to validation."""
    if not items:
        return [], [], 0
    frames = [f for _, f in items]
    span = max(frames) - min(frames)
    block = max(1, min(BLOCK, span // 10 or 1))              # a short film still has ten blocks to hold out from
    val = [(p, f) for p, f in items if (f - min(frames)) // block % HOLD_EVERY == HOLD_EVERY - 1]
    if not val and len(items) >= 10:                          # a film too short for any block to fall in: its last fifth
        cut = items[int(len(items) * 0.8)][1]
        val = [(p, f) for p, f in items if f >= cut]
    val_frames = sorted(f for _, f in val)
    held_out = {p for p, _ in val}
    train, held = [], 0
    for p, f in items:
        if p in held_out:
            continue
        if val_frames and min(abs(f - v) for v in val_frames) < GAP:
            held += 1
            continue
        train.append((p, f))
    return train, val, held


def _link(src: pathlib.Path, dst: pathlib.Path) -> None:
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    os.symlink(os.path.abspath(src), dst)


def make(folder, out, pack=None, unchecked: bool = False) -> dict:
    folder, out = pathlib.Path(folder), pathlib.Path(out)
    data = yaml.safe_load((folder / 'data.yaml').read_text()) or {}
    own = names_of(data)
    waiting = set((folder / 'proposed.txt').read_text().split()) if (folder / 'proposed.txt').exists() else set()
    pack = pathlib.Path(pack) if pack else None
    if pack:
        pack_names = names_of(yaml.safe_load((pack / 'data.yaml').read_text()) or {})
        missing = sorted(set(own) - set(pack_names))
        if missing:
            raise ValueError(f'the set names {", ".join(missing)}, which the pack does not have: its classes are {", ".join(pack_names)}')
        classes = pack_names
    else:
        classes = own
    if out.exists() and any(out.iterdir()):
        raise ValueError(f'{out} is not empty')

    pictures_here = [p for p in pictures(folder / 'images') if label_of(p).exists()]
    unlabelled = len(pictures(folder / 'images')) - len(pictures_here)
    checked = [p for p in pictures_here if p.name not in waiting]
    proposed = [p for p in pictures_here if p.name in waiting]
    used = checked + (proposed if unchecked else [])
    if not used:
        raise ValueError(f'none of the {len(proposed)} pictures is checked yet: check some in the bench first (Save marks a picture checked)')
    used.sort(key=lambda p: (frame_of(p) is None, frame_of(p) or 0, p.name))
    items = [(p, frame_of(p) if frame_of(p) is not None else k) for k, p in enumerate(used)]
    train, val, held = time_split(items)
    if not val:
        raise ValueError('no pictures to hold out for validation: the set is too small to judge a training on')

    for part in ('train', 'val'):
        (out / 'images' / part).mkdir(parents=True)
        (out / 'labels' / part).mkdir(parents=True)
    remap = {k: classes.index(name) for k, name in enumerate(own)} if pack else None
    stats = dict(set=str(folder), checked=len(checked), waiting=len(proposed), unchecked_used=len(proposed) if unchecked else 0,
                 left_out_unchecked=0 if unchecked else len(proposed), unlabelled=unlabelled, train=len(train), val=len(val),
                 gap_frames=GAP, held_back=held, pack_train=0, pack_val=0, names=classes)
    for part, group in (('train', train), ('val', val)):
        for p, _ in group:
            lines = []
            for row in label_of(p).read_text().splitlines():
                parts = row.split()
                if len(parts) == 5:
                    k = int(parts[0])
                    parts[0] = str(remap[k]) if remap else parts[0]
                    lines.append(' '.join(parts))
            stem = f'set_{folder.name}_{p.name}'
            _link(p, out / 'images' / part / stem)
            (out / 'labels' / part / pathlib.Path(stem).with_suffix('.txt').name).write_text(''.join(f'{x}\n' for x in lines))
    if pack:
        for part in ('train', 'val'):
            for p in pictures(pack / 'images' / part):
                lab = label_of(p)
                _link(p, out / 'images' / part / f'pack_{p.name}')
                if lab.exists():
                    _link(lab, out / 'labels' / part / f'pack_{p.stem}.txt')
                else:
                    (out / 'labels' / part / f'pack_{p.stem}.txt').write_text('')
                stats[f'pack_{part}'] += 1
    stats['train_pictures'] = len(list((out / 'images' / 'train').iterdir()))
    stats['val_pictures'] = len(list((out / 'images' / 'val').iterdir()))
    (out / 'data.yaml').write_text(yaml.safe_dump(dict(path=str(out), train=str(out / 'images' / 'train'), val=str(out / 'images' / 'val'),
                                                       names=dict(enumerate(classes))), sort_keys=False))
    (out / 'prepare.json').write_text(json.dumps(stats, indent=1))
    return stats


def say(s: dict) -> str:
    return (f"{s['checked']} checked, {s['waiting']} waiting for a person to check"
            + (f"; {s['unchecked_used']} of them trained on (--unchecked)" if s['unchecked_used'] else "; left out of training")
            + f". Train {s['train']} pictures, validation {s['val']} held out by time, {s['held_back']} more kept out within {s['gap_frames']} frames of it"
            + (f". Mixed with the pack: {s['pack_train']} train, {s['pack_val']} validation" if s['pack_train'] or s['pack_val'] else ''))


def self_test() -> int:
    import tempfile
    import cv2
    import numpy as np
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        src = td / 'set'
        (src / 'images').mkdir(parents=True)
        (src / 'labels').mkdir()
        for k in range(0, 3000, 30):
            name = f'film_{k:06}.jpg'
            cv2.imwrite(str(src / 'images' / name), np.zeros((8, 8, 3), np.uint8))
            (src / 'labels' / name.replace('.jpg', '.txt')).write_text('0 .5 .5 .2 .2\n')
        (src / 'proposed.txt').write_text(''.join(f'film_{k:06}.jpg\n' for k in range(0, 300, 30)))
        (src / 'data.yaml').write_text('names: {0: gate}\n')
        s = make(src, td / 'out')
        ok = s['waiting'] == 10 and s['left_out_unchecked'] == 10
        tr = [frame_of(p) for p in (td / 'out/images/train').iterdir()]
        va = [frame_of(p) for p in (td / 'out/images/val').iterdir()]
        ok = ok and all(f >= 300 for f in tr) and va and min(abs(t - v) for t in tr for v in va) >= GAP
    print('self-test', 'ok' if ok else f'FAIL {s}')
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('set', nargs='?', type=pathlib.Path)
    ap.add_argument('--out', type=pathlib.Path)
    ap.add_argument('--with', dest='pack', type=pathlib.Path, help='a main pack to mix in')
    ap.add_argument('--unchecked', action='store_true', help='train on the pictures no person has checked as well')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not (a.set and a.out):
        ap.error('a set and --out')
    s = make(a.set.expanduser(), a.out.expanduser(), a.pack.expanduser() if a.pack else None, a.unchecked)
    print(say(s))
    return 0


if __name__ == '__main__':
    sys.exit(main())
