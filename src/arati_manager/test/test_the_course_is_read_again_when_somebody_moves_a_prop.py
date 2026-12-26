"""The manager follows the course file: a prop dragged on Batighor's map is a place it knows a second later."""
import math
import os
from types import SimpleNamespace

import pytest

from arati_localization import course_survey
from arati_manager.node_told import BY_HAND_SD_M, MEASURED_SD_M, ToldMixin


class _Node(ToldMixin):
    def __init__(self, course):
        self.said, self.timer_group = [], None
        self.get_parameter = lambda _n: SimpleNamespace(value=course)
        self.create_subscription = self.create_timer = lambda *a, **k: None
        self.get_logger = lambda: SimpleNamespace(info=self.said.append, warning=self.said.append)
        self._setup_told(None)
        self._read_course()


@pytest.fixture(autouse=True)
def deck(tmp_path, monkeypatch):
    monkeypatch.setenv('ARATI_COURSE_DIR', str(tmp_path))
    return tmp_path


def test_a_prop_put_by_hand_and_one_measured(deck):
    course_survey.place('sauvc_olympic', 'flare_red', 16.0, 3.0)
    n = _Node('sauvc_olympic')
    assert ('flare_red', 16.0, 3.0, BY_HAND_SD_M) in n._course_props
    file = course_survey.survey('sauvc_olympic', 'final_gate', {'x': 11.0, 'y': -2.0})
    os.utime(file, (1e9, 1e9))                              # written since
    n._read_course()
    assert ('final_gate', 11.0, -2.0, MEASURED_SD_M) in n._course_props
    with pytest.raises(ValueError, match='was measured'):
        course_survey.place('sauvc_olympic', 'final_gate', 0.0, 0.0)


def test_the_pools_axes_begin_where_and_how_the_hull_was_armed(deck):
    course_survey.place('sauvc_olympic', 'flare_red', 10.0, 2.0)
    n = _Node('sauvc_olympic')
    assert n._told_things(1, None) == []
    (_, x, y, _), = n._told_things(1, math.radians(90))     # the bow east: ahead is east, to the right is south
    assert (x, y) == (pytest.approx(-2.0), pytest.approx(10.0))
    assert n._told_things(1, 0.0)[0][1:3] == (pytest.approx(-2.0), pytest.approx(10.0))       # and stays so when it turns
    n._told_bearing = 0.0                                   # `start_at` said which way the pool lies
    assert n._told_things(1, 0.0)[0][1:3] == (pytest.approx(10.0), pytest.approx(2.0))


def test_a_file_that_cannot_be_read_is_said_once_and_the_last_places_stay(deck):
    file = course_survey.place('sauvc_olympic', 'flare_red', 10.0, 2.0)
    n = _Node('sauvc_olympic')
    file.write_text('props: [')
    n._read_course()
    n._read_course()
    assert sum('cannot be read' in s for s in n.said) == 1 and n._course_props


def test_a_way_drawn_is_kept_in_the_same_file(deck):
    from arati_localization.course_map import load_course
    course_survey.draw_path('sauvc_olympic', [(0, 0), (5.004, 1), (11, -2)])
    assert load_course('sauvc_olympic').path == [(0.0, 0.0), (5.0, 1.0), (11.0, -2.0)]
    course_survey.draw_path('sauvc_olympic', [])
    assert load_course('sauvc_olympic').path == []
    with pytest.raises(ValueError):
        course_survey.draw_path('sauvc_olympic', [(0, float('nan'))])


