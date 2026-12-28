"""SAUVC finals: the gate, the three flares in order, the drum when there is a dropper, the Surfacing Square when it is on the map, up.

    ros2 run arati_planner mission sauvc_full

Points: gate 15, a flare 20 each, all three in the order given 60 more, the blue drum 30, surfacing 5 and 20 more inside the square, and 0.03 for every second left of 900.
Only the best attempt counts, and a new one starts from the starting zone (https://sauvc.org/rulebook/).
Flown in the simulator, never in water.
"""
from arati_planner.client import MoveFailed, TaskAbandoned
from arati_planner.missions import sauvc_target_acquisition
from arati_planner.missions.competition_config import (
    SAUVC_FLARE_DEPTH_M,
    SAUVC_FLARES_S,
    SAUVC_GATE_PASS_DEPTH_M,
    SAUVC_KEEP_CLEAR,
    SAUVC_MAX_DEPTH_M,
    SAUVC_RESERVE_S,
    SAUVC_RUN_BUDGET_S,
    SAUVC_SQUARE_DEPTH_M,
    SAUVC_SQUARE_MODEL,
    SAUVC_UNDER_FRAME_M,
)
from arati_planner.missions.sauvc_navigation import gate, start
from arati_planner.swim import go_on, turn_by

# The order the judges call, the first to touch first. This line is what is changed on the day.
FLARE_ORDER = ['red', 'yellow', 'blue']
ORDER_BY_RADIO = False                # a radio that reaches under water could say another one on the way; none does yet

FLARES = [f'flare_{colour}' for colour in FLARE_ORDER]
if sorted(FLARE_ORDER) != ['blue', 'red', 'yellow']:
    raise ValueError(f'FLARE_ORDER is red, yellow and blue, each once, not {FLARE_ORDER}')
MAX_DEPTH_M = -SAUVC_MAX_DEPTH_M
SQUARE = 'surfacing_square'
DIVES_TO_M = -min(SAUVC_FLARE_DEPTH_M, SAUVC_GATE_PASS_DEPTH_M)


def run(arati, log=None):
    arati.mission_reset()
    arati.use_budget(SAUVC_RUN_BUDGET_S, reserve_s=SAUVC_RESERVE_S)
    try:
        course = start(arati)
        gate(arati, course)                  # blind or not, it goes on: a gate passed unseen counts as well
        after = arati.travel()
        try:
            with arati.task('flares', seconds=SAUVC_FLARES_S):
                flares(arati, course)
        except TaskAbandoned:
            pass
        if sauvc_target_acquisition.possible(arati):
            sauvc_target_acquisition.acquire(arati, log, after)
        to_the_square(arati)
    finally:
        try:
            arati.surface()
        finally:                             # disarm even if surfacing raises
            arati.disarm()


def to_the_square(arati) -> None:
    """20 more for coming up inside the floating frame. It is gone to by the pool's map, taped or only seen from the deck, and put right on the
    way once the forward camera sees it, from 8 to 4 m: the way costs about two points of time, and coming up beside it no more."""
    at = arati.where(SQUARE)
    if not (at.told or at.known):
        return
    try:
        arati.set_model(SAUVC_SQUARE_MODEL)
    except RuntimeError as why:              # not started with it: the map alone then, as before there was one
        arati.note(SQUARE, f'by the map alone, the camera has no model for it: {why}')
    arati.set_classes([SQUARE, *SAUVC_KEEP_CLEAR])
    arati.set_depth(SAUVC_SQUARE_DEPTH_M, seconds=20)
    res = arati.vision.over(SQUARE, seconds=120)
    if not res and not arati.where(SQUARE).known and arati.search(SQUARE, how='look', seconds=20):
        res = arati.vision.over(SQUARE, seconds=60)
    at = arati.where(SQUARE)
    if not res:
        # The board gives a place up when its doubt has grown, for a camera ought to see it by then: 3.8 m short of it after 20
        # (simulated, 2026-12-26), where coming up is worth nothing.
        turn_by(arati, at.bearing_deg)
        go_on(arati, at.range_m)
    arati.note(SQUARE, ('under it' if res else f'{res.reason}: the rest of the way measured') + (', as it was seen' if at.known else ', by the map'))
    # Up to under the frame with its place held over the floor. SURFACE is the board's emergency way up and holds none: in 15 s the hull
    # drifted 0.3 m, out of the square (simulated, 2026-12-27).
    try:
        arati.set_depth(SAUVC_UNDER_FRAME_M, seconds=15)
    except MoveFailed as why:
        arati.log.warning(f'[SQR  ] not held on the way up: {why}')


def flares(arati, course) -> int:
    """First where all three stand, then into them one after the other. Returns how many were gone into."""
    arati.set_depth(SAUVC_FLARE_DEPTH_M, seconds=20)
    arati.set_classes(FLARES)
    if arati.clear:
        arati.clear.others = FLARES                  # looked for, and not run over on the way
    for metres in (0, 3, 3):
        turn_by(arati, course - arati.held_heading())
        if metres:
            go_on(arati, metres)
        for flare in FLARES:
            at = arati.where(flare)
            if not at.known:
                arati.search(flare, how='last_seen' if at.told else 'look')
        if all(arati.where(flare).known for flare in FLARES):
            break

    told = arati.flare_order(seconds=1.0) if ORDER_BY_RADIO else None
    order = [f'flare_{colour}' for colour in told] if told else FLARES
    hit = []
    for turn, flare in enumerate(order):        # the order is worth 60, another look costs one or two: so it is looked for before the next
        if touch(arati, flare, 'last_seen') or len(hit) == turn and touch(arati, flare, 'look'):
            hit.append(flare)
    hit += [flare for flare in order if flare not in hit and touch(arati, flare, 'look')]     # 20 each, in any order
    return len(hit)


def touch(arati, flare, search) -> bool:
    res = arati.vision.touch(flare, search=search)
    arati.note(flare, ('gone into' + (', and it was felt' if res.touched else ', nothing felt')) if res else f'{res.reason}: not touched',
               success=bool(res))
    return bool(res)
