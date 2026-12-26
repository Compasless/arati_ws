"""What Galena knows, read from the files its tools leave: runs, scores, exams, packs, films. Nothing is kept anywhere else.

Every picture has an address, `root/path under it`, so that a browser can ask for one and for nothing outside the roots.
"""
from __future__ import annotations

import csv
import functools
import hashlib
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

import yaml

GALENA = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GALENA))

from common import DATA, IMG_EXT, KINDS, RUNS, boxes, label_of  # noqa: E402

FILM_EXT = {'.mp4', '.mkv', '.avi', '.mov', '.webm', '.MP4', '.MOV'}
STALE_S = 180.0             # a run that said nothing for so long has no process any more
FAR, NEAR = 0.15, 0.35      # of the picture's height: judge.py's far, middle and near


def number(v):
    """For JSON: a NaN is nothing."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


# --- roots ------------------------------------------------------------------------------------------------------------------
@functools.lru_cache
def library() -> pathlib.Path | None:
    try:
        from library_root import library as at
        root = pathlib.Path(at())
        return root if root.is_dir() else None
    except (Exception, SystemExit):         # noqa: BLE001 -- no library on this machine is a state, not a fault
        return None


def roots() -> dict:
    out = {'data': DATA}
    if library():
        out['library'] = library()
    return out


def find(address: str) -> pathlib.Path:
    """The file an address means. PermissionError for anything that is not under a root."""
    name, _, rest = str(address).partition('/')
    root = roots().get(name)
    if root is None or not rest:
        raise PermissionError(address)
    if '..' in pathlib.PurePosixPath(rest).parts:
        raise PermissionError(address)
    real = os.path.realpath(os.path.join(root, rest))
    for r in roots().values():
        if real.startswith(os.path.realpath(r) + os.sep):
            return pathlib.Path(real)
    raise PermissionError(address)


def one_of(folder, name: str) -> pathlib.Path:
    """The entry of a folder that has this name. A request picks from what is there: it never writes a path."""
    for p in sorted(pathlib.Path(folder).iterdir()) if pathlib.Path(folder).is_dir() else []:
        if p.name == name:
            return p
    raise KeyError(name)


def address(path) -> str:
    path = pathlib.Path(path)
    for name, root in roots().items():
        if path.is_relative_to(root):
            return f'{name}/{path.relative_to(root)}'
    raise PermissionError(str(path))


# --- training ---------------------------------------------------------------------------------------------------------------
def run_folders() -> list:
    """Every run of this machine and of those that are followed (`elsewhere/`)."""
    out = [(None, f.parent) for f in (RUNS / 'runs').glob('*/run.json')]
    for there in sorted((RUNS / 'elsewhere').glob('*/')):
        out += [(there.name, f.parent) for f in (there / 'runs').glob('*/run.json')]
    return out


def table(folder) -> dict:
    """results.csv as {column: [numbers]}, names shortened."""
    file = folder / 'results.csv'
    if not file.exists():
        return {}
    with open(file, newline='') as f:
        rows = [{k.strip(): v for k, v in r.items() if k} for r in csv.DictReader(f)]
    short = {'metrics/mAP50(B)': 'mAP50', 'metrics/mAP50-95(B)': 'mAP50-95', 'metrics/precision(B)': 'precision', 'metrics/recall(B)': 'recall'}
    return {short.get(k, k): [number(r.get(k)) for r in rows] for k in (rows[0] if rows else {})}


def run(folder, elsewhere=None, whole=False) -> dict:
    r = json.loads((folder / 'run.json').read_text())
    is_, at = r.get('state', '?'), r.get('at') or 0
    if is_ in ('training', 'starting') and time.time() - at > STALE_S:
        is_ = 'stopped'
    done, spent = float(r.get('done') or 0), float(r.get('spent_s') or 0)
    t = table(folder)
    out = dict(id=f'{elsewhere or "here"}/{folder.name}', name=folder.name, where=elsewhere or r.get('host') or 'here', why=r.get('why', ''), state=is_, at=at,
               why_failed=r.get('why_failed', ''), done=done, epoch=r.get('epoch'), epochs=r.get('epochs'), spent_s=spent,
               left_s=spent * (1 - done) / done if is_ == 'training' and done > .02 else None,
               pack=pathlib.Path(r.get('pack') or '').name, weights=_named(r.get('weights')), curve=t.get('mAP50', []),
               settings=r.get('settings') or {}, score=score_of(folder.name))
    if whole:
        out['table'] = t
        out['sheets'] = [address(p) for p in sorted(folder.glob('*.jpg')) + sorted(folder.glob('*.png'))] if not elsewhere else []
        weights = folder / 'weights/best.pt'
        out['size_mb'] = round(weights.stat().st_size / 1e6, 1) if weights.exists() else None
        args = folder / 'args.yaml'
        out['args'] = yaml.safe_load(args.read_text()) if args.exists() else {}
    return out


def _named(weights) -> str:
    p = pathlib.Path(str(weights or ''))
    return p.parents[1].name if p.name in ('best.pt', 'last.pt') and len(p.parts) > 2 else p.stem


def training() -> dict:
    runs = []
    for there, folder in run_folders():
        try:
            runs.append(run(folder, there))
        except (OSError, ValueError):           # being written this moment
            continue
    runs.sort(key=lambda r: (r['state'] not in ('training', 'starting'), -r['at']))
    book = yaml.safe_load((GALENA / 'recipes.yaml').read_text())
    packs = [dict(name=p.name, at=str(p), pictures=_count(p), kind=kind) for kind, root in (('pack', RUNS / 'packs'), ('labelled here', DATA / 'datasets/labelled')) for p in sorted(root.glob('*/'))
             if (p / 'data.yaml').exists() and 'train' in (yaml.safe_load((p / 'data.yaml').read_text()) or {})]
    return dict(runs=runs, base=book.pop('base'), recipes=book, packs=packs, beginnings=list(beginnings()), machines=machines(), trials=trials())


@functools.lru_cache(maxsize=256)
def _count(folder) -> int:
    return sum(1 for d, _, files in os.walk(folder / 'images') for f in files if pathlib.Path(f).suffix.lower() in IMG_EXT)


def machines() -> list:
    """This one's graphics card now. Another one's is asked by the app's own Galena there."""
    out = []
    smi = shutil.which('nvidia-smi')
    if smi:
        got = subprocess.run([smi, '--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw', '--format=csv,noheader,nounits'],
                             capture_output=True, text=True, timeout=5)
        for line in got.stdout.splitlines():
            name, busy, used, whole, hot, watts = (x.strip() for x in line.split(','))
            out.append(dict(host=os.uname().nodename, card=name, busy=number(busy), used_mb=number(used), whole_mb=number(whole), hot=number(hot), watts=number(watts)))
    free = shutil.disk_usage(next(p for p in (DATA, *DATA.parents) if p.exists()))         # a new machine has no data yet
    out.append(dict(host=os.uname().nodename, disk_free_gb=round(free.free / 1e9), load=os.getloadavg()[0], cores=os.cpu_count()))
    return out


