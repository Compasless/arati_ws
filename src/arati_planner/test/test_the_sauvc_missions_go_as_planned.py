"""The SAUVC missions, step by step, in a pool that shows them everything, something or nothing."""
import pytest

from arati_planner.missions import competition_config as CFG
from arati_planner.missions import sauvc_full, sauvc_navigation, sauvc_qualification, sauvc_target_acquisition
from arati_planner.vision_dsl import VisionResult
from sauvc_pool import Pool

FLARES = {'flare_red': 1, 'flare_yellow': 1, 'flare_blue': 1}
ALL = {'final_gate': 1, 'qual_gate': 1, **FLARES}
RUNS = [sauvc_full.run, sauvc_navigation.run, sauvc_qualification.run]


@pytest.fixture(autouse=True)
def swum(monkeypatch):
    """What is swum on without seeing: `(mission, metres)`."""
    gone = []
    for m in (sauvc_full, sauvc_navigation, sauvc_qualification):
        monkeypatch.setattr(m, 'go_on', lambda _a, metres, m=m: gone.append((m.__name__.split('.')[-1], metres)))
    for m in (sauvc_navigation, sauvc_qualification):
        monkeypatch.setattr(m, 'hold_place', lambda a: a.calls.append(('hold_place', (), {})))
    return gone


@pytest.mark.parametrize('run', RUNS)
@pytest.mark.parametrize('sees', [ALL, {}])
@pytest.mark.parametrize('breaks', [None, 'arm', 'set_depth', 'pause', 'surface', 'set_classes'])
def test_it_always_ends_up_and_disarmed(run, sees, breaks):
    pool = Pool(sees, breaks=breaks)
    try:
        run(pool)
    except RuntimeError:
        assert breaks
    assert pool.sent[-1] == 'disarm' and pool.sent.count('surface') == 1
    assert pool.sent.count('mission_reset') == 1 and ('arm' not in pool.sent or pool.sent.index('mission_reset') < pool.sent.index('arm'))
    if 'arm' in pool.sent:
        assert pool.sent.index('countdown') < pool.sent.index('arm')          # the tether comes off before a thruster can turn


def test_the_whole_run_when_everything_is_there():
    pool = Pool(ALL)
    sauvc_full.run(pool)
    steps = [c[0] if c[0] != 'touch' else c[1][0] for c in pool.calls if c[0] in ('set_depth', 'through', 'touch', 'surface')]
    assert steps == ['set_depth', 'through', 'set_depth', 'flare_red', 'flare_yellow', 'flare_blue', 'surface']
    assert ('gate', 'passed', True) in pool.notes and all(ok for _, _, ok in pool.notes)


def test_all_three_flares_are_found_before_the_first_is_touched():
    pool = Pool({**ALL, 'flare_blue': 2})
    sauvc_full.run(pool)
    first = pool.sent.index('touch')
    assert {c[1][0] for c in pool.calls[:first] if c[0] == 'search'} >= set(FLARES) and pool.known >= set(FLARES)


def test_the_mission_file_says_the_order_and_a_radio_only_when_it_is_switched_on(monkeypatch):
    pool = Pool(ALL, order=('blue', 'red', 'yellow'))
    sauvc_full.run(pool)
    assert [c[1][0] for c in pool.did('touch')] == [f'flare_{c}' for c in sauvc_full.FLARE_ORDER], 'the radio is paused'
    monkeypatch.setattr(sauvc_full, 'ORDER_BY_RADIO', True)
    pool = Pool(ALL, order=('blue', 'red', 'yellow'))
    sauvc_full.run(pool)
    assert [c[1][0] for c in pool.did('touch')] == ['flare_blue', 'flare_red', 'flare_yellow']


def test_a_flare_that_was_missed_is_gone_to_again_before_the_next_for_the_order():
    pool = Pool(ALL, misses={'flare_yellow': 1})
    sauvc_full.run(pool)
    assert [c[1][0] for c in pool.did('touch')] == ['flare_red', 'flare_yellow', 'flare_yellow', 'flare_blue']
    assert pool.notes[-1][0] == 'flare_blue' and pool.notes[-1][2]


def test_once_the_order_is_lost_the_others_go_first():
    pool = Pool(ALL, misses={'flare_red': 2, 'flare_yellow': 1})
    sauvc_full.run(pool)
    assert [c[1][0] for c in pool.did('touch')] == ['flare_red', 'flare_red', 'flare_yellow', 'flare_blue', 'flare_red', 'flare_yellow']


def test_a_flare_nobody_sees_costs_no_other(swum):
    pool = Pool({**ALL, 'flare_yellow': None})
    sauvc_full.run(pool)
    done = {n for n, _, ok in pool.notes if ok}
    assert done == {'gate', 'flare_red', 'flare_blue'} and swum == [('sauvc_full', 3), ('sauvc_full', 3)]


def test_flares_out_of_time_still_surface():
    pool = Pool(ALL, abandon={'flares'})
    sauvc_full.run(pool)
    assert 'touch' not in pool.sent and pool.sent[-2:] == ['surface', 'disarm']


