"""Where the row of drums lies, from one, two, three or four of them, and with a false one off it (drum_row.py)."""
import math

import pytest

from arati_planner.drum_row import row_of

ROW = [(9.0, -3.0), (9.1, -1.0), (8.9, 1.0), (9.0, 3.0)]


def test_one_drum_is_no_row():
    assert row_of([]) is None and row_of(ROW[:1]) is None
    assert row_of([ROW[0], (9.2, -2.7)]) is None                    # one drum, read twice


def test_two_say_where_it_lies():
    r = row_of([ROW[1], ROW[3]])
    assert r.drums == 2 and (r.ahead, r.right) == pytest.approx((9.05, 1.0)) and abs(r.facing_deg) < 3
    assert r.before(3.5) == pytest.approx((5.55, 1.0), abs=.1)


@pytest.mark.parametrize('seen', [ROW[:3], ROW[1:], ROW])
def test_three_and_four(seen):
    r = row_of(seen)
    assert r.drums == len(seen) and r.right == pytest.approx((seen[0][1] + seen[-1][1]) / 2, abs=.05) and abs(r.facing_deg) < 4


@pytest.mark.parametrize('false_one', [(5.0, 0.5), (12.0, -2.0), (6.0, 6.0)])
def test_a_false_one_is_left_out(false_one):
    r = row_of([false_one, *ROW[:3]])
    assert r.drums == 3 and r.right == pytest.approx(-1.0, abs=.1) and abs(r.facing_deg) < 4


def test_two_that_lie_along_the_course_are_no_row():
    assert row_of([(6.0, 0.0), (9.0, 0.3)]) is None


def test_a_hull_that_looks_elsewhere():
    # the same pool from a bow turned 60 degrees to the right: the course is 60 to the left of it
    c, s = math.cos(math.radians(-60)), math.sin(math.radians(-60))
    turned = [(c * x - s * y, s * x + c * y) for x, y in ROW]
    r = row_of(turned, course_deg=-60.0)
    assert r.drums == 4 and r.facing_deg == pytest.approx(-60, abs=3)
    assert math.hypot(*r.before(3.5)) == pytest.approx(5.5, abs=.1)


def test_a_drum_across_the_pool_is_not_in_it():
    assert row_of([*ROW[:2], (9.0, 7.5)]).drums == 2
