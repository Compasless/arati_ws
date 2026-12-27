#!/usr/bin/env python3
"""Galena's app: http://localhost:8792 on this machine, and over Tailscale from anywhere with --tailnet.

    galena/app/serve.py [--port 8792] [--tailnet] [--also HOST:arati_data/training]
    galena/app/serve.py --self-test

It shows what store.py reads, runs a model on a picture or a film (eyes.py), starts and stops trainings (train.py) and puts labels right.
Nothing is sent anywhere. What changes something needs the page's own key, so another site open in the same browser cannot do it.
"""
from __future__ import annotations

import argparse
import contextlib
import functools
import ipaddress
import json
import math
import mimetypes
import os
import pathlib
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bench  # noqa: E402
import scenes  # noqa: E402
import store  # noqa: E402
import ledger  # noqa: E402 -- it lies beside the app, where `store` has just made Python look

WEB, THEME = HERE / 'web', store.GALENA.parent / 'src/arati_batighor/theme'
KEY = secrets.token_urlsafe(18)
JOBS = store.DATA / 'galena/films_seen'
LABELLED = store.DATA / 'datasets/labelled'
TRAININGS = store.DATA / 'galena/trainings'
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,60}')
VALUE = re.compile(r'[A-Za-z0-9.+-]{1,24}')          # of a setting: a number, true, or a word


def python() -> str:
    """The Python that has the models' libraries: $GALENA_PYTHON, else the training environment, else this one."""
    for p in (os.environ.get('GALENA_PYTHON'), store.DATA / 'venv-train/bin/python'):
        if p and pathlib.Path(p).exists():
            return str(p)
    return sys.executable


def plain(d):
    """JSON knows no NaN: what was not measured is null, wherever it stands."""
    if isinstance(d, float):
        return d if math.isfinite(d) else None
    if isinstance(d, dict):
        return {str(k): plain(v) for k, v in d.items()}
    if isinstance(d, (list, tuple)):
        return [plain(v) for v in d]
    return d


