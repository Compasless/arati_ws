"""`arati.go_to('flare_red')`: to a thing the cameras saw on this run or the pool's map knows, and stop before it.

The board flies there by the place it keeps, in one move (`go_to_seen`), so a late or a missing picture does not move the hull. What is
here is what a mission wants to say about it: how near, how fast, for how long, how often again, how it is looked for, how far at the
most and which way.
"""
from __future__ import annotations

import math
import time as _time

from .client import MoveFailed, MoveRejected
from .swim import refused_for_s

WAYS = {'straight': 'turn,ahead', 'sideways': 'aside,ahead', 'curve': 'turn,ahead'}
GLIMPSE_S = 2.0             # to be in the picture at all, before the memory is asked
CURVE_FROM_M = 1.5          # nearer than this there is no room for a curve
CURVE_BEND_DEG = 100.0      # and past this off the bow a curve would first swim away from it
FACE_M = 0.05               # of a move that only turns to it


class Went:
    """What came of it: true when the hull stands there. `why` says it in words, `left_m` is how far it is still off."""

    def __init__(self, ok: bool, why: str, left_m: float = math.nan, tries: int = 0):
        self.ok, self.why, self.left_m, self.tries = bool(ok), why, float(left_m), int(tries)

    def __bool__(self):
        return self.ok

    def __repr__(self):
        return f"{'there' if self.ok else 'not there'}: {self.why}"


def go_to(arati, name, *, stop: float = 1.0, speed: float = 0.4, seconds: float = 60.0, tries: int = 2,
          search: str | None = None, metres: float | None = None, way: str = 'straight', camera: str | None = None) -> Went:
    """See `AratiMission.go_to`."""
    key = str(getattr(name, 'class_name', name)).strip().lower()
    if way not in WAYS:
        raise ValueError(f'go_to: way is {", ".join(WAYS)}; not {way!r}')
    if not (stop >= 0 and speed > 0 and seconds > 0 and int(tries) >= 1 and (metres is None or metres > 0)):
        raise ValueError(f'go_to {key!r}: stop is 0 or more, speed, seconds and metres more than 0, tries 1 or more')
    end, cam, why, go = _time.monotonic() + float(seconds), camera or arati.camera, 'never seen, and not on the map', 0

    def said(ok, why, left=math.nan):
        out = Went(ok, why, left, go)
        if ok:                              # two lines: rclpy refuses one that changes its severity
            arati.log.info(f'[GO TO] {key!r}: {out!r}')
        else:
            arati.log.warning(f'[GO TO] {key!r}: {out!r}')
        return out

    arati._resume_default_detector(cam)
    while go < int(tries):
        go += 1
        if not (arati.wait_for(key, camera=cam, timeout=min(GLIMPSE_S, max(0.0, end - _time.monotonic())))
                or arati.remembered(key)):
            if not search:
                return said(False, f"{why}; it was not told to search: search='look'")
            if not arati.search(key, how=search, seconds=max(0.0, end - _time.monotonic()), camera=cam):
                return said(False, f'{why}; searched: {search}')
        here = _place(arati, key)
        if here is None:                    # in the picture, and nobody can say where: cut off by its edge
            arati.turn_until_whole(key, cam)
            here = _place(arati, key)
            if here is None:
                why = 'seen, but not where it stands'
                continue
        far, aside = here
        short = float(stop) if metres is None else max(float(stop), far - float(metres))
        left = end - _time.monotonic()
        if left <= 0:
            return said(False, f'{seconds:g} s were up', far - stop)
        if way == 'curve' and far - short > CURVE_FROM_M and abs(aside) < CURVE_BEND_DEG:
            if not arati.follow(curve_to(far - short, aside), speed=speed, seconds=left):
                why = 'the curve was not swum to its end'
        ok, why = _fly(arati, key, WAYS[way], short, speed, end)
        now = _place(arati, key)
        off = (now[0] if now else short) - stop
        if ok and metres is not None and short > stop:
            return said(False, f'{metres:g} m swum, as far as it was told', off)
        if ok:
            return said(True, f'{short:g} m from it', off)
        if ok is None:                      # it did not start: asking again changes nothing
            break
    return said(False, why)


def curve_to(way_m: float, aside_deg: float) -> list:
    """Two points of an arc that sets off along the bow and ends at `way_m`, `aside_deg` off it now."""
    a = math.radians(aside_deg)
    end = (way_m * math.cos(a), way_m * math.sin(a))
    # The arc through both with the bow along it at first turns by twice the angle; its middle is half that angle off the bow.
    chord = way_m / 2 / max(math.cos(a / 2), 0.2)
    return [(chord * math.cos(a / 2), chord * math.sin(a / 2)), end]


def _place(arati, key):
    """`(metres, degrees off the bow)` by the best there is, or None."""
    known = arati.remembered(key)
    return (known[0].range_m, known[0].bearing_deg) if known else None


def _fly(arati, key, axes, short, speed, end) -> tuple:
    """`(True, '')` there; `(False, why)` it went and is not there; `(None, why)` it did not start."""
    asked = _time.monotonic()
    while True:
        try:
            arati.go_to_seen(key, axes=axes, target=short, speed_mps=float(speed), timeout=max(5.0, end - _time.monotonic()))
            return True, ''
        except (MoveFailed, MoveRejected) as exc:
            code, floor = getattr(exc, 'code_name', 'DENIED'), 'fresh velocity' in str(exc)
            if code in ('ABORTED', 'PREEMPTED'):
                raise
            now = _time.monotonic()
            if now >= end:
                return False, 'its time was up'
            if code != 'DENIED':
                if not floor:
                    return False, str(exc)
                asked = now                 # it was on its way: the rest of it, once the floor is seen again
            elif not floor or now >= min(end, asked + refused_for_s(exc)):
                return None, str(exc)
            arati.pause(0.5)
