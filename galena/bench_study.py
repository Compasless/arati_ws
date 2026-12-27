#!/usr/bin/env python3
"""How long the bench takes per picture: the carry measured on real neighbouring pictures, the human time modelled.

    galena/bench_study.py            prints the summary, and writes $ARATI_DATA/galena/bench_study.json

The reference is a labelled film of ours (arena1_t1). Its labels were made by tracking, so the agreement is partly circular:
a carry that copies the tracker agrees with them better than a carry from a human would. The times are modelled with the
ledger's costs, not measured on a person: a look 1 s, a click or key 2 s, a drawn box 8 s.
"""
import json
import pathlib
import sys

GALENA = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(GALENA), str(GALENA / 'app')]
import bench  # noqa: E402
import store  # noqa: E402

ROOT = store.DATA / 'datasets/labelled/arena1_t1'
N = 30


def labels(p):
    f, out = store.label_of(p), []
    if f.exists():
        for line in f.read_text().split('\n'):
            v = line.split()
            if len(v) == 5:
                c, cx, cy, w, h = int(v[0]), *map(float, v[1:])
                out.append([c, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2])
    return out


def iou(a, b):
    w, h = min(a[3], b[3]) - max(a[1], b[1]), min(a[4], b[4]) - max(a[2], b[2])
    if w <= 0 or h <= 0:
        return 0.0
    i = w * h
    return i / ((a[3] - a[1]) * (a[4] - a[2]) + (b[3] - b[1]) * (b[4] - b[2]) - i)


def main() -> int:
    imgs = sorted((ROOT / 'images').glob('*.*'))
    both = [i for i in range(len(imgs) - 1) if store.label_of(imgs[i]).exists() and store.label_of(imgs[i + 1]).exists()]
    rows = []
    for k in range(N):
        i = both[round(k * (len(both) - 1) / (N - 1))]
        a, b = imgs[i], imgs[i + 1]
        gt_a, gt_b = labels(a), labels(b)
        carried = bench.carry(store.address(a), store.address(b), gt_a)['boxes']
        best = [max((iou(c, g) for g in gt_b), default=0.0) for c in carried]
        found = [max((iou(c, g) for c in carried), default=0.0) for g in gt_b]
        ok = sum(int(x >= .5) for x in best)
        rows.append(dict(picture=a.name, in_next=len(gt_b), carried=len(carried), right=ok, wrong=len(carried) - ok,
                         new=sum(int(x < .5) for x in found), lost=sum(int(c[5]) for c in carried)))
    tot = {k: sum(r[k] for r in rows) for k in ('in_next', 'carried', 'right', 'wrong', 'new', 'lost')}
    # before: every box drawn (8 s) and keyed (2 s); after: a right carried box costs nothing, a wrong one is drawn again (8 s),
    # a new one drawn and keyed (10 s). Each picture: a look (1 s) and the next key (2 s). The second person: a look and two keys.
    before = sum(1 + r['in_next'] * 10 + 2 for r in rows) / N
    after = sum(1 + r['wrong'] * 8 + r['new'] * 10 + 2 for r in rows) / N
    out = dict(pictures=N, totals=tot, modelled_seconds_per_picture=dict(before=round(before, 1), after=round(after, 1), second_person=3.0),
               reference=ROOT.name, note='times modelled with the ledger costs; reference labels were made by tracking')
    target = store.DATA / 'galena/bench_study.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(dict(out, rows=rows), indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
