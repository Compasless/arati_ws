#!/usr/bin/env python3
"""A model at work for Galena: one picture at a time while the page is looked at, or a whole film.

    eyes.py                                     reads {"model", "picture", "size"} a line, answers a line; the last models stay warm
                                                {"touch": [x, y]} or {"round": [x0, y0, x1, y1]} with a picture: the thing there, by SAM 2.1
    eyes.py --film FOLDER                       every picture of a film: boxes.json as it goes, and view.mp4 for the browser
    eyes.py --harvest FOLDER                    that film's different moments as a set of pictures, its boxes as proposals

Its own process, so that a model that takes the card down does not take the page with it, and so that the page starts at once.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))


def net(path, size):
    from judge import Onnx, Torch
    return Onnx(path, size) if str(path).endswith('.onnx') else Torch(path, size)


def shares(got, frame):
    h, w = frame.shape[:2]
    return [[n, round(float(s), 3), *(round(float(v), 4) for v in (b[0] / w, b[1] / h, b[2] / w, b[3] / h))] for n, s, b in got]


class Sam:
    """SAM 2.1, small: what stands under a touch, or in a rough box. A picture is read once, then a touch takes a few milliseconds."""

    def __init__(self):
        from common import RUNS
        from ultralytics.models.sam import SAM2Predictor
        self.net, self.at = SAM2Predictor(overrides=dict(task='segment', mode='predict', conf=0.25, imgsz=1024, model=str(RUNS / 'sam2.1_s.pt'), verbose=False, save=False)), None

    def __call__(self, q):
        import torch
        with torch.inference_mode():             # or every picture leaves its gradients on the card until it is full
            return self.under(q)

    def under(self, q):
        import cv2
        import numpy as np
        if self.at != q['picture']:
            self.frame = cv2.imread(q['picture'])
            if self.frame is None:
                raise OSError('not a picture')
            self.net.set_image(self.frame)
            self.at = q['picture']
        h, w = self.frame.shape[:2]
        if 'touch' in q:
            got = self.net(points=[[q['touch'][0] * w, q['touch'][1] * h]], labels=[1])
        else:
            x0, y0, x1, y1 = q['round']
            got = self.net(bboxes=[[x0 * w, y0 * h, x1 * w, y1 * h]])
        if not got or got[0].masks is None or not len(got[0].masks.data):
            return dict(box=None)
        mask = got[0].masks.data[0].cpu().numpy().astype(np.uint8)
        n, _, stats, _ = cv2.connectedComponentsWithStats(mask)          # crumbs beside the thing are not the thing
        if n < 2:
            return dict(box=None)
        x, y, bw, bh, area = stats[1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))]
        line = max(cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)[:, 0]
        mh, mw = mask.shape
        return dict(box=[round(float(v), 5) for v in (x / mw, y / mh, (x + bw) / mw, (y + bh) / mh)], share=round(float(area) / (mw * mh), 5),
                    line=[[round(float(px) / mw, 4), round(float(py) / mh, 4)] for px, py in line[::max(1, len(line) // 80)]])


def one_by_one() -> None:
    import cv2
    warm = collections.OrderedDict()
    for line in sys.stdin:
        try:
            q = json.loads(line)
            if 'touch' in q or 'round' in q:
                sam = warm.get('sam') or Sam()
                warm['sam'] = sam
                t = time.perf_counter()
                print(json.dumps(dict(sam(q), ms=round(1e3 * (time.perf_counter() - t), 1))), flush=True)
                continue
            key = (q['model'], int(q.get('size') or 640))
            if key not in warm:
                while len(warm) >= 2:
                    warm.popitem(last=False)
                warm[key] = net(*key)
                warm[key](cv2.imread(q['picture']))         # the first is slow: not counted
            warm.move_to_end(key)
            frame = cv2.imread(q['picture'])
            if frame is None:
                raise OSError('not a picture')
            t = time.perf_counter()
            got = warm[key](frame)
            if q.get('mix'):                                 # the mix: our model's boxes, each tightened by SAM 2.1 from its own box
                sam = warm.get('sam') or Sam()
                warm['sam'] = sam
                rows = []
                for name, s_, box in shares(got, frame):
                    if s_ < .25:
                        continue
                    tight = sam({'picture': q['picture'], 'round': box[2:]}).get('box')
                    rows.append([name, s_, *(tight or box[2:])])
                print(json.dumps(dict(boxes=rows, mix=True, ms=round(1e3 * (time.perf_counter() - t), 1))), flush=True)
                continue
            print(json.dumps(dict(boxes=shares(got, frame), ms=round(1e3 * (time.perf_counter() - t), 1))), flush=True)
        except Exception as exc:                            # noqa: BLE001 -- the next question is answered all the same
            print(json.dumps(dict(error=f'{type(exc).__name__}: {exc}')), flush=True)


def rate(path) -> float:
    """Pictures a second, by the stamps of the first of them: a Cockpit recording's own header says 1000 (B-114)."""
    import cv2
    cap, at = cv2.VideoCapture(str(path)), []
    while len(at) < 90 and cap.grab():
        at.append(cap.get(cv2.CAP_PROP_POS_MSEC))
    steps = sorted(b - a for a, b in zip(at, at[1:]) if b > a)
    if len(steps) >= 5:
        return min(240.0, 1000.0 * len(steps) / sum(steps))
    said = cap.get(cv2.CAP_PROP_FPS)
    return said if 1 <= said <= 240 else 30.0


