"""`arati.go_to('flare_red')`: its seven controls, and what it answers (go_to_thing.py)."""
import math
import types

import pytest

from arati_interfaces.action import Move
from arati_planner import go_to_thing
from arati_planner.arati_dsl import AratiMission
from arati_planner.client import MoveFailed
from arati_planner.dsl_around import Stands

R = Move.Result


class Hull:
    """`at`: where it stands, (ahead, right), or None. `ends`: how each flight ends, 'there' or an error."""
    camera = 'forward'

    def __init__(self, at=(6.0, 0.0), ends=('there',), sees=True, finds=None):
        self.at, self.ends, self.sees, self.finds = at, list(ends), sees, finds
        self.sent, self.log = [], types.SimpleNamespace(info=lambda t: None, warning=lambda t: None)

    def _resume_default_detector(self, _cam):
        pass

    def named(self, name, _camera=None):
        return str(name).strip().lower()

    def wait_for(self, _name, camera, timeout):
        return self.sees

    def remembered(self, name):
        return [] if self.at is None else [Stands(name, *self.at, 0.1, 1.0, 20, '', 1, 0.0, 0.0)]

    def turn_until_whole(self, _name, _cam):
        self.sent.append('turn until whole')

    def search(self, _name, how, seconds, camera):
        self.sent.append(('search', how))
        self.at = self.finds
        return self.finds is not None

    def follow(self, points, speed, seconds):
        self.sent.append(('curve', [tuple(round(v, 2) for v in p) for p in points]))
        return True

    def go_to_seen(self, _name, axes, target, speed_mps, timeout):
        self.sent.append((axes, round(target, 2), speed_mps))
        end = self.ends.pop(0)
        if end != 'there':
            raise MoveFailed(end, R.DENIED if 'denied' in end else R.FAILED)
        far = math.hypot(*self.at)
        self.at = (target, 0.0) if far > target else self.at

    def pause(self, s):
        self.sent.append(('pause', s))


def go(hull, *a, **k):
    return AratiMission.go_to(hull, *a, **k)


def test_it_stops_before_it_and_says_so():
    h = Hull()
    got = go(h, 'Flare_Red', stop=1.5, speed=.3)
    assert got and h.sent == [('turn,ahead', 1.5, .3)] and got.left_m == pytest.approx(0) and got.tries == 1


def test_the_way_sideways_keeps_the_bow():
    h = Hull(at=(4.0, 2.0))
    assert go(h, 'gate', way='sideways') and h.sent[0][0] == 'aside,ahead'


def test_a_curve_sets_off_along_the_bow():
    h = Hull(at=(3.0, 3.0))
    assert go(h, 'gate', way='curve')
    (_, (middle, end)), (axes, *_rest) = h.sent
    far = math.hypot(3, 3) - 1.0
    assert math.hypot(*end) == pytest.approx(far, abs=.02) and math.degrees(math.atan2(end[1], end[0])) == pytest.approx(45, abs=.5)
    assert 0 < math.degrees(math.atan2(middle[1], middle[0])) < 25 and axes == 'turn,ahead'
    # near, or behind: there is no curve to swim
    for at in ((1.8, 0.5), (-4.0, 1.0)):
        h = Hull(at=at)
        assert go(h, 'gate', way='curve') and len(h.sent) == 1


def test_so_many_metres_at_the_most():
    h = Hull(at=(9.0, 0.0))
    got = go(h, 'gate', metres=3)
    assert not got and h.sent == [('turn,ahead', 6.0, .4)] and got.left_m == pytest.approx(5) and '3 m swum' in got.why
    h = Hull(at=(3.0, 0.0))
    assert go(h, 'gate', metres=3) and h.sent[0][1] == 1.0


def test_it_tries_again_and_then_gives_up():
    h = Hull(ends=('lost it', 'there'))
    got = go(h, 'gate')
    assert got and got.tries == 2
    h = Hull(ends=('lost it', 'lost it', 'there'))
    got = go(h, 'gate')
    assert not got and got.tries == 2 and 'lost it' in got.why
    assert not go(Hull(ends=('lost it', 'there')), 'gate', tries=1)


def test_it_searches_only_when_told():
    h = Hull(at=None, sees=False, finds=(4.0, 1.0))
    got = go(h, 'gate')
    assert not got and h.sent == [] and "search='look'" in got.why
    assert go(h, 'gate', search='look') and h.sent[0] == ('search', 'look')
    h = Hull(at=None, sees=False)
    assert 'searched: forward' in go(h, 'gate', search='forward').why


def test_a_board_that_will_not_start_is_not_asked_twice(monkeypatch):
    h = Hull(ends=('denied: revision 26', 'there'))
    got = go(h, 'gate', tries=3)
    assert not got and len(h.sent) == 1 and 'revision 26' in got.why


def test_the_floor_gone_for_a_moment_is_waited_for():
    h = Hull(ends=('denied (needs DEPTH_HOLD and fresh velocity)', 'there'))
    assert go(h, 'gate') and ('pause', 0.5) in h.sent


def test_seen_but_cut_off_the_bow_turns_to_it():
    h = Hull(at=None)
    h.turn_until_whole = lambda *_a: setattr(h, 'at', (3.0, 0.0))
    assert go(h, 'gate')


def test_what_makes_no_sense_is_refused_before_anything_moves():
    for bad in ({'way': 'backwards'}, {'stop': -1}, {'speed': 0}, {'tries': 0}, {'metres': 0}):
        h = Hull()
        with pytest.raises(ValueError):
            go(h, 'gate', **bad)
        assert h.sent == []
    with pytest.raises(TypeError, match='stop'):
        go(Hull(), 1.0, 2.0, stop=1)


def test_a_curve_is_an_arc():
    (mx, my), (ex, ey) = go_to_thing.curve_to(4.0, 60.0)
    # the circle through the start, tangent to the bow: its middle is straight to the right
    r = (ex * ex + ey * ey) / (2 * ey)
    assert math.hypot(mx, my - r) == pytest.approx(r, rel=1e-6)
