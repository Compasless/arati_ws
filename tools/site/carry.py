"""The numbers behind "in the dark" on the site (docs/mind.html#carry): what carries the hull's speed when the bottom camera sees no floor.

    BOARD=~/…/arati_sim/board/build/libboard.so python3 tools/site/carry.py ~/…/arati_sim docs/_data/carry.json      # about six minutes on five cores

One drawn line, swum by the board's own firmware in arati_sim's hull and water, six times: the camera away for 0, 1, 3, 5, 10 and 15 s from the eighth second on. Its track, its
true speed, the speed the board believes and the doubt it states are kept, five a second. Then 24 other lines for each length: how far off is the end?
"""
import json
import math
import multiprocessing
import sys

import numpy as np

SIM, OUT = sys.argv[1:3] if len(sys.argv) > 2 else (None, None)
if not SIM:
    sys.exit(__doc__)
sys.path[:0] = [SIM, SIM + '/tools']
import fly_fast  # noqa: E402  arati_sim's
import fly_path  # noqa: E402

GAPS, DARK_AT = (0, 1, 3, 5, 10, 15), 8.
SHOWN = [(2., .2, None, None), (4., 1.6, None, None), (6.2, 1.4, None, None), (7.6, -.4, None, None), (9.6, -.6, None, None)]
PATH, DIST, SPEED = fly_path.PATH, 10, .35


class Swim(fly_path.Drawn):
    def __init__(self, *a, **k):
        self.believed = []
        super().__init__(*a, **k)

    def hear(self, m):
        if m.get_type() == 'DEBUG_VECT' and m.name == 'VM_V':
            self.believed.append((self.board.time, m.x, m.y, m.z))
        super().hear(m)


def a_line(rng):
    points, x, y, way = [], 0., 0., 0.
    for _ in range(5):
        way = np.clip(way + math.radians(rng.uniform(-70, 70)), -1.5, 1.5)
        far = rng.uniform(1.6, 2.4)
        x, y = x + far * math.cos(way), y + far * math.sin(way)
        points.append((x, y, None, None))
    return points


def swum(job):
    gap, seed, shown = job
    rng = np.random.default_rng(seed)
    to = rng.uniform(0, 2 * math.pi)
    f = Swim(seed, [('hull.current', (.03 * math.cos(to), .03 * math.sin(to), 0)), *fly_fast.swell(rng, 1.)])
    f.scale = 1.                                              # the camera's own error of height is another story than the dark
    f.dive(1., (8., 0.))
    for k in range(4):                                        # the hull is learnt on the way, as in any run
        f.move(DIST, (3., -3.)[k % 2], .4, 0, 20)
        f.move(DIST, (1.5, -1.5)[k % 2], .3, 1, 15)
    f.run(6)
    points = SHOWN if shown else a_line(rng)
    line, b, first = f.upload(points), f.board, len(f.rows)
    began = b.time
    bow = float(np.unwrap(np.radians([r[6] for r in f.rows[-500:]])).mean())
    a, due, run = b['hull.at'].copy(), [began + DARK_AT] if gap else [], f.run

    def dark():
        if due and b.time >= due[0]:
            f.flow_due, due[:] = due[0] + gap, []
    f.run = lambda seconds, each=None: run(seconds, lambda: dark() or (each() if each else False))
    said = f.move(PATH, len(points), SPEED, 1, 200, line)
    f.run(.5)
    c, s = math.cos(bow), math.sin(bow)
    r = np.array([q[:9] for q in f.rows[first:]], float)
    n, e = r[:, 1] - a[0], r[:, 2] - a[1]
    x, y, drawn = c * n + s * e, c * e - s * n, fly_path.curve(points, 1.)
    off = float(np.hypot(x[-1] - drawn[-1, 0], y[-1] - drawn[-1, 1]))
    if not shown:
        return gap, off
    t, v = r[:, 0] - began, np.array([q for q in f.believed if q[0] >= began])
    at = np.arange(0, t[-1], .2)

    def kept(times, values):
        return np.interp(at, times, values).round(3).tolist()
    return dict(gap=gap, said=said[1], off=round(off, 3), t=at.round(1).tolist(), x=kept(t, x), y=kept(t, y), v=kept(t, r[:, 7]), b=kept(v[:, 0] - began, v[:, 1]),
                s=kept(v[:, 0] - began, v[:, 3]), line=drawn[::8, :2].round(2).tolist())


if __name__ == '__main__':
    with multiprocessing.Pool(5) as pool:
        flights = pool.map(swum, [(gap, 7, True) for gap in GAPS], 1)
        others = pool.map(swum, [(gap, 200 + k, False) for gap in GAPS for k in range(24)], 1)
    ends = [dict(gap=gap, n=24, mid=round(100 * float(np.median([o for g, o in others if g == gap])), 1), most=round(100 * float(np.percentile([o for g, o in others if g == gap], 95)), 1)) for gap in GAPS]
    with open(OUT, 'w') as f:
        json.dump(dict(flights=flights, ends=ends), f, separators=(',', ':'))
    print([(q['gap'], q['said'], round(100 * q['off'])) for q in flights], ends)
