#!/usr/bin/env python3
"""Galena for everybody: the ledger, the journey, the firmware, the defects and the way from YOLO to the Hailo, as plain files for GitHub Pages.

    galena/publish.py            writes docs/galena/ (https://compasless.github.io/arati_ws/galena/)
    galena/publish.py --check    says what of it is out of date, and exits 1

It is the app's own pages (galena/app/web) with files in the place of a server, so there is one Galena and not two. Only what the repository already
shows goes in: no pool film, no picture of another team, no training, no labels. Anything that looks like an address of our own machines stops it.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

GALENA = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(GALENA), str(GALENA / 'app')]
import ledger  # noqa: E402
import store  # noqa: E402

OUT, WEB = GALENA.parent / 'docs/galena', GALENA / 'app/web'
PRIVATE = re.compile(r'/home/\w|/mnt/\w|\b100\.\d+\.\d+\.\d+|\bhf_\w{8}|tailnet name')


def pages() -> dict:
    """Every file of docs/galena, by its name."""
    out = {f.name: f.read_text() for f in sorted(WEB.iterdir()) if f.suffix in ('.js', '.css', '.json', '.svg')}
    out['galena.css'] = out['galena.css'].replace('/theme/fonts/', '../assets/fonts/')
    out['index.html'] = ((WEB / 'index.html').read_text().replace('{{KEY}}', 'public').replace('href="/', 'href="./').replace('src="/', 'src="./')
                         .replace('<title>Galena</title>', '<title>Galena</title>\n<meta name="description" content="What the Arati underwater robot has measured, from the light in its cameras to the water behind its thrusters.">'))
    as_json = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'), default=str) + '\n'     # noqa: E731
    read = ledger.read()
    out['data/ledger.json'], out['data/hailo.json'] = as_json(store.book()), as_json(store.hailo())
    for what, rows, field in (('entry', read['entries'], 'key'), ('defect', read['defects'], 'key'), ('revision', read['revisions'], 'n')):
        for row in rows:
            out[f'data/{what}-{row[field]}.json'] = as_json(row)
    out['data/words.json'] = as_json({e['key']: ' '.join(f"{e['says']} {e.get('title', '')} {e['body']}".split()) for e in read['entries'] + read['defects']})
    for name, text in out.items():
        if found := PRIVATE.search(text):
            raise SystemExit(f'{name} holds {found.group(0)!r}: that stays with us. Nothing was written.')
    return out


def main() -> int:
    want = pages()
    have = {str(f.relative_to(OUT)): f for f in OUT.rglob('*') if f.is_file() and f.suffix != '.webp'} if OUT.exists() else {}
    old = sorted(n for n, text in want.items() if n not in have or have[n].read_text() != text) + sorted(set(have) - set(want))
    if '--check' in sys.argv:
        print('\n'.join(f'out of date: docs/galena/{n}' for n in old[:12]) or 'docs/galena is as the ledger has it')
        return bool(old)
    for name in set(have) - set(want):
        have[name].unlink()
    for name, text in want.items():
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_text(text)
    print(f'docs/galena: {len(want)} files, {sum(map(len, want.values())) / 1e6:.1f} MB, {len(old)} of them new')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
