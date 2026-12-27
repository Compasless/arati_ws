"""Click once a scene, in the app: a film cut into scenes, one picture to click per scene, SAM 2.1 carrying the clicks through the film
as a job, and the result made into a set that goes to the same checks as any other set.

The work of each film is one folder under $ARATI_DATA/galena/scenes/<id>: film.mp4, scenes.json, clicks.json, tracks.json, the pictures,
and state.json (what the follow job is doing). The stages are galena/click_once.py, which runs them; nothing here is a second method.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import secrets
import shutil
import signal
import subprocess
import sys
import time

import store
from bench import child

GALENA = pathlib.Path(__file__).resolve().parents[1]
ROOT = store.DATA / 'galena/scenes'
SAM = store.DATA / 'training/sam2.1_s.pt'
ID = re.compile(r'[0-9a-f]{12}')
CLASSES = ('gate', 'flare', 'drum', 'ball', 'square')          # the props one click a scene is measured on (ledger 215 to 217)
NOTE = ('Flares are not proposed: draw them by hand. One click a scene found 1 of 8 thin yellow flares on a real clip (ledger 216), '
        'so a flare box here is a person\'s, and the checks look at every picture with one.')


def python() -> str:
    """The Python with the model libraries: the training environment, else this one."""
    for p in (os.environ.get('GALENA_PYTHON'), store.DATA / 'venv-train/bin/python'):
        if p and pathlib.Path(p).exists():
            return p
    return sys.executable


def folder(job_id: str) -> pathlib.Path:
    if not isinstance(job_id, str) or not ID.fullmatch(job_id):
        raise ValueError('not a scene job')
    return child(ROOT, job_id)


def _read(path: pathlib.Path, default):
    return json.loads(path.read_text()) if path.exists() else default


def start(film_address: str) -> dict:
    """Cut the film into scenes. A minute of film takes seconds; the sheet and the pictures are written here."""
    film = store.find(film_address)
    if film.suffix not in store.FILM_EXT:
        raise PermissionError('not a film')
    job = folder(secrets.token_hex(6))
    job.mkdir(parents=True)
    (job / 'film.name').write_text(film.name)
    shutil.copy2(film, job / 'film.mp4')
    done = subprocess.run([python(), str(GALENA / 'click_once.py'), 'scenes', str(job / 'film.mp4'), str(job)], capture_output=True, text=True, timeout=900)
    if done.returncode:
        raise ValueError((done.stderr or done.stdout).strip().splitlines()[-1][:300])
    return state(job.name)


def state(job_id: str) -> dict:
    job = folder(job_id)
    sc = _read(job / 'scenes.json', {})
    clicks = _read(job / 'clicks.json', {'clicks': []})['clicks']
    st = _read(job / 'state.json', {'state': 'cut' if sc else 'empty'})
    pics = sorted((job / 'pictures').glob('*.jpg')) if (job / 'pictures').is_dir() else []
    scenes = []
    for i, s in enumerate(sc.get('scenes', [])):
        mine = [c for c in clicks if c['scene'] == i]
        scenes.append(dict(start=s['start'], end=s['end'], look=s['look'], at=store.address(pics[s['look']]) if pics else None,
                           boxes=mine[0]['boxes'] if mine else None, picture=mine[0]['picture'] if mine else s['look']))
    return dict(id=job.name, film=(job / 'film.name').read_text() if (job / 'film.name').exists() else '', pictures=len(pics),
                state=st.get('state', 'cut'), scenes=scenes, follow=st, boxes_found=st.get('boxes', 0), classes=list(CLASSES), note=NOTE)


def click(job_id: str, scene: int, picture: int, boxes: list) -> dict:
    """One scene's clicks: a list of boxes [x0, y0, x1, y1, class] in the picture's own pixels. An empty list is 'no prop here'."""
    job = folder(job_id)
    sc = _read(job / 'scenes.json', {}).get('scenes', [])
    if not 0 <= int(scene) < len(sc):
        raise ValueError('no such scene')
    s = sc[int(scene)]
    if not s['start'] <= int(picture) < s['end']:
        raise ValueError('the picture is not in that scene')
    rows = []
    for b in boxes:
        x0, y0, x1, y1 = (float(v) for v in b[:4])
        cls = str(b[4])
        if cls not in CLASSES or x1 - x0 < 4 or y1 - y0 < 4:
            raise ValueError('a box of a known class and some size')
        rows.append([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), cls])
    data = _read(job / 'clicks.json', {'clicks': []})
    data['clicks'] = [c for c in data['clicks'] if c['scene'] != int(scene)]
    if rows:
        data['clicks'].append(dict(scene=int(scene), picture=int(picture), boxes=rows))
    (job / 'clicks.json').write_text(json.dumps(data, indent=1))
    return dict(scene=int(scene), boxes=len(rows))


def follow(job_id: str) -> dict:
    """SAM 2.1 carries the clicks through their scenes, as a job. On the processor when the card is training; the page is told which."""
    job = folder(job_id)
    cur = _read(job / 'state.json', {})
    if cur.get('state') == 'running' and _alive(cur.get('pid')):
        return state(job.name)
    if not _read(job / 'clicks.json', {'clicks': []})['clicks']:
        raise ValueError('click at least one scene first')
    on_card = may_use_card() and not card_busy()      # the app may use the card (not hidden) and it is free; else the processor
    env = dict(os.environ) if on_card else dict(os.environ, CUDA_VISIBLE_DEVICES='')
    log = open(job / 'follow.log', 'ab')       # noqa: SIM115 -- the process owns it
    proc = subprocess.Popen([python(), str(GALENA / 'click_once.py'), 'follow', str(job), '--weights', str(SAM)], stdout=log, stderr=log,
                            env=env, start_new_session=True, cwd=str(GALENA))
    (job / 'state.json').write_text(json.dumps(dict(state='running', pid=proc.pid, started=time.time(), where='the card' if on_card else 'the processor')))
    return state(job.name)


def stop(job_id: str) -> dict:
    job = folder(job_id)
    cur = _read(job / 'state.json', {})
    if cur.get('state') == 'running' and _alive(cur.get('pid')):
        os.killpg(cur['pid'], signal.SIGTERM)
    (job / 'state.json').write_text(json.dumps(dict(cur, state='stopped')))
    return state(job.name)


def may_use_card() -> bool:
    """False when this app was started with the card hidden (CUDA_VISIBLE_DEVICES empty), as on the laptop while its card trains."""
    return os.environ.get('CUDA_VISIBLE_DEVICES', None) != ''


def card_busy() -> bool:
    """True when this machine's card is in use by something else, say a training: then the follow runs on the processor."""
    return any((m.get('busy') or 0) > 20 for m in store.machines() if m.get('card'))


