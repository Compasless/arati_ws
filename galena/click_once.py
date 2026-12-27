#!/usr/bin/env python3
"""Label a film by one click a scene: the pictures a person sees, the clicks, SAM 2.1 both ways, then the export.

    galena/click_once.py scenes  FILM.mp4 WORK          cut the film into scenes; one picture each to look at (sheet.jpg)
    galena/click_once.py click   WORK                   the person writes WORK/clicks.json (picture, boxes) by hand
    galena/click_once.py follow  WORK [--weights SAM]   SAM 2.1 carries every click forward and back within its scene
    galena/click_once.py export  WORK OUT               YOLO labels for the pictures, least sure tracks first (review.json)

A scene starts where the change between two pictures is in the top 1 % of the film's own changes. A track is kept
when it lives eight pictures or more; a short one is a flicker. Clicks are boxes (x0, y0, x1, y1, class).
Nothing here is trained; the run that measured this is in ledger 215 to 217 (the scoring is in galena/judge.py's rule).
"""
import argparse, json, os, pathlib
import cv2
import numpy as np

FPS = 8.0
CH = 120          # pictures per SAM run: the predictor keeps every picture of a run in memory (about 18 GB for 1,462)


def pictures(film):
    cap = cv2.VideoCapture(str(film)); src = cap.get(cv2.CAP_PROP_FPS) or 30.0
    if not 1 <= src <= 120:       # some containers report a rate of 1000 for a film that runs at about 30: take 30 then
        src = 30.0
    step = max(1, round(src / FPS))
    out, k = [], 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if k % step == 0: out.append(cv2.resize(f, (640, 360)) if f.shape[1] > 640 else f)
        k += 1
    return out


def cuts(pics):
    small = [cv2.resize(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), (160, 90)).astype(np.float32) for p in pics]
    d = np.array([np.abs(small[i] - small[i - 1]).mean() for i in range(1, len(small))]) if len(small) > 1 else np.array([0.])
    thr = float(np.percentile(d, 99)) if len(d) else 0.
    return [0] + [i + 1 for i, v in enumerate(d) if v > thr] + [len(pics)], thr


def scenes(work):
    film = work / 'film.mp4'
    pics = pictures(film)
    bounds, thr = cuts(pics)
    (work / 'pictures').mkdir(exist_ok=True)
    for i, p in enumerate(pics): cv2.imwrite(str(work / 'pictures' / f'{i:05d}.jpg'), p)
    seen = []
    tiles = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        mid = (a + b) // 2
        seen.append(dict(start=a, end=b, look=mid))
        im = pics[mid].copy()
        cv2.putText(im, f'scene {len(seen)-1}  picture {mid}', (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        tiles.append(cv2.resize(im, (320, 180)))
    while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[r:r + 3]) for r in range(0, len(tiles), 3)]
    cv2.imwrite(str(work / 'sheet.jpg'), np.vstack(rows))
    json.dump(dict(fps=FPS, pictures=len(pics), cut_threshold=thr, scenes=seen), open(work / 'scenes.json', 'w'), indent=1)
    print(f'{len(pics)} pictures, {len(seen)} scenes, cut at {thr:.1f}; look at {work / "sheet.jpg"}')


def click(work):
    p = work / 'clicks.json'
    if not p.exists():
        json.dump({'_how': 'one entry per scene that holds a prop: {"scene": N, "picture": P, "boxes": [[x0,y0,x1,y1,"class"], ...]}',
                   'clicks': []}, open(p, 'w'), indent=1)
    print('write the clicks in ' + str(p))


