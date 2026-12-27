#!/usr/bin/env python3
"""No word of the owner is lost: every prompt is written down, sorted into tasks, and a task that was asked for closes only with its proof.

    asks.py                                   what is not sorted, and what was asked for and is still open
    asks.py show 12                           the words of ask 12
    asks.py add 12 "title" --accept "..."     a new task out of ask 12
    asks.py sort 12 --to arati-ab1,arati-cd2  ask 12 is in these tasks
    asks.py sort 12 --nothing "why"           ask 12 needs no task: answered, a go-ahead, taken back
    asks.py close arati-ab1 --proof "..."     done: #PR, `ledger N` or a file that exists; or --not "why" when it was looked into and left

From April to December 2026 the owner wrote 3 611 messages on 99 days: 'finish, continue' on 88 of them, 'look and verify' and 'best, not shallow' on
83, 'research' on 82 (26 with a number of searches), 'land it' on 73, 'I asked, again, still' on 60; on 73 days many wishes came in one message. As hooks: `prompt` (UserPromptSubmit) keeps the words and says what waits; `stop` (Stop)
sends a turn back once while an ask is not sorted; `start` (SessionStart, also after a summary) brings back what a cut context forgets: the asks, the open
tasks out of them, the owner's last words, the rows of `.agent/LANDING.md` that are not merged, and commits no other machine has; `keep` (PreCompact) tells
the summary which words it may not change. The words stay on this machine, in `.agent/asks.jsonl`, which git ignores. Tasks are beads with
the label `asked`. An ask that wants research needs a note of it (skill `research`) with WIDTH searches over PLACES.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import time

WIDTH = 20
PLACES = {'github': 'code: GitHub, GitLab', 'papers': 'papers and their citations', 'teams': 'winners and rivals: SAUVC, RoboSub, their reports and repositories',
          'docs': 'data sheets, official documents', 'community': 'forums, blogs, ROS Discourse, Reddit, videos'}
RESEARCH = re.compile(r're?s+e?a?r+[ae]*c?h|\bsota\b|state of the art|s+e?a?r?ch+es|breakth?r?ough', re.I)
AGAIN = re.compile(r"\b(i|we) (already |have )?(asked|told|said)|\bagain\b|\bstill\b|\b(for|don.?t for)get|\byou (didn.?t|did not|missed)", re.I)
WISH = re.compile(r'\balso\b|\band (make|fix|add|see|check|test|find|do|use|get|finish|land|push|show|tell)\b|[?]|(?:^|\n) ?(?:\d+[.)]|[-*]) ', re.I)
GO_AHEAD = re.compile(r"[\s.!,]*((ok(ay)?|yes|yep|thanks?( you)?|thx|go( on| ahead)?|continue|keep going|and|please|now|good|great|nice|do it)[\s.!,]*)+", re.I)
NOT_THE_OWNER = ('<task-notification', '[SYSTEM NOTIFICATION', 'Tool loaded', '[Image', '<bash-', '<local-command', '<command-name>/model', '<command-name>/login',
                 '<command-name>/effort', '<command-name>/compact', '[Request interrupted', 'Stop hook', 'Caveat', 'Goal check')


def home() -> pathlib.Path:
    """The main checkout: every worktree writes into one book."""
    root = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    got = subprocess.run(['git', '-C', root, 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True, timeout=5)
    return pathlib.Path(got.stdout.strip()).parent if got.returncode == 0 and got.stdout.strip() else pathlib.Path(root)


def book() -> pathlib.Path:
    return home() / '.agent/asks.jsonl'


def read() -> list:
    """Every ask, with what was said of it later laid over it."""
    asks = {}
    if book().exists():
        for row in book().read_text().splitlines():
            try:
                row = json.loads(row)
                asks.setdefault(row['n'], {}).update(row)
            except (ValueError, KeyError, TypeError):       # a line cut short by a crash: the others stand, and the new words are kept
                print('asks.py: a line of .agent/asks.jsonl cannot be read', file=sys.stderr)
    return [asks[n] for n in sorted(asks)]


def write(row: dict) -> None:
    book().parent.mkdir(exist_ok=True)
    with book().open('a') as f:                 # one line added, never one changed: two sessions may write at once
        f.write(json.dumps(row, ensure_ascii=False) + '\n')


def owners(prompt: str) -> str:
    """The owner's words in a prompt, '' when it holds none."""
    words = re.sub(r'<system-reminder>.*?</system-reminder>', '', prompt, flags=re.S).strip()
    return '' if len(words) < 8 or words.startswith(NOT_THE_OWNER) else words


