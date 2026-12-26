"""Galena is Arati's ledger: every measurement is in it, on a front, with what became of it. New ones are files in galena/ledger/entries.

It was not so at first: the app listed measured-bars.md and guessed the subject of each entry from its words. Whole fronts could not be found (owner, 2026-12-26).
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'galena'))
import ledger  # noqa: E402


def test_nothing_in_the_ledger_is_wrong():
    assert ledger.check() == []


def test_every_section_of_the_first_book_has_its_line_and_the_book_is_closed():
    sections = re.findall(r'(?m)^## (.+)$', ledger.FIRST.read_text())
    first = [e for e in ledger.read()['entries'] if e['file'] == 'measured-bars.md']
    assert len(first) == len(sections) == 224, 'measured-bars.md is closed: write a new entry with `galena/ledger.py new FRONT "what was found"`'


def test_a_front_without_entries_or_a_number_without_its_source_is_found(tmp_path, monkeypatch):
    broken = ledger.FRONTS.read_text().replace('ref: 185', 'ref: 9999', 1)
    assert 'ref: 9999' in broken
    (tmp_path / 'fronts.yaml').write_text(broken)
    monkeypatch.setattr(ledger, 'FRONTS', tmp_path / 'fronts.yaml')
    assert any('there is no entry 9999' in w for w in ledger.check())


def test_a_number_used_twice_opens_its_own_page():
    assert 'Phase correlation' in ledger.entry('28')['title'] and 'XFeat' in ledger.entry('28b')['title']


def test_every_revision_of_the_firmware_up_to_the_boards_newest_has_a_line():
    said = {r['n'] for r in ledger.read()['revisions']}
    protocol = (ROOT / 'src/arati_control/arati_control/fc/srot_protocol.py').read_text()
    newest = int(re.search(r'(?m)^FW_BEHAVIOUR_REV\s*=\s*(\d+)', protocol)[1])
    assert set(range(10, newest + 1)) <= said, f'galena/ledger/firmware.yaml says nothing of {sorted(set(range(10, newest + 1)) - said)}'
