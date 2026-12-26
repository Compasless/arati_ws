"""The tiles' direction and the board's heading together say where bearing 0 is; hands say which quarter."""
import math
import random

import pytest
from arati_control.pool_direction import ENOUGH, PoolDirection


def looks(pool, count, seed=0, wrong=0.0, noise=0.2):
    """Readings of a hull that turns about, in a pool whose bearing 0 is `pool` degrees on the board's compass."""
    dice, floor = random.Random(seed), PoolDirection()
    for _ in range(count):
        yaw = dice.uniform(0, 360)
        grid = dice.uniform(0, 90) if dice.random() < wrong else (yaw - pool + dice.gauss(0, noise)) % 90
        floor.add(grid, math.radians(yaw))
    return floor


@pytest.mark.parametrize('pool', [0.0, 5.8, 89.9, 133.0, 271.0, 359.5])
@pytest.mark.parametrize('crooked', [-15.0, -3.0, 0.0, 9.0])
def test_a_crooked_start_is_put_right_whatever_the_compass_says(pool, crooked):
    got = looks(pool, 20).north(math.radians(pool + crooked))
    assert abs(math.remainder(math.degrees(got) - pool, 360.0)) < 0.3
    assert abs(math.degrees(got) - (pool + crooked)) < 20.0          # the turn it was told, and not one 360 degrees on


def test_a_third_of_the_looks_may_be_of_something_else():
    said = [math.degrees(got) for seed in range(200) if (got := looks(12.0, 20, seed, wrong=0.33).north(0.2)) is not None]
    assert len(said) > 170 and max(abs(q - 12.0) for q in said) < 1.0        # silent when more than half were, never wrong


def test_it_says_nothing_before_enough_looks_agree():
    assert looks(12.0, ENOUGH - 1).north(0.2) is None and PoolDirection().north(0.2) is None
    assert sum(looks(0.0, 20, seed, wrong=1.0).north(0.0) is not None for seed in range(200)) <= 2       # no tiles at all, only noise


def test_hands_do_not_lay_a_hull_that_crooked():
    assert looks(30.0, 20).north(0.0) is None


def test_what_is_no_number_is_no_look():
    floor = looks(12.0, 20)
    floor.add(math.nan, 0.0)
    floor.add(3.0, math.inf)
    assert abs(math.degrees(floor.north(0.2)) - 12.0) < 0.3
