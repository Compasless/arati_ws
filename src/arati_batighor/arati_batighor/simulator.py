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


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Batighor: the simulated pool</title>
<style>
:root{--red:#ff2a14;--sea:#5a8dff;--ink:#f2f4f8;--soft:#8b93a5;--rule:#1a2030;--card:#080b12}
*{box-sizing:border-box}body{background:#000;color:var(--ink);font:16px/1.45 Manrope,Inter,system-ui,sans-serif;margin:0;padding:22px clamp(14px,3vw,34px) 40px}
h1{font-size:24px;margin:0}h2{font-size:15px;margin:0 0 12px;font-weight:700}.soft{color:var(--soft);font-size:14px}
main{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:16px;margin-top:18px;max-width:1180px}@media(max-width:820px){main{grid-template-columns:minmax(0,1fr)}}
main>section{align-self:start}section{background:var(--card);border:1px solid var(--rule);border-radius:14px;padding:18px}.stack{display:grid;gap:16px;align-content:start}
.pts{font-size:clamp(56px,9vw,96px);line-height:1;font-weight:800;letter-spacing:-.03em;font-variant-numeric:tabular-nums}.pts small{font-size:18px;font-weight:600;color:var(--soft);letter-spacing:0;margin-left:8px}
.bar{display:flex;gap:2px;height:16px;margin:18px 0 14px;background:#10141e;border-radius:5px;overflow:hidden}.bar i{display:block}
.part{display:grid;grid-template-columns:12px 1fr auto;gap:10px;align-items:center;padding:7px 0;border-top:1px solid var(--rule);font-size:15px}.part b{font-variant-numeric:tabular-nums}.dot{width:12px;height:12px;border-radius:3px}
button,input{font:inherit;color:var(--ink);background:#10141e;border:1px solid #2b3446;border-radius:10px;min-height:44px;padding:0 14px}button{cursor:pointer}button:hover{border-color:var(--sea)}
button.go{background:var(--sea);border-color:var(--sea);color:#04060b;font-weight:700}button.on{background:var(--ink);color:#05070c;border-color:var(--ink)}button.dead{background:var(--red);border-color:var(--red);color:#fff}
:focus-visible{outline:2px solid var(--sea);outline-offset:2px}.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}input{width:92px;font-variant-numeric:tabular-nums}
.pool{display:grid;grid-template-columns:150px 1fr;gap:16px;align-items:center}svg{display:block;touch-action:none;cursor:crosshair}#msg{min-height:22px;margin-top:14px}
</style>
<h1>The simulated pool</h1><div class="soft" id="run">looking for the simulator</div>
<main>
<section><h2>The referee</h2><div class="pts"><span id="pts">--</span><small id="time"></small></div><div class="bar" id="bar"></div><div id="lines"></div><div class="soft" id="why"></div></section>
<div class="stack">
<section><h2>Arena</h2><div class="row"><button aria-label="arena before" onclick="step(-1)">&minus;</button><input id="draw" type="number" min="0" max="999" value="0" aria-label="arena number"><button aria-label="arena after" onclick="step(1)">+</button>
<button class="go" onclick="go('arena',{draw:+el('draw').value})">Set it up</button><button onclick="go('attempt',{})">New attempt</button></div></section>
<section><h2>Water and light</h2><div class="row" id="looks"></div></section>
<section><h2>Current</h2><div class="pool"><svg id="cur" viewBox="-50 -50 100 100" width="150" height="150" role="img" aria-label="touch where the water goes, 0.3 metres a second at the rim">
<circle r="46" fill="#05070c" stroke="#2b3446"/><circle r="30.700" fill="none" stroke="#1a2030"/><circle r="15.300" fill="none" stroke="#1a2030"/><text y="-37" text-anchor="middle" fill="#8b93a5" font-size="8">N</text>
<line id="arrow" x1="0" y1="0" x2="0" y2="0" stroke="#5a8dff" stroke-width="3" stroke-linecap="round"/><circle id="tip" r="4" fill="#5a8dff"/></svg>
<div><div id="flow">still water</div><div class="soft">Touch where the water goes. The rim is 0.3 m/s.</div><p><button onclick="flow(0,0)">Still water</button></p></div></div></section>
<section><h2>What fails</h2><div class="row"><button id="gyro" onclick="fail('gyro')">Gyro</button><button id="compass" onclick="fail('compass')">Compass</button><button id="depth" onclick="fail('depth')">Depth sensor</button>
<button onclick="go('power_cycle',{})">Power off and on</button></div><div class="soft" style="margin-top:10px">Press one to break it, again to mend it.</div></section>
</div></main><div class="soft" id="msg" role="status"></div>
<script>
const el = (id) => document.getElementById(id), dead = {};
const LOOKS = ['sauvc','sauvc_sun','sauvc_deep','sauvc_bright','sauvc_green','sunny','hazy_sun','shade','outdoor_pale','roofed'];
const INKS = [['gate','#f2f2f2'],['red flare','#ff2a14'],['yellow flare','#f5b301'],['blue flare','#5a8dff'],['order','#8a63d2'],['surfac','#2fbfa7'],['time','#4a5162'],['drum','#2f6bff']];
const ink = (words) => (INKS.find(([w]) => words.toLowerCase().includes(w)) || [0, '#c6ccd8'])[1];
async function go(action, args) {
  try {
    const r = await fetch('/sim/do', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action, args }) });
    const j = await r.json(); el('msg').textContent = j.ok ? 'done: ' + action.replace('_', ' ') : 'refused: ' + j.message; return j.ok;
  } catch (e) { el('msg').textContent = 'Batighor does not answer'; return false; }
}
function step(by) { el('draw').value = Math.min(999, Math.max(0, +el('draw').value + by)); }
async function fail(chip) { const now = !dead[chip]; if (await go('fault', { chip, dead: now })) { dead[chip] = now; el(chip).classList.toggle('dead', now); } }
async function flow(north, east) {
  if (!await go('current', { north, east })) return;
  const x = east / .3 * 46, y = -north / .3 * 46; el('arrow').setAttribute('x2', x); el('arrow').setAttribute('y2', y); el('tip').setAttribute('cx', x); el('tip').setAttribute('cy', y);
  const v = Math.hypot(north, east); el('flow').textContent = v < .005 ? 'still water' : v.toFixed(2) + ' m/s towards ' + Math.round((Math.atan2(east, north) * 57.2958 + 360) % 360) + ' degrees';
}
el('cur').addEventListener('pointerdown', (ev) => {
  const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(el('cur').getScreenCTM().inverse()), far = Math.max(1, Math.hypot(p.x, p.y) / 46);
  flow(+(-p.y / far / 46 * .3).toFixed(3), +(p.x / far / 46 * .3).toFixed(3));
});
for (const name of LOOKS) { const b = document.createElement('button'); b.textContent = name.replaceAll('_', ' '); b.dataset.look = name; b.onclick = () => go('look', { name }); el('looks').append(b); }
let first = true;
async function poll() {
  try {
    const j = await (await fetch('/sim/state')).json(), s = j.score || {}, got = (s.lines || []).filter((l) => l[1] > 0);
    el('run').textContent = j.running ? 'arena ' + (j.draw ?? '?') + ', ' + (s.state || 'waiting') : 'no simulator is running';
    if (first && j.draw != null) { el('draw').value = j.draw; first = false; }
    el('pts').textContent = j.running ? Math.round((s.points ?? 0) * 10) / 10 : '--'; el('time').textContent = j.running ? 'points, ' + Math.round(s.time ?? 0) + ' s' : '';
    el('why').textContent = s.why || (j.running && !(s.lines || []).length ? 'Nothing scored yet: the clock starts when the hull leaves the start.' : '');
    el('bar').replaceChildren(...got.map((l) => { const i = document.createElement('i'); i.style.cssText = 'background:' + ink(l[0]) + ';width:' + l[1] / 1.8 + '%'; return i; }));
    el('lines').replaceChildren(...(s.lines || []).map((l) => { const d = document.createElement('div'), dot = document.createElement('span'), w = document.createElement('span'), b = document.createElement('b');
      d.className = 'part'; dot.className = 'dot'; dot.style.background = ink(l[0]); w.textContent = l[0]; b.textContent = l[1]; d.append(dot, w, b); return d; }));
    for (const b of el('looks').children) b.classList.toggle('on', b.dataset.look === j.look);
  } catch (e) { el('run').textContent = 'Batighor does not answer'; }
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
