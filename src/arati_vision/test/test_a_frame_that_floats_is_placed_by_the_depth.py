"""The Surfacing Square: 2 x 2 m of white pipe on the surface. No size is needed: the hull's depth and how steeply it is seen say where it is."""
import math

import numpy as np
import pytest

from arati_vision.box_place import PIPE_M, afloat_above

F, CX, CY = 1100.0, 640.0, 360.0
K = [[F, 0.0, CX], [0.0, F, CY], [0.0, 0.0, 1.0]]
RECT = None                                # air: no lens to undo


def _box(ahead, right, turned, depth, roll=0.0, pitch=0.0, side=2.05):
    """What a perfect detector would draw round it."""
    depth -= PIPE_M                         # the pipe's lowest line is what the lens sees
    h, c, s = side / 2, math.cos(turned), math.sin(turned)
    corners = [(ahead + a * c - b * s, right + a * s + b * c, -depth) for a, b in ((h, h), (h, -h), (-h, -h), (-h, h))]
    cr, sr, cp, sp = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch)
    px = []
    for x, y, z in corners:
        x1, z1 = x * cp - z * sp, x * sp + z * cp                 # nose up by pitch, then rolled to starboard
        y2, z2 = y * cr + z1 * sr, -y * sr + z1 * cr
        px.append((CX + F * y2 / x1, CY + F * z2 / x1))
    (x0, y0), (x1, y1) = np.min(px, 0), np.max(px, 0)
    return (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0


@pytest.mark.parametrize('ahead, right', [(4.0, 0.0), (6.0, 1.0), (8.0, -2.0)])
@pytest.mark.parametrize('turned', [0.0, 0.3, math.pi / 4])
@pytest.mark.parametrize('roll, pitch', [(0.0, 0.0), (0.03, -0.05), (-0.05, 0.04)])
def test_its_middle_is_found_from_every_side_and_with_a_leaning_hull(ahead, right, turned, roll, pitch):
    got = afloat_above(RECT, K, _box(ahead, right, turned, 1.0, roll, pitch), 1.0, roll, pitch, 2.05)
    assert math.dist(got[:2], (ahead, right)) < 0.30, got             # a hull of 70 cm comes up inside 2 m when it is within 60 cm of the middle


def test_a_degree_of_lean_that_nobody_knows_is_inside_what_it_claims():
    for ahead in (4.0, 6.0, 8.0):
        got = afloat_above(RECT, K, _box(ahead, 0.0, 0.4, 1.0, 0.0, math.radians(0.7)), 1.0, 0.0, 0.0, 2.05)
        assert abs(got[0] - ahead) < 2.0 * got[2]


def test_what_is_not_above_the_lens_is_no_frame_on_the_surface():
    assert afloat_above(RECT, K, (640.0, 420.0, 200.0, 60.0), 1.0, 0.0, 0.0, 2.05) is None
    assert afloat_above(RECT, K, (640.0, 200.0, 200.0, 60.0), 0.0, 0.0, 0.0, 2.05) is None


def _seen(ahead, right, turned, depth, size=(1280, 720), side=2.05):
    """The box round what is left of it in the picture."""
    depth -= PIPE_M
    c, s, h, t = math.cos(turned), math.sin(turned), side / 2, np.linspace(-1.0, 1.0, 400)
    a, b = np.concatenate([np.stack([t, 1 + 0 * t]), np.stack([t, -1 + 0 * t]), np.stack([1 + 0 * t, t]), np.stack([-1 + 0 * t, t])], 1) * h
    x, y = ahead + a * c - b * s, right + a * s + b * c
    u, v = (CX + F * y / x)[x > 0.2], (CY - F * depth / x)[x > 0.2]
    in_it = (u >= 0) & (u <= size[0]) & (v >= 0) & (v <= size[1])
    if not in_it.any():
        return None
    u, v = u[in_it], v[in_it]
    return (u.min() + u.max()) / 2, (v.min() + v.max()) / 2, u.max() - u.min(), v.max() - v.min()


@pytest.mark.parametrize('depth', [0.6, 0.7, 1.0, 1.3])
def test_a_frame_cut_off_by_the_picture_is_placed_by_what_is_left_of_it(depth):
    """From about 4 m its near side is above the picture. The box's top is the picture's then: taken for the frame's, it put the square 1 m too
    far (simulated, 2026-12-27)."""
    cut = placed = 0
    for ahead in np.arange(2.5, 8.0, 0.25):
        for right in (0.0, 0.8):
            for turned in (0.0, 0.3, math.pi / 4):
                box = _seen(ahead, right, turned, depth)
                if box is None or box[3] < 5.0:
                    continue
                got = afloat_above(RECT, K, box, depth, 0.0, 0.0, 2.05, (1280, 720))
                cut += box[1] - box[3] / 2 < 1.0
                placed += got is not None and box[1] - box[3] / 2 < 1.0
                assert got is None or (abs(got[0] - ahead) < 2.0 * got[2] and abs(got[1] - right) < 2.0 * got[3]), (ahead, right, turned, got)
    assert cut > 10 and placed > 0.8 * cut, (cut, placed)
