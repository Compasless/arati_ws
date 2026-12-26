"""The Surfacing Square: 2 x 2 m of white pipe on the surface. No size is needed: the hull's depth and how steeply it is seen say where it is."""
import math

import numpy as np
import pytest

from arati_vision.box_place import afloat_above

F, CX, CY = 1100.0, 640.0, 360.0
K = [[F, 0.0, CX], [0.0, F, CY], [0.0, 0.0, 1.0]]
RECT = None                                # air: no lens to undo


def _box(ahead, right, turned, depth, roll=0.0, pitch=0.0, side=2.05):
    """What a perfect detector would draw round it."""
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


@pytest.mark.parametrize('depth', [0.6, 1.0, 1.3])
def test_a_box_cut_by_the_top_of_the_picture_is_refused_or_still_right(depth):
    """From about 4 m its near side is above the picture, and the box ends at the picture's edge and not at the frame's."""
    cut = 0
    for ahead in np.arange(2.0, 8.0, 0.25):
        for right in (0.0, 0.8):
            for turned in (0.0, 0.3, math.pi / 4):
                cx, cy, w, h = _box(ahead, right, turned, depth)
                top, foot = max(0.0, cy - h / 2), cy + h / 2
                if foot < 5.0 or cx + w / 2 > 1270.0:
                    continue
                cut += cy - h / 2 < 0.0
                got = afloat_above(RECT, K, (cx, (top + foot) / 2, w, foot - top), depth, 0.0, 0.0, 2.05)
                assert got is None or math.dist(got[:2], (ahead, right)) < 0.15 + 2.0 * math.hypot(got[2], got[3]), (ahead, right, turned, got)
    assert cut > 3
