"""Where the thing in a box is from the lens: its range from its known size, and its bearing.

The one copy of this arithmetic: the mission's `range_to` and what the manager tells the board
both read it.
"""
from __future__ import annotations

import math
from typing import NamedTuple

import numpy as np

END_PX = 4.0            # a box that ends this near the edge of the picture may go on beyond it


def _through(rect, points):
    return points if rect is None else rect.rectify(points)     # None: air, and no lens to undo


def box_bearing(rect, K_rect, cx: float, cy: float) -> float:
    """Radians right of the lens to a point of the picture, through the port."""
    u = float(_through(rect, [[cx, cy]])[0][0])
    return math.atan2(u - float(K_rect[0][2]), float(K_rect[0][0]))


EDGE_SD_PX = 3.0        # what a box's width or height reads wrong by, from its two edges together
WIDE_SD, TALL_SD = 0.06, 0.03   # and the share that stays at any size: a thing turned away is
                                # narrower, and nothing upright is shorter


class Place(NamedTuple):
    range_m: float
    sd_m: float
    bearing: float          # radians right of the lens


def box_place(rect, K_rect, box, width_m: float, height_m: float = math.nan, image_height: float = 0.0,
              shares=(math.nan, math.nan)):
    """The `Place` of an upright thing of a known size in a box `(cx, cy, w, h)` px, or None.

    Its width and its height each give a range; they are weighted by how well a box of that many
    pixels tells it. A bump flare is 5 px wide and 220 tall at 5 m: its height places it. The
    height counts only when `image_height` is known and both ends are in the picture.

    The EDGES go through the port, then the pinhole at K_rect: a box shrinks by the refraction at
    ITS field angle.

    `shares`: by how much this thing's own width and height may be wrong (`target_geometry.shares_for`), where that is more than a box's own error.
    """
    wide_sd, tall_sd = (mine if mine > 0.0 else any_s for mine, any_s in zip(shares, (WIDE_SD, TALL_SD)))
    cx, cy, w_px, h_px = (float(v) for v in box)
    if w_px <= 0.0:
        return None
    e = _through(rect, [[cx - w_px / 2.0, cy], [cx + w_px / 2.0, cy],
                        [cx, cy - h_px / 2.0], [cx, cy + h_px / 2.0]])
    f_px, wide, tall = float(K_rect[0][0]), abs(float(e[1][0] - e[0][0])), abs(float(e[3][1] - e[2][1]))
    says = []
    if width_m > 0.0 and wide > 0.0:
        says.append((f_px * width_m / wide, math.hypot(EDGE_SD_PX / wide, wide_sd)))
    if height_m > 0.0 and tall > 0.0 and whole_height(cy, h_px, image_height):
        says.append((float(K_rect[1][1]) * height_m / tall, math.hypot(EDGE_SD_PX / tall, tall_sd)))
    if not says:
        return None
    weights = [1.0 / share ** 2 for _, share in says]
    z = math.exp(sum(w * math.log(far) for w, (far, _) in zip(weights, says)) / sum(weights))
    u = 0.5 * float(e[0][0] + e[1][0]) - float(K_rect[0][2])
    slant = math.hypot(1.0, u / f_px)
    return Place(z * slant, z * slant / math.sqrt(sum(weights)), math.atan2(u, f_px))


def whole_height(cy: float, h_px: float, image_height: float) -> bool:
    """Whether the top and the foot of a box are both in the picture."""
    return image_height > 0.0 and cy - h_px / 2.0 > END_PX and cy + h_px / 2.0 < image_height - END_PX


def cut_off(cx: float, w_px: float, image_width: float, margin: float) -> bool:
    """Whether a box runs out of the side of the picture, so that its width and its middle are the
    picture's and not the thing's, by `margin` half-widths. False when the picture's size is unknown."""
    band = image_width / 2.0 * margin
    return image_width > 0.0 and (cx - w_px / 2.0 <= band or cx + w_px / 2.0 >= image_width - band)


def place_below(rect, K_rect, cx: float, cy: float, height_m: float, roll: float, pitch: float):
    """`(ahead, right)` of the lens, level metres, of what a camera that looks down sees at a point
    of the picture `height_m` below it. The top of the picture is ahead. Roll and pitch (radians, the
    board's signs) take the lean out: 3 degrees of pitch moves the picture 5 cm at 1 m. None when the
    ray does not go down."""
    u, v = (float(c) for c in _through(rect, [[cx, cy]])[0])
    ahead, right = -(v - float(K_rect[1][2])) / float(K_rect[1][1]), (u - float(K_rect[0][2])) / float(K_rect[0][0])
    cr, sr, cp, sp = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch)
    x, y, z = ahead * cp + (right * sr + cr) * sp, right * cr - sr, -ahead * sp + (right * sr + cr) * cp
    return (height_m * x / z, height_m * y / z) if z > 0.2 and height_m > 0.0 else None


