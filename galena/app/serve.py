#!/usr/bin/env python3
"""Galena's app: http://localhost:8792 on this machine, and over Tailscale from anywhere with --tailnet.

    galena/app/serve.py [--port 8792] [--tailnet] [--also homie.local:arati_data/training]
    galena/app/serve.py --self-test

It shows what store.py reads, runs a model on a picture or a film (eyes.py), starts and stops trainings (train.py) and puts labels right.
Nothing is sent anywhere. What changes something needs the page's own key, so another site open in the same browser cannot do it.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import store  # noqa: E402

WEB, THEME = HERE / 'web', store.GALENA.parent / 'src/arati_batighor/theme'
KEY = secrets.token_urlsafe(18)
JOBS = store.DATA / 'galena/films_seen'
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,60}')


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
    if path == 'training':
        return store.training()
    if path == 'run':
        there, _, name = one('id').partition('/')
        for where, folder in store.run_folders():
            if (where or 'here', folder.name) == (there, name):
                return store.run(folder, where, whole=True)
        raise KeyError(one('id'))
    if path == 'models':
        return store.models()
    if path == 'exam':
        return store.exam_pictures(one('exam'), one('answers'), float(one('bar', '.25')), one('kind'), one('what', 'missed'), one('set'), one('far'),
                                   int(one('offset', '0')), min(96, int(one('limit', '48'))))
    if path == 'look':
        return EYES.ask(model=usable(one('model')), picture=str(store.find(one('at'))), size=int(one('size', '640')))
    if path == 'collections':
        return store.collections()
    if path == 'pictures':
        return store.look(one('at'), one('kind'), int(one('offset', '0')), min(120, int(one('limit', '60'))), one('order'))
    if path == 'films':
        return dict(films=store.films(), models=store.usable(), seen=seen())
    if path == 'film':
        return state(one('id'))
    if path == 'chip':
        return dict(store.chip(), vehicle=store.on_the_vehicle(), machines=store.machines())
    if path == 'machines':
        return store.machines()
    raise KeyError(path)


def usable(path: str) -> str:
    """Only a model of the list is loaded: a weights file is a program."""
    if path not in {m['path'] for m in store.usable()}:
        raise PermissionError('not one of our models')
    return path


def post(path: str, d: dict):
    if path == 'train':
        return start(d)
    if path == 'stop':
        return stop(str(d['name']))
    if path == 'labels':
        return store.save_labels(str(d['at']), d['boxes'])
    if path == 'film':
        film, model = store.find(str(d['at'])), usable(str(d['model']))
        size, every, most = int(d.get('size') or 640), max(1, int(d.get('every') or 1)), min(1800.0, float(d.get('most') or 60))
        id_ = hashlib.sha1(json.dumps([str(film), model, os.path.getmtime(model), size, every, most]).encode()).hexdigest()[:12]
        folder = JOBS / id_
        if not (folder / 'boxes.json').exists() and state(id_).get('state') != 'running':
            folder.mkdir(parents=True, exist_ok=True)
            (folder / 'asked.json').write_text(json.dumps(dict(film=film.name, at=d['at'], model=next(m['name'] for m in store.usable() if m['path'] == model),
                                                               size=size, every=every, most=most, when=time.time())))
            (folder / 'state.json').write_text(json.dumps(dict(state='running', done=0)))
            log = open(folder / 'log.txt', 'ab')                            # noqa: SIM115 -- the process owns it
            subprocess.Popen(['nice', python(), str(HERE / 'eyes.py'), '--film', str(film), '--model', model, '--out', str(folder), '--size', str(size),
                              '--every', str(every), '--most', str(most)], stdout=log, stderr=log, start_new_session=True)
        return dict(id=id_)
    raise KeyError(path)


def state(id_: str) -> dict:
    folder = JOBS / pathlib.Path(id_).name
    out = dict(id=id_)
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


def at_work(name: str | None = None) -> dict:
    """{name: process} of the trainings this app started that still run. The process itself is asked: `run.json` comes seconds later."""
    out = {}
    for file in (store.DATA / 'galena').glob(f'train_{name or "*"}.pid'):
        who = file.stem.removeprefix('train_')
        with contextlib.suppress(OSError, ValueError):
            pid = int(file.read_text())
            said = pathlib.Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
            if who.encode() in said and b'--name' in said:      # else the number is another process's by now
                out[who] = pid
    return out


def start(d: dict) -> dict:
    """A training of this machine, exactly as from a shell: train.py RECIPE --pack P --name N --set k=v ..."""
    recipe, pack, name = str(d['recipe']), store.RUNS / 'packs' / pathlib.Path(str(d['pack'])).name, str(d.get('name') or '').strip()
    known = store.training()
    if recipe not in known['recipes']:
        raise ValueError(f'no recipe {recipe}')
    if not pack.is_dir():
        raise ValueError(f'no pack {pack.name}')
    if not NAME.fullmatch(name):
        raise ValueError('a name of letters, digits, - and _')
    if (store.RUNS / 'runs' / name).exists():
        raise ValueError(f'{name} is there already: another name, or finish that one')
    if at_work() or any(r['state'] in ('training', 'starting') and r['id'].startswith('here/') for r in known['runs']):
        raise ValueError('one is training here already: two on one card both take twice as long')
    sets = []
    for k, v in (d.get('set') or {}).items():
        if k not in known['base'] and k not in known['recipes'][recipe]:
            raise ValueError(f'no setting {k}')
        sets += [f'{k}={v}']
    log = open(store.DATA / 'galena' / f'train_{name}.log', 'ab')           # noqa: SIM115 -- the process owns it
    cmd = [python(), str(store.GALENA / 'train.py'), recipe, '--pack', str(pack), '--name', name, *(['--set', *sets] if sets else [])]
    p = subprocess.Popen(cmd, cwd=store.GALENA, stdout=log, stderr=log, start_new_session=True)
    (store.DATA / 'galena' / f'train_{name}.pid').write_text(str(p.pid))
    return dict(started=name, command=' '.join(cmd[1:]))


def stop(name: str) -> dict:
    """Asks a training this app started to end. Its last weights stay, and train.py --resume goes on from them."""
    if not NAME.fullmatch(name):
        raise ValueError(name)
    if not (store.DATA / 'galena' / f'train_{name}.pid').exists():
        raise ValueError(f'{name} was not started from here: stop it where it was started')
    pid = at_work(name).get(name)
    if pid is None:
        return dict(stopped=name, was='over already')
    for how in (signal.SIGTERM, signal.SIGKILL):        # not SIGINT: a program started in the background may have been told to ignore that
        with contextlib.suppress(ProcessLookupError):
            os.killpg(pid, how)
        for _ in range(40):
            if not at_work(name):
                break
            time.sleep(0.2)
    file = store.RUNS / 'runs' / name / 'run.json'
    if file.exists():
        from train import note
        note(file.parent, state='stopped')
    return dict(stopped=name)


# --- the server ----------------------------------------------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *_a):
        pass

    def _send(self, body: bytes, kind: str, code=200, keep=0, more=()):
        self.send_response(code)
        for k, v in (('Content-Type', kind), ('Content-Length', str(len(body))), ('Cache-Control', f'max-age={keep}' if keep else 'no-store'),
                     ('X-Content-Type-Options', 'nosniff'), ('Content-Security-Policy', "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'"),
                     *more):
            self.send_header(k, v)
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

    def _ours(self) -> bool:
        """The page of this server asks, and not another site through the same browser (its name may be made to point here)."""
        host = (self.headers.get('Host') or '').rsplit(':', 1)[0].strip('[]')
        return host in self.server.names

    def do_GET(self):               # noqa: N802
        url = urlsplit(self.path)
        path, q = unquote(url.path), parse_qs(url.query)
        try:
            if not self._ours():
                return self._json(dict(error='not this server\'s name'), 403)
            if path.startswith('/api/'):
                return self._json(get(path[5:], q))
            if path == '/pic':
                return self._picture(store.find(q['at'][0]), int(q.get('w', ['0'])[0]))
            if path.startswith('/view/'):
                return self._file(JOBS / pathlib.Path(path[6:]).name / 'view.mp4')
            if path.startswith('/theme/'):
                file = (THEME / path[7:]).resolve()
                fonts = store.GALENA.parent / 'docs/assets/fonts'
                if path.startswith('/theme/fonts/'):
                    file = (fonts / pathlib.Path(path).name).resolve()
                if file.is_file() and (file.is_relative_to(THEME.resolve()) or file.is_relative_to(fonts.resolve())):
                    return self._file(file)
                raise FileNotFoundError(path)
            file = WEB / (pathlib.PurePosixPath(path).name if '.' in path else 'index.html')
            if not file.is_file():
                raise FileNotFoundError(path)
            if file.name == 'index.html':
                return self._send(file.read_text().replace('{{KEY}}', KEY).encode(), 'text/html; charset=utf-8')
            return self._file(file, keep=0)
        except (PermissionError, KeyError, FileNotFoundError, ValueError) as exc:
            code = 403 if isinstance(exc, PermissionError) else 404 if isinstance(exc, (KeyError, FileNotFoundError)) else 400
            return self._json(dict(error=f'{exc}'), code)

    def _picture(self, file, width):
        if file.suffix.lower() not in store.IMG_EXT:
            raise PermissionError('not a picture')
        if not width:
            return self._file(file)
        import cv2
        im = cv2.imread(str(file))
        if im is None:
            raise FileNotFoundError(str(file))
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
    code, said = ask('/api/train', dict(recipe='rm -rf', pack='v1', name='x'), **{'X-Galena': KEY})
    assert code == 400 and b'no recipe' in said
    code, said = ask('/api/stop', dict(name='../../x'), **{'X-Galena': KEY})
    assert code == 400
    assert plain({'a': [float('nan'), 1.5, (float('inf'),)]}) == {'a': [None, 1.5, [None]]}
    # a training: seen at once, and really over when it was stopped
    (store.DATA / 'galena').mkdir(parents=True, exist_ok=True)
    pid = store.DATA / 'galena/train_self-test.pid'
    fake = subprocess.Popen([sys.executable, '-c', 'import signal, time; signal.signal(signal.SIGINT, signal.SIG_IGN); time.sleep(60)', '--name', 'self-test'],
                            start_new_session=True)
    try:
        pid.write_text(str(fake.pid))
        for _ in range(50):
            if at_work():
                break
            time.sleep(.05)
        assert at_work().get('self-test') == fake.pid
        threading.Thread(target=fake.wait, daemon=True).start()             # or its name stays when it is gone
        assert stop('self-test') == {'stopped': 'self-test'} and not at_work('self-test')
        assert stop('self-test')['was'] == 'over already'
    finally:
        pid.unlink()
        fake.kill()
    code, chip = ask('/api/chip')
    assert code == 200 and json.loads(chip)['chain'], 'the measured numbers are read'
    s.shutdown()
    print('galena app: self-test ok')
    return 0


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--port', type=int, default=8792)
    a.add_argument('--tailnet', action='store_true', help='also on this machine\'s Tailscale address: your own devices, and nobody else')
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
    if o.also:
        host = o.also.partition(':')[0].rpartition('@')[2]
        there = store.RUNS / 'elsewhere' / host
        there.mkdir(parents=True, exist_ok=True)
        threading.Thread(target=follow, args=(o.also, there), daemon=True).start()
    for one in at[1:]:
        threading.Thread(target=serve(one, o.port).serve_forever, daemon=True).start()
    for one in at:
        print(f'galena: http://{one}:{o.port}', flush=True)
    with contextlib.suppress(KeyboardInterrupt):
        serve(at[0], o.port).serve_forever()
    return 0


if __name__ == '__main__':
    sys.exit(main())
