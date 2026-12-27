"""The public scorecard shows the model that flies, exactly once, lit and first; the rows are one per model.

It reads the committed public copy (docs/galena/data), which galena/publish.py writes from the exam's scores. A flying model
that is missing from the scorecard, or shown twice, is a wrong picture of what the vehicle is: this test says so.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'docs/galena/data'


def load(name: str):
    return json.loads((DATA / name).read_text())


def test_the_flying_model_is_on_the_scorecard_exactly_once() -> None:
    rows = load('exam.json')['rows']
    flying = [r for r in rows if r['shipped']]
    assert len(flying) == 1, f'the flying model must be on the exam exactly once, found {len(flying)}'


def test_the_flying_model_is_the_card_that_flies() -> None:
    cards = load('cards.json')['cards']
    asked = [c for c in cards if c.get('asked')]
    assert len(asked) == 1, 'one card flies'
    row = next(r for r in load('exam.json')['rows'] if r['shipped'])
    assert row['words'] == asked[0]['words'] and row['net'] == asked[0]['net'], 'the lit row is the card that flies'


def test_one_row_a_model_and_the_flying_one_comes_first() -> None:
    rows = load('exam.json')['rows']
    names = [r['name'] for r in rows]
    assert len(names) == len(set(names)), 'one row a model'
    assert rows[0]['shipped'], 'the flying model is the first row, lit'
    scores = [r['ap'] for r in rows[1:]]
    assert scores == sorted(scores, reverse=True), 'the rest are by score'
