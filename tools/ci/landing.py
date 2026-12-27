#!/usr/bin/env python3
"""What is not on main, in every repository of ours: nothing is done until it is merged.

    tools/ci/landing.py                      every branch that still holds lines main does not have, and every open pull request
    tools/ci/landing.py --repos ../a ../b    other checkouts than the ones beside this one

Merges here are squashed, so git calls a merged branch unmerged. This asks something simpler: of the lines a branch added since it left main, how many
are nowhere on main today, in any file? A branch that had its pull request merged is left out: main reworded it since. Read before you delete.
"""
import argparse
import pathlib
import subprocess

BESIDE = ('../arati_sim', '../../Arati_others/hengla-dev', '../../Arati_others/srot-ground-station', '../../Arati_others/srot-esc-flasher', '../../Arati_others/srot_power_subsystem')
MADE = (':!docs/galena', ':!*.webp', ':!*.png', ':!docs/stats.json')          # generated: a rebuild brings them back


def git(repo, *args) -> str:
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, errors='replace').stdout


def missing(repo, branch, main) -> tuple:
    """`(lines not on main, lines added, the file with most of them)`. `main`: every line of it."""
    base, file, left, added = git(repo, 'merge-base', 'origin/main', branch).strip(), None, {}, 0
    for line in git(repo, 'diff', '-U0', base, branch, '--', '.', *MADE).split('\n') if base else ():
        if line.startswith('+++ '):
            file = line[6:] if line[4:] != '/dev/null' else None
        elif file and line.startswith('+') and len(line.strip()) > 12:
            added += 1
            left[file] = left.get(file, 0) + (line[1:].strip() not in main)
    return sum(left.values()), added, max(left, key=left.get, default='')


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    here = pathlib.Path(git('.', 'rev-parse', '--path-format=absolute', '--git-common-dir').strip()).parent
    a.add_argument('--repos', nargs='*', default=[here, *(here / b for b in BESIDE)])
    for repo in map(pathlib.Path, a.parse_args().repos):
        if not (repo / '.git').exists():
            continue
        git(repo, 'fetch', '-q', '--prune', 'origin')
        print(f'== {repo.resolve().name}')
        heads = git(repo, 'for-each-ref', '--format=%(refname:short) %(authorname) %(authordate:short)', 'refs/heads', 'refs/remotes/origin').split('\n')
        merged = dict(line.split(' ', 1) for line in subprocess.run(['gh', 'pr', 'list', '--state', 'merged', '--limit', '500', '--json', 'headRefName,number', '-q',
                      '.[] | "\\(.headRefName) #\\(.number)"'], cwd=repo, capture_output=True, text=True).stdout.splitlines())
        seen, main = set(), {x.strip() for x in git(repo, 'grep', '-hI', '', 'origin/main').split('\n')}
        for name, *who in (h.split(' ') for h in heads if h):
            plain = name.removeprefix('origin/')
            if plain in ('main', 'HEAD', 'origin') or plain in seen or plain.startswith('dependabot/'):
                continue
            seen.add(plain)
            n, added, most = missing(repo, name, main)
            if n > 5 and plain not in merged:                    # merged and reworded since is no loss
                print(f'  {n:5d} of {added:5d} lines  {plain:52s} {" ".join(who)}  most in {most}')
        prs = subprocess.run(['gh', 'pr', 'list', '--limit', '50', '--json', 'number,title,author,isDraft', '--template',
                              '{{range .}}  PR #{{.number}} {{if .isDraft}}draft {{end}}{{.title}} ({{.author.login}}){{"\\n"}}{{end}}'],
                             cwd=repo, capture_output=True, text=True).stdout
        print(prs.rstrip() or '  no open pull request')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
