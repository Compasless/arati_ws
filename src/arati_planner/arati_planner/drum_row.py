"""The row four drums stand in, from those of them that were seen: where to stand to see all of it.

SAUVC's mat is 8 by 2 m across the course and the drums stand on it in a row, the blue one anywhere among the red. One drum says nothing of
the row; two or more do, and one that was misread stands off it. Pure geometry, metres ahead and to the right of the hull.
"""
from __future__ import annotations

import itertools
import math
from typing import NamedTuple

OFF_ROW_M = 0.6         # a drum's middle from the row's line: the mat is 2 m deep, and a place is read to 0.3 m or so
LONGEST_M = 8.0         # the mat
APART_M = 0.8           # two nearer than this are one drum read twice
ACROSS_DEG = 40.0       # the row lies across the course to within this, or it is no row


class Row(NamedTuple):
    ahead: float            # its middle
    right: float
    facing_deg: float       # the way that looks at it square on, off the bow, + right
    drums: int              # how many of those given stand in it

    def before(self, metres: float) -> tuple:
        """`(ahead, right)` of the point so many metres before its middle, on the hull's side."""
        a = math.radians(self.facing_deg)
        return self.ahead - metres * math.cos(a), self.right - metres * math.sin(a)


def row_of(drums, course_deg: float = 0.0):
    """The Row most of `drums`, [(ahead, right)], stand in, or None: fewer than two, or none that lie across the course.

    `course_deg`: the way of the course off the bow now, for a hull that looks elsewhere."""
    apart = []
    for d in drums:
        if all(math.dist(d, o) >= APART_M for o in apart):
            apart.append((float(d[0]), float(d[1])))
    best = None
    for a, b in itertools.combinations(apart, 2):
        long = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
        facing = math.degrees(math.atan2(ux, -uy))                  # square to the line: one of the two ways
        if math.cos(math.radians(facing - course_deg)) < 0:
            facing += 180.0
        off = (facing - course_deg + 180.0) % 360.0 - 180.0
        if long > LONGEST_M or abs(off) > ACROSS_DEG:
            continue
        on = sorted((ux * (x - a[0]) + uy * (y - a[1]), x, y) for x, y in apart
                    if abs(ux * (y - a[1]) - uy * (x - a[0])) <= OFF_ROW_M)
        # One that stands further along than the mat is long is not on it: the fullest eight metres count.
        on = max(([q for q in on if first[0] <= q[0] <= first[0] + LONGEST_M] for first in on), key=len)
        miss = sum(abs(ux * (y - a[1]) - uy * (x - a[0])) for _, x, y in on)
        score = (len(on), -miss)
        if best is None or score > best[0]:
            best = (score, Row((on[0][1] + on[-1][1]) / 2, (on[0][2] + on[-1][2]) / 2, (facing + 180.0) % 360.0 - 180.0, len(on)))
    return best and best[1]