class Eyes:
    """One warm model process; questions one after another."""

    def __init__(self):
        self.lock, self.proc = threading.Lock(), None

    def ask(self, **q) -> dict:
        with self.lock:
            if self.proc is None or self.proc.poll() is not None:
                log = open(store.DATA / 'galena/eyes.log', 'ab')            # noqa: SIM115 -- the process owns it
                self.proc = subprocess.Popen([python(), str(HERE / 'eyes.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, text=True)
            try:
                self.proc.stdin.write(json.dumps(q) + '\n')
                self.proc.stdin.flush()
                while True:                                                 # a library that prints is not an answer
                    line = self.proc.stdout.readline()
                    if not line:
                        raise OSError('the model process ended: see galena/eyes.log')
                    if line.startswith('{'):
                        return json.loads(line)
            except OSError as exc:
                self.proc = None
                return dict(error=str(exc))


EYES = Eyes()


# --- what the page may ask -----------------------------------------------------------------------------------------------------
def get(path: str, q: dict):
    one = lambda k, d='': q.get(k, [d])[0]                                  # noqa: E731
    if path == 'credits':                    # who made each set of pictures, and its licence as its own page states it
        return store.credits()
    if path == 'training':                  # a run is stoppable here only if this app started it: another's stays as it is
        out, mine = store.training(), set(asked_for())
        for r in out['runs']:
            r['stoppable'] = r['name'] in mine and r['state'] in ('training', 'starting')
        return out
    if path == 'run':
        there, _, name = one('id').partition('/')
        for where, folder in store.run_folders():
            if (where or 'here', folder.name) == (there, name):
                return store.run(folder, where, whole=True)
        raise KeyError(one('id'))
    if path == 'models':
        return store.models()
    if path == 'cards':
        return store.cards()
    if path == 'card':
        return store.cards(one('id'))
    if path == 'sight':
        return store.sight(one('answers'))
    if path == 'worst':
        return store.worst(one('answers'), float(one('bar', '.25')))
    if path == 'exam':
        return store.exam_pictures(one('exam'), one('answers'), float(one('bar', '.25')), one('kind'), one('what', 'missed'), one('set'), one('far'),
                                   int(one('offset', '0')), min(96, int(one('limit', '48'))))
    if path == 'look':
        return EYES.ask(model=usable(one('model')), picture=str(store.find(one('at'))), size=int(one('size', '640')), mix=bool(one('mix')))
    if path == 'collections':
        return store.collections()
    if path == 'pictures':
        return store.look(one('at'), one('kind'), int(one('offset', '0')), min(120, int(one('limit', '60'))), one('order'))
    if path == 'films':
        return dict(films=store.films(), models=store.usable(), seen=seen())
    if path == 'beginnings':                # the models to ask, the vehicle's own first
        return [m['path'] for m in store.usable()]
    if path == 'seen':
        return seen()
    if path == 'film':
        return state(one('id'))
    if path == 'chip':
        return dict(store.chip(), vehicle=store.on_the_vehicle(), machines=store.machines())
    if path == 'ledger':
        return store.book()
    if path in ('entry', 'defect', 'revision'):
        return store.page(path, one('n'))
    if path == 'words':
        return store.words(one('find'))
    if path == 'document':
        return store.document(one('path'))
    if path == 'hailo':
        return store.hailo()
    if path == 'machines':
        return store.machines()
    if path == 'jobs':                      # sets given to people, with progress and who checked them
        return [store.job_progress(r) for r in store.jobs()]
    if path == 'who':                       # who did what, newest first
        return store.who_log()
    if path == 'can':                       # what this machine can run, said before a button is pressed
        return can_run()
    if path == 'scene':                     # a click-once job: its scenes, clicks and follow, settled if the follow has ended
        return scenes.settle(one('id'))
    raise KeyError(path)


def usable(path: str) -> str:
    """Only a model of the list is loaded: a weights file is a program."""
    for m in store.usable():
        if m['path'] == path:
            return m['path']
    raise PermissionError('not one of our models')


def post(path: str, d: dict):
    if path == 'train':
        return start(d)
    if path == 'stop':
        return stop(str(d['name']))
    if path == 'labels':
        return store.save_labels(str(d['at']), d['boxes'], str(d.get('who') or ''))
    if path == 'job':
        return store.give_job(str(d['set']), str(d['person']), str(d.get('who') or ''))
    if path == 'check':
        return store.check_job(str(d['id']), str(d.get('who') or ''))
    if path == 'carry':                     # the boxes of one picture, where they are in the next (optical flow, on the processor)
        return bench.carry(str(d['src']), str(d['dst']), d['boxes'])
    if path == 'mark':                      # a check's verdict on one picture: ok or wrong
        return bench.mark(str(d['set']), str(d['at']), str(d['verdict']), str(d.get('who') or ''))
    if path == 'scene/start':               # cut a film into scenes
        return scenes.start(str(d['film']))
    if path == 'scene/click':               # one scene's boxes (or none: no prop in it)
        return scenes.click(str(d['id']), d['scene'], d['picture'], d.get('boxes') or [])
    if path == 'scene/follow':              # SAM 2.1 carries the clicks, as a job
        return scenes.follow(str(d['id']))
    if path == 'scene/stop':
        return scenes.stop(str(d['id']))
    if path == 'scene/make':                # the followed clicks as a set, with the checks that exist for any set
        return scenes.make(str(d['id']), str(d['name']), str(d.get('who') or ''))
    if path == 'export':                    # a pack of the set: who labelled and who checked each picture
        return bench.export(str(d['set']), str(d['name']), str(d.get('who') or ''))
    if path == 'film':
        return watch(d)
    if path == 'touch':
        ask = {k: [float(v) for v in d[k]] for k in ('touch', 'round') if k in d}
        return EYES.ask(picture=str(store.find(str(d['at']))), **ask)
    if path == 'harvest':
        return harvest(d)
    raise KeyError(path)


def card_here() -> bool:
    """Whether this app may use the graphics card. Started with CUDA_VISIBLE_DEVICES empty, it does not: trainings run on the processor."""
    return os.environ.get('CUDA_VISIBLE_DEVICES', None) != ''


@functools.lru_cache(maxsize=1)
def can_run() -> dict:
    """Whether this machine has the model library. Asked once: a library import takes seconds, and a page asks on every visit."""
    try:
        ok = subprocess.run([python(), '-c', 'import torch, ultralytics'], capture_output=True, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        ok = False
    why = '' if ok else ('This machine has no model library (torch and ultralytics), so a model cannot look at a film or a picture here, '
                         'and cannot train. Use the laptop, which has them, or ask the owner to install them.')
    return dict(models=ok, training=ok, card=card_here(), where=os.uname().nodename, why=why)


def watch(d: dict) -> dict:
    """A film through a model: eyes.py reads what was asked from the folder it writes to. The same question is answered once."""
    film, model = store.find(str(d['at'])), usable(str(d['model']))
    if film.suffix not in store.FILM_EXT:
        raise PermissionError('not a film')
    ask = dict(film=film.name, at=store.address(film), path=str(film), weights=model, stamp=os.path.getmtime(model),
               size=max(320, min(1280, int(d.get('size') or 640))), every=max(1, int(d.get('every') or 1)), most=min(1800.0, float(d.get('most') or 60)))
    for file in JOBS.glob('*/asked.json'):
        with contextlib.suppress(OSError, ValueError):
            old = json.loads(file.read_text())
            if all(old.get(k) == v for k, v in ask.items()) and state(file.parent.name).get('state') in ('running', 'done'):
                return dict(id=file.parent.name)
    folder = JOBS / secrets.token_hex(6)
    folder.mkdir(parents=True)
    (folder / 'asked.json').write_text(json.dumps(dict(ask, model=next(m['name'] for m in store.usable() if m['path'] == model), when=time.time())))
    (folder / 'state.json').write_text(json.dumps(dict(state='running', done=0)))
    log = open(folder / 'log.txt', 'ab')                                    # noqa: SIM115 -- the process owns it
    subprocess.Popen(['nice', python(), str(HERE / 'eyes.py'), '--film', str(folder)], stdout=log, stderr=log, start_new_session=True)
    return dict(id=folder.name)


def harvest(d: dict) -> dict:
    """A film that was looked at becomes a set of pictures with the model's boxes as proposals, ready for the bench."""
    job, name = store.one_of(JOBS, str(d['id'])), str(d.get('name') or '').strip()
    if not NAME.fullmatch(name):
        raise ValueError('a name of letters, digits, - and _')
    if any(p.name == name for p in LABELLED.glob('*')):
        raise ValueError(f'{name} is there already')
    asked = json.loads((job / 'asked.json').read_text())
    (job / 'harvest.json').write_text(json.dumps(dict(path=str(store.find(asked['at'])), every=int(asked.get('every') or 1), name=name, out=str(LABELLED / name), bar=max(.05, min(.95, float(d.get('bar') or .35))), most=max(1, min(2000, int(d.get('most') or 300))), apart=28)))
    done = subprocess.run([python(), str(HERE / 'eyes.py'), '--harvest', str(job)], capture_output=True, text=True, timeout=900)
    if done.returncode:
        raise ValueError(done.stderr.strip().splitlines()[-1] if done.stderr.strip() else 'it failed')
    return dict(json.loads((job / 'harvested.json').read_text()), at=store.address(LABELLED / name))


def state(id_: str) -> dict:
    folder = store.one_of(JOBS, id_)
    out = dict(id=folder.name)
    for f in ('asked.json', 'state.json'):
        with contextlib.suppress(OSError, ValueError):
            out.update(json.loads((folder / f).read_text()))
    if out.get('state') == 'done':
        out['boxes'] = json.loads((folder / 'boxes.json').read_text())
        out['view'] = f'/view/{folder.name}'
    return out


def seen() -> list:
    out = [{k: v for k, v in state(f.parent.name).items() if k != 'boxes'} for f in JOBS.glob('*/asked.json')]
    return sorted(out, key=lambda s: -s.get('when', 0))[:40]


def asked_for() -> dict:
    """{name: (its job file, its process or None)} of the trainings this app started, the newest of each name.
    The process itself is asked whether it is still that training: `run.json` comes seconds later, and a number is given again."""
    out = {}
    for job in sorted(TRAININGS.glob('*.json'), key=lambda f: f.stat().st_mtime):
        with contextlib.suppress(OSError, ValueError, KeyError):
            d, pid = json.loads(job.read_text()), None
            with contextlib.suppress(OSError, ValueError):
                p = int(job.with_suffix('.pid').read_text())
                if str(job).encode() in pathlib.Path(f'/proc/{p}/cmdline').read_bytes().split(b'\0'):
                    pid = p
            out[d['name']] = (job, pid)
    return out


def at_work() -> list:
    return [name for name, (_, pid) in asked_for().items() if pid]


def start(d: dict) -> dict:
    """A training of this machine, as from a shell. What was asked goes into a file, and train.py reads it: --job FILE.
    A training is started by a named person, and is logged under that name: it costs the card for hours."""
    who = store.person(d.get("who"))
    known, name = store.training(), str(d.get('name') or '').strip()
    recipe = next((r for r in known['recipes'] if r == d.get('recipe')), None)
    if recipe is None:
        raise ValueError(f"no recipe {d.get('recipe')}")
    pack = next((p for p in known['packs'] if p['name'] == d.get('pack')), None)
    if pack is None:
        raise ValueError(f"no pack {d.get('pack')}")
    if not NAME.fullmatch(name):
        raise ValueError('a name of letters, digits, - and _')
    if any(r['name'] == name for r in known['runs']):
        raise ValueError(f'{name} is there already: another name, or finish that one')
    if card_here() and (at_work() or any(r['state'] in ('training', 'starting') and r['id'].startswith('here/') for r in known['runs'])):
        raise ValueError('one is training here already: two on one card both take twice as long')
    counts = None
    if pack['kind'] == 'labelled here':                 # a set made here is read through prepare.py: unchecked left out, validation by time
        import prepare
        main = next((p for p in known['packs'] if p['name'] == d.get('with')), None) if d.get('with') else None
        if main is None and d.get('mix', True):          # the main pack, the biggest, so that what it knows is not forgotten
            main = max((p for p in known['packs'] if p['kind'] == 'pack'), key=lambda p: p['pictures'], default=None)
        made = prepare.make(pack['at'], store.RUNS / 'sets' / name, pack=main and main['at'], unchecked=bool(d.get('unchecked')))
        counts = dict(made, text=prepare.say(made), mixed_with=main and main['name'])
        pack = dict(pack, at=str(store.RUNS / 'sets' / name), name=name)
    usual, sets = {**known['base'], **known['recipes'][recipe]}, {}
    for k, v in (d.get('set') or {}).items():
        if k not in usual:
            raise ValueError(f'no setting {k}')
        if k == 'weights' and v != usual[k]:
            if v not in store.beginnings():                     # a weights file is a program
                raise PermissionError(f'{v} is not one of our models')
            v = store.beginnings()[v]
        elif not VALUE.fullmatch(str(v)):
            raise ValueError(f'{k}: {v}')
        sets[k] = v
    TRAININGS.mkdir(parents=True, exist_ok=True)
    job = TRAININGS / f'{secrets.token_hex(6)}.json'
    job.write_text(json.dumps(dict(recipe=recipe, pack=pack['at'], name=name, who=who, set=[f'{k}={v}' for k, v in sets.items()]), indent=1))
    store.who_did(who, f'started the training {name} ({recipe})', pack['name'])
    log = open(job.with_suffix('.log'), 'ab')                               # noqa: SIM115 -- the process owns it
    p = subprocess.Popen([python(), str(store.GALENA / 'train.py'), '--job', str(job)], cwd=store.GALENA, stdout=log, stderr=log, start_new_session=True)
    job.with_suffix('.pid').write_text(str(p.pid))
    return dict(started=name, counts=counts, command=f"train.py {recipe} --pack {pack['name']} --name {name}" + (f" --set {' '.join(f'{k}={v}' for k, v in sets.items())}" if sets else ''))


def stop(name: str) -> dict:
    """Asks a training this app started to end. Its last weights stay, and train.py --resume goes on from them."""
    if name not in asked_for():
        raise ValueError(f'{name} was not started from here: stop it where it was started')
    pid = asked_for()[name][1]
    if pid is None:
        return dict(stopped=name, was='over already')
    for how in (signal.SIGTERM, signal.SIGKILL):        # not SIGINT: a program started in the background may have been told to ignore that
        with contextlib.suppress(ProcessLookupError):
            os.killpg(pid, how)
        for _ in range(40):
            if name not in at_work():
                break
            time.sleep(0.2)
    with contextlib.suppress(KeyError):
        folder = store.one_of(store.RUNS / 'runs', name)
        if (folder / 'run.json').exists():
            from train import note
            note(folder, state='stopped')
    return dict(stopped=name)


# --- the server ----------------------------------------------------------------------------------------------------------------
def inside(address: str) -> bool:
    """This machine, the local network, or the owner's Tailscale network. Nothing from the open internet gets an answer."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    if getattr(ip, 'ipv4_mapped', None):
        ip = ip.ipv4_mapped
    return ip.is_loopback or ip.is_private or ip in TAILNET4 or ip in TAILNET6


TAILNET4, TAILNET6 = ipaddress.ip_network('100.64.0.0/10'), ipaddress.ip_network('fd7a:115c:a1e0::/48')


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *_a):
        pass

    def _send(self, body: bytes, kind: str, code=200, keep=0, more=()):
        self.send_response(code)
        for k, v in (('Content-Type', kind), ('Content-Length', str(len(body))), ('Cache-Control', f'max-age={keep}' if keep else 'no-store'),
                     ('X-Content-Type-Options', 'nosniff'), ('Content-Security-Policy', "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'"),
                     *more):
            self.send_header(k, str(v).replace('\r', '').replace('\n', ''))
        self.end_headers()
        with contextlib.suppress(BrokenPipeError, ConnectionResetError):
            self.wfile.write(body)

    def _json(self, what, code=200):
        self._send(json.dumps(plain(what), default=str, allow_nan=False).encode(), 'application/json', code)

    def _file(self, path: pathlib.Path, keep=86400):
        """Whole, or the part a video asks for."""
        size, kind = path.stat().st_size, mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
        asked = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers.get('Range') or '')
        if not asked:
            return self._send(path.read_bytes(), kind, keep=keep, more=[('Accept-Ranges', 'bytes')])
        first = int(asked[1]) if asked[1] else max(0, size - int(asked[2] or 0))
        last = min(size - 1, int(asked[2]) if asked[1] and asked[2] else size - 1, first + 4_000_000)
        if first > last:
            return self._send(b'', kind, 416, more=[('Content-Range', f'bytes */{size}')])
        with open(path, 'rb') as f:
            f.seek(first)
            part = f.read(last - first + 1)
        return self._send(part, kind, 206, more=[('Content-Range', f'bytes {first}-{last}/{size}'), ('Accept-Ranges', 'bytes')])

    def _broke(self, exc):
        traceback.print_exc()
        with contextlib.suppress(OSError):
            self._json(dict(error=f'{type(exc).__name__}: {exc}'), 500)

    def _ours(self) -> bool:
        """The page of this server asks, and not another site through the same browser (its name may be made to point here).
        And only from this machine, the local network or Tailscale: a request from anywhere else is refused before it is read."""
        host = (self.headers.get('Host') or '').rsplit(':', 1)[0].strip('[]')
        return host in self.server.names and inside(self.client_address[0])

    def do_GET(self):               # noqa: N802
        url = urlsplit(self.path)
        path, q = unquote(url.path), parse_qs(url.query)
        try:
            if not self._ours():
                return self._json(dict(error='not this server\'s name'), 403)
            if path.startswith('/api/'):
                return self._json(get(path[5:], q))
            if path == '/pic':
                return self._picture(store.find(q['at'][0]), int(q.get('w', ['0'])[0]), [float(v) for v in q.get('cut', [''])[0].split(',') if v])
            if path.startswith('/view/'):
                return self._file(store.one_of(JOBS, path[6:]) / 'view.mp4')
            fonts = store.GALENA.parent / 'docs/assets/fonts'
            site = store.GALENA.parent / 'docs/assets'
            for prefix, folder in (('/theme/fonts/', fonts), ('/theme/', THEME), ('/hull/hull.arti', site / 'cad'), ('/hull/', site)):
                if path.startswith(prefix):
                    return self._file(store.one_of(folder, path.rsplit('/', 1)[-1] if prefix.startswith('/hull') else path.removeprefix(prefix)))
            file = store.one_of(WEB, path[1:] if '.' in path else 'index.html')
            if file.name == 'index.html':
                return self._send(file.read_text().replace('{{KEY}}', KEY).encode(), 'text/html; charset=utf-8')
            return self._file(file, keep=0)
        except (PermissionError, KeyError, FileNotFoundError, ValueError) as exc:
            code = 403 if isinstance(exc, PermissionError) else 404 if isinstance(exc, (KeyError, FileNotFoundError)) else 400
            return self._json(dict(error=f'{exc}'), code)
        except Exception as exc:                            # noqa: BLE001 -- the page says what broke, instead of a closed door
            return self._broke(exc)

    def _picture(self, file, width, cut=()):
        if file.suffix.lower() not in store.IMG_EXT:
            raise PermissionError('not a picture')
        if not width:
            return self._file(file)
        import cv2
        im = cv2.imread(str(file))
        if im is None:
            raise FileNotFoundError(str(file))
        if len(cut) == 4:                   # a piece of it, in shares of the picture
            h, w = im.shape[:2]
            x0, y0, x1, y1 = (max(0.0, min(1.0, v)) for v in cut)
            im = im[int(y0 * h):max(int(y0 * h) + 8, int(y1 * h)), int(x0 * w):max(int(x0 * w) + 8, int(x1 * w))]
            width = max(64, min(1920, width))
            im = cv2.resize(im, (width, max(1, round(im.shape[0] * width / im.shape[1]))), interpolation=cv2.INTER_CUBIC)
        width = max(64, min(1920, width))
        if im.shape[1] > width:
            im = cv2.resize(im, (width, round(im.shape[0] * width / im.shape[1])), interpolation=cv2.INTER_AREA)
        return self._send(cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 82])[1].tobytes(), 'image/jpeg', keep=86400)

    def do_POST(self):              # noqa: N802
        try:
            if not self._ours() or not secrets.compare_digest(self.headers.get('X-Galena') or '', KEY):
                return self._json(dict(error='open the page again: its key is another run\'s'), 403)
            n = int(self.headers.get('Content-Length') or 0)
            if n > 2_000_000:
                raise ValueError('too long')
            return self._json(post(urlsplit(self.path).path.removeprefix('/api/'), json.loads(self.rfile.read(n) or b'{}')))
        except (PermissionError, KeyError, FileNotFoundError, ValueError, TypeError) as exc:
            return self._json(dict(error=f'{exc}'), 403 if isinstance(exc, PermissionError) else 400)
        except Exception as exc:                            # noqa: BLE001
            return self._broke(exc)


def follow(where, to) -> None:
    """Another machine's runs, copied small and often: no weights, no pictures."""
    host = ['distrobox-host-exec'] if shutil.which('distrobox-host-exec') else []      # the keys are the host's
    while True:
        subprocess.run([*host, 'rsync', '-a', '-m', '--include', '*/', '--include', 'run.json', '--include', 'results.csv', '--include', 'scores.jsonl', '--exclude', '*',
                        '-e', 'ssh -o BatchMode=yes', f'{where}/', f'{to}/'], capture_output=True)
        time.sleep(8)


def tailnet() -> str | None:
    """This machine's address in the owner's own network, or None."""
    for cmd in (['tailscale', 'ip', '-4'], ['distrobox-host-exec', 'tailscale', 'ip', '-4']):
        if shutil.which(cmd[0]):
            got = subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.split()
            if got and got[0].startswith('100.'):
                return got[0]
    return None


def lan() -> str | None:
    """This machine's address on the local network: the one the default route leaves by, or None."""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(('192.0.2.1', 9))          # no packet is sent: this only asks which address would be used
            mine = probe.getsockname()[0]
    except OSError:
        return None
    return mine if ipaddress.ip_address(mine).is_private and not mine.startswith('127.') else None


def warm() -> None:
    """The lists the pages open on, read once at start: a big set takes seconds to list the first time."""
    sets = store.collections()
    store.films()
    can_run()
    if sets:
        store.look(sets[0]['at'], '', 0, 60, '')


def serve(address: str, port: int, names=()) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((address, port), Handler)
    server.names = {'localhost', '127.0.0.1', address, os.uname().nodename.lower(), *names}
    server.daemon_threads = True
    return server


def self_test() -> int:
    import urllib.error
    import urllib.request
    s = serve('127.0.0.1', 0)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{s.server_port}'

    def ask(path, data=None, **head):
        r = urllib.request.Request(base + path, data=None if data is None else json.dumps(data).encode(), headers=head)
        try:
            with urllib.request.urlopen(r, timeout=30) as a:
                return a.status, a.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()
    code, page = ask('/')
    assert code == 200 and KEY.encode() in page and b'{{KEY}}' not in page
    assert ask('/training')[0] == 200, 'a page of its own address opens as well'
    assert ask('/app.js')[0] == 200 and ask('/nothing.js')[0] == 404
    # out of the roots, and by another name for this machine
    for bad in ('data/../../etc/passwd', '/etc/passwd', 'data', 'elsewhere/x.jpg', 'data/%2e%2e/%2e%2e/etc/passwd'):
        assert ask(f'/pic?at={bad}')[0] in (403, 404), bad
    assert ask('/', Host='evil.example')[0] == 403
    # nothing is changed without the page's key
    for path in ('train', 'stop', 'labels', 'film'):
        assert ask(f'/api/{path}', {})[0] == 403, path
    assert ask('/api/look?model=/tmp/any.pt&at=data/x.jpg')[0] == 403, 'a weights file is a program: only ours'
    code, said = ask('/api/train', dict(recipe='rm -rf', pack='v1', name='x', who='Self Test'), **{'X-Galena': KEY})
    assert code == 400 and b'no recipe' in said
    code, said = ask('/api/stop', dict(name='../../x'), **{'X-Galena': KEY})
    assert code == 400
    code, said = ask('/api/export', dict(set='data/x', name='../../x', who='Self Test'), **{'X-Galena': KEY})
    assert code == 400, 'a pack name that leaves its folder is refused with 400'
    assert plain({'a': [float('nan'), 1.5, (float('inf'),)]}) == {'a': [None, 1.5, [None]]}
    code, said = ask('/api/train', dict(recipe='v8n', pack='x', name='x', who='Self Test', set=dict(weights='/tmp/any.pt')), **{'X-Galena': KEY})
    assert code == 400 and ask('/api/train', dict(recipe='v8n', pack='x', name='x'), **{'X-Galena': KEY})[0] == 400, 'a training needs a person'
    assert code in (400, 403)
    for bad in ('..', '../..', 'nothing'):
        assert ask(f'/api/film?id={bad}')[0] == 404 and ask(f'/view/{bad}')[0] == 404
    # a training: seen at once, and really over when it was stopped
    TRAININGS.mkdir(parents=True, exist_ok=True)
    job = TRAININGS / 'self-test.json'
    job.write_text(json.dumps(dict(name='self-test')))
    fake = subprocess.Popen([sys.executable, '-c', 'import signal, time; signal.signal(signal.SIGINT, signal.SIG_IGN); time.sleep(60)', '--job', str(job)],
                            start_new_session=True)
    try:
        job.with_suffix('.pid').write_text(str(fake.pid))
        for _ in range(50):
            if at_work():
                break
            time.sleep(.05)
        assert 'self-test' in at_work()
        threading.Thread(target=fake.wait, daemon=True).start()             # or its name stays when it is gone
        assert stop('self-test') == {'stopped': 'self-test'} and 'self-test' not in at_work()
        assert stop('self-test')['was'] == 'over already'
    finally:
        job.unlink()
        job.with_suffix('.pid').unlink()
        fake.kill()
    code, chip = ask('/api/chip')
    assert code == 200 and json.loads(chip)['chain'], 'the measured numbers are read'
    code, said = ask('/api/ledger')
    said = json.loads(said)
    assert code == 200 and len(said['entries']) > 224 and len(said['fronts']) > 10, 'the whole ledger is read'
    assert sum(e['state'] == 'back' for e in said['entries']) > 9 and not ledger.check(), 'it says what was taken back, and nothing in it is wrong'
    assert ask('/api/entry?n=28b')[0] == 200 and b'space-to-depth' in ask('/api/entry?n=28b')[1], 'a number used twice opens its own page'
    assert '83' in json.loads(ask('/api/words?find=hailort+service')[1]), 'and its words are found'
    for step in (h := store.hailo())['steps'] + h['running']:
        assert 'bar' not in step or ledger.entry(step['bar']), step['name']
        assert 'doc' not in step or store.document(step['doc']), step['name']
    assert ask('/api/document?path=../../../../etc/passwd')[0] == 404
    # who did what, and the check: kept in a scratch folder, never in the library
    import tempfile
    scratch = pathlib.Path(tempfile.mkdtemp())
    store.JOB_FILE, store.WHO_LOG = scratch / 'jobs.json', scratch / 'who.jsonl'
    store.JOB_FILE.write_text(json.dumps([dict(id='j1', set='data/none', name='none', person='Ana', checked_by=None)]))
    try:
        store.check_job('j1', 'ana')
        raise AssertionError('the one who labelled checked their own work')
    except PermissionError:
        pass
    assert store.check_job('j1', 'Ben Cruz')['checked_by'] == 'Ben Cruz', 'another person may check'
    assert [e['who'] for e in store.who_log()] == ['Ben Cruz'], 'and it is logged under that name'
    for bad in ('', 'x' * 40, '../etc', 'a;rm'):
        try:
            store.person(bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    # the page is for this machine, the local network and Tailscale: nothing else gets an answer
    assert inside('127.0.0.1') and inside('192.168.1.20') and inside('10.0.0.4') and inside('100.101.102.103') and inside('::ffff:192.168.1.20')
    assert not inside('8.8.8.8') and not inside('2606:4700:4700::1111') and not inside('not an address')
    s.shutdown()
    print('galena app: self-test ok')
    return 0


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--port', type=int, default=8792)
    a.add_argument('--tailnet', action='store_true', help='also on this machine\'s Tailscale address: your own devices, and nobody else')
    a.add_argument('--lan', action='store_true', help='also on the local network address, for the team in the same building: refused from anywhere else')
    a.add_argument('--also', metavar='HOST:FOLDER', help='another machine\'s runs, copied small and often')
    a.add_argument('--self-test', action='store_true')
    o = a.parse_args()
    if o.self_test:
        return self_test()
    (store.DATA / 'galena').mkdir(parents=True, exist_ok=True)
    at = ['127.0.0.1']
    if o.tailnet:
        mine = tailnet()
        if not mine:
            print('WARNING: no Tailscale address here: only on this machine')
        else:
            at.append(mine)
    if o.lan:
        mine = lan()
        if not mine:
            print('WARNING: no local network address here: not on the local network')
        else:
            at.append(mine)
    if o.also:
        host = o.also.partition(':')[0].rpartition('@')[2]
        there = store.RUNS / 'elsewhere' / host
        there.mkdir(parents=True, exist_ok=True)
        threading.Thread(target=follow, args=(o.also, there), daemon=True).start()
    threading.Thread(target=lambda: warm(), daemon=True).start()       # can_run imports the model library once, here, not on the first page       # the library lies on another computer: its lists take seconds the first time
    for one in at[1:]:
        threading.Thread(target=serve(one, o.port).serve_forever, daemon=True).start()
    for one in at:
        print(f'galena: http://{one}:{o.port}', flush=True)
    with contextlib.suppress(KeyboardInterrupt):
        serve(at[0], o.port).serve_forever()
    return 0


if __name__ == '__main__':
    sys.exit(main())
