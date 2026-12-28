"""The days to the competition, right on every day: before it, on it and after."""
import importlib.util
import pathlib
import re
from datetime import date

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('usage_context', ROOT / '.claude/hooks/usage_context.py')
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


@pytest.mark.parametrize('today, says', [
    (date(2026, 12, 28), 'SAUVC 2027 in 58 days (24 February 2027).'),
    (date(2026, 12, 30), 'SAUVC 2027 in 56 days (24 February 2027).'),
    (date(2027, 2, 23), 'SAUVC 2027 in 1 day (24 February 2027).'),
    (date(2027, 2, 24), 'SAUVC 2027 is on: day 1.'),
    (date(2027, 2, 27), 'SAUVC 2027 is on: day 4.'),
    (date(2027, 2, 28), 'SAUVC 2027 is over.'),
])
def test_the_days_left(today, says):
    assert hook.days_left(today) == says


def test_the_site_counts_to_the_same_day():
    for page in ('index.html', 'sauvc.html'):
        assert 'data-days-to="{{ site.data.event.first_day }}"' in (ROOT / 'docs' / page).read_text()
    first = re.search(r'^first_day: (\S+)$', (ROOT / 'docs/_data/event.yml').read_text(), re.M)[1]
    assert f'{date.fromisoformat(first).day} to 27 February 2027' in (ROOT / 'docs/sauvc.html').read_text(), 'the words beside it'
