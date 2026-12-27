"""Batighor's simulator mode: off unless asked, a whitelist of controls, one request per control, and the referee's score as it runs."""
import json
import socket
import threading

import pytest

from arati_batighor import simulator as sim


def test_it_is_off_unless_the_simulator_asks_for_it():
    assert sim.enabled({}) is False
    assert sim.enabled({'ARATI_SIMULATOR': '0'}) is False
    assert sim.enabled({'ARATI_SIMULATOR': '1'}) is True


def test_the_paths_are_not_ours_when_the_mode_is_not_routed(tmp_path):
    assert sim.handle('GET', '/layouts/index.json', b'', tmp_path) is None


@pytest.mark.parametrize('action,args,words', [
    ('arena', {'draw': 22}, ['arena', 22]),
    ('current', {'north': .1, 'east': -.05}, ['set', 'hull.current', .1, -.05, 0.]),
    ('fault', {'chip': 'gyro', 'dead': True}, ['fail', '0x68', True]),
    ('fault', {'chip': 'compass', 'dead': False}, ['fail', '0x4A', False]),
    ('power_cycle', {}, ['power_cycle']),
    ('attempt', {}, ['attempt']),
    ('look', {'name': 'sauvc_sun'}, ['look', 'sauvc_sun', {}]),
])
def test_each_control_is_one_request_of_the_simulator(action, args, words):
    assert sim.request(action, args) == words


@pytest.mark.parametrize('action,args', [
    ('arena', {'draw': 1000}),                       # out of the rulebook's range
    ('current', {'north': 2.0}),                     # stronger than a pool day
    ('fault', {'chip': 'everything'}),
    ('look', {'name': '../../etc'}),
])
def test_a_bad_value_is_refused_before_the_simulator_sees_it(action, args):
    with pytest.raises(ValueError):
        sim.request(action, args)


def test_an_action_that_is_not_a_control_is_refused_as_forbidden():
    with pytest.raises(PermissionError):
        sim.request('set', {'name': 'world.kill', 'value': 1})


def test_a_control_is_sent_as_the_json_list_the_simulator_reads(tmp_path):
    ask = tmp_path / 'ask'
    ear = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    ear.bind(str(ask))
    got = []
    t = threading.Thread(target=lambda: got.append(ear.recv(4096)))
    t.start()
    status, _, body = sim.handle('POST', '/sim/do', json.dumps({'action': 'arena', 'args': {'draw': 5}}).encode(), tmp_path)
    t.join(5)
    ear.close()
    assert status == 200 and json.loads(body)['sent'] == ['arena', 5]
    assert json.loads(got[0]) == ['arena', 5]


def test_a_refused_post_says_so_and_sends_nothing(tmp_path):
    status, _, body = sim.handle('POST', '/sim/do', json.dumps({'action': 'shell', 'args': {}}).encode(), tmp_path)
    assert status == 403 and json.loads(body)['ok'] is False


def test_no_simulator_is_said_so(tmp_path):
    status, _, body = sim.handle('POST', '/sim/do', json.dumps({'action': 'attempt', 'args': {}}).encode(), tmp_path)
    assert status == 503 and 'no simulator' in json.loads(body)['message']


def test_the_score_is_read_as_the_referee_writes_it(tmp_path):
    (tmp_path / 'score').write_text(json.dumps({'state': 'over', 'points': 95.0, 'why': 'surfaced', 'time': 272.9,
                                                'lines': [['Gate', 15], ['Surfaced', 5]]}))
    (tmp_path / 'plan').write_text(json.dumps({'draw': 115, 'pool': {'look': 'sauvc'}}))
    status, _, body = sim.handle('GET', '/sim/state', b'', tmp_path)
    got = json.loads(body)
    assert status == 200 and got['running'] is True and got['score']['points'] == 95.0 and got['draw'] == 115 and got['look'] == 'sauvc'


def test_the_page_is_served_only_by_the_mode(tmp_path):
    status, ctype, body = sim.handle('GET', '/sim', b'', tmp_path)
    assert status == 200 and 'text/html' in ctype and b'Set it up' in body
    assert b'Touch where the water goes' in body and b'Power off and on' in body
