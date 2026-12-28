#!/usr/bin/env python3
"""Arati's ledger: every measurement and every decision made on it, from the light in a camera to the water behind a thruster.

    galena/ledger.py                       how many entries, by front and state
    galena/ledger.py new eyes "What was found, in one sentence"      the next number's file, to be written
    galena/ledger.py --check               every entry has a front, a state and a sentence, and no number is made up

Entries 1 to 182 are the sections of .claude/context/measured-bars.md, which is closed; `ledger/first.yaml` says of each what it found.
From 183 on an entry is a file in `ledger/entries`: a few fields, then the text. `ledger/fronts.yaml` has the story of each front.
A number used twice in the old book is told apart by a letter: 28 is the first of them, 28b the second.
"""
import datetime
import functools
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
BOOK = HERE.parent / '.claude/context'
FIRST, ENTRIES, FRONTS = BOOK / 'measured-bars.md', HERE / 'ledger/entries', HERE / 'ledger/fronts.yaml'
STATES = {'kept': 'in use', 'tried': 'not taken', 'back': 'taken back', 'old': 'replaced', 'open': 'open'}
STEPS = ('land', 'bench', *range(11))        # where in the pool day a question is settled: first-pool-verification.md, the finals step by step
WHERE = {'water': 'in water', 'kutum': 'on Kutum', 'bench': 'on the bench', 'footage': 'on films', 'sim': 'simulated', 'laptop': 'on the laptop', 'paper': 'by reasoning'}


def _stamp() -> tuple:
    return tuple((str(f), f.stat().st_mtime_ns) for f in [FIRST, HERE / 'ledger/first.yaml', HERE / 'ledger/firmware.yaml', HERE / 'ledger/stacks.yaml', FRONTS, BOOK / 'BUGS.md', BOOK / 'platform/firmware-revisions.md', *sorted(ENTRIES.glob('*.md'))])


def _first() -> list:
    said, out, times = yaml.safe_load((HERE / 'ledger/first.yaml').read_text()), [], {}
    for part in re.split(r'^(?=## )', FIRST.read_text(), flags=re.M)[1:]:
        heading, _, body = part[3:].partition('\n')
        heading = heading.strip()
        n = re.match(r'\u00a7?(\d+)\.\s*', heading)
        if n:
            times[n[1]] = times.get(n[1], 0) + 1
        key = n[1] + ('' if times[n[1]] == 1 else 'abcdefgh'[times[n[1]] - 1]) if n else f'x{len(out)}'
        mine = [s for s in said if heading.startswith(s[4])]
        if len(mine) != 1:
            raise ValueError(f'{len(mine)} lines of ledger/first.yaml are about "{heading[:60]}": one is needed')
        front, state, where, says, _ = mine[0]
        day = re.search(r'20\d\d-\d\d-\d\d', heading) or re.search(r'20\d\d-\d\d-\d\d', body[:900])
        out.append(dict(key=key, front=front, state=state, where=where, says=says, day=day[0] if day else None, title=heading, body=body.strip(), moved=[], file='measured-bars.md'))
    if len(said) != len(out):
        raise ValueError(f'{len(said)} lines in ledger/first.yaml for {len(out)} sections')
    return out


def _files() -> list:
    out = []
    for f in sorted(ENTRIES.glob('*.md')):
        _, fields, body = f.read_text().split('---\n', 2)
        e = yaml.safe_load(fields)
        out.append(dict(key=re.match(r'\d+', f.name)[0], front=e['front'], state=e['state'], where=e['where'], says=e['says'], day=str(e['day']), title=e['says'],
                        body=body.strip(), moved=e.get('moved') or [], file=f'galena/ledger/entries/{f.name}'))
    return out


@functools.lru_cache(maxsize=2)
def _read(stamp) -> dict:
    entries = _first() + _files()
    return dict(entries=entries, by={e['key']: e for e in entries}, fronts=yaml.safe_load(FRONTS.read_text()), stacks=yaml.safe_load((HERE / 'ledger/stacks.yaml').read_text()), defects=_defects(), revisions=_revisions())


def read() -> dict:
    return _read(_stamp())


def _defects() -> list:
    """BUGS.md: what was wrong, and whether it is put right."""
    out = []
    for part in re.split(r'^(?=### )', (BOOK / 'BUGS.md').read_text(), flags=re.M)[1:]:
        heading, _, body = part[4:].partition('\n')
        m = re.match(r'(B-?\d+)\s*[:\u2014-]\s*(.+?)(?:\s*`([^`]*)`)?\s*(?:\*\*(.+?)\*\*)?\s*$', heading)
        if m:
            day = re.search(r'20\d\d-\d\d-\d\d', m[3] or '') or re.search(r'20\d\d-\d\d-\d\d', body[:600])
            out.append(dict(key=m[1], says=m[2].strip(' *'), found=(m[3] or '').split(' 20')[0].lower(), day=day[0] if day else None, state=(m[4] or '').lower(),
                            fixed=bool(re.search('fixed|closed|removed|withdrawn', (m[4] or '').lower())), body=body.strip()))
    return out


