#!/usr/bin/env python3
"""A card for every model we have: what it finds, under a name that says so, and what it learnt that from.

    galena/card.py                      # all of them, into $ARATI_DATA/galena/cards.json
    galena/card.py some/best.pt         # one, to read
    galena/card.py --about STEM         # its card, short, into STEM.yaml beside the model that ships: what a person asks of a file
    galena/card.py --self-test

A weights file is a program: nothing in it is run here. Its own record (date, classes, data, passes) is read with every object in it replaced by an
empty one. The rest is counted: pictures and boxes from the pack's labels, or from the library's index; the water's colour and contrast from the pictures.
What is not known stays null.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import io
import json
import os
import pathlib
import pickle
import re
import statistics
import sys
import time
import zipfile

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from common import DATA, HERE, IMG_EXT, RUNS, label_of  # noqa: E402

OUT = DATA / 'galena'
SHIP = HERE.parent / 'src/arati_vision/models'
# What a class is called here, in the order a name is made of them. The first word that fits counts.
PROPS = [('qual_gate', r'qual'), ('gate', r'gate'), ('orange_flare', r'(orange|o)[ _-]?flare|flare[ _-]orange|^flag$|suar'), ('flare', r'flare|^pole$'), ('drum_set', r'drum_set|tubs'),
         ('drum', r'drum|bucket|tub|pail|ember'), ('ball', r'ball|golf|bola')]
COLOURS = re.compile(r'red|blue|yellow|merah|biru|kuning', re.I)


# --- what the file says ----------------------------------------------------------------------------------------------------
class _Nothing:
    """Stands for any object of a checkpoint. It keeps what it was given and does nothing."""

    def __init__(self, *_a, **_k):
        pass

    def __setstate__(self, state):
        self.held = state if isinstance(state, dict) else {}

    def __call__(self, *_a, **_k):
        return _Nothing()

    def __setitem__(self, _k, _v):
        pass

    append = extend = update = add = __call__


class _Reader(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ('collections', 'OrderedDict'):
            return collections.OrderedDict
        if (module, name) in (('builtins', 'set'), ('__builtin__', 'set')):
            return set
        return type(name, (_Nothing,), {})

    def persistent_load(self, _pid):
        return _Nothing()


def record(path) -> dict:
    """What a .pt says of itself: {} for one that is no Ultralytics checkpoint."""
    try:
        with zipfile.ZipFile(path) as z:
            inside = next(n for n in z.namelist() if n.endswith('/data.pkl'))
            if z.getinfo(inside).file_size > 60e6:
                return {}
            d = _Reader(io.BytesIO(z.read(inside))).load()
    except Exception:           # noqa: BLE001 -- another program's file, or a torn one: it has no record
        return {}
    if not isinstance(d, dict):
        return {}
    args = d.get('train_args') if isinstance(d.get('train_args'), dict) else {}
    held = getattr(d.get('model') if d.get('model') is not None else d.get('ema'), 'held', {})
    names = held.get('names') or {}
    net = held.get('yaml') if isinstance(held.get('yaml'), dict) else {}
    return dict(names={int(k): str(v) for k, v in (names.items() if isinstance(names, dict) else enumerate(names))}, date=str(d.get('date') or '')[:10] or None,
                data=args.get('data'), began=args.get('model'), epochs=args.get('epochs'), size=args.get('imgsz'), run=args.get('name'), task=args.get('task') or 'detect',
                library=d.get('version'), net=str(net.get('yaml_file') or ''), wide=net.get('width_multiple'))


def family(rec: dict, path='') -> str | None:
    """yolov8s, yolo11n ...: from the network's own file, else from what the run began with, back to the network it all came from."""
    seen = set()
    for word in (rec.get('net'), rec.get('began'), rec.get('run'), str(path)):
        while word and str(word) not in seen:
            seen.add(str(word))
            m = re.search(r'(yolo)(?:v)?(5|8|9|10|11|12|26)[_-]?([nsmlx])(?![a-z0-9])', pathlib.PurePosixPath(str(word).replace('\\', '/')).name.lower())
            if m:
                return f"yolo{'v' if m[2] in ('5', '8', '9', '10') else ''}{m[2]}{m[3]}"
            word = record(word).get('began') if str(word).endswith('.pt') and pathlib.Path(str(word)).exists() else None
    return None