def test_the_pool_is_laid_where_the_measured_props_were_found(deck):
    for name, x, y in (('final_gate', 10.0, 0.0), ('drum_blue', 20.0, -4.0), ('surfacing_square', 5.0, -20.0)):
        course_survey.survey('sauvc_olympic', name, {'x': x, 'y': y}, detect_class=name)
    n = _Node('sauvc_olympic')
    n._flow_path = SimpleNamespace(run=1, length_m=40.0, blind_s=0.0)

    def saw(name, x, y, way):
        return SimpleNamespace(name=name, x=x, y=y, sure=True, sd_now=lambda now, _blind: 0.05 + 0.02 * (now - way))
    at = lambda *seen: next(t[1:3] for t in n._told_things(1, 0.0, seen) if t[0] == 'surfacing_square')  # noqa: E731
    assert at() == (5.0, -20.0)
    gate, drum = saw('final_gate', 10.1, 0.2, 12.0), saw('drum_blue', 20.5, -4.6, 39.0)
    assert at(gate) == pytest.approx((5.1, -19.8), abs=0.2) and at(gate, drum) == pytest.approx(at(drum, gate))
    # A bow two degrees off at the start: both props say so, and the square is turned with them. The last one's shift alone left it 0.8 m out.
    c, s = math.cos(math.radians(2)), math.sin(math.radians(2))
    turned = [saw(name, c * x - s * y, s * x + c * y, 39.0) for name, x, y in (('final_gate', 10.0, 0.0), ('drum_blue', 20.0, -4.0))]
    assert math.dist(at(*turned), (c * 5 + s * 20, s * 5 - c * 20)) < 0.45
    assert at(saw('drum_blue', 20.0, 3.0, 39.0)) == (5.0, -20.0)          # seven metres off is another drum


def test_a_map_made_by_eye_is_turned_by_what_was_seen_as_well(deck):
    """Put down 5.8 degrees crooked, the hull came up 2.8 m beside a square 28 m away: the gate and three flares had all said so (simulated, 2026-12-27)."""
    props = {'final_gate': (10.6, 7.8), 'flare_red': (13.8, -4.0), 'flare_yellow': (13.0, 14.0), 'flare_blue': (15.2, 4.6)}
    for name, (x, y) in {**props, 'surfacing_square': (5.5, -20.6)}.items():
        course_survey.survey('sauvc_olympic', name, {'x': x, 'y': y}, detect_class=name, measured=False)
    n = _Node('sauvc_olympic')
    n._flow_path = SimpleNamespace(run=1, length_m=40.0, blind_s=0.0)
    c, s = math.cos(math.radians(5.8)), math.sin(math.radians(5.8))
    on_path = lambda x, y: (c * x - s * y, s * x + c * y)  # noqa: E731
    seen = [SimpleNamespace(name=k, x=on_path(*v)[0], y=on_path(*v)[1], sure=True, sd_now=lambda *_: 0.2) for k, v in props.items()]
    at = lambda *seen: next(t[1:3] for t in n._told_things(1, 0.0, seen) if t[0] == 'surfacing_square')  # noqa: E731
    before, now = (math.dist(p, on_path(5.5, -20.6)) for p in (at(), at(*seen)))
    assert before > 2.0 and now < 0.85 * before          # an eye's 1.5 m turns the pool only part of the way: a tape, or a bearing, does the rest


def test_the_tiles_turn_the_map_before_any_prop_is_seen(deck):
    """Put down 5.8 degrees crooked: with no prop in sight yet a square 21 m away was looked for 2.2 m beside it."""
    course_survey.survey('sauvc_olympic', 'surfacing_square', {'x': 5.5, 'y': -20.6}, detect_class='surfacing_square', measured=False)
    n = _Node('sauvc_olympic')
    n._flow_path = SimpleNamespace(run=1, length_m=0.0, blind_s=0.0)
    n._yaw_history = [(100.0 + 0.1 * k, 40.0) for k in range(200)]              # the board says 40 degrees all along, and the pool's bearing 0 is 45.8 on it
    c, s = math.cos(math.radians(45.8)), math.sin(math.radians(45.8))
    want = c * 5.5 + s * 20.6, s * 5.5 - c * 20.6
    at = lambda: next(t[1:3] for t in n._told_things(1, math.radians(40.0), ()) if t[0] == 'surfacing_square')  # noqa: E731
    assert math.dist(at(), want) > 2.0
    for k in range(20):
        sec = 101 + k // 2
        n._on_floor_grid(SimpleNamespace(heading_deg=(40.0 - 45.8) % 90.0, header=SimpleNamespace(stamp=SimpleNamespace(sec=sec, nanosec=500000000 * (k % 2)))))
    assert math.dist(at(), want) < 0.05
    at()
    assert sum('by its tiles' in w for w in n.said) == 1