def trials() -> list:
    out = []
    for f in sorted((GALENA / 'trials').glob('*.yaml')):
        d = yaml.safe_load(f.read_text()) or {}
        out.append(dict(name=f.stem, question=d.get('question') or d.get('why', ''), arms=list(d.get('arms') or {}), answer=d.get('answer', ''), differs=d.get('differs', '')))
    return out


# --- models and the exam ------------------------------------------------------------------------------------------------------
def scores() -> list:
    """The newest score of each model at each size on each exam, best first."""
    last = {}
    files = [RUNS / 'scores.jsonl', *(RUNS / 'elsewhere').glob('*/scores.jsonl')]
    for file in files:
        if file.exists():
            for line in file.read_text().splitlines():
                if line.strip():
                    s = json.loads(line)
                    last[(s['model'], s.get('size'), s.get('exam'))] = s
    return sorted(last.values(), key=lambda s: -(s.get('ap') or 0))


def model_name(path: str) -> str:
    path, _, bits = str(path).partition('#')
    return _named(path) + (f' ({bits})' if bits else '')


def score_of(run_name: str):
    got = [s for s in scores() if _named(s['model'].partition('#')[0]) == run_name and s.get('exam') == newest_exam()]
    return dict(ap=got[0]['ap'], range=got[0].get('ap_95')) if got else None


