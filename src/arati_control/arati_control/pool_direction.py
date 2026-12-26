"""Which way the pool lies on the board's compass, read off its own floor.

Tiles are laid square to the walls, and the bottom camera reads their direction twice a second (flow/tile_grating.py, flow/joints.py). A reading and the
board's heading at the same instant say where the pool's bearing 0 is, but for a quarter turn, and which quarter is known from how the hull was put down.
No compass is in it, so nothing drifts, and hands need not lay the hull straight. In the simulated pool a reading together with nine more was within 0.2
degrees over tiles, bricks and mosaic, and creased sheets, cloth and hard sunlight said nothing (arati_sim/tools/score_direction.py, 2026-12-27).

A bottom camera that sits crooked on the hull does no harm here: the path is measured by the same camera, and is crooked by as much.

    floor = PoolDirection()
    floor.add(grid_deg, yaw_rad)       # at the instant of the picture
    floor.north(near_rad)              # rad on the board's compass, or None
"""
from __future__ import annotations

import collections
import math

QUARTER = math.pi / 2
LOOKS = 20                      # 10 s of them: what the pool lies like now, should the board's heading wander
ENOUGH = 8
AGREE = math.radians(1.5)
CROOKED = math.radians(20.0)    # hands do not lay a hull further off than this; past 45 degrees it would be the next wall
TURN_SD = math.radians(1.0)     # how far the props of a map may be turned against the tiles: judged, the reading itself is far better


def _off(a: float, b: float) -> float:
    return (a - b + QUARTER / 2) % QUARTER - QUARTER / 2


class PoolDirection:
    def __init__(self):
        self._looks, self._said = collections.deque(maxlen=LOOKS), None

    def add(self, grid_deg: float, yaw_rad: float) -> None:
        if not (math.isfinite(grid_deg) and math.isfinite(yaw_rad)):
            return
        self._looks.append((yaw_rad - math.radians(grid_deg)) % QUARTER)
        best = max(self._looks, key=lambda m: sum(abs(_off(q, m)) < AGREE for q in self._looks))
        near = sorted(d for q in self._looks if abs(d := _off(q, best)) < AGREE)
        if len(near) >= max(ENOUGH, len(self._looks) / 2):
            self._said = (best + near[len(near) // 2]) % QUARTER

    def north(self, near_rad: float):
        """Bearing 0 of the pool, the quarter nearest to `near_rad`; None before enough looks agree, or when hands would have had to lay the hull that far off."""
        if self._said is None:
            return None
        off = _off(self._said, near_rad)
        return near_rad + off if abs(off) <= CROOKED else None
