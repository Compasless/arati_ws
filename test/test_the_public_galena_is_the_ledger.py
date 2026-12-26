"""docs/galena is made from the app and the ledger by galena/publish.py, and is what they say today: nobody edits it by hand."""
import pathlib
import subprocess
import sys

import pytest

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
