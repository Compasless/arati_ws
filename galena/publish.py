#!/usr/bin/env python3
"""Galena for everybody: the ledger, the journey, the firmware, the defects and the way from YOLO to the Hailo, as plain files for GitHub Pages.

    galena/publish.py            writes what comes from the repository into docs/galena/ (https://compasless.github.io/arati_ws/galena/)
    galena/publish.py --check    says what of that is out of date, and exits 1
    galena/publish.py --data     also writes the files made from our own data (the scores, the cards, the demo): needs ~/arati_data

It is the app's own pages (galena/app/web) with files in the place of a server, so there is one Galena and not two. The plain run needs
no data, no graphics library and no network: it runs on any machine, the CI included. The --data files are made only where the data is, and
kept in the tree; a plain run leaves them alone. No pool film, no picture of another team, no training, no labels goes in. Anything that
looks like an address of our own machines stops it.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

GALENA = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(GALENA), str(GALENA / 'app')]
import yaml  # noqa: E402
import ledger  # noqa: E402
import store  # noqa: E402  -- reads no data at import: only the --data files do

OUT, WEB = GALENA.parent / 'docs/galena', GALENA / 'app/web'
PRIVATE = re.compile(r'/home/\w|/mnt/\w|\b100\.\d+\.\d+\.\d+|\bhf_\w{8}|tailnet name')


MODEL_KEYS = ('name', 'exam', 'now', 'size', 'ap', 'range', 'bar', 'found', 'by_size', 'quiet', 'orange_told', 'colour', 'sure')
CARD_KEYS = ('words', 'run', 'whose', 'net', 'date', 'props', 'passes', 'score', 'pictures', 'saw', 'asked')
DEMO_FRAMES = ('sauvc_22_00032', 'sauvc_22_00033')      # a gate and a flare in both: chosen by looking, 2026-12-27
# Made from our own data, only by `publish.py --data`: a plain run neither makes nor deletes them.
PRIVATE_FILES = ('data/models.json', 'data/exam.json', 'data/cards.json', 'data/demo.json') + tuple(f'demo/{stem}.jpg' for stem in DEMO_FRAMES)


NETS = (('yolov8', 'YOLOv8'), ('yolo11', 'YOLO11'), ('yolo26', 'YOLO26'), ('v26', 'YOLO26'), ('v8', 'YOLOv8'), ('v5', 'YOLOv5'))
SIZES = {'n': 'nano', 's': 'small', 'm': 'medium', 'l': 'large', 'x': 'extra large'}
PROPS = ('gate', 'flare', 'drum', 'ball', 'shark', 'sawfish', 'bin', 'pipe', 'square')


def plain(run: str) -> dict:
    """A run's name in words, from the name alone: the props, the network and its size. A card's own words win when there is one."""
    low = run.lower()
    net = next((label for key, label in NETS if key in low), None)
    size = re.search(r'(?:v8|v26|yolo11|yolov8|v5)([nsmlx])\b', low)
    props = [p for p in PROPS if p in low]
    return dict(words=', '.join(props) or run.replace('_', ' '), net=(f"{net} {SIZES[size[1]]}" if net and size else net or 'network not recorded'))


OVERLAP = GALENA / 'exam_overlap_record.json'      # what was checked by content, and what it found: see galena/exam_overlap.py


def public_exam(m: dict) -> dict:
    """The exam that counts, one row a model: what it finds, its network, what it learnt from, its day, and its score as a range.
    Far, middling and near are the distances of the props; the other exams stay in the models file, behind 'every score'."""
    cards = {c['score']['answers']: c for c in store.cards()['cards'] if c.get('score')}
    rows, seen = [], set()
    for r in m['models']:
        if not r['now'] or r['ap'] is None or r['name'] in seen:
            continue
        seen.add(r['name'])
        card = cards.get(r['answers'])
        words = plain(r['name'])
        by = r.get('by_size') or {}
        rows.append(dict(id=(r['answers'] or '------')[:6], name=r['name'], words=card['words'] if card else words['words'], net=card['net'] if card and card['net'] else words['net'],
                         date=card['date'] if card else '', pictures=card['pictures'] if card else None, learnt=card['whose'] if card else '',
                         ap=r['ap'], range=r['range'], shipped=bool(card and card['asked']),
                         far=by.get('far', {}).get('found'), middle=by.get('middle', {}).get('found'), near=by.get('near', {}).get('found')))
    checked = {name: t for t in json.loads(OVERLAP.read_text())['trainings'] for name in t['models']} if OVERLAP.exists() else {}
    # One model under two names has the same score to the last digit: the name it flies under stays, else the first.
    flying = [(r['ap'], r['range']) for r in rows if r['shipped']]
    rows = [r for i, r in enumerate(rows) if r['shipped'] or ((r['ap'], r['range']) not in flying and (r['ap'], r['range']) not in [(q['ap'], q['range']) for q in rows[:i]])]
    kept, set_aside = [], []
    for row in rows:
        rec = checked.get(row['name'])
        if rec and rec['exam'] == m['exam'] and rec['same'] > 0:
            # A model that learnt from exam pictures has a score that says nothing: it leaves the ranking, and is kept under every score.
            set_aside.append(dict(row, why=f"{rec['same']} of {rec['exam_pictures']} exam pictures were in its training"))
            continue
        row['checked'] = ('no exam picture in its training' if rec and rec['exam'] == m['exam'] and rec['near'] == 0 else
                          f"no exam picture in its training as the same picture; {rec['near']} of {rec['exam_pictures']} have a near copy" if rec and rec['exam'] == m['exam'] else 'not known')
        kept.append(row)
    kept.sort(key=lambda x: (not x['shipped'], -x['ap']))      # the flying model first, then by score
    exam = next((e for e in m['exams'] if e['id'] == m['exam']), {})
    return dict(exam=m['exam'], pictures=exam.get('pictures'), rows=kept, set_aside=set_aside)


def demo() -> tuple:
    """Three steps of the bench on two simulated frames, each with boxes the tools produced: drawn, carried by optical flow, corrected."""
    import bench          # the graphics library and our own data are needed here, and only here
    import cv2
    DEMO = store.DATA / 'training/drawn_v2'      # simulated pictures drawn by arati_sim: ours, and no one else's
    frames = []
    for stem in DEMO_FRAMES:
        image = DEMO / 'images' / f'{stem}.jpg'
        im = cv2.imread(str(image))
        if im is None:
            raise SystemExit(f'the simulated frame {stem} is not there: the public demo cannot be made')
        h, w = im.shape[:2]
        scale = 640 / w
        small = cv2.resize(im, (640, round(h * scale)), interpolation=cv2.INTER_AREA)
        label = DEMO / 'labels' / f'{stem}.txt'
        rows = [[int(v[0]), float(v[1]) - float(v[3]) / 2, float(v[2]) - float(v[4]) / 2, float(v[1]) + float(v[3]) / 2, float(v[2]) + float(v[4]) / 2]
                for v in (line.split() for line in label.read_text().splitlines()) if len(v) == 5]
        frames.append((stem, small, rows))
    pictures = {}
    for stem, small, _ in frames:
        pictures[f'{stem}.jpg'] = cv2.imencode('.jpg', small, [cv2.IMWRITE_JPEG_QUALITY, 84])[1].tobytes()
    carried = bench.carry(store.address(DEMO / 'images' / f'{frames[0][0]}.jpg'), store.address(DEMO / 'images' / f'{frames[1][0]}.jpg'),
                          [[c, *b] for c, *b in frames[0][2]])['boxes']
    steps = [dict(title='Drawn', text='A person draws the boxes in the first picture.', picture=f'{frames[0][0]}.jpg', boxes=frames[0][2], carried=False),
             dict(title='Carried', text='The boxes are carried to the next picture by optical flow. Dashed: not yet checked.', picture=f'{frames[1][0]}.jpg',
                  boxes=[b[:5] for b in carried], carried=True),
             dict(title='Corrected', text='The person moves what moved and saves. The picture is then checked by a second person.', picture=f'{frames[1][0]}.jpg',
                  boxes=frames[1][2], carried=False)]
    names = {int(k): v for k, v in yaml.safe_load((DEMO / 'data.yaml').read_text())['names'].items()}
    return dict(steps=steps, names=names), pictures


PICTURES = ('.png',)          # only the guide's own screenshots, which are of public pages (galena/app/web/guide)


def credits() -> list:
    """The sets others published and we use, for their own page: who, which set, where, under what licence. Never where it lies with us."""
    out = {}                                # by its page: one repository can hold many sets
    for name, c in store.credits().items():
        if not c.get('link'):               # ours
            continue
        team = str(c['team']).split(' (')[0]
        site, _, account = team.rpartition(' account ') if ' account ' in team else ('GitHub', '', team)
        parts = [x for x in c['link'].split('/')[3:] if x]
        called = parts[1] if 'roboflow' in c['link'] else '/'.join(parts[1:2] + parts[4:]) or name
        out[c['link']] = dict(team=account, on=site, name=called, link=c['link'], licence=str(c['licence']).split(' (')[0])
    return list(out.values())


def pages(data: bool = False) -> dict:
    """Every file of docs/galena, by its name, as bytes. `data` adds the files made from our own data."""
    out = {}
    for f in sorted(WEB.rglob('*')):
        if f.is_file() and (f.suffix in ('.js', '.css', '.json', '.svg') or (f.suffix in PICTURES and f.parent.name == 'guide')):
            out[str(f.relative_to(WEB))] = f.read_bytes()
    out['galena.css'] = out['galena.css'].decode().replace('/theme/fonts/', '../assets/fonts/').encode()
    index = ((WEB / 'index.html').read_text().replace('{{KEY}}', 'public').replace('href="/', 'href="./').replace('src="/', 'src="./')
             .replace('<title>Galena</title>', '<title>Galena</title>\n<meta name="description" content="What the Arati underwater robot has measured, from the light in its cameras to the water behind its thrusters.">'))
    out['index.html'] = index.encode()
    as_json = lambda v: (json.dumps(v, ensure_ascii=False, separators=(',', ':'), default=str) + '\n').encode()     # noqa: E731
    read = ledger.read()
    out['data/ledger.json'], out['data/hailo.json'] = as_json(store.book()), as_json(store.hailo())
    out['data/credits.json'] = as_json(credits())
    for what, rows, field in (('entry', read['entries'], 'key'), ('defect', read['defects'], 'key'), ('revision', read['revisions'], 'n')):
        for row in rows:
            out[f'data/{what}-{row[field]}.json'] = as_json(row)
    if data:
        # Numbers only for the scorecard: no paths, no names of other teams' sets, no pictures of the exam.
        m = store.models()
        out['data/models.json'] = as_json(dict(exam=m['exam'], exams=m['exams'], models=[{k: r.get(k) for k in MODEL_KEYS} for r in m['models']]))
        out['data/exam.json'] = as_json(public_exam(m))
        out['data/cards.json'] = as_json(dict(cards=[{k: c.get(k) for k in CARD_KEYS} for c in store.cards()['cards']]))
        demo_json, demo_pictures = demo()
        out['data/demo.json'] = as_json(demo_json)
        out.update({f'demo/{name}': picture for name, picture in demo_pictures.items()})
    out['data/words.json'] = as_json({e['key']: ' '.join(f"{e['says']} {e.get('title', '')} {e['body']}".split()) for e in read['entries'] + read['defects']})
    for name, data in out.items():
        if name.endswith(('.png', '.jpg')):
            continue
        if found := PRIVATE.search(data.decode()):
            raise SystemExit(f'{name} holds {found.group(0)!r}: that stays with us. Nothing was written.')
    return out


def main() -> int:
    data = '--data' in sys.argv
    want = pages(data)
    have = {str(f.relative_to(OUT)): f for f in OUT.rglob('*') if f.is_file() and f.suffix != '.webp'} if OUT.exists() else {}      # the .webp pictures are made by hand, and kept
    # A plain run leaves the files made from our data as they are: it has no data to make them with.
    left_alone = set() if data else set(PRIVATE_FILES)
    old = sorted(n for n, text in want.items() if n not in have or have[n].read_bytes() != text) + sorted(set(have) - set(want) - left_alone)
    if '--check' in sys.argv:
        print('\n'.join(f'out of date: docs/galena/{n}' for n in old[:12]) or 'docs/galena is as the ledger has it')
        return bool(old)
    for name in set(have) - set(want) - left_alone:
        have[name].unlink()
    for name, data in want.items():
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_bytes(data)
    print(f'docs/galena: {len(want)} files, {sum(map(len, want.values())) / 1e6:.1f} MB, {len(old)} of them new')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