def follow(work, weights):
    import torch  # noqa: F401  (needs a card; see ledger 215 for the run that measured this)
    from ultralytics.models.sam import SAM2VideoPredictor
    S = json.loads((work / 'scenes.json').read_text()); C = json.loads((work / 'clicks.json').read_text())['clicks']
    pics = sorted((work / 'pictures').glob('*.jpg'))
    tracks = []
    for c in C:
        sc = S['scenes'][c['scene']]; a, b = sc['start'], sc['end']; p = c['picture']
        for lo, hi, rev in ((p, b, False), (a, p + 1, True)):
            frames = [cv2.imread(str(pics[i])) for i in range(lo, hi)]
            if rev: frames = frames[::-1]
            for s in range(0, len(frames), CH):
                chunk = frames[s:s + CH]
                tmp = work / 'clip.mp4'
                wr = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*'mp4v'), FPS, (chunk[0].shape[1], chunk[0].shape[0]))
                for f in chunk: wr.write(f)
                wr.release()
                pred = SAM2VideoPredictor(overrides=dict(conf=0.25, task='segment', mode='predict', model=weights, save=False, verbose=False))
                res = list(pred(source=str(tmp), bboxes=[bx[:4] for bx in c['boxes']], stream=True))
                for k, r in enumerate(res):
                    if r.masks is None: continue
                    for j, m in enumerate(r.masks.data.cpu().numpy()):
                        ys, xs = np.where(m > 0.5)
                        if not len(xs): continue
                        idx = (lo + (len(frames) - 1 - (s + k)) if rev else lo + s + k)
                        tracks.append(dict(scene=c['scene'], object=j, cls=c['boxes'][j][4] if j < len(c['boxes']) else '', picture=int(idx),
                                           box=[float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())]))
    (work / 'tracks.json').write_text(json.dumps(tracks))
    print(f'{len(tracks)} boxes from {len(C)} clicks')


def export(work, out):
    T = json.loads((work / 'tracks.json').read_text())
    pics = sorted((work / 'pictures').glob('*.jpg'))
    out.mkdir(parents=True, exist_ok=True)
    names = sorted({t['cls'] for t in T if t['cls']})
    by = {}
    for t in T: by.setdefault(t['picture'], []).append(t)
    for i, p in enumerate(pics):
        h, w = cv2.imread(str(p)).shape[:2]
        lines = [f"{names.index(t['cls'])} {(t['box'][0]+t['box'][2])/2/w:.6f} {(t['box'][1]+t['box'][3])/2/h:.6f} {(t['box'][2]-t['box'][0])/w:.6f} {(t['box'][3]-t['box'][1])/h:.6f}\n"
                 for t in by.get(i, []) if t['cls']]
        (out / f'{p.stem}.txt').write_text(''.join(lines))
        cv2.imwrite(str(out / f'{p.stem}.jpg'), cv2.imread(str(p)))
    counts = {}
    for t in T: counts[t['scene']] = counts.get(t['scene'], 0) + 1
    review = sorted(by.items(), key=lambda kv: len(kv[1]))          # fewest boxes first: the pictures least sure come first for a person
    (out / 'review.json').write_text(json.dumps([[k, len(v)] for k, v in review]))
    (out / 'data.yaml').write_text('path: .\ntrain: .\nval: .\nnames:\n' + ''.join(f'  {i}: {n}\n' for i, n in enumerate(names)))
    print(f'exported {len(pics)} pictures to {out}; classes {names}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('scenes'); s.add_argument('film', type=pathlib.Path); s.add_argument('work', type=pathlib.Path)
    c = sub.add_parser('click'); c.add_argument('work', type=pathlib.Path)
    f = sub.add_parser('follow'); f.add_argument('work', type=pathlib.Path); f.add_argument('--weights', default=os.path.expanduser('~/arati_data/training/sam2.1_s.pt'))
    e = sub.add_parser('export'); e.add_argument('work', type=pathlib.Path); e.add_argument('out', type=pathlib.Path)
    a = ap.parse_args()
    if a.cmd == 'scenes':
        a.work.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copy(a.film, a.work / 'film.mp4') if not (a.work / 'film.mp4').exists() else None
        scenes(a.work)
    elif a.cmd == 'click': click(a.work)
    elif a.cmd == 'follow': follow(a.work, a.weights)
    elif a.cmd == 'export': export(a.work, a.out)


if __name__ == '__main__':
    main()