def newest_exam() -> str:
    """The exam that counts now: the one the lock names."""
    lock = GALENA / 'exam.lock'
    words = lock.read_text().split() if lock.exists() else []
    known = [w.strip('",:') for w in words]
    for w in known:
        if (RUNS / 'exams' / f'{w}.json').exists():
            return w
    return max((s.get('exam') or '' for s in scores()), key=lambda e: sum(s.get('exam') == e for s in scores()), default='')


def models() -> dict:
    exam, rows = newest_exam(), []
    for s in scores():
        path = s['model'].partition('#')[0]
        rows.append(dict(name=model_name(s['model']), path=s['model'], exam=s.get('exam'), now=s.get('exam') == exam, size=s.get('size'), at=s.get('at'),
                         ap=number(s.get('ap')), range=s.get('ap_95'), bar=number(s.get('bar')), found=s.get('found') or {}, by_size=s.get('by_size') or {},
                         quiet=number(s.get('quiet')), orange_told=number(s.get('orange_told')), colour=number(s.get('colour')), sure=s.get('sure') or [],
                         answers=_answers_name(s), runs_here=pathlib.Path(path).exists() and path.endswith(('.pt', '.onnx')),
                         sets={k: dict(pictures=v.get('pictures'), kinds=v.get('kinds')) for k, v in (s.get('sets') or {}).items()}))
    exams = [dict(id=f.stem, pictures=sum(len(v['rows']) for v in json.loads(f.read_text()).values() if isinstance(v, dict) and 'rows' in v))
             for f in sorted((RUNS / 'exams').glob('*.json')) if len(f.stem) == 10]
    return dict(exam=exam, exams=exams, models=rows, vehicle=on_the_vehicle(), trials=trials(), kinds=KINDS)


def cards(id_=None):
    """Every model with what it learnt from, as card.py counted it; or one, whole."""
    file = DATA / 'galena/cards.json'
    if not file.exists():
        return dict(cards=[])
    known, asked, sat = json.loads(file.read_text()), mission_model(), {}
    for s in scores():
        if s.get('exam') == newest_exam() and '#' not in s['model'] and s.get('size') == 640:
            mark = (_answers_name(s) or '').partition('_')[0]                    # the file's own fingerprint: a name can stand for other weights by now
            sat.setdefault(mark, s)
            sat.setdefault(s['model'].replace('/last.pt', '/best.pt'), s)       # a trial is judged by its last pass; its card is the run's
    out = []
    for c in known['cards']:
        places = [c['path'], *c.get('also', [])]
        mine, learnt = hashlib.sha1(c['path'].encode()).hexdigest()[:10], c['learnt'] or {}
        s = sat.get(c.get('mark')) or next((sat[p] for p in places if p in sat and c['whose'] != 'on the vehicle'), None)
        score = dict(ap=number(s.get('ap')), range=s.get('ap_95'), bar=number(s.get('bar')), answers=_answers_name(s), sure=s.get('sure') or []) if s else None
        if id_ == mine:
            return dict({k: v for k, v in c.items() if k != 'path'}, id=mine, score=score, at=_try(c['path']) or pathlib.Path(c['path']).name)
        if id_ is None:
            out.append(dict(id=mine, slug=c['slug'], words=c['words'], run=c['run'], whose=c['whose'], net=c['net'], date=c['date'], props=c['props'], passes=c['passes'], score=score, saw=learnt.get('saw') or 0,
                            pictures=learnt.get('pictures'), asked=c['whose'] == 'on the vehicle' and c['run'] == asked, also=len(c.get('also', [])),
                            waters=[dict(name=x['name'], n=x['pictures'], **x['water']) for x in learnt.get('sources', []) if x.get('water')],
                            **{'from': ', '.join(filter(None, [learnt.get('name'), learnt.get('year')]))}))
    if id_ is not None:
        raise KeyError(id_)
    out.sort(key=lambda c: c['date'] or '', reverse=True)
    out.sort(key=lambda c: not c['asked'])
    return dict(at=known['at'], cards=out)


def _answers_name(s):
    for f in (RUNS / 'answers' / str(s.get('exam'))).glob('*.json'):
        head = _head(f)
        if head.get('model') == s['model'] and head.get('size') == s.get('size'):
            return f.name
    return None