# --- the name --------------------------------------------------------------------------------------------------------------
def prop(name: str) -> str:
    low = name.strip().lower()
    return next((p for p, words in PROPS if re.search(words, low)), re.sub(r'[^a-z0-9]+', '_', low).strip('_').replace('shaw_fish', 'sawfish'))


def props(names) -> list:
    found, order = {prop(n) for n in names}, [p for p, _ in PROPS]
    return [p for p in order if p in found] + sorted(found - set(order))


def told_by_colour(names) -> bool:
    n = collections.Counter(prop(x) for x in names if COLOURS.search(x))
    return any(v > 1 for v in n.values())


def named(names, net, date) -> tuple:
    """(the name of the file, the name for a person)."""
    ps, by = props(names), told_by_colour(names)
    words = ', '.join(p.replace('_', ' ') for p in ps) + (', by colour' if by else '')
    return '_'.join(filter(None, ['-'.join(ps) + ('-by_colour' if by else ''), net, date])), words


# --- what it learnt from ----------------------------------------------------------------------------------------------------
def boxes_of(label) -> list:
    with open(label) as f:
        return [int(float(line.split()[0])) for line in f if line.strip()]


def half(book: dict, base: pathlib.Path, key: str) -> list:
    """The pictures one half of a set names: folders, or files that list them, as the trainer reads it."""
    out, said = [], book.get(key) or []
    root = pathlib.Path(renamed(book.get('path') or base))
    root = root if root.is_dir() else base
    for s in said if isinstance(said, list) else [said]:
        at = pathlib.Path(renamed(s))
        at = at if at.is_absolute() else root / at
        if at.suffix == '.txt' and at.exists():
            out += [pathlib.Path(renamed(line.strip())) for line in at.read_text().splitlines() if line.strip()]
        elif at.is_dir():
            out += [pathlib.Path(d) / f for d, _, files in os.walk(at, followlinks=True) for f in files if pathlib.Path(f).suffix.lower() in IMG_EXT]
    return out


def renamed(path) -> str:
    """The data folder had the project's old name until December 2026, and the older sets still say so."""
    path = re.sub(r'^/home/\w+/arati/training/', str(RUNS) + '/', str(path))        # Homie's own place for the same packs
    return path.replace('/mongla_data/', '/arati_data/')


def shot(name: str) -> str:
    """The name a picture had before Roboflow gave each copy its own ending, and before a set's name was put in front of it."""
    return re.split(r'\.rf[._]', pathlib.PurePath(name).name.split('__')[-1])[0]


def exam_shots() -> tuple:
    """(the exam's id, the names of its pictures), long enough to mean something: `12_jpg` is in every set."""
    lock = re.findall(r'^exam: (\w+)', (HERE / 'exam.lock').read_text(), re.M)
    file = RUNS / 'exams' / f'{lock[0]}.json' if lock else None
    if not file or not file.exists():
        return '', set()
    return lock[0], {n for v in json.loads(file.read_text()).values() for r in v['rows'] for n in [shot(r['at'])] if len(n) > 9}