def round_below(rect, K_rect, box, height_m: float, roll: float, pitch: float, radius_m: float, image_size):
    """`(ahead, right, sd_ahead, sd_right)` of the MIDDLE of a round thing seen from above, `height_m` below the lens, or None.

    A drum 0.6 m wide does not fit in a picture 0.48 m high, so the middle of its box is the picture's as much as the drum's: a
    ball was let go 33 cm off one (simulated, 2026-12-25). Its size is known, so one edge in the picture is enough: the middle is
    a radius from it. With neither edge of an axis in sight the drum fills the picture, and its middle is no further from the
    picture's than what is left of the radius.
    """
    (cx, cy, w, h), (wide, tall) = (float(v) for v in box), (float(v) for v in image_size)

    def at(x, y):
        return place_below(rect, K_rect, x, y, height_m, roll, pitch)
    top, foot, left, right = (at(cx, cy - h / 2), at(cx, cy + h / 2), at(cx - w / 2, cy), at(cx + w / 2, cy))
    if None in (top, foot, left, right):
        return None

    def middle(low, high, low_seen, high_seen):
        if low_seen and high_seen:
            return (low + high) / 2, 0.03
        if low_seen or high_seen:
            return (low + radius_m if low_seen else high - radius_m), 0.05
        return (low + high) / 2, max(0.05, radius_m - (high - low) / 2)
    ahead, sd_ahead = middle(foot[0], top[0], cy + h / 2 < tall - END_PX, cy - h / 2 > END_PX)
    aside, sd_aside = middle(left[1], right[1], cx - w / 2 > END_PX, cx + w / 2 < wide - END_PX)
    return ahead, aside, sd_ahead, sd_aside


# Slope: what an edge of a found frame is off by, from 13 000 boxes of 17 simulated flights. Its foot is exact. Its sides are, too, until the frame's
# near side leaves the picture: the box then goes by the blue markers under the corners, and is up to 0.1 off.
FOOT_SD, SIDE_SD, SIDE_CUT_SD = 0.004, 0.015, 0.08
PIPE_M = 0.03           # a floating pipe is seen by its lowest line, 1 to 5 cm under the surface by how fat it is and what hangs on it
AFLOAT_SD_M = 0.036     # that, and a depth zeroed 3 cm off: afloat, the hull read 0.10 to 0.17 m (2026-12-15)


