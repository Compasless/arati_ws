"""docs/galena is made from the app and the ledger by galena/publish.py, and is what they say today: nobody edits it by hand."""
import json
import pathlib
import subprocess
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'galena'))


def test_it_is_up_to_date():
    said = subprocess.run([sys.executable, str(ROOT / 'galena/publish.py'), '--check'], capture_output=True, text=True, timeout=120)
    assert said.returncode == 0, f'{said.stdout[-600:]}{said.stderr[-300:]}\nrun: python3 galena/publish.py'


def test_an_address_of_ours_stops_it(monkeypatch):
    import publish
    monkeypatch.setattr(publish.store, 'hailo', lambda: {'steps': ['read /home/somebody/films']})
    with pytest.raises(SystemExit, match='stays with us'):
        publish.pages()


def test_everyone_whose_pictures_we_use_is_thanked_in_public():
    """The owner asked for it, and most of the licences do: each set by others with its team, its own page and its licence, and never where it lies with us."""
    shown = json.loads((ROOT / 'docs/galena/data/credits.json').read_text())
    ours = yaml.safe_load((ROOT / 'galena/credits.yaml').read_text())
    assert {c['link'] for c in ours.values() if c.get('link')} == {c['link'] for c in shown}
    assert all(c['team'] and c['name'] and c['licence'] and set(c) == {'team', 'on', 'name', 'link', 'licence'} for c in shown)
    assert all(c['team'].startswith('ours') for c in ours.values() if not c.get('link')), 'a set of others without a link to its page'
    uncredited = set(yaml.safe_load((ROOT / 'galena/sources.yaml').read_text())) - set(ours)
    assert not uncredited, f'run galena/credit.py: {sorted(uncredited)}'
