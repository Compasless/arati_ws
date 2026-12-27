"""`find_flares` cries a flare in 65 of 100 real pictures of empty water (ledger 229): nobody gets it without asking for it."""
import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parents[2]


def test_nothing_switches_it_on():
    setup = (SRC / 'arati_vision/arati_vision/detector_setup.py').read_text()
    assert re.search(r"declare_parameter\('find_flares',\s+False\)", setup)
    asked = [str(p.relative_to(SRC)) for p in SRC.rglob('*') if p.suffix in ('.py', '.yaml') and '/test/' not in str(p) and '/launch/' in str(p)
             and 'find_flares' in p.read_text(errors='ignore')]
    assert not asked, asked
