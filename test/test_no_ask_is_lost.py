"""`.claude/hooks/asks.py`: every word of the owner is written down, nothing ends unsorted, and nothing closes without its proof."""
import json
import pathlib
import subprocess
import sys

import pytest

HOOK = pathlib.Path(__file__).resolve().parents[1] / '.claude/hooks/asks.py'


@pytest.fixture
def desk(tmp_path):
    subprocess.run(['git', 'init', '-q'], cwd=tmp_path, check=True)
    (tmp_path / 'bin').mkdir()
    bd = tmp_path / 'bin/bd'                     # the tracker: says what it was asked, and gives one open task
    bd.write_text('#!/bin/sh\necho "$@" >> "$(dirname "$0")/said"\ncase $1 in create) echo "Created issue: arati-new1";; list) echo \'[{"id":"arati-old1","title":"Tight gates","priority":0}]\';; esac\n')
    bd.chmod(0o755)

    gh = tmp_path / 'bin/gh'                     # GitHub: 945 is merged, everything else is open
    gh.write_text('#!/bin/sh\n[ "$3" = 945 ] && echo MERGED || echo OPEN\n')
    gh.chmod(0o755)

    def run(*args, event=None):
        return subprocess.run([sys.executable, str(HOOK), *args], input=json.dumps(event) if event is not None else None, text=True, capture_output=True, cwd=tmp_path,
                              env={'CLAUDE_PROJECT_DIR': str(tmp_path), 'PATH': f'{tmp_path}/bin:/usr/bin:/bin'})
    run.at = tmp_path
    run.told = lambda words: json.loads(run('prompt', event={'prompt': words}).stdout or '{}').get('hookSpecificOutput', {}).get('additionalContext', '')
    return run


def test_a_turn_does_not_end_before_the_words_are_sorted(desk):
    assert 'ask #1' in desk.told('fix the wobble at the gate')
    book = (desk.at / '.agent/asks.jsonl').read_text()
    assert 'fix the wobble at the gate' in book
    said = json.loads(desk('stop', event={}).stdout)
    assert said['decision'] == 'block' and '#1' in said['reason']
    assert desk('stop', event={'stop_hook_active': True}).stdout == '', 'once, or it would never end'
    desk('sort', '1', '--to', 'arati-old1')
    assert desk('stop', event={}).stdout == '' and (desk.at / '.agent/asks.jsonl').read_text().startswith(book), 'added to, never rewritten'


def test_an_ask_that_needs_no_task_says_why(desk):
    desk.told('go ahead with it')
    assert desk('sort', '1').returncode != 0
    assert desk('sort', '1', '--nothing', 'a go-ahead').returncode == 0 and desk('stop', event={}).stdout == ''


@pytest.mark.parametrize('noise', ['<task-notification>x done</task-notification>', '[SYSTEM NOTIFICATION - NOT USER INPUT] it ended', 'Tool loaded.', 'ok'])
def test_what_no_person_wrote_is_not_an_ask(desk, noise):
    assert desk.told(noise) == '' and not (desk.at / '.agent/asks.jsonl').exists()


def test_every_wish_of_a_long_message_is_counted(desk):
    assert '4 wishes' in desk.told('land the gate also check the site and make the film. Did it merge?')
    assert 'wishes' not in desk.told('land the gate work today')


def test_what_was_asked_before_is_put_beside_it(desk):
    for words in ('octave should check the mathematics', 'paint the site in red', 'fly the finals tonight'):
        desk.told(words)
    assert 'octave should check' in desk.told('I asked for octave mathematics, where is it')
    assert 'asked before' not in desk.told('octave mathematics')


def test_research_is_wide_or_the_ask_stays_open(desk):
    assert '`research`' in desk.told('do resrach on tight gate passes')
    note = desk.at / 'note.md'
    lines = [f'- {p}: "words {k}" -> read' for k in range(4) for p in ('github', 'papers', 'teams', 'docs', 'community')]
    note.write_text('\n'.join(lines[:-1]) + '\n## What came of it\nbuilt\n')
    assert desk('sort', '1', '--to', 'arati-old1', '--research', str(note)).returncode != 0, '19 are not 20'
    note.write_text('\n'.join(lines) + '\n## What came of it\n\n')
    assert desk('sort', '1', '--to', 'arati-old1', '--research', str(note)).returncode != 0, 'and something has to come of it'
    note.write_text('\n'.join(lines) + '\n## What came of it\nmeasured, ledger 205\n')
    assert desk('sort', '1', '--to', 'arati-old1', '--research', str(note)).returncode == 0


def test_a_task_closes_with_a_proof_one_can_open(desk):
    assert desk('close', 'arati-old1', '--proof', 'done, works great').returncode != 0
    assert desk('close', 'arati-old1', '--proof', 'ledger 999').returncode != 0
    assert desk('close', 'arati-old1', '--proof', '#946').returncode != 0, 'open is not merged'
    assert desk('close', 'arati-old1', '--proof', '/usr/bin').returncode != 0, 'a path is no proof'
    assert desk('close', 'arati-old1', '--proof', '#945').returncode == 0
    assert desk('close', 'arati-old1', '--not', 'measured, no better').returncode == 0


def test_after_a_cut_everything_open_comes_back(desk):
    desk.told('fly the slope again')
    (desk.at / '.agent/LANDING.md').write_text('| 1 | the floor | wt-floor | tests pass | a flight | main |\n| 2 | the square | #945 | MERGED | | |\n')
    said = json.loads(desk('start', event={}).stdout)['hookSpecificOutput']['additionalContext']
    assert 'fly the slope again' in said and 'Tight gates' in said and 'the floor' in said and 'the square' not in said


def test_a_broken_line_loses_no_words(desk):
    (desk.at / '.agent').mkdir()
    (desk.at / '.agent/asks.jsonl').write_text('not json\n')
    got = desk('prompt', event={'prompt': 'do the thing now'})
    assert got.returncode == 0 and 'asks.py' in got.stderr and 'do the thing now' in (desk.at / '.agent/asks.jsonl').read_text()


def test_a_go_ahead_blocks_nothing_and_a_wish_behind_it_does(desk):
    assert desk.told('okay thanks, go on please') == '' and desk('stop', event={}).stdout == ''
    assert 'ask #2' in desk.told('okay go on and make the film')


def test_the_owners_last_words_survive_a_cut_unchanged(desk):
    desk.told('make 0.43 m tighter ' + 'and so on ' * 200 + 'also film it from two sides')
    kept = desk('keep', event={}).stdout
    started = json.loads(desk('start', event={}).stdout)['hookSpecificOutput']['additionalContext']
    for said in (kept, started):
        assert 'make 0.43 m tighter' in said and 'also film it from two sides' in said and len(said) < 4000


def test_a_tracker_that_cannot_be_read_is_said_aloud(desk):
    (desk.at / 'bin/bd').write_text('#!/bin/sh\necho broken >&2; exit 1\n')
    assert 'WARNING' in json.loads(desk('start', event={}).stdout)['hookSpecificOutput']['additionalContext']


def test_how_often_it_was_asked_again_is_counted(desk):
    desk.told('fix the gate for good')
    desk.told('I asked you to fix the gate')
    assert '2 messages    1 ( 50%) say again' in desk('count').stdout
