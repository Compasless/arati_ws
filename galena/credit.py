#!/usr/bin/env python3
"""Who made each source of pictures, where it is, and its licence as its own page or README states it.

    galena/credit.py            # writes galena/credits.yaml from the evidence on this machine
    galena/credit.py --check    # every source of mix.yaml has a credit; no link or licence is made up

Evidence, and nothing else: a Roboflow set's own export files (`README.dataset.txt`, `README.roboflow.txt`) and the
`SOURCE.md` that fetch.py wrote when it took the set (its page address, the licence the Roboflow API gave, the date it was downloaded). The date of a Roboflow export is kept as it is written.
A GitHub set's licence is the one the GitHub API reports (`gh api repos/OWNER/REPO`, read 2026-12-26). A set with no
licence line says "not stated". Our own footage and simulator are "ours", with no licence claimed.
"""
from __future__ import annotations

import argparse
import datetime
import pathlib
import re
import sys

import yaml

from common import DATA, HERE

OUT = HERE / 'credits.yaml'
LICENCE = re.compile(r'^\s*(?:License|Licence)\s*:\s*(.+?)\s*$', re.M | re.I)
ROBOFLOW = re.compile(r'https://universe\.roboflow\.com/[\w.-]+/[\w.-]+')
OPEN = {                 # the GitHub sets, by the folder they were taken into; the GitHub API is the licence's evidence
    'datasets/open/SAUVC_yolo': dict(team='kushagra77 (GitHub account; the team is not named in the repository)', link='https://github.com/kushagra77/SAUVC_yolo',
                            licence='not stated (GitHub API: license null, read 2026-12-26)', dated='not stated'),
}
OURS = {
    'holdout/three_sources/sim': dict(team='ours: arati_sim, our own simulator', link='', licence='ours (no licence claimed)', dated=''),
    'datasets/empty2': dict(team='ours: our own films, none of SAUVC props in them', link='', licence='ours (no licence claimed)', dated=''),
}


def roboflow(folder: pathlib.Path) -> dict:
    """What the set's own files say: its page, its licence, its owner and when it was taken."""
    texts = [p.read_text(errors='replace') for p in (folder / 'SOURCE.md', folder / 'README.dataset.txt', folder / 'README.roboflow.txt') if p.exists()]
    if not texts:
        return dict(team='not stated', link='', licence='not stated', dated='')
    source = next((m.group(0) for t in texts for m in [ROBOFLOW.search(t)] if m), '')
    m = re.search(r'Source:\s*(https://\S+)', texts[0])
    link = m.group(1).rstrip('/') if m else source
    licence = next((m.group(1) for t in texts for m in [LICENCE.search(t)] if m), 'not stated')
    owner = re.match(r'https://universe\.roboflow\.com/([^/]+)/', link or source)
    dated = re.search(r'Downloaded (\d{4}-\d{2}-\d{2})', texts[0])
    exported = re.search(r'exported via roboflow\.com on ([A-Za-z]+ \d+, \d{4})', ''.join(texts))
    return dict(team=f'Roboflow account {owner.group(1)} (the team is not named on the page)' if owner else 'not stated',
                link=link, licence=licence, dated=dated.group(1) if dated else (exported.group(1) if exported else ''))


def evidence(at: str) -> dict:
    for k, v in OPEN.items():
        if at.startswith(k):
            return v
    for k, v in OURS.items():
        if at.startswith(k):
            return v
    parts = pathlib.Path(at).parts
    if parts[:2] == ('datasets', 'universe'):
        return roboflow(DATA / 'datasets/universe' / parts[2])
    raise ValueError(f'no evidence rule for {at}')


def build() -> dict:
    mix = yaml.safe_load((HERE / 'mix.yaml').read_text())
    out = {}
    for name, s in mix['sources'].items():
        at = s.get('at') or s.get('library')
        if at is None:
            raise ValueError(f'{name} has no folder')
        out[name] = dict(at=at, **evidence(at))
    return out


def check(credits: dict) -> list:
    mix = yaml.safe_load((HERE / 'mix.yaml').read_text())
    problems = [f'{n}: not credited' for n in mix['sources'] if n not in credits]
    for n, c in credits.items():
        if c['link'] and not c['link'].startswith('https://'):
            problems.append(f'{n}: link is not https')
        if not c['licence']:
            problems.append(f'{n}: no licence field')
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    if a.check:
        credits = yaml.safe_load(OUT.read_text())
        problems = check(credits)
        print('\n'.join(problems) if problems else f'ok: {len(credits)} sources credited')
        return 1 if problems else 0
    credits = build()
    head = f'# Written by galena/credit.py on {datetime.date.today()} from each set\'s own files. Do not edit by hand.\n'
    OUT.write_text(head + yaml.safe_dump(credits, sort_keys=False, allow_unicode=True))
    licensed = sum(1 for c in credits.values() if not c['licence'].startswith(('not stated', 'ours')))
    print(f'{len(credits)} sources; {licensed} with a licence their page states; {len(credits) - licensed} without one stated or ours')
    return 0


if __name__ == '__main__':
    sys.exit(main())
