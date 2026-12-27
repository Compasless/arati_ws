"""Batighor's simulator mode: while the simulator runs, the operator can choose an arena and a look, set a current, make a
fault and take it back, begin a new attempt, and see the referee's score as it runs.

Absent on the vehicle: it is on only when ARATI_SIMULATOR=1 is set (the simulator's own launch sets it, Kutum never does),
and then /sim, /sim/state and /sim/do exist. Otherwise those paths are not answered here and a POST is refused as before.

Every control is a fixed request, sent to the simulator's own request socket (arati_sim/share.py): a whitelist, not a pass-through.
The score is the referee's page, read from the same folder the simulator writes it to.
"""
import json
import os
import pathlib
import re
import socket

SIM_FOLDER = pathlib.Path(os.environ.get('ARATI_SIM', '/dev/shm/arati-sim'))
MAX_CURRENT = .3                                        # m/s: a stronger current than this is not a pool day
CHIPS = {'gyro': '0x68', 'compass': '0x4A', 'depth': '0x76'}     # the simulator's own chip addresses
LOOK_NAME = re.compile(r'^[a-z][a-z_]{0,31}$')
DRAW_MAX = 999


def enabled(env=os.environ) -> bool:
    return env.get('ARATI_SIMULATOR') == '1'


def request(action: str, args: dict):
    """The simulator request one control means, or raise ValueError. Only these reach the simulator."""
    if action == 'arena':
        draw = int(args.get('draw', -1))
        if not 0 <= draw <= DRAW_MAX:
            raise ValueError('draw must be 0 to 999')
        return ['arena', draw]
    if action == 'look':
        name = str(args.get('name', ''))
        if not LOOK_NAME.match(name):
            raise ValueError('a look is a lower-case name')
        return ['look', name, {}]
    if action == 'current':
        north, east = float(args.get('north', 0)), float(args.get('east', 0))
        if max(abs(north), abs(east)) > MAX_CURRENT:
            raise ValueError(f'a current of {MAX_CURRENT} m/s at most')
        return ['set', 'hull.current', north, east, 0.]
    if action == 'fault':
        chip = str(args.get('chip', ''))
        if chip not in CHIPS:
            raise ValueError('the chips are: ' + ', '.join(CHIPS))
        return ['fail', CHIPS[chip], bool(args.get('dead', True))]
    if action == 'power_cycle':
        return ['power_cycle']
    if action == 'attempt':
        return ['attempt']
    raise PermissionError(f'{action!r} is not a simulator control here')


def send(words, folder: pathlib.Path = SIM_FOLDER) -> None:
    """One request to the simulator's socket, as its own client sends it: a JSON list in one datagram."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as mouth:
        mouth.sendto(json.dumps(words).encode(), str(folder / 'ask'))


def state(folder: pathlib.Path = SIM_FOLDER) -> dict:
    """The referee's page as it is now, and what the simulator says it is running; empty when no simulator is up."""
    out = {'running': False, 'score': {}, 'look': None, 'draw': None}
    try:
        out['score'] = json.loads((folder / 'score').read_text())
        out['running'] = True
    except (OSError, ValueError):
        pass
    try:
        plan = json.loads((folder / 'plan').read_text())
        out['look'] = plan.get('pool', {}).get('look')
        out['draw'] = plan.get('draw')
    except (OSError, ValueError):
        pass
    return out


PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Batighor: simulator</title>
<style>
body{background:#000;color:#f2f2f2;font:17px/1.45 system-ui,sans-serif;margin:0;padding:18px;max-width:760px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:15px;color:#ff2a14;text-transform:none;margin:22px 0 8px;font-weight:600}
.dim{color:#8a8a8a;font-size:14px}.score{font-size:44px;font-weight:600;color:#5a8dff;margin:10px 0 0}
table{border-collapse:collapse;width:100%}td{padding:4px 6px;border-bottom:1px solid #222;font-size:15px}
input,select,button{font:inherit;background:#111;color:#f2f2f2;border:1px solid #333;padding:9px 10px;border-radius:6px;margin:3px 3px 3px 0}
button{border-color:#5a8dff;color:#5a8dff;cursor:pointer;min-height:40px}button.red{border-color:#ff2a14;color:#ff2a14}
.row{display:flex;flex-wrap:wrap;gap:4px;align-items:center}#msg{min-height:22px;color:#8a8a8a;font-size:14px}
</style>
<h1>Simulator</h1><div class="dim" id="run">waiting for the simulator</div>
<div class="score" id="pts">&ndash;</div><div class="dim" id="why"></div>
<h2>Lines</h2><table id="lines"></table>
<h2>Arena</h2>
<div class="row"><input id="draw" type="number" min="0" max="999" value="0" aria-label="draw"><button onclick="go('arena',{draw:+draw.value})">Choose arena</button>
<button onclick="go('attempt',{})">New attempt</button></div>
<h2>Look</h2>
<div class="row"><input id="look" placeholder="a look name" aria-label="look"><button onclick="go('look',{name:look.value})">Set look</button></div>
<h2>Current</h2>
<div class="row"><input id="north" type="number" step="0.05" value="0" aria-label="north m/s"><input id="east" type="number" step="0.05" value="0" aria-label="east m/s">
<button onclick="go('current',{north:+north.value,east:+east.value})">Set current</button><button onclick="go('current',{north:0,east:0})">No current</button></div>
<h2>Faults</h2>
<div class="row">
<button class="red" onclick="go('fault',{chip:'gyro',dead:true})">Gyro dead</button><button onclick="go('fault',{chip:'gyro',dead:false})">Gyro back</button>
<button class="red" onclick="go('fault',{chip:'compass',dead:true})">Compass dead</button><button onclick="go('fault',{chip:'compass',dead:false})">Compass back</button>
<button class="red" onclick="go('fault',{chip:'depth',dead:true})">Depth dead</button><button onclick="go('fault',{chip:'depth',dead:false})">Depth back</button>
<button class="red" onclick="go('power_cycle',{})">Power-cycle the board</button>
</div>
<div id="msg"></div>
<script>
async function go(action, args){
  const r = await fetch('/sim/do', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({action, args})});
  const j = await r.json(); document.getElementById('msg').textContent = j.ok ? 'sent: ' + action : 'refused: ' + j.message;
}
async function poll(){
  try{
    const j = await (await fetch('/sim/state')).json(); const s = j.score || {};
    document.getElementById('run').textContent = j.running ? ('arena ' + (j.draw ?? '?') + ' · look ' + (j.look || '?')) : 'no simulator is running';
    document.getElementById('pts').textContent = j.running ? (s.points ?? 0) + ' points' : '–';
    document.getElementById('why').textContent = s.why ? (s.state + ': ' + s.why + ' · ' + (s.time ?? 0) + ' s') : (s.state || '');
    document.getElementById('lines').innerHTML = (s.lines || []).map(l => '<tr><td>' + l[0] + '</td><td style="text-align:right">' + l[1] + '</td></tr>').join('');
  }catch(e){ document.getElementById('run').textContent = 'the page cannot reach Batighor'; }
}
poll(); setInterval(poll, 1000);
</script>
"""


def handle(method: str, path: str, body: bytes, folder: pathlib.Path = SIM_FOLDER):
    """(status, content type, bytes) for the simulator's paths, or None when the path is not ours. Off unless enabled."""
    if not (path == '/sim' or path.startswith('/sim/')):
        return None
    if path == '/sim' and method == 'GET':
        return 200, 'text/html; charset=utf-8', PAGE.encode()
    if path == '/sim/state' and method == 'GET':
        return 200, 'application/json', json.dumps(state(folder)).encode()
    if path == '/sim/do' and method == 'POST':
        try:
            data = json.loads(body or b'{}')
            words = request(str(data.get('action', '')), dict(data.get('args') or {}))
        except PermissionError as e:
            return 403, 'application/json', json.dumps({'ok': False, 'message': str(e)}).encode()
        except (ValueError, TypeError, KeyError) as e:
            return 400, 'application/json', json.dumps({'ok': False, 'message': str(e)}).encode()
        try:
            send(words, folder)
        except OSError as e:
            return 503, 'application/json', json.dumps({'ok': False, 'message': f'no simulator answers: {e}'}).encode()
        return 200, 'application/json', json.dumps({'ok': True, 'sent': words}).encode()
    return 404, 'text/plain', b'not found\n'