def _revisions() -> list:
    """What each revision of Hengla brought: a line of ledger/firmware.yaml, with its text in firmware-revisions.md where it has one."""
    text, bodies = (BOOK / 'platform/firmware-revisions.md').read_text(), {}
    for m in re.finditer(r'^ {0,2}(?:rev )?(\d+)  ?(.*?)(?=^ {0,2}(?:rev )?\d+  ?|\Z)', re.search(r'```text\n(.*?)```', text, re.S)[1], re.S | re.M):
        bodies[int(m[1])] = ' '.join(m[2].split())
    for part in re.split(r'^(?=## )', text, flags=re.M)[1:]:
        heading, _, body = part[3:].partition('\n')
        m = re.match(r'Revisions? (\d+)(?: to (\d+))?', heading)
        for n in range(int(m[1]), int(m[2] or m[1]) + 1) if m else ():
            bodies[n] = body.strip()
    return [dict(n=n, day=str(day) or None, kind=kind, says=says, body=bodies.get(n, '')) for n, day, kind, says in yaml.safe_load((HERE / 'ledger/firmware.yaml').read_text())]


def entry(key: str) -> dict:
    return read()['by'][str(key)]


def check() -> list:
    """What is wrong with the ledger, in words."""
    book, wrong = read(), []
    fronts = {f['key'] for f in book['fronts']}
    for e in book['entries']:
        for field, allowed in (('front', fronts), ('state', STATES), ('where', WHERE)):
            if e[field] not in allowed:
                wrong.append(f"{e['key']}: {field} is {e[field]!r}, not one of {', '.join(sorted(allowed))}")
        if not 12 < len(e['says']) < 170:
            wrong.append(f"{e['key']}: `says` is one plain sentence of at most 170 letters")
    numbers = [int(e['key']) for e in book['entries'] if e['file'].startswith('galena')]
    if numbers != list(range(183, 183 + len(numbers))):
        wrong.append(f'entries/ has the numbers {numbers}: they go on from 183 without a gap')
    for f in [*book['fronts'], dict(key='stacks', head=dict(count=1), moved=book['stacks']['rows'])]:
        for what in [f['head'], *f['moved']]:
            if 'ref' in what and str(what['ref']) not in book['by']:
                wrong.append(f"{f['key']}: there is no entry {what['ref']}")
            elif 'doc' in what and not (BOOK / what['doc']).exists():
                wrong.append(f"{f['key']}: there is no page {what['doc']}")
            elif not {'ref', 'doc', 'count'} & set(what):
                wrong.append(f"{f['key']}: {what.get('title') or what.get('says')} does not say where it was measured")
        for o in f.get('open', []):
            if not isinstance(o, dict) or not o.get('says') or not o.get('test') or o.get('from') not in WHERE or o.get('step') not in STEPS:
                wrong.append(f"{f['key']}: what is open says what nobody knows (`says`), what that rests on (`from`), the `test` that settles it and its `step`: {o}")
            elif 'ref' in o and str(o['ref']) not in book['by']:
                wrong.append(f"{f['key']}: there is no entry {o['ref']}")
    return wrong


def new(front: str, says: str) -> pathlib.Path:
    n = max(int(e['key']) for e in read()['entries'] if e['key'].isdigit()) + 1
    f = ENTRIES / f"{n}-{'-'.join(re.findall(r'[a-z0-9]+', says.lower())[:6])}.md"
    f.write_text(f"---\nfront: {front}\nstate: open                # {', '.join(STATES)}\nwhere: laptop              # {', '.join(WHERE)}\nday: {datetime.date.today()}\nsays: {says!r}\nmoved: []                  # {{title, unit, better: higher or lower, bar, points: [[before, 1.0], [after, 0.5]]}}\n---\n"
                 "**Asked, and the mark set before the run:**\n\n**How:**\n\n**Found:**\n\n**So:**\n")
    return f


if __name__ == '__main__':
    if sys.argv[1:2] == ['new']:
        print(new(*sys.argv[2:4]))
    elif '--check' in sys.argv:
        sys.exit('\n'.join(check()) or 0)
    else:
        book = read()
        for f in book['fronts']:
            mine = [e for e in book['entries'] if e['front'] == f['key']]
            print(f"{f['name']:28s}{len(mine):4d}  " + ', '.join(f"{sum(e['state'] == s for e in mine)} {w}" for s, w in STATES.items() if any(e['state'] == s for e in mine)))
        print(f"{len(book['entries'])} entries, {len(book['defects'])} defects of which {sum(d['fixed'] for d in book['defects'])} put right, {len(book['revisions'])} revisions of the firmware")
