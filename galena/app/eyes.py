#!/usr/bin/env python3
"""A model at work for Galena: one picture at a time while the page is looked at, or a whole film.

    eyes.py                                     reads {"model", "picture", "size"} a line, answers a line; the last models stay warm
    eyes.py --film F --model M --out FOLDER     every picture of a film: boxes.json as it goes, and view.mp4 for the browser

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


def one_by_one() -> None:
    import cv2
    warm = collections.OrderedDict()
    for line in sys.stdin:
        try:
            q = json.loads(line)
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


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--film')
    a.add_argument('--model')
    a.add_argument('--out', type=pathlib.Path)
    a.add_argument('--size', type=int, default=640)
    a.add_argument('--every', type=int, default=1)
    a.add_argument('--most', type=float, default=120.0, help='seconds of film')
    o = a.parse_args()
    if o.film:
        film(o.film, o.model, o.out, o.size, max(1, o.every), o.most)
    else:
        one_by_one()
