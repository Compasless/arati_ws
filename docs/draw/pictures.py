#!/usr/bin/env python3
"""The pictures of the arati_ws pages that are not from a run: the water record and the plans of the pool.

    ARATI_SIM=/path/to/arati_sim python3 docs/draw/pictures.py [depth pool-line-check]

    depth              the water record of 15 December 2026, held at 0.2 m, the hull to scale at that depth (this repository's CSV)
    pool-line-check    the start of the pool from above, to scale, with the line check's loop (missions/line_check.py)

Needs numpy, Pillow and Chrome (CHROME="google-chrome-stable", or the distrobox wrapper for it). Writes docs/assets/diagrams/*.webp. The finals picture is a copy of arati_sim's own simulated final (docs/pictures/final.webp), with its score box painted over; it is not drawn here.
The three simulated pictures on the trajectory and filter pages (line-way, blind-way, place-kept) are drawn by the firmware repository's
docs/draw/simulated.py, which runs the firmware in the simulated pool; they are copied here, not redrawn.
"""
import csv
import math
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs' / 'assets' / 'diagrams'
SIM = pathlib.Path(os.environ.get('ARATI_SIM', ROOT.parent / 'arati_sim')).resolve()
FONTS = ROOT / 'docs' / 'assets' / 'fonts'
CHROME = os.environ.get('CHROME', 'google-chrome-stable').split()
INK, INK2, INK3, RULE, RED, SEA, AMBER, TEAL = '#e4e8ef', '#98a2b4', '#7b8598', '#1a2030', '#ff2a14', '#5a8dff', '#f88701', '#22d3c5'
YELLOW, PALE = '#f2c230', '#0c1424'
A, R = .351, .0855                                 # half the hull's length and width, m (702 by 171 mm)


# The hull from the CAD (arati_sim/arati_sim/hull.py, 457 000 triangles), its silhouette in metres, simplified to sixty points.
# HULL_SIDE: forward and down, the origin at the hull's middle. HULL_TOP: forward and starboard. Length 0.70 m; 0.41 m across at the
# waist, 0.10 m at the bow; 0.17 m deep.
HULL_SIDE = [
    (-0.160, -0.085), (-0.127, -0.086), (-0.125, -0.072), (-0.123, -0.086), (+0.121, -0.086),
    (+0.122, -0.069), (+0.125, -0.068), (+0.127, -0.086), (+0.155, -0.086), (+0.161, -0.082),
    (+0.239, -0.072), (+0.269, -0.062), (+0.309, -0.064), (+0.349, -0.058), (+0.352, -0.055),
    (+0.352, +0.033), (+0.309, +0.042), (+0.265, +0.040), (+0.239, +0.050), (+0.211, +0.052),
    (+0.195, +0.058), (+0.173, +0.058), (+0.141, +0.066), (+0.126, +0.065), (+0.125, +0.046),
    (+0.122, +0.047), (+0.121, +0.066), (+0.116, +0.065), (+0.115, +0.050), (+0.091, +0.050),
    (+0.090, +0.055), (+0.104, +0.069), (+0.102, +0.077), (+0.093, +0.086), (-0.087, +0.086),
    (-0.094, +0.079), (-0.094, +0.071), (-0.084, +0.057), (-0.083, +0.050), (-0.119, +0.050),
    (-0.121, +0.066), (-0.124, +0.065), (-0.125, +0.050), (-0.127, +0.066), (-0.143, +0.066),
    (-0.159, +0.060), (-0.195, +0.058), (-0.211, +0.052), (-0.239, +0.050), (-0.265, +0.040),
    (-0.309, +0.042), (-0.345, +0.036), (-0.352, +0.033), (-0.351, -0.056), (-0.309, -0.064),
    (-0.269, -0.062), (-0.239, -0.072), (-0.161, -0.082), (-0.160, -0.085),
]
HULL_TOP = [
    (-0.068, -0.205), (+0.061, -0.206), (+0.078, -0.191), (+0.094, -0.157), (+0.114, -0.083),
    (+0.122, -0.077), (+0.123, +0.070), (+0.126, +0.069), (+0.127, -0.078), (+0.227, -0.066),
    (+0.235, -0.062), (+0.251, -0.062), (+0.257, -0.058), (+0.281, -0.058), (+0.349, -0.048),
    (+0.352, -0.045), (+0.352, +0.043), (+0.321, +0.050), (+0.283, +0.052), (+0.279, +0.056),
    (+0.255, +0.056), (+0.251, +0.060), (+0.231, +0.060), (+0.225, +0.064), (+0.159, +0.070),
    (+0.155, +0.074), (+0.117, +0.074), (+0.090, +0.167), (+0.076, +0.191), (+0.061, +0.204),
    (-0.069, +0.202), (-0.086, +0.185), (-0.096, +0.167), (-0.114, +0.109), (-0.121, +0.074),
    (-0.155, +0.074), (-0.159, +0.070), (-0.225, +0.064), (-0.243, +0.058), (-0.279, +0.056),
    (-0.283, +0.052), (-0.305, +0.052), (-0.351, +0.044), (-0.352, -0.045), (-0.347, -0.048),
    (-0.281, -0.058), (-0.257, -0.058), (-0.253, -0.062), (-0.235, -0.062), (-0.197, -0.070),
    (-0.147, -0.074), (-0.143, -0.078), (-0.127, -0.078), (-0.125, -0.062), (-0.124, -0.077),
    (-0.120, -0.079), (-0.114, -0.111), (-0.096, -0.169), (-0.088, -0.185), (-0.068, -0.205),
]


