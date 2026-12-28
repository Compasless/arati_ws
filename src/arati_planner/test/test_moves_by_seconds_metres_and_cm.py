"""move_forward and its three sisters: by the clock, or to a place so many metres or cm away; and `seconds`, the one word for time."""
import pytest

from arati_planner import swim as S, words
from arati_planner.arati_dsl import AratiMission
from arati_planner.client import MoveFailed


class Log:
    def __init__(self):
        self.said = []

    def __getattr__(self, _level):
        return self.said.append


class Hull:
    """The real move commands on a hull that writes down what it was sent. `ends`: what each measured leg leaves, metres; 'dark' refuses it."""
    without_floor = 'clock'
    clear = None
    _move = AratiMission._move
    move_forward, move_back, move_left, move_right = (AratiMission.__dict__[f'move_{w}'] for w in ('forward', 'back', 'left', 'right'))

    def __init__(self, *ends):
        self.ends, self.sent, self.log, self.at = list(ends), [], Log(), 0.0

    def _send(self, verb, **fields):
        self.sent.append((verb, fields))

    def travel(self):
        from types import SimpleNamespace
        now = self.at
        return SimpleNamespace(since=lambda then: SimpleNamespace(forward_m=now - then.mark, right_m=now - then.mark), mark=now)

    def move_distance(self, target, **fields):
        self.sent.append(('move_distance', dict(fields, target=target)))
        left = self.ends.pop(0) if self.ends else 0.0
        if left == 'dark':
            raise MoveFailed('no fresh velocity', code=3)
        self.at += target - left
        if left:
            raise MoveFailed('camera gap', code=2)


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(S._time, 'monotonic', lambda: clock.__setitem__(0, clock[0] + 0.5) or clock[0])
    monkeypatch.setattr(S._time, 'sleep', lambda s: clock.__setitem__(0, clock[0] + s))


@pytest.mark.parametrize('call, target, axis', [
    (lambda h: h.move_forward(metres=2.5), 2.5, None), (lambda h: h.move_forward(cm=20), 0.2, None), (lambda h: h.move_back(metres=1), -1.0, None),
    (lambda h: h.move_right(cm=15), 0.15, 'sway'), (lambda h: h.move_left(metres=0.4), -0.4, 'sway'),
])
def test_metres_and_cm_go_to_a_place_by_the_camera(call, target, axis):
    h = Hull()
    went = call(h)
    (verb, f), = h.sent
    assert verb == 'move_distance' and f['target'] == pytest.approx(target) and f.get('target_name') == axis
    assert f['speed_mps'] == (0.2 if abs(target) < 0.5 else 0.4)
    assert went and went.by == 'camera' and went.went_m == pytest.approx(target)


def test_seconds_go_by_the_clock_as_ever():
    h = Hull()
    h.move_forward(3, gain=20)
    h.move_left(seconds=1.5)
    assert h.sent == [('move_forward', dict(duration=3.0, gain=20, settle=0.0)), ('move_left', dict(duration=1.5, gain=80.0, settle=0.0))]


def test_what_is_left_of_it_is_asked_for_again_down_to_three_cm():
    h = Hull(1.2, 0.05)
    assert h.move_forward(metres=3)
    assert [round(f['target'], 2) for _, f in h.sent] == [3.0, 1.2, 0.05]


def test_without_a_floor_to_see_the_clock_does_the_rest_and_it_says_no():
    h = Hull(*['dark'] * 200)
    went = h.move_right(metres=1)
    assert not went and went.by == 'clock' and went.left_m == pytest.approx(1.0) and h.sent[-1][0] == 'move_right'
    assert any('floor' in s for s in h.log.said)


def test_or_it_stops_short_when_the_mission_said_so():
    h = Hull(*['dark'] * 200)
    h.without_floor = 'stop'
    went = h.move_right(metres=1)
    assert not went and went.by == 'stopped' and all(v == 'move_distance' for v, _ in h.sent)


@pytest.mark.parametrize('bad', [dict(), dict(seconds=3, metres=2), dict(metres=1, cm=10), dict(metres=-1), dict(cm=0), dict(seconds=2, speed=.3)])
def test_a_call_that_can_be_read_two_ways_is_refused(bad):
    with pytest.raises(ValueError):
        Hull().move_forward(**bad)


def test_the_old_words_for_time_are_still_understood():
    @words.takes_old_words
    class M:
        def surface(self, seconds=60.0):
            return seconds

        def both(self, seconds, timeout=None):
            return seconds, timeout
    m = M()
    assert [m.surface(**{w: 5}) for w in ('seconds', *words.OLD)] == [5] * 5 and m.surface(7) == 7
    assert m.both(1, timeout=2) == (1, 2)
    with pytest.raises(TypeError):
        m.surface(seconds=1, timeout=2)


def test_no_command_says_time_in_another_word():
    import inspect
    from arati_planner.vision_dsl import _VisionDSL
    for cls in (AratiMission, _VisionDSL):
        for name in dir(cls):
            fn = inspect.getattr_static(cls, name)
            if name.startswith('_') or not inspect.isfunction(fn) or name == 'move_arc':     # an arc has both: how long it goes on, and when it is given up
                continue
            other = [w for w in inspect.signature(fn).parameters if w in words.OLD]
            assert not other, f'{name} says {other} for seconds'