def test_a_gate_is_looked_for_on_the_side_it_is_known_to_be(monkeypatch):
    monkeypatch.setattr(sauvc_navigation, 'SAUVC_GATE_SIDE', 'left')
    pool = Pool(ALL)
    sauvc_navigation.run(pool)
    assert [c[2]['how'] for c in pool.did('search')] == ['left']


def test_a_gate_never_seen_is_swum_through_blind_and_said_to_be(swum):
    pool = Pool({**FLARES})
    sauvc_full.run(pool)
    assert swum[0] == ('sauvc_navigation', sauvc_navigation.REACH_M)
    assert [ok for n, _, ok in pool.notes if n == 'gate'] == [False]
    assert len(pool.did('touch')) == 3                                       # it may well have gone through


def test_the_gate_is_met_square(monkeypatch):
    pool = Pool(ALL)
    look = pool.search

    def turned(name, **k):
        pool.heading += 50.0
        return look(name, **k)
    pool.search = turned
    sauvc_navigation.run(pool)
    before = pool.calls[:pool.sent.index('through')]
    assert ('yaw_left', (50.0,), {}) in before


def test_what_must_not_be_touched_is_known_before_anything_moves():
    pool = Pool(ALL)
    sauvc_navigation.run(pool)
    assert pool.clear is not None and set(pool.clear.widths) == set(CFG.SAUVC_KEEP_CLEAR)
    assert any('orange_flare' in c[1][0] for c in pool.did('set_classes'))


def test_qualification_goes_out_turns_clockwise_and_comes_back():
    pool = Pool({'qual_gate': 1})
    assert sauvc_qualification.run(pool) == 2
    assert [c for c in pool.sent if c in ('through', 'yaw_right')] == ['through', 'yaw_right', 'through']
    assert pool.did('yaw_right')[0][1] == (180,)


def test_qualification_without_a_gate_in_sight_goes_both_ways_and_claims_nothing(swum):
    pool = Pool({})
    assert sauvc_qualification.run(pool) == 0
    assert len(swum) == 2 and pool.did('yaw_right')


def test_no_setpoint_is_deeper_than_the_water_allows():
    for run, floor in ((sauvc_full.run, CFG.SAUVC_MAX_DEPTH_M), (sauvc_navigation.run, CFG.SAUVC_MAX_DEPTH_M),
                       (sauvc_qualification.run, CFG.SAUVC_QUAL_MAX_DEPTH_M)):
        pool = Pool(ALL)
        run(pool)
        assert all(floor <= c[1][0] < 0 for c in pool.did('set_depth'))


def test_the_drum_waits_for_a_dropper(monkeypatch):
    pool = Pool({**ALL, 'drum_blue': 1})
    sauvc_full.run(pool)
    assert 'fire' not in pool.sent and 'over' not in pool.sent
    monkeypatch.setattr(sauvc_target_acquisition, 'SAUVC_DROPPER_CHANNEL', 9)
    pool = Pool({**ALL, 'drum_blue': 1})
    pool.align = lambda *a, **k: True
    sauvc_full.run(pool)
    assert pool.sent.index('over') < pool.sent.index('fire') < pool.sent.index('surface')


def test_every_search_and_every_task_has_an_end():
    pool = Pool({})
    sauvc_full.run(pool)
    assert sum(c[2]['seconds'] for c in pool.did('search')) < CFG.SAUVC_RUN_BUDGET_S and pool.did('task') and pool.did('use_budget')


def _found_at(monkeypatch, places):
    """A pool whose gate is, look after look, `(range, bearing)` off; every leg is written down."""
    pool, legs, places = Pool(ALL), [], list(places)
    pool.known.add('final_gate')
    where = pool.where

    def stands(name, **k):
        at = where(name, **k)
        if name == 'final_gate':
            at.range_m, at.bearing_deg = places[0] if len(places) == 1 else places.pop(0)
        return at
    pool.where = stands
    monkeypatch.setattr(sauvc_navigation, 'go_on', lambda _a, m: legs.append(round(m, 1)))
    return pool, legs


def test_a_gate_found_from_the_side_is_got_in_front_of_first(monkeypatch):
    pool, legs = _found_at(monkeypatch, [(5.0, -70.0), (5.0, -70.0), (3.6, 10.0)])         # asked for the map's place first
    sauvc_navigation.run(pool)
    # Bow first, 1.3 m back and 4.7 m to port of where it is; sideways it swam into the orange flare it had on its map (simulated, 2026-12-27).
    assert legs == [4.9] and round(pool.did('yaw_left')[0][1][0]) == 105 and not pool.did('move_distance') and pool.sent.count('through') == 1
    assert pool.sent.index('through') > len(pool.sent) - 6 and ('gate', 'passed', True) in pool.notes


def test_a_gate_ahead_is_gone_through_from_where_it_was_found(monkeypatch):
    pool, legs = _found_at(monkeypatch, [(9.0, 28.0)])
    sauvc_navigation.run(pool)
    assert legs == [] and pool.sent.count('through') == 1