_clip = [0]


def _poly(points, x, y, k, sx=1., sy=1.):
    return ' '.join(f'{x + sx * a * k:.1f},{y + sy * b * k:.1f}' for a, b in points)


def hull_side(x, y, k, shade=RED, alpha=1.):
    """Arati from the side, bow to the right, from the CAD's own silhouette: x, y the middle in px, k px a metre.
    Red at both ends, a dark band across the middle (the hull's middle section)."""
    _clip[0] += 1
    cid = f'hs{_clip[0]}'
    poly = _poly(HULL_SIDE, x, y, k)
    band = f'<rect x="{x - .148 * k:.1f}" y="{y - .3 * k:.1f}" width="{.296 * k:.1f}" height="{.6 * k:.1f}" fill="#2b3447" stroke="#4a566e" stroke-width="1" clip-path="url(#{cid})"/>'
    return (f'<g opacity="{alpha:.2f}"><defs><clipPath id="{cid}"><polygon points="{poly}"/></clipPath></defs>'
            f'<polygon points="{poly}" fill="{shade}"/>{band}</g>')


def hull_top(x, y, k, heading_deg, shade=RED, alpha=1.):
    """Arati from above, from the CAD's own silhouette: x, y the middle in px, k px a metre; the bow is at heading_deg,
    clockwise from straight up (0 is up the page, 90 is to the right)."""
    _clip[0] += 1
    cid = f'ht{_clip[0]}'
    poly = _poly(HULL_TOP, 0, 0, k)
    band = f'<rect x="{-.148 * k:.1f}" y="{-.3 * k:.1f}" width="{.296 * k:.1f}" height="{.6 * k:.1f}" fill="#2b3447" stroke="#4a566e" stroke-width="1" clip-path="url(#{cid})"/>'
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({heading_deg - 90:.2f})" opacity="{alpha:.2f}">'
            f'<defs><clipPath id="{cid}"><polygon points="{poly}"/></clipPath></defs>'
            f'<polygon points="{poly}" fill="{shade}"/>{band}<circle cx="{.33 * k:.1f}" cy="0" r="{max(1.5, .016 * k):.1f}" fill="{INK}"/></g>')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text(x, y, s, cls='', anchor='start', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'


def line(x1, y1, x2, y2, stroke, width=1., dash='', opacity=1.):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"{d} opacity="{opacity:.2f}"/>'


def polyline(points, stroke, width=1.5, opacity=1., dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)
    return f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" opacity="{opacity:.2f}"{d}/>'


def page(w, h, body, title):
    faces = (f"@font-face{{font-family:M;src:url('file://{FONTS}/manrope-latin.woff2');font-weight:200 800}}"
             f"@font-face{{font-family:Z;src:url('file://{FONTS}/zed-mono-extended.woff2')}}")
    style = (faces + f"text{{font-family:M,Manrope,Helvetica,Arial,sans-serif;fill:{INK}}}"
             f".n{{font-family:Z,'Zed Mono',ui-monospace,monospace;fill:{INK3};font-size:13px}}"
             f".s{{fill:{INK2};font-size:16px;font-weight:500}}.b{{font-size:24px;font-weight:700}}")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
           f'<style>{style}</style><rect width="{w}" height="{h}" fill="#000"/>' + ''.join(body) + '</svg>')
    return '<!doctype html><meta charset="utf-8"><body style="margin:0;background:#000">' + svg