def afloat_above(rect, K_rect, box, depth_m: float, roll: float, pitch: float, side_m: float, size=None):
    """`(ahead, right, sd_ahead, sd_right)` of the middle of a square frame that floats, seen from below and before it, or None.

    The surface is flat and the board knows its depth, so a frame on it is known by three numbers: where its middle is, and how it is turned. For
    every turn it is laid where its outline, cut off where the picture (`size`) ends, has the box's edges; what they leave open is in the answer's
    doubt. An edge of the picture taken for the frame's own put the square 1 m too far (simulated, 2026-12-27). `depth_m`: the lens under the surface.
    """
    cx, cy, w, h = (float(v) for v in box)
    depth_m -= PIPE_M
    if not (depth_m > 0.0 and w > 0.0 and h > 0.0):
        return None
    wide, high = size or (0.0, 0.0)
    side = SIDE_CUT_SD if size and cy - h / 2 < 4.0 else SIDE_SD
    sd_edge = np.array([side, side, FOOT_SD, FOOT_SD])
    ends = [[cx - w / 2, cy], [cx + w / 2, cy], [cx, cy - h / 2], [cx, cy + h / 2]]
    if size:
        ends = np.clip(ends, 0.0, size)
    slope = lambda points: (np.asarray(_through(rect, points), float) - [K_rect[0][2], K_rect[1][2]]) / [K_rect[0][0], K_rect[1][1]]  # noqa: E731
    seen = slope(ends)[[0, 1, 2, 3], [0, 0, 1, 1]]
    ends = slope([[0.0, cy], [wide, cy], [cx, 0.0], [cx, high]])[[0, 1, 2, 3], [0, 0, 1, 1]] if size else (-9.0, 9.0, -9.0, 9.0)
    planes = np.array([[1.0, 0, 0], [-ends[0], 1, 0], [ends[1], -1, 0], [-ends[2], 0, 1], [ends[3], 0, -1]])      # what the lens sees is on the good side of all
    cr, sr, cp, sp = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch)
    turned, k = np.radians(np.arange(0.0, 90.0, 10.0)), side_m / 2                                                 # it looks the same after a quarter turn
    c, s = np.cos(turned), np.sin(turned)
    corner = k * np.stack([[c - s, s + c], [c + s, s - c], [s - c, -s - c], [-c - s, c - s]]).transpose(2, 0, 1)      # turn, corner, (ahead, right)

    def looks(p):
        """The box's edges, as slopes, of the frame at `p` (one place a turn), nan where none of it is in the picture."""
        x, y = (corner + p[:, None]).transpose(2, 0, 1)
        a, d = x * cp + depth_m * sp, x * sp - depth_m * cp                # nose up by `pitch`, then down to starboard by `roll`
        one = np.stack([a, y * cr + d * sr, d * cr - y * sr], -1)
        way = np.roll(one, -1, 1) - one
        here, there = one @ planes.T - [0.2, 0, 0, 0, 0], way @ planes.T
        with np.errstate(divide='ignore', invalid='ignore'):
            cross = -here / there
            start = np.where(there > 0, cross, np.where((there == 0) & (here < 0), np.inf, -np.inf)).max(-1).clip(0.0)
            stop = np.where(there < 0, cross, np.inf).min(-1).clip(None, 1.0)
            q = one[:, :, None] + way[:, :, None] * np.stack([start, stop], -1)[..., None]
            u, v = q[..., 1] / q[..., 0], q[..., 2] / q[..., 0]
        out = ~(start < stop)
        lo, hi = (lambda e: np.where(out[..., None], np.inf, e).min((1, 2))), (lambda e: np.where(out[..., None], -np.inf, e).max((1, 2)))
        got = np.stack([lo(u), hi(u), lo(v), hi(v)], -1)
        return np.where(np.isfinite(got), got, np.nan)

    # The far side first: it is the last to leave the picture.
    low = seen[3] * cp * cr - sp
    if low > -0.03:
        return None                                         # not above the lens, or too flat to say how far
    far = max(depth_m / -low - 0.6 * side_m, 0.5)
    p = np.tile([far, (seen[0] + seen[1]) / 2 * far], (len(turned), 1))
    for _ in range(10):
        now = looks(p)
        J = np.stack([(looks(p + d) - now) / 1e-4 for d in np.eye(2) * 1e-4], -1)
        J, off = np.nan_to_num(J) / sd_edge[:, None], np.nan_to_num(seen - now) / sd_edge
        A = J.transpose(0, 2, 1) @ J + 1e-7 * np.eye(2)
        step = np.linalg.solve(A, J.transpose(0, 2, 1) @ off[..., None])[..., 0].clip(-1.0, 1.0)
        p = p + step
        if np.abs(step).max() < 0.02:
            break
    off = (seen - looks(p)) / sd_edge
    worst = np.where(np.isfinite(off).all(1), np.abs(off).max(1), np.inf)
    if worst.min() > 5.0:                                   # no frame of this size looks so: the box is of something else
        return None
    chi = np.where(np.isfinite(worst), (np.nan_to_num(off) ** 2).sum(1), np.inf)
    sure = np.exp(-(chi - chi.min()) / 2)
    sure /= sure.sum()
    ahead, right = sure @ p
    if ahead < 0.5:
        return None
    spread = ((p - [ahead, right]).T * sure) @ (p - [ahead, right]) + np.tensordot(sure, np.linalg.inv(A), 1)
    r = math.hypot(ahead, right)
    # 0.7 degrees of lean nobody told us of, and the depth's own doubt.
    along, across = 0.05 + math.hypot(math.radians(0.7) * (r ** 2 + depth_m ** 2) / depth_m, AFLOAT_SD_M * r / depth_m), 0.05 + 0.02 * r
    c, s = ahead / r, right / r
    sd = math.sqrt(spread[0, 0] + (along * c) ** 2 + (across * s) ** 2), math.sqrt(spread[1, 1] + (along * s) ** 2 + (across * c) ** 2)
    return (float(ahead), float(right), *sd) if max(sd) < 0.5 * max(r, 2.0) else None