def pack(book: pathlib.Path) -> dict | None:
    """A set we still have, counted from its labels: per source and per prop. Kept in galena/counted until it changes."""
    book = book / 'data.yaml' if book.is_dir() else book
    if not book.exists():
        return None
    d = yaml.safe_load(book.read_text()) or {}
    names = d.get('names') or {}
    names = names if isinstance(names, dict) else dict(enumerate(names))
    kept, halves = OUT / 'counted' / (re.sub(r'[^A-Za-z0-9]+', '_', str(book.with_suffix('')).split('arati_data/')[-1]).strip('_') + '.json'), {}
    for key in ('train', 'val'):
        halves[key] = half(d, book.parent, key)
    if not halves['train']:
        return None
    exam, shots = exam_shots()
    stamp = [exam, len(halves['train']), len(halves['val']), max(os.path.getmtime(x) for x in {book, *(label_of(f).parent for f in halves['train'][:1] + halves['train'][-1:]) } if os.path.exists(x))]
    if kept.exists():
        old = json.loads(kept.read_text())
        if old.get('stamp') == stamp:
            return old
    per = collections.defaultdict(lambda: dict(pictures=0, sample=[], props=collections.defaultdict(lambda: [0, 0])))
    for f in halves['train'] + halves['val']:
        source = re.sub(r'_\d+$', '', f.stem) if '/packs/' in str(f) else book.parent.name
        s = per[source]
        s['pictures'] += 1
        if s['pictures'] % 97 == 1 and len(s['sample']) < 24:
            s['sample'].append(str(f))
        label = label_of(f)
        for c, n in collections.Counter(boxes_of(label) if label.exists() else []).items():
            p = s['props'][str(names.get(c, c))]
            p[0] += 1
            p[1] += n
    # A model that learnt from pictures of the exam has a score that says nothing. Our packs leave out by likeness what looks like the exam (pack.py), and
    # give every picture a name of their own; older sets kept the names.
    out = dict(stamp=stamp, saw=sum(shot(f.name) in shots for f in halves['train']), halves={k: len(v) for k, v in halves.items()}, sources={k: dict(v, props=dict(v['props'])) for k, v in per.items()})
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(json.dumps(out))
    return out