def _alive(pid) -> bool:
    """A process that has ended but not been reaped is a zombie: it still answers signal 0, so it is not alive."""
    try:
        os.kill(int(pid), 0)
    except (OSError, TypeError, ValueError):
        return False
    try:
        return pathlib.Path(f'/proc/{int(pid)}/stat').read_text().split(')')[-1].split()[0] != 'Z'
    except (OSError, ValueError, IndexError):
        return True


def settle(job_id: str) -> dict:
    """Called by the page while it waits: a finished follow is written down as done, with its box count."""
    job = folder(job_id)
    cur = _read(job / 'state.json', {})
    if cur.get('state') == 'running' and not _alive(cur.get('pid')):
        tracks = _read(job / 'tracks.json', None)
        cur = dict(cur, state='done' if tracks is not None else 'failed', boxes=len(tracks or []),
                   took_s=round(time.time() - cur.get('started', time.time()), 1))
        (job / 'state.json').write_text(json.dumps(cur))
    return state(job.name)


def make(job_id: str, name: str, who: str) -> dict:
    """The followed clicks as a set, like 'Make pictures of it': proposals for gates, drums, balls and squares; flares left to a person."""
    import re as _re
    if not _re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,59}', name or ''):
        raise ValueError('a name of letters, digits, _ and -')
    job = folder(job_id)
    if _read(job / 'state.json', {}).get('state') != 'done':
        raise ValueError('the follow has not finished')
    dest = child(store.DATA / 'datasets/labelled', name)
    if dest.exists():
        raise ValueError(f'{name} is there already')
    tmp = job / 'export'
    done = subprocess.run([python(), '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import click_once as c, pathlib; '
                           'c.export(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))', str(GALENA), str(job), str(tmp)],
                          capture_output=True, text=True, timeout=900, cwd=str(GALENA))
    if done.returncode:
        raise ValueError((done.stderr or done.stdout).strip().splitlines()[-1][:300])
    (dest / 'images').mkdir(parents=True)
    (dest / 'labels').mkdir()
    flares = 0
    for jpg in tmp.glob('*.jpg'):
        shutil.move(str(jpg), dest / 'images' / jpg.name)
    for txt in tmp.glob('*.txt'):
        lines = [ln for ln in txt.read_text().splitlines() if ln.strip()]
        keep = [ln for ln in lines if ln.split()[0] != str(_flare_index(tmp))]
        flares += len(lines) - len(keep)
        (dest / 'labels' / txt.name).write_text(''.join(ln + '\n' for ln in keep))
    if (tmp / 'data.yaml').exists():
        shutil.move(str(tmp / 'data.yaml'), dest / 'data.yaml')
    shutil.copy2(tmp / 'review.json', dest / 'review.json')
    shutil.rmtree(tmp, ignore_errors=True)
    proposed = sorted(p.name for p in (dest / 'labels').glob('*.txt') if p.read_text().strip())
    (dest / 'proposed.txt').write_text(''.join(n.replace('.txt', '.jpg') + '\n' for n in proposed))
    (dest / 'NOTE.txt').write_text(NOTE + '\n')
    store.who_did(store.person(who), f'made {name} from a followed scene job: {len(proposed)} pictures with proposals, flares left by hand', store.address(dest))
    return dict(name=name, at=store.address(dest), pictures=len(list((dest / 'images').glob('*.jpg'))), with_proposals=len(proposed), flares_left_out=flares)


def _flare_index(tmp: pathlib.Path) -> int:
    """The class number of the flare in this export's names table (data.yaml)."""
    names = (tmp / 'data.yaml').read_text().split('names:')[1].split('\n') if (tmp / 'data.yaml').exists() else []
    for ln in names:
        if ln.strip().endswith(': flare'):
            return int(ln.strip().split(':')[0])
    return -1