def test_a_gate_glimpsed_and_lost_was_not_passed(monkeypatch):
    """Its line was crossed 13.6 m beside it, by the map alone, and "passed" was said: 5 points for a final with three flares (simulated, 2026-12-27)."""
    pool = Pool(ALL)
    where = pool.where

    def stands(name, **k):
        at = where(name, **k)
        if name == 'final_gate':
            at.told, at.sure_m, at.range_m, at.bearing_deg = True, 1.5, 9.0, 5.0
            if pool.sent.count('through') and pool.sent.count('through') <= 1:
                at.known = False
        return at
    pool.where = stands
    monkeypatch.setattr(sauvc_navigation, 'go_on', lambda *_a: None)
    sauvc_navigation.run(pool)
    assert pool.sent.count('through') == 2, 'the first crossing saw nothing, so it goes again'
    assert [ok for n, _, ok in pool.notes if n == 'gate'][-1] and [ok for n, _, ok in pool.notes if n == 'gate'].count(False) == 1

@pytest.mark.parametrize('sure_m, seen, goes', [(0.3, True, True), (0.3, False, True), (1.5, False, False)])
def test_a_surveyed_gate_is_gone_to_by_the_map_and_said_to_be_seen_only_when_it_was(sure_m, seen, goes):
    """In murky water it came into sight too late to be gone through, and nothing else counts without it (simulated, 2026-12-26)."""
    pool = Pool({})
    where, through = pool.where, pool.through

    def told(name, **k):
        at = where(name, **k)
        if name == 'final_gate' and not at.known:
            at.told, at.sure_m, at.range_m, at.bearing_deg = True, sure_m, 11.0, 12.0
        return at

    def swims(name, **k):
        if seen:
            pool.known.add(name)
        pool.calls.append(('through', (name,), k))
        return VisionResult(True, 'ESTIMATED_CROSSING')
    pool.where, pool.through = told, swims if goes else through
    sauvc_navigation.run(pool)
    assert ('through' in pool.sent, 'search' in pool.sent) == (goes, not goes)
    assert [ok for n, _, ok in pool.notes if n == 'gate'] == [seen and goes]


TURNED, SWUM = ('yaw_left', 40.0), ('on', 3.8)


@pytest.mark.parametrize('told, seen, found, misses, does, says', [
    (False, False, False, 0, [], None),                                              # not on the map: no way for it
    (True, False, False, 0, ['over'], 'under it, by the map'),
    (False, True, False, 0, ['over'], 'under it, as it was seen'),                   # seen before anybody asked for it
    (True, True, False, 0, ['over'], 'under it, as it was seen'),                    # the camera put the place right on the way
    (True, False, True, 1, ['over', 'search', 'over'], 'under it, as it was seen'),
    (True, False, False, 1, ['over', 'search', TURNED, SWUM], 'by the map'),         # given up 3.8 m short, where coming up is worth nothing
    (True, True, False, 1, ['over', TURNED, SWUM], 'as it was seen')])               # seen and lost under it: its place is known, no look round
def test_the_square_is_gone_to_and_looked_for_only_when_it_was_not_seen(monkeypatch, told, seen, found, misses, does, says):
    pool = Pool(ALL, misses={'surfacing_square': misses})
    where, know = pool.where, [seen]

    def stands(name, **k):
        at = where(name, **k)
        if name == 'surfacing_square':
            pool.known.add(name) if told or seen else None           # so that the pool's `over` finds it
            at.told, at.known, at.sure_m, at.range_m, at.bearing_deg = told, know[0], 0.3, 3.8, -40.0
        return at

    def look(name, **k):
        pool.calls.append(('search', (name,), k))
        know[0] = found
        return found
    pool.where, pool.search = stands, look
    monkeypatch.setattr(sauvc_full, 'go_on', lambda _a, m: pool.calls.append(('on', (m,), {})))
    sauvc_full.to_the_square(pool)
    assert [c[0] if c[0] in ('over', 'search') else (c[0], round(c[1][0], 1)) for c in pool.calls if c[0] in ('over', 'search', 'yaw_left', 'yaw_right', 'on')] == does
    said = [(what, ok) for n, what, ok in pool.notes if n == 'surfacing_square']
    assert said == [] if says is None else len(said) == 1 and says in said[0][0] and said[0][1]
    assert not does or 'surfacing_square' in pool.did('set_classes')[-1][1][0]
    assert not does or pool.did('set_model')[-1][1][0] == CFG.SAUVC_SQUARE_MODEL
    assert not does or [c[1][0] for c in pool.did('set_depth')] == [CFG.SAUVC_SQUARE_DEPTH_M, CFG.SAUVC_UNDER_FRAME_M], 'it rises with its place held'


def test_a_final_started_without_the_squares_model_still_goes_there_by_the_map():
    """Somebody forgot it in the launch: the switch is refused, and that is said, not raised through the last leg."""
    pool = Pool(ALL)
    pool.known.add('surfacing_square')

    def refused(name, **_):
        raise RuntimeError(f'{name}: not in the registry')
    pool.set_model = refused
    sauvc_full.to_the_square(pool)
    assert 'over' in pool.sent and any('no model' in what for n, what, _ in pool.notes if n == 'surfacing_square')