@functools.lru_cache(maxsize=512)
def _head(file) -> dict:
    d = json.loads(file.read_text())
    return {k: d.get(k) for k in ('model', 'exam', 'size', 'sealed')}


@functools.lru_cache(maxsize=8)
def _answers(file) -> dict:
    return json.loads(file.read_text())['sets']


@functools.lru_cache(maxsize=4)
def _exam(name) -> dict:
    return json.loads((RUNS / 'exams' / f'{name}.json').read_text())


def set_root(name):
    s = yaml.safe_load((GALENA / 'sets.yaml').read_text())['judged'][name]
    if 'at' in s:
        return DATA / s['at']
    return library() / s['library'] if library() else None


def exam_pictures(exam: str, answers: str, bar: float, kind='', what='missed', where='', far='', offset=0, limit=48) -> dict:
    """The exam's pictures with what one model said of each: `what` is missed, false, found or all."""
    asked = one_of(RUNS / 'answers', exam)
    file, exam = one_of(asked, answers), asked.name
    out, total, counts = [], 0, dict(missed=0, false=0, found=0, pictures=0)
    for name, said in _answers(file).items():
        if where and name != where:
            continue
        root, rows = set_root(name), _exam(exam)[name]['rows']
        for (scene, r), row in zip(said, rows):
            missed, false, found = [], [], []
            for k in ([kind] if kind else KINDS):
                marks = [m for m in r['kinds'][k]['marks'] if m[0] >= bar]
                hit = sorted(m[2] for m in marks if m[1])
                left = sorted(r['kinds'][k]['props'])
                for h in hit:
                    near = min(left, key=lambda p: abs(p - h), default=None)
                    if near is not None:
                        left.remove(near)
                missed += [(k, t) for t in left if _in(t, far)]
                found += [(k, t) for t in hit if _in(t, far)]
                false += [(k, m[2], m[0]) for m in marks if not m[1] and _in(m[2], far)]
            counts['missed'] += len(missed)
            counts['false'] += len(false)
            counts['found'] += len(found)
            counts['pictures'] += 1
            if what != 'all' and not dict(missed=missed, false=false, found=found)[what]:
                continue
            total += 1
            if offset < total <= offset + limit and root is not None:
                out.append(dict(at=_try(root / row['at']), set=name, scene=scene, truth=_with_fate(row['truth'], missed), missed=missed, false=false, found=found))
    return dict(total=total, counts=counts, pictures=out)


def sight(answers: str) -> dict:
    """What one model said of every prop of the exam: [its height as a share of the picture, the best score that found it, the set], and every box it made up."""
    file = one_of(RUNS / 'answers' / newest_exam(), answers)
    kinds, sets, pictures = {k: dict(props=[], made=[]) for k in KINDS}, [], 0
    for i, (name, said) in enumerate(_answers(file).items()):
        rows, root = _exam(newest_exam())[name]['rows'], set_root(name)
        show = next((r['at'] for (_, a), r in zip(said, rows) if sum(len(k['props']) for k in a['kinds'].values()) > 1), rows[0]['at'])
        sets.append(dict(name=name, pictures=len(rows), at=_try(root / show) if root else None))
        for _, r in said:
            pictures += 1
            for k in KINDS:
                left = [[t, 0.0, i] for t in r['kinds'][k]['props']]
                out = kinds[k]
                out['props'] += left
                for score, ok, tall in r['kinds'][k]['marks']:
                    if not ok:
                        out['made'].append([round(score, 3), round(tall, 4), i])
                        continue
                    near = min((p for p in left if not p[1]), key=lambda p: abs(p[0] - tall), default=None)
                    if near:
                        near[1] = round(score, 3)
    return dict(pictures=pictures, kinds=kinds, sets=sets)


def worst(answers: str, bar: float, most=12) -> list:
    """The largest props it missed: what a person sees at once and the model does not. One a scene, so that they are different failures."""
    out, seen = [], set()
    got = exam_pictures(newest_exam(), answers, bar, what='missed', limit=5000)['pictures']
    lost = [(y1 - y0, p, [name, x0, y0, x1, y1]) for p in got for name, x0, y0, x1, y1, gone in p['truth'] if gone]
    for tall, p, box in sorted(lost, key=lambda t: -t[0]):
        if (p['set'], p['scene'], box[0]) not in seen and p['at']:
            seen.add((p['set'], p['scene'], box[0]))
            out.append(dict(at=p['at'], set=p['set'], box=box, tall=tall))
        if len(out) == most:
            break
    return out


