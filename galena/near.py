#!/usr/bin/env python3
"""The training picture from much nearer: a prop that fills it and is cut by its edges.

    galena/near.py PACK --show out.jpg     # what comes out, with its boxes, to look at
    galena/near.py --self-test

A hull that goes into a flare has it a metre ahead: a bar from the top of the picture to the bottom, no foot and no head. Pictures like that are rare in
every set, since people film a prop to show it. The shipped model lost most of the plain props it lost there, and in a simulated final a box round
a piece of a flare sent the hull 46 cm past it (2026-12-26).

So a window is cut out of the picture round a point of a prop, smaller than the prop, and shown at full size. A gate is hollow: its window is laid on a post,
and one in which no post or bar is left holds no gate. A recipe asks for it with `near: 0.15`, the share of the pictures it is done to.
"""
import argparse
import pathlib
import random
import sys

import cv2
import numpy as np

SIZE = 0.25, 0.9             # of the window, as a share of the prop's longer side
LEAST = 0.06                 # of the window: a sliver is not a prop


class Near:
    """One step of the trainer's own chain, after its mosaic and its turning: the picture and its boxes in pixels."""

    def __init__(self, share, hollow=()):
        self.share, self.hollow = share, set(hollow)

    def __call__(self, labels):
        inst = labels.get('instances')
        if inst is None or not len(inst) or random.random() >= self.share:
            return labels
        inst.convert_bbox('xyxy')
        h, w = labels['img'].shape[:2]
        if inst.normalized:
            inst.denormalize(w, h)
        got = self.cut(labels['img'], inst.bboxes, labels['cls'].reshape(-1))
        if got is None:
            return labels
        from ultralytics.utils.instance import Instances
        img, boxes, cls = got
        labels['img'], labels['cls'] = img, cls.reshape(-1, 1).astype(labels['cls'].dtype)
        labels['instances'] = Instances(boxes.astype(np.float32), np.zeros((len(boxes), 0, 2), np.float32), bbox_format='xyxy', normalized=False)
        return labels

    def cut(self, img, boxes, cls):
        """(picture, boxes, classes) of a window on one of the props, or None when none is large enough to go nearer to."""
        h, w = img.shape[:2]
        large = [i for i, (x0, y0, x1, y1) in enumerate(boxes) if max(x1 - x0, y1 - y0) >= 0.12 * h]
        if not large:
            return None
        i = random.choice(large)
        x0, y0, x1, y1 = boxes[i]
        side = float(np.clip(random.uniform(*SIZE) * max(x1 - x0, y1 - y0), 0.08 * h, min(h, w)))
        cx = random.choice((x0, x1)) + random.uniform(-0.2, 0.2) * side if int(cls[i]) in self.hollow else random.uniform(x0, x1)
        cy = random.uniform(y0 + 0.2 * (y1 - y0), y1 - 0.2 * (y1 - y0))
        left, top = np.clip(cx - side / 2, 0, w - side), np.clip(cy - side / 2, 0, h - side)
        a, b, s = int(left), int(top), int(side)
        seen = cv2.resize(img[b:b + s, a:a + s], (w, h), interpolation=cv2.INTER_LINEAR)
        out, kept = [], []
        for box, c in zip(boxes, cls):
            u0, v0, u1, v1 = (box[0] - a) / s, (box[1] - b) / s, (box[2] - a) / s, (box[3] - b) / s
            if int(c) in self.hollow and u0 < 0.0 and u1 > 1.0 and v0 < 0.0:      # inside it: water, and no gate to be seen
                continue
            q = np.clip([u0, v0, u1, v1], 0, 1)
            if q[2] - q[0] < 0.012 or q[3] - q[1] < LEAST or max(q[2] - q[0], q[3] - q[1]) < 2 * LEAST:
                continue
            out.append(q * [w, h, w, h])
            kept.append(c)
        return (seen, np.array(out, np.float32), np.array(kept)) if out else None


def self_test() -> int:
    random.seed(1)
    img = np.zeros((640, 640, 3), np.uint8)
    img[100:600, 300:310] = (0, 0, 255)                      # a flare
    img[200:500, 60:70] = img[200:500, 250:260] = img[200:210, 60:260] = (0, 255, 0)         # and a gate
    boxes, cls = np.array([[300, 100, 310, 600], [60, 200, 260, 500]], np.float32), np.array([1, 0])
    step, cuts = Near(1.0, hollow=[0]), 0
    for _ in range(400):
        seen, b, c = step.cut(img, boxes, cls) or (None, [], [])
        for (x0, y0, x1, y1), k in zip(b, c):
            part = seen[int(y0):int(np.ceil(y1)), int(x0):int(np.ceil(x1))]
            assert (part[..., 2 if k == 1 else 1] > 90).any(), 'a box holds the prop it names'
            assert 0 <= x0 < x1 <= 640 and 0 <= y0 < y1 <= 640
            cuts += k == 1 and y1 - y0 > 630
    assert cuts > 50, 'flares that go through the whole picture come out of it'
    same = {'img': img, 'cls': cls.reshape(-1, 1)}
    assert Near(1.0)(same) is same, 'a picture without boxes is left alone'
    print('near: self-test ok')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pack', nargs='?', type=pathlib.Path)
    ap.add_argument('--show', type=pathlib.Path)
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.pack or not a.show:
        ap.error('PACK --show out.jpg')
    from common import label_of, pictures
    from common import boxes as read
    step, tiles, rng = Near(1.0, hollow=[0]), [], random.Random(5)
    for p in rng.sample(pictures(a.pack.expanduser() / 'images/train'), 400):
        img = cv2.imread(str(p))
        h, w = img.shape[:2]
        rows = [r for r in read(label_of(p)) if r[4] - r[2] > .25]
        got = step.cut(img, np.array([[x0 * w, y0 * h, x1 * w, y1 * h] for _, x0, y0, x1, y1 in rows], np.float32), np.array([r[0] for r in rows])) if rows else None
        if got is None:
            continue
        seen, b, c = got
        for (x0, y0, x1, y1), k in zip(b, c):
            cv2.rectangle(seen, (int(x0) + 2, int(y0) + 2), (int(x1) - 2, int(y1) - 2), [(240, 61, 255), (0, 230, 255), (0, 138, 255), (26, 255, 182), (255, 255, 255)][int(k) % 5], max(2, w // 130))
        tiles.append(cv2.resize(seen, (240, 240)))
        if len(tiles) == 40:
            break
    cv2.imwrite(str(a.show), np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles) // 8 * 8, 8)]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
