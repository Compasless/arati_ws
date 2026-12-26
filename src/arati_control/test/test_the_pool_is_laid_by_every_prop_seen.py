"""One seen prop shifts the course's map; several turn and stretch it as well, and one that is somewhere else does not."""
import math
import random

import pytest
from arati_control.pool_fit import TURN_SD, fit

PROPS = {'gate': (10.8, -0.9), 'flare_red': (15.3, -2.0), 'flare_blue': (14.1, 4.0), 'flare_yellow': (15.4, -7.8)}
SQUARE = (5.6, -20.4)


def path(x, y, turn=0.0, metre=1.0, at=(0.0, 0.0)):
    c, s = metre * math.cos(turn), metre * math.sin(turn)
    return c * x - s * y + at[0], s * x + c * y + at[1]


def test_nothing_seen_is_the_start_as_it_was():
    assert fit([], 0.3)(*SQUARE) == pytest.approx(path(*SQUARE, turn=0.3)) and fit([], 0.3).props == 0


def test_one_prop_shifts_the_pool():
    x, y = PROPS['gate']
    got = fit([(x, y, x + 0.5, y - 0.4, 0.05)], 0.0)
    assert math.dist(got(x, y), (x + 0.5, y - 0.4)) < 0.05


@pytest.mark.parametrize('turn, metre', [(2.0, 1.0), (0.0, 0.97), (-1.5, 1.02)])
def test_a_bow_off_and_a_metre_out_are_found(turn, metre):
    truth = dict(turn=math.radians(turn), metre=metre, at=(0.2, -0.1))
    got = fit([(x, y, *path(x, y, **truth), 0.03) for x, y in PROPS.values()], 0.0)
    want = path(*SQUARE, **truth)
    x, y = PROPS['flare_yellow']
    u, v = path(x, y, **truth)
    shifted = SQUARE[0] + u - x, SQUARE[1] + v - y                       # what it was until now: the last prop's shift alone
    assert math.dist(got(*SQUARE), want) < 0.12 < math.dist(shifted, want)


def test_a_prop_that_stands_elsewhere_has_no_say():
    pairs = [(x, y, x, y, 0.05) for x, y in PROPS.values()]
    pairs[2] = (*pairs[2][:2], pairs[2][0] + 1.6, pairs[2][1], 0.05)
    got = fit(pairs, 0.0)
    assert got.props == 3 and math.dist(got(*SQUARE), SQUARE) < 0.05


def test_two_props_side_by_side_do_not_turn_the_pool():
    random.seed(2)
    for _ in range(200):
        pairs = [(14.0, y, 14.0 + random.gauss(0, .2), y + random.gauss(0, .2), 0.2) for y in (-1.0, 1.0)]
        got = fit(pairs, 0.0)
        assert abs(math.atan2(got.sin_m, got.cos_m)) < 2.0 * TURN_SD and abs(math.hypot(got.cos_m, got.sin_m) - 1) < 0.06