def _with_fate(truth, missed) -> list:
    """Each prop of a picture with whether it was missed: told by its kind and its height, which is what an answer keeps."""
    left, out = list(missed), []
    for name, x0, y0, x1, y1 in truth:
        same = [m for m in left if m[0] in str(name) and abs(m[1] - (y1 - y0)) < .004]
        if same:
            left.remove(same[0])
        out.append([name, x0, y0, x1, y1, bool(same)])
    return out


def _in(tall, far) -> bool:
    return not far or dict(far=tall < FAR, middle=FAR <= tall < NEAR, near=tall >= NEAR)[far]


def _try(path):
    try:
        return address(path)
    except PermissionError:
        return None


def on_the_vehicle() -> list:
    """The models that ship: what is in the package, and what its sidecar says."""
    out = []
    for f in sorted((GALENA.parent / 'src/arati_vision/models').glob('*.yaml')):
        d = yaml.safe_load(f.read_text()) or {}
        top = f.read_text().splitlines()[0]
        first = top.lstrip('# ') if top.startswith('#') else ''
        out.append(dict(name=f.stem, says=first, names=d.get('names'), conf=d.get('recommended_conf'),
                        files=[p.suffix[1:] for p in sorted(f.parent.glob(f.stem + '.*')) if p.suffix != '.yaml']))
    return out


# --- pictures and labels ------------------------------------------------------------------------------------------------------
def credits() -> dict:
    """galena/credits.yaml (written by credit.py from each set's own files): team, link, licence, date, by source."""
    file = GALENA / 'credits.yaml'
    return yaml.safe_load(file.read_text()) if file.exists() else {}


def collections() -> list:
    """Every folder of pictures that has labels, or could: packs, labelled films, public sets, exam sets."""
    out = []
    for group, root in (('packs', RUNS / 'packs'), ('films labelled', DATA / 'datasets/labelled'), ('runs', DATA / 'datasets/runs'),
                        ('public sets', DATA / 'datasets/universe'), ('drawn', DATA / 'datasets/drawn')):
        for p in sorted(root.glob('*/')) if root.is_dir() else []:
            n = _pictures_in(p)
            if n:
                out.append(dict(group=group, name=p.name, at=address(p), pictures=n))
    for name in yaml.safe_load((GALENA / 'sets.yaml').read_text())['judged']:
        root = set_root(name)
        if root and root.is_dir():
            out.append(dict(group='the exam', name=name, at=_try(root), pictures=_pictures_in(root), locked=True))
    return [c for c in out if c['at']]


@functools.lru_cache(maxsize=512)
def _listing(folder: str, stamp) -> tuple:
    return tuple(sorted(os.path.join(d, f) for d, _, files in os.walk(folder, followlinks=True) for f in files if os.path.splitext(f)[1].lower() in IMG_EXT))


