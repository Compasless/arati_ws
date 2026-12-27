#!/usr/bin/env python3
"""The same task ten times in the water, counted: what passed, what did not and why, and how sure that number is.

    tools/pool/count_runs.py gate --mark 9 --note "sun, 0.35 m/s" -- mission sauvc_navigation
    tools/pool/count_runs.py --table                                 every condition counted so far

It starts the command after `--` again for each run, and after each asks the person at the poolside what they SAW: that is the truth here, not what
the vehicle believes. The mark, how many of the runs must pass, is asked for before the first one and kept beside the result, met or not.
Stop at any time with q: what was counted stays. One line a run in ~/arati_runs/counts.csv ($ARATI_RUN_DIR), with the run's own folder.

Why ten: the vehicle that came second at SAUVC 2026 with one webcam counted ten a condition. 10 of 10 still allows a true rate of 72 percent, and
the table says so.
"""
import argparse
import csv
import math
import os
import pathlib
import subprocess
import sys
import time

FIELDS = ('at', 'task', 'note', 'run', 'mark', 'of', 'passed', 'off_cm', 'why', 'seconds', 'exit', 'folder', 'version')


def runs_dir() -> pathlib.Path:
    return pathlib.Path(os.environ.get('ARATI_RUN_DIR') or pathlib.Path.home() / 'arati_runs')


def sure(passed: int, n: int, z: float = 1.96) -> tuple:
    """Where the true share lies, 95 times in 100 (Wilson)."""
    if not n:
        return 0.0, 1.0
    p, d = passed / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def table(rows: list) -> str:
    out, groups = [], {}
    for r in rows:
        if not r['passed']:                         # flown again, not counted
            continue
        groups.setdefault((r['task'], r['note'], r['at'][:10]), []).append(r)
    for (task, note, day), g in groups.items():
        ok = sum(r['passed'] == 'yes' for r in g)
        low, high = sure(ok, len(g))
        off = sorted(float(r['off_cm']) for r in g if r['off_cm'])
        why = {}
        for r in g:
            if r['why']:
                why[r['why']] = why.get(r['why'], 0) + 1
        mark, of = int(g[-1]['mark']), int(g[-1]['of'])
        said = 'mark met' if ok >= mark and len(g) >= of else 'mark missed' if ok + max(0, of - len(g)) < mark else f'{of - len(g)} runs still to fly'
        out.append(f'{day}  {task:10s} {ok:2d} of {len(g):2d}  (true rate {low:.0%} to {high:.0%})  {said} ({mark} of {of})'
                   + (f'  off the middle: {off[len(off) // 2]:.0f} cm, worst {off[-1]:.0f}' if off else '') + (f'  [{note}]' if note else '')
                   + ''.join(f'\n            {n} x {w}' for w, n in sorted(why.items(), key=lambda k: -k[1])))
    return '\n'.join(out) or 'nothing counted yet'


def read() -> list:
    f = runs_dir() / 'counts.csv'
    return list(csv.DictReader(f.open())) if f.exists() else []


def newest(since: float) -> str:
    """The run's own folder, when it left one."""
    made = [p for p in runs_dir().glob('*') if p.is_dir() and p.stat().st_mtime >= since]
    return str(max(made, key=lambda p: p.stat().st_mtime)) if made else ''


def main() -> int:
    argv, command = (sys.argv[1:sys.argv.index('--')], sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else (sys.argv[1:], [])
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('task', nargs='?', help='what is counted: gate, flare, dive, hold, drums, square')
    a.add_argument('--runs', type=int, default=10)
    a.add_argument('--mark', type=int, help='how many must pass; say it before the first run')
    a.add_argument('--note', default='', help='the condition: light, speed, depth, model. Another condition is another row')
    a.add_argument('--table', action='store_true')
    o = a.parse_args(argv)
    if o.table or not o.task:
        print(table(read()))
        return 0
    if o.mark is None or not command:
        a.error('say the mark (--mark 9) and the command (-- mission sauvc_navigation) before the first run')
    f = runs_dir() / 'counts.csv'
    f.parent.mkdir(parents=True, exist_ok=True)
    version = subprocess.run(['git', '-C', str(pathlib.Path(__file__).parent), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    for k in range(1, o.runs + 1):
        print(f'\n== {o.task} {k} of {o.runs}: {" ".join(command)}')
        t0 = time.time()
        code = subprocess.run(command).returncode
        took = time.time() - t0
        while (said := input('Did you SEE it pass? y / n / r fly it again, not counted / q stop: ').strip().lower()[:1]) not in 'ynrq' or not said:
            pass
        if said == 'q':
            break
        if said == 'r':
            print('not counted; the count says how many were flown, so say why in the note of the day')
        off = input('How far from the middle, cm (empty: not seen): ').strip() if said in 'yn' else ''
        why = input('What went wrong, in two words: ').strip() if said == 'n' else 'not counted' if said == 'r' else ''
        row = dict(at=time.strftime('%Y-%m-%d %H:%M'), task=o.task, note=o.note, run=k, mark=o.mark, of=o.runs, passed={'y': 'yes', 'n': 'no', 'r': ''}[said],
                   off_cm=off if off.replace('.', '', 1).isdigit() else '', why=why, seconds=round(took), exit=code, folder=newest(t0), version=version)
        new = not f.exists()
        with f.open('a', newline='') as out:                # a line at once: a flat battery loses nothing
            w = csv.DictWriter(out, FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)
        print(table([r for r in read() if r['task'] == o.task and r['note'] == o.note and r['at'][:10] == row['at'][:10] and r['passed']]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