def looks(pictures, most=24) -> dict | None:
    """The water of some pictures: its colour, and how much contrast is left in it (the spread of brightness over its mean, in the picture's middle)."""
    import cv2
    colour, clear = [], []
    for f in pictures[::max(1, len(pictures) // most)][:most]:
        im = cv2.imread(str(f), cv2.IMREAD_REDUCED_COLOR_4)
        if im is None:
            continue
        h, w = im.shape[:2]
        mid = im[h // 4:3 * h // 4, w // 8:7 * w // 8].reshape(-1, 3)
        colour.append([float(v) for v in sorted(mid.tolist(), key=sum)[len(mid) // 2]])
        grey = mid.mean(1)
        clear.append(float(grey.std() / max(grey.mean(), 1.0)))
    if not colour:
        return None
    b, g, r = (round(statistics.median(c[i] for c in colour)) for i in range(3))
    return dict(rgb=[r, g, b], contrast=round(statistics.median(clear), 3), pictures=len(colour))


def water() -> dict:
    """{source: how its water looks}, each looked at once."""
    file = OUT / 'water.json'
    return json.loads(file.read_text()) if file.exists() else {}


def look_at_water(cards: list) -> None:
    """Each source's water, once: from the pictures that were kept aside while it was counted, or from the library's folder."""
    known = water()
    for c in cards:
        for x in (c['learnt'] or {}).get('sources', []):
            if x['name'] not in known and x.get('sample'):
                known[x['name']] = looks([pathlib.Path(f) for f in x['sample']])
            x['water'] = known.get(x['name'])
            x.pop('sample', None)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'water.json').write_text(json.dumps(known))


def learnt(rec: dict, path: pathlib.Path, index: list) -> dict | None:
    """What the pictures were: from our pack when it is one, else from the library's index."""
    data = renamed(str(rec.get('data') or '').replace('\\', '/'))
    run = path.parents[1] / 'run.json' if path.parent.name == 'weights' else None
    if run and run.exists():
        data = json.loads(run.read_text()).get('pack') or data
    if not data:
        return None
    got = pack(pathlib.Path(data)) if pathlib.Path(data).exists() else None
    if got:
        folder = pathlib.Path(data).parent if data.endswith('.yaml') else pathlib.Path(data)
        about = yaml.safe_load((HERE / 'sources.yaml').read_text())
        mix = yaml.safe_load((HERE / 'mix.yaml').read_text())['sources']
        filled = json.loads((folder / 'fill.json').read_text()) if (folder / 'fill.json').exists() else {}
        total, sources = collections.defaultdict(lambda: [0, 0]), []
        for name, s in sorted(got['sources'].items(), key=lambda kv: -kv[1]['pictures']):
            a, f = about.get(name, {}), filled.get(name, {})
            for p, (n, b) in s['props'].items():
                total[p][0] += n
                total[p][1] += b
            sources.append(dict(name=name, pictures=s['pictures'], props=s['props'], drawn=a.get('drawn', False), where=a.get('where'), labels=a.get('labels', 'its publisher' if name in mix else None),
                                from_=mix.get(name, {}).get('at'), by_model=sum(v for k, v in f.items() if k not in ('looked', 'filled', 'aside')), sample=s['sample']))
        whole = sum(s['pictures'] for s in sources)
        drawn = sum(s['pictures'] for s in sources if s['drawn'] in (True, 'mostly'))
        return dict(name=folder.name, kind='ours', saw=got.get('saw', 0), pictures=whole, halves=got['halves'], drawn=drawn, props={k: dict(pictures=n, boxes=b) for k, (n, b) in total.items()},
                    boxes=sum(b for _, b in total.values()), by_model=sum(s['by_model'] for s in sources), exact=sum(b for s in sources if s['labels'] == 'exact' for _, b in s['props'].values()),
                    sources=sources)
    tail = [p for p in pathlib.PurePosixPath(data).parts if p not in ('/', '..')][:-1]
    for n in range(min(len(tail), 6), 0, -1):                # the longest end of the old path that the library knows
        end = '/'.join(tail[-n:])
        hit = [r for r in index if r['kind'] == 'labelled' and (r['path'].endswith('/' + end) or r['path'] == end)]
        if len(hit) == 1 and (n > 1 or len(end) > 5):
            r = hit[0]
            return dict(name=r['path'].split('/')[-1], kind='library', pictures=r['images'], at='library/' + r['path'], year=r['year'], props={k: dict(pictures=None, boxes=v) for k, v in r['boxes'].items()},
                        boxes=sum(r['boxes'].values()), labels='autolabel' if 'autolabel' in data else None, sources=[])
    return dict(name=pathlib.PurePosixPath(data).parent.name or data, kind='gone', pictures=None, said=data, labels='autolabel' if 'autolabel' in data else None, props={}, sources=[])


# --- all of them ------------------------------------------------------------------------------------------------------------
def places(index, library) -> list:
    out = [(f, 'on the vehicle') for f in sorted(SHIP.glob('*.pt'))]
    out += [(f, 'trained here') for f in sorted((RUNS / 'runs').glob('*/weights/best.pt'))]
    for root in ('holdout', 'family_ab', 'v8s_vs_11n', 'training/drum_set', 'training/aside', 'models'):
        out += [(f, 'an earlier trial') for f in sorted((DATA / root).rglob('*.pt')) if f.name not in ('last.pt',) and 'epoch' not in f.name]
    out += [(f, "another team's") for f in sorted((DATA / 'datasets/open').rglob('best.pt'))]
    if library:
        paths = {r['path'] for r in index if r['kind'] == 'model' and r['path'].endswith('.pt')}
        for p in sorted(paths):
            spare = p.endswith('/last.pt') or re.search(r'/epoch\d+\.pt$', p)
            if not (spare and re.sub(r'[^/]+$', 'best.pt', p) in paths):
                out.append((library / p, 'the library'))
    return out


def card(path: pathlib.Path, whose: str, index: list) -> dict | None:
    rec = record(path)
    names = list((rec.get('names') or {}).values())
    if not names or 'person' in names:                       # no record, or a published network nobody trained further
        return None
    net = family(rec, path)
    slug, words = named(names, net, rec.get('date'))
    run = path.parents[1].name if path.parent.name == 'weights' else path.stem
    side = {}
    if path.with_suffix('.yaml').exists() and path.parent == SHIP:
        side = yaml.safe_load(path.with_suffix('.yaml').read_text()) or {}
    return dict(slug=slug, words=words, run=run, path=str(path), mark=None if whose == 'the library' else hashlib.sha256(path.read_bytes()).hexdigest()[:12], whose=whose, net=net, date=rec.get('date'), task=rec.get('task'), classes=names, props=props(names), passes=rec.get('epochs'),
                size=rec.get('size'), began=pathlib.PurePosixPath(str(rec.get('began') or '').replace('\\', '/')).name or None, library=rec.get('library'), mb=round(path.stat().st_size / 1e6, 1),
                files=sorted(p.suffix[1:] for p in path.parent.glob(path.stem + '.*')) if path.parent == SHIP else [], conf=side.get('recommended_conf'), learnt=learnt(rec, path, index))


def everything() -> list:
    sys.path.insert(0, str(HERE.parent / 'tools'))
    library, index = None, []
    try:
        from library_root import library as at
        library = pathlib.Path(at())
        index = [json.loads(line) for line in (library / 'index.jsonl').read_text().splitlines()]
    except (Exception, SystemExit):         # noqa: BLE001 -- no library on this machine: its models are not listed
        library = None
    out, same = [], {}
    for path, whose in places(index, library):
        try:
            c = card(path, whose, index)
        except OSError as e:
            print(f'WARNING: {path}: {e}', file=sys.stderr)
            continue
        if c is None:
            continue
        key = (c['slug'], c['passes'], json.dumps(c['learnt'], sort_keys=True)[:200], c['date'] and record(path).get('run'))
        if key in same:
            same[key].setdefault('also', []).append(str(path))
        else:
            same[key] = c
            out.append(c)
    return out


def about(stem: str) -> str:
    """The `about:` of a sidecar: what the model finds, and what it learnt that from. Written by this, read by people and by Galena."""
    c = card(SHIP / f'{stem}.pt', 'on the vehicle', [])
    if c is None or not c['learnt'] or not c['learnt'].get('pictures'):
        raise SystemExit(f'{stem}: what it learnt from is not on this computer, and is not guessed')
    x, look = c['learnt'], water()
    known = [s for s in x['sources'] if look.get(s['name'])]
    said = dict(finds=c['words'], network=c['net'], trained=c['date'], passes=c['passes'], picture_px=c['size'], began_as=c['began'], checkpoint=c['mark'],
                pictures=dict(total=x['pictures'], known_drawn=x['drawn'], learnt_from=x['halves'].get('train'), watched_on=x['halves'].get('val')),
                props={k: dict(pictures=v['pictures'], boxes=v['boxes']) for k, v in sorted(x['props'].items(), key=lambda kv: -kv[1]['boxes'])},
                boxes=dict(total=x['boxes'], by_a_model_of_ours=x['by_model'], by_the_simulator_exact=x['exact'], as_published=x['boxes'] - x['by_model'] - x['exact']),
                water=dict(contrast_least=min((look[s['name']]['contrast'] for s in known), default=None), contrast_most=max((look[s['name']]['contrast'] for s in known), default=None)),
                sources=[' '.join(filter(None, [s['name'], str(s['pictures']), f"({s['where']})" if s['where'] else ''])) for s in x['sources']])
    file = SHIP / f'{stem}.yaml'
    text = file.read_text().split('\n# --- galena/card.py --about')[0].rstrip()
    file.write_text(text + '\n\n# --- galena/card.py --about wrote what follows; nothing on the vehicle reads it ---\n' + yaml.safe_dump(dict(about=said), sort_keys=False, width=150, allow_unicode=True))
    return file.read_text()


def write() -> list:
    cards = everything()
    look_at_water(cards)
    OUT.mkdir(parents=True, exist_ok=True)
    fresh = OUT / 'cards.new'
    fresh.write_text(json.dumps(dict(at=time.time(), cards=cards)))
    os.replace(fresh, OUT / 'cards.json')
    return cards


def self_test() -> None:
    import tempfile
    assert named(['gate', 'flare', 'flare_orange', 'drum', 'ball'], 'yolov8s', '2026-12-26') == ('gate-orange_flare-flare-drum-ball_yolov8s_2026-12-26', 'gate, orange flare, flare, drum, ball')
    assert named(['final_gate', 'flare_red', 'flare_blue', 'drum_red'], 'yolov8n', None)[0] == 'gate-flare-drum-by_colour_yolov8n'
    assert props(['Blue Bucket', 'Orange Flare', 'Gate', 'shaw_fish']) == ['gate', 'orange_flare', 'drum', 'sawfish'] and not told_by_colour(['gate', 'flare_orange'])
    assert family(dict(net='yolo11n.yaml')) == 'yolo11n' and family(dict(began='yolov8s.pt')) == 'yolov8s' and family({}) is None
    with tempfile.TemporaryDirectory() as t:
        bad = pathlib.Path(t) / 'bad.pt'                     # a weights file that would run something, if anything in it were run
        mark = pathlib.Path(t) / 'ran'

        class Evil:
            def __reduce__(self):
                return os.system, (f'touch {mark}',)
        with zipfile.ZipFile(bad, 'w') as z:
            z.writestr('x/data.pkl', pickle.dumps({'date': '2026-01-01T00', 'train_args': {'epochs': 3}, 'evil': Evil()}))
        got = record(bad)
        assert got['epochs'] == 3 and got['date'] == '2026-01-01' and not mark.exists(), 'read, and nothing run'
        pickle.loads(zipfile.ZipFile(bad).read('x/data.pkl'))
        assert mark.exists(), 'the same file runs its command when it is loaded the usual way'
        p = pathlib.Path(t) / 'packs/p'
        for d in ('labels/train', 'images/train', 'images/val'):
            (p / d).mkdir(parents=True)
        (p / 'labels/train.cache').write_text('')              # the trainer leaves this beside the folders
        (p / 'data.yaml').write_text('train: images/train\nval: images/val\nnames: {0: gate, 1: flare}')
        (p / 'labels/train/a_b_000001.txt').write_text('0 .5 .5 .1 .1\n1 .5 .5 .1 .1\n1 .2 .5 .1 .1\n')
        for n in (1, 2):
            (p / f'images/train/a_b_{n:06}.jpg').write_text('')
        global OUT
        OUT = pathlib.Path(t) / 'out'
        got = pack(p)
        assert got['halves'] == dict(train=2, val=0) and got['sources']['a_b']['pictures'] == 2 and got['sources']['a_b']['props'] == {'gate': [1, 1], 'flare': [1, 2]}
        assert pack(p) == json.loads(json.dumps(got)), 'the second time from what was kept'
        assert shot('sauvc-o23xq__v1__zed5_mp4-0111_jpg.rf.b6ec13.jpg') == shot('zed5_mp4-0111_jpg.rf.aaaa.jpg') == 'zed5_mp4-0111_jpg'
    print('card: self-test ok')


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('model', nargs='?', type=pathlib.Path)
    a.add_argument('--about', metavar='STEM')
    a.add_argument('--self-test', action='store_true')
    o = a.parse_args()
    if o.self_test:
        self_test()
    elif o.about:
        print(about(o.about))
    elif o.model:
        print(json.dumps(card(o.model.resolve(), '', []), indent=1))
    else:
        began = time.time()
        cards = write()
        print(f"{len(cards)} models, {sum(c['learnt'] is not None and c['learnt']['pictures'] is not None for c in cards)} of them with their pictures known, "
              f"{datetime.timedelta(seconds=round(time.time() - began))}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