def listing(folder) -> tuple:
    return _listing(str(folder), int(time.time() // 600))


def _pictures_in(folder) -> int:
    return len(listing(folder))


def names_of(folder) -> dict:
    """The class numbers of a set, from its data.yaml, wherever it lies above the pictures."""
    folder = pathlib.Path(folder)
    for up in (folder, *folder.parents[:4]):
        for f in (*up.glob('data.yaml'), *up.glob('*.yaml')):
            try:
                names = (yaml.safe_load(f.read_text()) or {}).get('names')
            except (yaml.YAMLError, AttributeError, UnicodeDecodeError):
                continue
            if names:
                return {int(k): str(v) for k, v in (names.items() if isinstance(names, dict) else enumerate(names))}
    return {}


def look(at: str, kind='', offset=0, limit=60, order='') -> dict:
    """A collection's pictures with their boxes. `kind`: a class number, 'empty' or 'unlabelled'."""
    folder = find(at)
    files, names, out, total = listing(folder), names_of(folder), [], 0
    waiting = set((folder / 'proposed.txt').read_text().split()) if (folder / 'proposed.txt').exists() else set()
    if kind == 'proposed':
        files, kind = [f for f in files if pathlib.Path(f).name in waiting], ''
    if order == 'mixed':                    # another corner of the set each time the page is opened, the same all along it
        files = sorted(files, key=lambda f: hash(f) % 1000003)
    if order == 'useful':                   # the work most worth doing first: no label yet, then a proposal no person has checked, then the rest
        files = sorted(files, key=lambda f: (label_of(f).exists(), pathlib.Path(f).name not in waiting, f))
    for f in files:
        if kind != '':
            label = label_of(f)
            if kind == 'unlabelled':
                if label.exists():
                    continue
            else:
                held = {b[0] for b in boxes(label)}
                if (kind == 'empty' and (held or not label.exists())) or (kind.isdigit() and int(kind) not in held):
                    continue
        total += 1
        if offset < total <= offset + limit:
            out.append(dict(at=address(f), boxes=boxes(label_of(f)), labelled=label_of(f).exists(), proposed=pathlib.Path(f).name in waiting))
        if total > offset + 20 * limit:     # enough to turn pages by; a whole pack is 70 000 files
            break
    return dict(names=names, total=total, more=total > offset + limit, pictures=out, waiting=len(waiting))


def save_labels(at: str, new: list) -> dict:
    """Boxes put right by hand. What was there is kept beside it, dated; an exam's labels are never touched from here."""
    picture = find(at)
    for name in yaml.safe_load((GALENA / 'sets.yaml').read_text())['judged']:
        root = set_root(name)
        if root and picture.is_relative_to(pathlib.Path(os.path.realpath(root))):
            raise PermissionError('an exam picture: its labels are locked (audit.py)')
    label, rows = label_of(picture), []
    for c, x0, y0, x1, y1 in new:
        x0, x1, y0, y1 = max(0., min(x0, x1)), min(1., max(x0, x1)), max(0., min(y0, y1)), min(1., max(y0, y1))
        if x1 - x0 < .002 or y1 - y0 < .002:
            raise ValueError('a box without a size')
        rows.append(f'{int(c)} {(x0 + x1) / 2:.6f} {(y0 + y1) / 2:.6f} {x1 - x0:.6f} {y1 - y0:.6f}')
    if label.exists():
        kept = DATA / 'labelling/before_galena' / time.strftime('%Y-%m-%d') / label.relative_to(label.anchor)
        if not kept.exists():
            kept.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(label, kept)
    label.parent.mkdir(parents=True, exist_ok=True)
    fresh = label.with_suffix('.new')
    fresh.write_text('\n'.join(rows) + ('\n' if rows else ''))
    os.replace(fresh, label)
    waiting = picture.parents[1] / 'proposed.txt'               # a person has looked at it now
    if waiting.exists():
        left = [n for n in waiting.read_text().split() if n != picture.name]
        waiting.write_text(''.join(f'{n}\n' for n in left))
    return dict(saved=len(rows))


# --- films and the chip --------------------------------------------------------------------------------------------------------
def films() -> list:
    out = []
    for root in (DATA / 'galena/films', DATA / 'finals-2026-12-26', library()):
        if root and root.is_dir():
            for d, _, files in os.walk(root, followlinks=True):
                out += [pathlib.Path(d) / f for f in files if pathlib.Path(f).suffix in FILM_EXT]
    seen = [dict(at=address(f), name=f.name, folder=str(f.parent.name), mb=round(f.stat().st_size / 1e6, 1)) for f in out if f.stat().st_size > 1e5]
    return sorted(seen, key=lambda f: (f['folder'], f['name']))[:2000]


def usable() -> list:
    """The models a picture or a film can be run through on this machine."""
    out = [dict(name=f.parents[1].name, path=str(f)) for f in sorted((RUNS / 'runs').glob('*/weights/best.pt'), key=lambda f: -f.stat().st_mtime)]
    ship = [dict(name=f'{f.stem}, on the vehicle', path=str(f)) for f in sorted((GALENA.parent / 'src/arati_vision/models').glob('*.pt'))]
    # The one the missions ask for first: it is what a film or a picture is shown to as a rule.
    ship.sort(key=lambda m: not m['name'].startswith(mission_model() + ','))
    return ship[:1] + out + ship[1:]


def beginnings() -> dict:
    """{name: file} of what a training may start from: the published networks that were fetched, and our own."""
    return {**{p.name: str(p) for p in sorted(RUNS.glob('*.pt'))}, **{m['name']: m['path'] for m in usable()}}


@functools.lru_cache
def mission_model() -> str:
    file = GALENA.parent / 'src/arati_planner/arati_planner/missions/competition_config.py'
    got = re.search(r"^SAUVC_MODEL\s*=\s*'([\w-]+)'", file.read_text(), re.M) if file.exists() else None
    return got[1] if got else ''


# --- the record ---------------------------------------------------------------------------------------------------------------
BOOK = GALENA.parent / '.claude/context'
ABOUT = [('the chip', r'hailo|int8|hef\b|nms|yolo|compile'), ('detector', r'detect|model|recall|train|exam|label|clahe|drum|gate|flare'), ('lock', r'lock|ladder|anchor|xfeat|track|follow|gap|rung|feature|match|re-?id'),
         ('own motion', r'flow|velocity|distance|localiz|ekf|heading|odom|place|loop|drift|line|leg|blind|camera'), ('control', r'depth|thrust|control|gain|yaw|hold|mixer|pid|esc|rpm|servo|tune|frame'),
         ('link and clock', r'link|clock|serial|latency|uplink|mavlink|board|firmware|kutum|kernel|jpeg|numpy'), ('water', r'water|pool|murk|turbid|underwater|colou?r')]


@functools.lru_cache(maxsize=2)
def _record(stamp) -> tuple:
    text = (BOOK / 'measured-bars.md').read_text()
    # The contents say of some that they were taken back, or measured and not adopted: that word is the record's own.
    said = {m[1].strip(): m[2] for m in re.finditer(r'^- \[(.+?)\]\(#.*?\) \u2014 \*(.+?)\*$', text, re.M)}
    out = []
    for part in re.split(r'^(?=## )', text, flags=re.M)[1:]:
        title, _, body = part[3:].partition('\n')
        title = title.strip()
        n = re.match(r'\u00a7?(\d+)\.\s*', title)
        day = re.search(r'20\d\d-\d\d-\d\d', title) or re.search(r'20\d\d-\d\d-\d\d', body[:900])
        low, state_ = title.lower(), said.get(title, '')
        if not state_:
            state_ = 'taken back' if 'retracted' in low else 'taken back in part' if re.search(r'\*\*retracted|^retracted', body, re.I | re.M) else ''
        out.append(dict(id=len(out), n=int(n[1]) if n else None, title=re.sub(r'\s*\(20\d\d-\d\d-\d\d[^)]*\)$', '', title[n.end():] if n else title), day=day[0] if day else None, state=state_,
                        about=next((name for name, words in ABOUT if re.search(words, low)), 'method'), simulated=bool(re.search(r'simulated|arati_sim', (title + body[:1500]).lower())), body=body.strip()))
    return tuple(out)


def record(find='', id_=None):
    """measured-bars.md: every number that ships, with what measured it. One entry whole, or all of them without their text."""
    all_ = _record(os.path.getmtime(BOOK / 'measured-bars.md'))
    if id_ is not None:
        return next(e for e in all_ if str(e['n'] if e['n'] is not None else f"x{e['id']}") == id_)
    words, out = find.lower().split(), []
    for e in all_:
        text = f"{e['title']} {e['body']}".lower()
        if all(w in text for w in words):
            at = text.find(words[0], len(e['title'])) if words else -1
            near = ' '.join(e['body'][max(0, at - len(e['title']) - 70):at - len(e['title']) + 130].split()) if at > 0 else ''
            out.append({**{k: v for k, v in e.items() if k != 'body'}, 'near': near})
    return dict(entries=out, all=len(all_))


def document(path: str) -> dict:
    """A page of the book, by its name in the list of those that are there."""
    for f in BOOK.rglob('*.md'):
        if str(f.relative_to(BOOK)) == path:
            return dict(path=path, text=f.read_text())
    raise KeyError(path)


def hailo() -> dict:
    return yaml.safe_load((GALENA / 'app/hailo.yaml').read_text())


def chip() -> dict:
    """What was measured of the chip and of the live chain, with where each number is written down (chip.yaml)."""
    return yaml.safe_load((GALENA / 'app/measured.yaml').read_text())
