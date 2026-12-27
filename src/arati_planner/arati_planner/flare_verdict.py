"""Did the hull really hit a flare? A pure verdict from what the forward camera saw just before the nose reached it.

The board's jolt is not enough: a light foot topples without one, so a silent pass proves nothing. The camera gives a
second, independent reading: where the flare stood in the picture at its last sighting before the nose got there.

Geometry. The pole is 0.8 m tall on a 2 m floor, and the hull's centre runs about 0.7 m above the floor when it
touches a flare. Near the bow the flare's foot is below the bottom edge of the picture, so a box that touches the bottom
edge means the flare is closer than `r_clip`. At that range the bearing bounds the lateral offset: |lateral| <= r_clip *
|tan(bearing)|. A bound inside the hull's half width is a contact.

Constants: the forward camera's calibration in water (pi_forward_1280x720.json, hfov/vfov in water, Snell through the
flat port). `W_HULL` is the half width at the roll pods (319.5 mm across the pods in the CAD). `W_MISS` is the owner's
0.3 m line for "swam past".
"""
import math
from dataclasses import dataclass
from typing import Optional, Tuple

W_HULL = 0.16                 # half width of the hull at the roll pods, m (CAD: 319.5 mm across)
W_MISS = 0.30                 # a pass this far off is a miss, m (owner's line)
MAX_AGE_S = 3.0               # a sighting older than this says nothing about the crossing, s
POLE_TALL = 0.8               # flare height, m (rulebook)
WIDTH, HEIGHT = 1280, 720
CX0, CY0 = 675.4, 290.3       # principal point of the forward camera, px (air calibration)
HFOV_WATER_DEG, VFOV_WATER_DEG = 53.593, 33.741      # the same calibration measured through the water
FX_W = (WIDTH / 2) / math.tan(math.radians(HFOV_WATER_DEG / 2))     # about 1269 px
FY_W = (HEIGHT / 2) / math.tan(math.radians(VFOV_WATER_DEG / 2))    # about 1188 px
VFOV_LOW = math.atan((HEIGHT - CY0) / FY_W)                          # angle below the axis of the picture's bottom edge


@dataclass(frozen=True)
class Sighting:
    """The last forward-camera box of the flare before the crossing, and the hull's state at that time."""
    age_s: float              # seconds between that box and the crossing
    box_h_px: float           # box height, px
    bearing_tan: float        # (box centre x - CX0) / FX_W: the tangent of the bearing, + to the right
    clipped_bottom: bool      # the box runs into the bottom edge of the picture
    clipped_side: bool        # the box runs into the left, right or top edge
    camera_height_m: float    # the floor minus the hull's centre: the camera is about this high above the floor


def r_clip(camera_height_m: float) -> float:
    """The nearest range at which the floor (and the foot of the flare) is still in the picture."""
    return camera_height_m / math.tan(VFOV_LOW)


def verdict(s: Optional[Sighting]) -> Tuple[str, str]:
    """'hit', 'missed' or 'not sure', with the reason in words."""
    if s is None or s.age_s > MAX_AGE_S:
        return 'not sure', 'no sighting of it in the 3 s before the nose reached it'
    if s.clipped_side:
        return 'not sure', 'it was at the side of the picture: how far off to the side is not known'
    rc = r_clip(s.camera_height_m)
    tan_b = abs(s.bearing_tan)
    if s.clipped_bottom or FY_W * POLE_TALL / max(s.box_h_px, 1e-6) < rc:
        bound = rc * tan_b
        if bound <= W_HULL:
            return 'hit', f'seen at the bottom edge, at most {rc:.2f} m away, {bound:.2f} m off the centreline: inside the hull'
        return 'not sure', f'seen at the bottom edge, up to {bound:.2f} m off the centreline: the hull may have missed it'
    rng = FY_W * POLE_TALL / s.box_h_px
    return 'not sure', f'seen whole at {rng:.1f} m: the range is not trusted this close yet'
