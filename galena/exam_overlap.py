#!/usr/bin/env python3
"""Did a model learn from exam pictures? The same check the pack builder uses, by content, not by file name.

    galena/exam_overlap.py TRAIN_FOLDER... [--exam aceefad127]      # prints how many exam pictures have a copy in the training folder
    galena/exam_overlap.py --self-test

A picture is the same as another when its 256-bit fingerprint (pack.fingerprint) differs by at most SAME bits: a copy at another
JPEG quality. A near copy differs by fewer than the packer's `--apart` (28): the packer would have kept only one of the two.
An exam picture found in a training folder is one the model learnt from, whatever its name.
"""
import argparse
import json
import multiprocessing
import pathlib
import sys

import cv2
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'app')]
import pack  # noqa: E402
import store  # noqa: E402

SAME = 6          # bits: the same picture after another round of JPEG
APART = 28        # bits: the packer keeps pictures this far apart; nearer is a copy


def fp(path: str):
    im = cv2.imread(path)
    return None if im is None else pack.fingerprint(im)


def fingerprints(paths, workers=4):
    with multiprocessing.Pool(workers) as pool:
        return [f for f in pool.map(fp, paths, chunksize=64) if f is not None]


def exam_paths(exam: str) -> list:
    """Every picture the exam scores, as a file path (the scene's path after the arrow, or the set's own folder)."""
    out = []
    for name, part in json.loads((store.RUNS / 'exams' / f'{exam}.json').read_text()).items():
        if not isinstance(part, dict) or 'rows' not in part:
            continue
        root = store.set_root(name)
        for row in part['rows']:
            scene = str(row.get('scene') or '')
            if '\u21d2' in scene:
                out.append(scene.split('\u21d2', 1)[1].strip())
            elif root:
                out.append(str(pathlib.Path(root) / row['at']))
    return [p for p in out if pathlib.Path(p).exists()]


def overlap(train_paths, exam_list, workers=4) -> dict:
    """{'pictures': exam pictures checked, 'same': with a copy within SAME bits, 'near': with one within APART bits}."""
    tr = np.array(fingerprints(train_paths, workers), dtype=np.int16)
    ex = fingerprints(exam_list, workers)
    same = near = 0
    for f in ex:
        d = (tr != f.astype(np.int16)).sum(axis=1)
        best = int(d.min()) if len(d) else 256
        same += best <= SAME
        near += best < APART
    return dict(pictures=len(ex), same=int(same), near=int(near), train=len(tr))


def self_test() -> int:
    import tempfile
    rng = np.random.default_rng(0)
    base = (rng.random((96, 128, 3)) * 255).astype(np.uint8)
    other = (rng.random((96, 128, 3)) * 255).astype(np.uint8)
    d = pathlib.Path(tempfile.mkdtemp())
    cv2.imwrite(str(d / 'a.jpg'), base, [cv2.IMWRITE_JPEG_QUALITY, 60])
    cv2.imwrite(str(d / 'b.jpg'), other)
    tr = [str(d / 'b.jpg')]
    assert overlap(tr, [str(d / 'a.jpg')], 1)['same'] == 0, 'a different picture is not a copy'
    cv2.imwrite(str(d / 'c.jpg'), base, [cv2.IMWRITE_JPEG_QUALITY, 95])
    assert overlap([str(d / 'c.jpg')], [str(d / 'a.jpg')], 1)['same'] == 1, 'the same picture at another quality is a copy'
    print('exam overlap: self-test ok')
    return 0


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('train', nargs='+', help='the training folders of the model, as the pack holds them')
    a.add_argument('--exam', default='aceefad127')
    a.add_argument('--self-test', action='store_true')
    o = a.parse_args()
    if o.self_test:
        return self_test()
    files = sorted(p for folder in o.train for p in pathlib.Path(folder).rglob('*') if p.suffix.lower() in ('.jpg', '.jpeg', '.png'))
    print(json.dumps(overlap([str(f) for f in files], exam_paths(o.exam)), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