def waiting(asks: list) -> list:
    return [a for a in asks if not a.get('sorted')]


def short(a: dict) -> str:
    return f'#{a["n"]} "{" ".join(a["words"].split())[:90]}"'


def like(words: str, asks: list, most: int = 3) -> list:
    """Earlier asks that share the most of this one's rarer words."""
    said = [(a, set(re.findall(r'[a-z]{4,}', a['words'].lower()))) for a in asks]
    often = {}
    for _, w in said:
        for x in w:
            often[x] = often.get(x, 0) + 1
    mine = {w for w in re.findall(r'[a-z]{4,}', words.lower()) if often.get(w, 0) <= max(3, len(asks) // 20)}
    score = sorted(((sum(1.0 / often[x] for x in mine & w), a['n'], a) for a, w in said if len(mine & w) >= 2), key=lambda s: s[:2], reverse=True)
    return [a for _, _, a in score[:most]]


def hook_prompt(event: dict) -> str:
    asks, words = read(), owners(event.get('prompt') or '')
    if not words:
        return ''
    n = max((a['n'] for a in asks), default=0) + 1
    wide = bool(RESEARCH.search(words))
    write({'n': n, 'at': time.strftime('%Y-%m-%d %H:%M'), 'words': words, 'research': wide, **({'sorted': 'nothing: a go-ahead'} if GO_AHEAD.fullmatch(words) else {})})
    if GO_AHEAD.fullmatch(words):
        return ''
    left = waiting(asks)
    out = [f'This is ask #{n}, written down word for word. Before the turn ends, sort it: `python3 .claude/hooks/asks.py add {n} "title" --accept "..."`, '
           f'`sort {n} --to BEADS` or `sort {n} --nothing "why"`; one task for each thing asked.']
    if (many := len(WISH.findall(words))) >= 2:
        out.append(f'It holds about {many + 1} wishes: go through it to its last word, one task or answer for each.')
    if AGAIN.search(words) and (old := like(words, asks)):
        out.append('The owner says it was asked before. The nearest earlier asks: ' + '; '.join(f'{short(a)} ({a["at"][:10]}: {str(a.get("sorted", "not sorted"))[:60]})' for a in old)
                   + '. Say what came of each, with its proof, or finish it now.')
    if left:
        out.append(f'{len(left)} earlier not sorted: ' + '; '.join(short(a) for a in left[-3:]) + '.')
    if wide:
        out.append(f'It wants research: use the skill `research` (at least {WIDTH} searches over {", ".join(PLACES)}, read in full, a note with what came of it).')
    return ' '.join(out)


def hook_stop(event: dict) -> str:
    left = [] if event.get('stop_hook_active') else waiting(read())
    return '' if not left else (f'{len(left)} of the owner\'s asks not sorted into tasks: ' + '; '.join(short(a) for a in left[:5])
                                + '. Sort each with .claude/hooks/asks.py (add, sort --to, sort --nothing), then end.')


def tasks() -> list:
    """The open tasks that come from an ask, the most urgent first."""
    said = bd('list', '--status', 'open', '--label', 'asked', '--limit', '0', '--json')
    return sorted(json.loads(said[said.index('['):] if '[' in said else '[]'), key=lambda r: (r['priority'], r['id']))


def last_words(asks: list, most: int = 3, long: int = 700) -> list:
    """The owner's last asks as they were written: a summary changes words, and the end of a long message is where wishes were lost."""
    return [f'#{a["n"]} ({a["at"]}, {str(a.get("sorted", "not sorted"))[:40]}): ' + (w if len(w := ' '.join(a['words'].split())) <= long
            else f'{w[:long * 2 // 3]} [...] {w[-long // 3:]} (whole: asks.py show {a["n"]})') for a in asks if not str(a.get('sorted', '')).startswith('before')][-most:]


def only_here() -> str:
    """Branches with commits that no remote has: a dead disk would take them."""
    got = subprocess.run(['git', '-C', str(home()), 'log', '--branches', '--not', '--remotes', '--no-walk=unsorted', '--format=%S', '--simplify-by-decoration'],
                         capture_output=True, text=True, timeout=10).stdout.split()
    return ', '.join(sorted({b.removeprefix('refs/heads/') for b in got}))


def hook_start(_event: dict) -> str:
    asks, board = read(), home() / '.agent/LANDING.md'
    left = waiting(asks)
    out = [f'What the owner asked for (.claude/hooks/asks.py): {len(left)} asks not sorted' + ''.join('; ' + short(a) for a in left[:6]) + '.']
    try:
        rows = tasks()
        out.append(f'{len(rows)} asked for and open, the first: ' + '; '.join(f'{r["id"]} {r["title"][:70]}' for r in rows[:12]) + '.')
    except (Exception, SystemExit) as e:        # nothing said would read as nothing open
        out.append(f'WARNING: the open tasks could not be read ({str(e)[:160]}): run `bd list --label asked` before saying what is left.')
    if last := last_words(asks):
        out += ['The owner\'s last words, unchanged:', *last]
    if board.exists():
        out += ['Not merged yet (.agent/LANDING.md):', *(' '.join(line.split())[:220] for line in board.read_text().splitlines()
                                                         if re.match(r'\| \d+ \|', line) and 'MERGED' not in line)]
    if here := only_here():
        out.append(f'Commits that exist only on this machine, in branches: {here}. Push them or say why not.')
    out.append('Also on disk and to be read before work goes on: .agent/HANDOFF.md, .agent/HELPERS.md (every subagent reads it first).')
    return '\n'.join(out)


def hook_keep(_event: dict) -> str:
    return '\n'.join(['Copy these words of the owner into the summary unchanged, each with its number, and say for each what was done and what is not:', *last_words(read(), most=6),
                      'Keep as well, exactly: numbers with what they were measured on; which branch, pull request and running job each piece of work is in; what was '
                      'retracted; what each helper was told. Never write "done" for something that is not merged or not seen.'])


def count() -> str:
    """Does it help? By week: messages, how many say 'again, still, I asked', and how long the tasks that came of them stayed open."""
    weeks = {}
    for a in read():
        w = weeks.setdefault(time.strftime('%G week %V', time.strptime(a['at'][:10], '%Y-%m-%d')), [0, 0, 0])
        w[0], w[1], w[2] = w[0] + 1, w[1] + bool(AGAIN.search(a['words'])), w[2] + (not a.get('sorted'))
    return '\n'.join(f'{w}  {n:4d} messages  {again:3d} ({again / n:4.0%}) say again  {left} not sorted' for w, (n, again, left) in sorted(weeks.items()))


def research_note(path: str) -> str:
    """'' when the note is wide enough, else what it lacks."""
    f = pathlib.Path(path)
    if not f.exists():
        return f'{path} does not exist'
    said = re.findall(r'^- (\w+): .+', f.read_text(), flags=re.M)
    lacks = [p for p in PLACES if p not in said]
    if sum(s in PLACES for s in said) < WIDTH or lacks:
        return f'{sum(s in PLACES for s in said)} of {WIDTH} searches' + (f', nowhere looked: {", ".join(lacks)}' if lacks else '')
    return '' if re.search(r'^## What came of it\n+\S', f.read_text(), flags=re.M) else 'nothing under "## What came of it"'


def bd(*args) -> str:
    got = subprocess.run(['bd', *args], cwd=home(), capture_output=True, text=True, timeout=60)
    if got.returncode:
        raise SystemExit(f'bd {args[0]}: {got.stderr.strip() or got.stdout.strip()}')
    return got.stdout


def proof_lacks(proof: str) -> str:
    """'' when the proof names something finished that one can open: a merged pull request, a ledger entry, a file of the project."""
    for repo, n in re.findall(r'([\w-]*)#(\d+)', proof):
        got = subprocess.run(['gh', 'pr', 'view', n, *(['-R', f'Compasless/{repo}'] if repo else []), '--json', 'state', '-q', '.state'], cwd=home(), capture_output=True, text=True, timeout=40)
        if got.stdout.strip() != 'MERGED':
            return f'{repo}#{n} is {got.stdout.strip().lower() or "not to be read"}, not merged'
    for n in re.findall(r'ledger (\d+)', proof):
        if int(n) > 182 and not list((home() / 'galena/ledger/entries').glob(f'{n}-*.md')):
            return f'there is no ledger entry {n} on main'
    files = [w for w in re.findall(r'[\w.-]+(?:/[\w.-]+)+', proof) if (home() / w).is_file()]
    return '' if files or re.search(r'#\d+|ledger \d+', proof) else 'name a merged pull request (#945, arati_sim#25), a ledger entry (ledger 205) or a file of this project'


def main() -> int:
    if sys.argv[1:] in (['prompt'], ['stop'], ['start'], ['keep']):
        try:
            event = json.load(sys.stdin)
            said = {'prompt': hook_prompt, 'stop': hook_stop, 'start': hook_start, 'keep': hook_keep}[sys.argv[1]](event)
        except (Exception, SystemExit) as e:    # a hook that breaks must not stop the owner's words
            print(f'asks.py: {type(e).__name__}: {e}', file=sys.stderr)
            return 0
        if said and sys.argv[1] == 'keep':
            print(said)                          # plain words on this event are the summary's instructions
        elif said:
            event_name = {'prompt': 'UserPromptSubmit', 'start': 'SessionStart'}.get(sys.argv[1])
            json.dump({'hookSpecificOutput': {'hookEventName': event_name, 'additionalContext': said}} if event_name
                      else {'decision': 'block', 'reason': said}, sys.stdout)
        return 0
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    do = p.add_subparsers(dest='do')
    do.add_parser('show').add_argument('n', type=int)
    do.add_parser('count', help='by week: how often something had to be asked again')
    add = do.add_parser('add')
    add.add_argument('n', type=int)
    add.add_argument('title')
    add.add_argument('--accept', required=True)
    add.add_argument('--priority', default='1')
    put = do.add_parser('sort')
    put.add_argument('n', type=int)
    put.add_argument('--to')
    put.add_argument('--nothing')
    put.add_argument('--research', help='the note of the research it asked for')
    put.add_argument('--no-research', help='why it needs none')
    end = do.add_parser('close')
    end.add_argument('bead')
    end.add_argument('--proof')
    end.add_argument('--not', dest='left', help='looked into and left out: why')
    a = p.parse_args()
    asks = {k['n']: k for k in read()}
    if a.do in ('show', 'add', 'sort') and a.n not in asks:
        raise SystemExit(f'no ask {a.n}')
    if a.do == 'count':
        print(count())
    elif a.do == 'show':
        print(asks[a.n]['at'], asks[a.n].get('sorted', 'not sorted'), '\n' + asks[a.n]['words'])
    elif a.do == 'add':
        made = bd('create', a.title, '-t', 'task', '-p', a.priority, '-l', 'asked', '--acceptance', a.accept,
                  '-d', f'Asked {asks[a.n]["at"]} (ask {a.n}): {asks[a.n]["words"][:1500]}')
        bead = re.search(r'arati-[\w.]+', made)[0]
        write({'n': a.n, 'to': [*asks[a.n].get('to', []), bead], 'sorted': 'tasks'})
        print(bead)
    elif a.do == 'sort':
        if bool(a.to) == bool(a.nothing):
            raise SystemExit('either --to BEADS or --nothing WHY')
        if a.to and asks[a.n].get('research') and not a.no_research:
            lacks = research_note(a.research) if a.research else 'no note given (--research FILE), and no reason (--no-research WHY)'
            if lacks and not a.research:
                print(f'research was asked for: {lacks}. Its tasks stay open until there is one.')
            elif lacks:
                raise SystemExit(f'the research note is not wide enough: {lacks}')
        for bead in (a.to or '').split(',') if a.to else []:
            bd('update', bead.strip(), '--add-label', 'asked')
        write({'n': a.n, 'sorted': 'tasks' if a.to else f'nothing: {a.nothing}', **({'to': [*asks[a.n].get('to', []), *a.to.split(',')]} if a.to else {}),
               **({'note': a.research} if a.research else {})})
    elif a.do == 'close':
        if bool(a.proof) == bool(a.left):
            raise SystemExit('either --proof or --not')
        if a.proof and (lacks := proof_lacks(a.proof)):
            raise SystemExit(f'no proof: {lacks}')
        bd('close', a.bead, '--reason', a.proof or f'Looked into and left out: {a.left}')
        print(f'{a.bead} closed')
    else:
        left = waiting(list(asks.values()))
        print(f'{len(asks)} asks, {len(left)} not sorted' + ''.join('\n  ' + short(k) for k in left))
        rows = tasks()
        print(f'{len(rows)} asked for and open' + ''.join(f'\n  {r["id"]:14s} P{r["priority"]} {r["title"][:100]}' for r in rows))
    return 0


if __name__ == '__main__':
    sys.exit(main())