def length(path) -> float | None:
    got = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True).stdout.strip()
    try:
        return float(got)
    except ValueError:                      # a recording that was cut off has none
        return None


def film(path, model, out, size, every, most) -> None:
    import cv2
    out.mkdir(parents=True, exist_ok=True)
    said = out / 'state.json'

    def tell(**what):
        fresh = said.with_suffix('.new')
        fresh.write_text(json.dumps(what))
        fresh.replace(said)
    try:
        cap = cv2.VideoCapture(str(path))
        fps = rate(path)
        whole = max(1e-3, min(most, length(path) or most))
        n = net(model, size)
        w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        vw, vh = (min(w, 1280) // 2 * 2, round(h * min(w, 1280) / w) // 2 * 2)
        view = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{vw}x{vh}', '-r', f'{fps / every:.6f}', '-i', '-',
                                 '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out / 'view.mp4')],
                                stdin=subprocess.PIPE)
        rows, spent, k, began = [], 0.0, 0, time.time()
        while k / fps < most:
            ok, frame = cap.read()
            if not ok:
                break
            k += 1
            if (k - 1) % every:
                continue
            t = time.perf_counter()
            got = n(frame)
            spent += time.perf_counter() - t
            rows.append(shares([g for g in got if g[1] >= .1], frame))
            view.stdin.write(cv2.resize(frame, (vw, vh), interpolation=cv2.INTER_AREA).tobytes())
            if len(rows) % 15 == 0:
                tell(state='running', done=min(1.0, k / fps / whole), pictures=len(rows), ms=round(1e3 * spent / len(rows), 1), took_s=round(time.time() - began))
        view.stdin.close()
        view.wait()
        (out / 'boxes.json').write_text(json.dumps(dict(fps=fps / every, width=vw, height=vh, rows=rows)))
        tell(state='done', done=1, pictures=len(rows), ms=round(1e3 * spent / max(len(rows), 1), 1), took_s=round(time.time() - began))
    except Exception as exc:                                # noqa: BLE001 -- the page says what went wrong
        tell(state='failed', why=f'{type(exc).__name__}: {exc}')
        raise


def harvest(job) -> None:
    """The different moments of a film that a model went through, as a labelled set: every picture unlike those already taken, its boxes the model's.
    They are proposals: `proposed.txt` names the pictures no person has looked at yet."""
    import cv2
    import yaml
    from pack import fingerprint
    ask, want = json.loads((job / 'asked.json').read_text()), json.loads((job / 'harvest.json').read_text())
    said, out = json.loads((job / 'boxes.json').read_text()), pathlib.Path(want['out'])
    names = sorted({b[0] for row in said['rows'] for b in row}) if not want.get('names') else want['names']
    cap, kept, taken, k = cv2.VideoCapture(want['path']), [], 0, 0
    if not cap.isOpened():
        raise SystemExit(f"{want['path']} does not open")
    for d in ('images', 'labels'):
        (out / d).mkdir(parents=True, exist_ok=True)
    while taken < want['most']:
        ok, frame = cap.read()
        if not ok or k // want['every'] >= len(said['rows']):
            break
        i, k = k, k + 1
        if i % want['every'] or i % 3:
            continue
        print_ = fingerprint(cv2.resize(frame, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)).astype('int32')
        if any((len(print_) - int(print_ @ old)) // 2 < want['apart'] for old in kept[-400:]):
            continue
        kept.append(print_)
        rows = [b for b in said['rows'][i // want['every']] if b[1] >= want['bar'] and b[0] in names]
        name = f"{want['name']}_{i:06}"
        cv2.imwrite(str(out / f'images/{name}.jpg'), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        (out / f'labels/{name}.txt').write_text(''.join(f'{names.index(n)} {(x0 + x1) / 2:.6f} {(y0 + y1) / 2:.6f} {x1 - x0:.6f} {y1 - y0:.6f}\n' for n, _, x0, y0, x1, y1 in rows))
        with open(out / 'proposed.txt', 'a') as f:
            f.write(f'{name}.jpg\n')
        taken += 1
    # No validation here: it would be these very pictures. galena/prepare.py makes the training folder, holds validation out by time and leaves out the proposals.
    (out / 'data.yaml').write_text(yaml.safe_dump(dict(path=str(out), train='images', names=dict(enumerate(names)), film=ask['at'], by=ask['model']), sort_keys=False))
    (job / 'harvested.json').write_text(json.dumps(dict(pictures=taken, out=str(out))))


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--film', type=pathlib.Path, metavar='FOLDER', help='with asked.json in it: path, weights, size, every, most')
    a.add_argument('--harvest', type=pathlib.Path, metavar='FOLDER', help='with harvest.json in it: name, out, bar, most, apart')
    o = a.parse_args()
    if o.harvest:
        harvest(o.harvest)
    elif o.film:
        ask = json.loads((o.film / 'asked.json').read_text())
        film(ask['path'], ask['weights'], o.film, ask['size'], ask['every'], ask['most'])
    else:
        one_by_one()
