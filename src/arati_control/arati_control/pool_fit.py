"""How the pool of the course file lies on the hull's own path: shifted, turned and stretched as the props that were seen say.

The path starts where the hull was armed, and bearing 0 is where the bow pointed then. A bow one degree off, or a camera whose metre is 2 % out, puts a thing
22 m away half a metre beside its place. One seen prop can only shift the map. Two or more far apart tell the turn and the stretch as well, and what is
known of both beforehand keeps one badly placed prop from turning the pool: a start is laid within four degrees, a metre within three hundredths.

    place = fit([(told_x, told_y, seen_x, seen_y, sd), ...], north)
    place(x, y)            # of the pool, on the path's axes
"""
from __future__ import annotations

import math
from typing import NamedTuple

import numpy as np

TURN_SD = math.radians(4.0)     # how far off bearing 0 hands put a hull down: judged, nobody has measured it
METRE_SD = 0.03                 # of the bottom camera's metre, before a tile or the depth was taped
SHIFT_SD_M = 2.0
STRAY = 3.0                     # sigma: a prop further off than this from what the others say is left out


class Lies(NamedTuple):
    """x' = cos_m x - sin_m y + dx,  y' = sin_m x + cos_m y + dy: the turn's cosine and sine, times the metre."""
    cos_m: float
    sin_m: float
    dx: float
    dy: float
    props: int                  # how many it stands on

    def __call__(self, x: float, y: float) -> tuple:
        return self.cos_m * x - self.sin_m * y + self.dx, self.sin_m * x + self.cos_m * y + self.dy


def fit(pairs, north: float, turn_sd: float = TURN_SD) -> Lies:
    """The most likely lie of the pool. `north`: bearing 0 on the path's axes, rad, and how sure; `sd` of a pair: the tape's and the sighting's together, m."""
    c, s, left = math.cos(north), math.sin(north), list(pairs)
    while True:
        rows, got, know = [], [], np.diag([METRE_SD ** -2, turn_sd ** -2, SHIFT_SD_M ** -2, SHIFT_SD_M ** -2])
        for x, y, u, v, sd in left:
            X, Y = c * x - s * y, s * x + c * y
            rows += [[X / sd, -Y / sd, 1 / sd, 0], [Y / sd, X / sd, 0, 1 / sd]]
            got += [(u - X) / sd, (v - Y) / sd]
        if not rows:
            return Lies(c, s, 0.0, 0.0, 0)
        A, z = np.array(rows), np.array(got)
        k, w, dx, dy = np.linalg.solve(A.T @ A + know, A.T @ z)
        off = np.hypot(*(z - A @ [k, w, dx, dy]).reshape(-1, 2).T)
        if len(left) < 3 or off.max() <= STRAY:
            return Lies(c * (1 + k) - s * w, s * (1 + k) + c * w, float(dx), float(dy), len(left))
        left.pop(int(off.argmax()))