def shoot(name, w, h, body, title):
    """Photograph the SVG at 2x with headless Chrome, in a folder under docs/draw that is removed afterwards."""
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / 'docs' / 'draw') as at:
        at = pathlib.Path(at)
        (at / 'p.html').write_text(page(w, h, body, title), encoding='utf-8')
        subprocess.run([*CHROME, '--headless=new', '--no-sandbox', '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=2',
                        f'--window-size={w},{h}', f'--screenshot={at}/p.png', f'file://{at}/p.html'], check=True, capture_output=True)
        img = Image.open(at / 'p.png').convert('RGB')
        path = OUT / f'{name}.webp'
        img.save(path, quality=84, method=6)
    print(path.relative_to(ROOT), img.size, path.stat().st_size // 1000, 'kB', flush=True)


# ── depth: the water record, held at 0.2 m ─────────────────────────────────
def depth_body():
    with open(ROOT / 'docs' / 'evidence' / 'recordings' / '2026-12-15-untethered-auto.csv', newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    win = [r for r in rows if '21:16:37' <= r['time'] <= '21:24:10']         # the run of the four missions, one after another
    secs = [int(r['time'][:2]) * 3600 + int(r['time'][3:5]) * 60 + int(r['time'][6:]) for r in win]
    tt = np.array([s - secs[0] for s in secs], float)
    dep = np.array([float(r['depth_m']) for r in win])
    armed = np.array([r['armed'] == 'ARMED' for r in win])                   # disarmed at the surface: not drawn
    hold = armed & np.array([r['mode'] in ('Auto', 'Depth hold') for r in win])
    h = dep[hold]
    within = float(np.mean(np.abs(h - .2) <= .03)) * 100
    W, H = 1100, 660
    k, top = 700., 200.
    Yd = lambda d: top + k * d
    body = [text(40, 58, 'Held at 0.2 metres: the depth of the water run, and the hull to scale at that depth', 'b'),
            text(40, 86, f'Recorded in water, 15 December 2026, untethered. One run of four missions: {len(h)} armed seconds in Auto or Depth hold.', 's'),
            line(40, top, 1060, top, SEA, 1.4), text(40, top - 10, 'surface', 'n', 'start', f'style="fill:{SEA}"')]
    for d in (.1, .2, .3):
        body.append(line(40, Yd(d), 1060, Yd(d), RULE, .8, '2 4'))
        body.append(text(40, Yd(d) - 6, f'{d:.1f} m', 'n', 'start'))
    body.append(line(40, Yd(.2), 1060, Yd(.2), AMBER, 1.2, '6 5', .8))
    body.append(hull_side(330, Yd(.2), k, shade=RED))
    body.append(text(330, Yd(.2) + 110, 'the hull, 0.70 m long, its middle at 0.20 m', 'n', 'middle', f'style="fill:{INK2}"'))
    px0, pw = 640, 400
    Xt = lambda s: px0 + pw * s / tt[-1]
    seg = []
    for a, b, ar in zip(tt, dep, armed):
        if ar:
            seg.append((Xt(a), Yd(b)))
        elif len(seg) > 1:
            body.append(polyline(seg, INK, 1.6, .9))
            seg = []
    if len(seg) > 1:
        body.append(polyline(seg, INK, 1.6, .9))
    run = []
    for a, b, hd in zip(tt, dep, hold):
        if hd:
            run.append((Xt(a), Yd(b)))
        elif len(run) > 1:
            body.append(polyline(run, AMBER, 1.6, .9))
            run = []
    if len(run) > 1:
        body.append(polyline(run, AMBER, 1.6, .9))
    for m in range(0, int(tt[-1]) + 1, 60):
        body.append(text(Xt(m), Yd(.35) + 24, f'{m // 60} min', 'n', 'middle'))
    body.append(text(px0, top - 14, 'depth against time, armed rows only', 'n', 'start', f'style="fill:{INK2}"'))
    body.append(text(40, 628, f'Depth below the surface, as the board recorded it, 1 Hz. Held rows (amber): mean {h.mean():.3f} m, sd {h.std():.3f} m, '
                             f'{within:.0f} % within 3 cm of 0.20 m.', 'n'))
    return W, H, body, dict(held=len(h), mean=float(h.mean()), sd=float(h.std()), within3=within)


# ── the pool, from above, to scale: arati_sim's arena (worlds/sauvc.yaml), the open places at their middles ──
def pool_frame(x_left, y_bottom, k, e0, n0):
    """(north, east) in metres to px: east is right, north is up. (e0, n0) is the metre at x_left, y_bottom."""
    return (lambda no, e: (x_left + (e - e0) * k, y_bottom - (no - n0) * k))


def plan_props():
    sys.path[:0] = [str(SIM)]
    from arati_sim.worlds import plan_of
    return plan_of('sauvc', 0)['props']


def pool_line_check_body():
    W, H = 1100, 660
    k = 62.
    P = pool_frame(520, 380, k, 0., 0.)                                    # the start at the middle of the page
    loop = [(2.0, 0.0), (3.0, 1.0), (2.0, 2.0), (0.0, 2.0), (-1.0, 1.0), (0.0, 0.0)]
    body = [text(40, 58, 'The line check: a loop of 9.6 metres that must end where it began', 'b'),
            text(40, 86, 'The start of the pool, from above, to scale. Points are the mission\'s own; the curve is the board\'s rule computed from them.', 's')]
    for n in range(-2, 13):                                                # a grid of one metre, from the start
        body.append(line(*P(n, -6), *P(n, 12), RULE, .8))
    for e in range(-6, 13):
        body.append(line(*P(-2, e), *P(12, e), RULE, .8))
    # the curve, the same rule as the board's, through the same points: centripetal Catmull-Rom
    pts = [np.array([0., 0.])] + [np.array([a, b]) for a, b in loop]
    p = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    curve = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = np.cumsum([0, *(math.sqrt(max(np.linalg.norm(q - r), 1e-6)) for q, r in ((b, a), (c, b), (d, c)))])
        for u in np.linspace(t[1], t[2], 40, endpoint=False):
            def mix(q, r, i, j, u=u, t=t):
                return ((t[j] - u) * q + (u - t[i]) * r) / (t[j] - t[i])
            a1, a2, a3 = mix(a, b, 0, 1), mix(b, c, 1, 2), mix(c, d, 2, 3)
            curve.append(mix(mix(a1, a2, 0, 2), mix(a2, a3, 1, 3), 1, 2))
    curve.append(p[-2])
    body.append(polyline([P(a, b) for a, b in curve], SEA, 2.5))
    for n, (a, b) in enumerate(loop, 1):
        c = P(a, b)
        body.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="5" fill="#000" stroke="{INK}" stroke-width="2"/>')
        body.append(text(c[0] + 9, c[1] - 7, str(n), 'n', 'start', f'style="fill:{INK}"'))
    st = P(0, 0)
    body.append(f'<circle cx="{st[0]:.1f}" cy="{st[1]:.1f}" r="7" fill="{INK}"/>')
    body.append(text(st[0] - 10, st[1] + 24, 'start, and the end', 'n', 'end', f'style="fill:{INK}"'))
    body.append(text(P(12, -6)[0] + 6, P(12, -6)[1] + 14, 'north: up the page', 'n', 'start'))
    body.append(text(P(-2, 12)[0] - 6, P(-2, 12)[1] - 8, 'east: right', 'n', 'end'))
    body.append(text(40, 628, 'Planned loop from missions/line_check.py: 9.6 m, ends where it began. BUILT, NEVER FLOWN. Not swum in water.', 'n'))
    body.append(line(60, 600, 60 + 5 * k, 600, INK2, 2))
    body.append(text(60, 590, '5 m', 'n', 'start'))
    return W, H, body


PICTURES = {
    'depth': ('depth-hold', 'Held at 0.2 metres', lambda: depth_body()[:3]),
    'pool-line-check': ('pool-line-check', 'The line check, from above', lambda: pool_line_check_body()),
}

if __name__ == '__main__':
    chosen = sys.argv[1:] or list(PICTURES)
    for name in chosen:
        if name not in PICTURES:
            raise SystemExit(f'unknown picture {name}: {" ".join(PICTURES)}')
        out_name, title, make = PICTURES[name]
        w, h, body = make()
        shoot(out_name, w, h, body, title)
