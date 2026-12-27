"""Where a film's proposed boxes come in, from any method: one function, one shape.

    propose(film: pathlib.Path, every: int, model: str) -> dict[str, list[[cls, x0, y0, x1, y1]]]

The key is the picture's file name; the boxes are shares of the picture (0 to 1), class numbers as the set's data.yaml names them.
Today the one proposer wired here is the detector in eyes.py, through serve.py's harvest. The labelling method worker
(branch feat/labels-that-hold: day.py, zero_shot.py, study_labelling.py) will supply its own function with the same shape
and be added to PROPOSERS below; nothing else changes. A proposer not listed here is not run, and is not reachable from the page.
"""
from __future__ import annotations

import pathlib


def from_detector(film: pathlib.Path, every: int, model: str) -> dict:
    """What the detector sees. Delegates to the harvest that serve.py already runs (eyes.py --harvest)."""
    raise NotImplementedError('use serve.py harvest: the detector runs in eyes.py with the card')


PROPOSERS = {'detector': from_detector}


def propose(method: str, film: pathlib.Path, every: int, model: str) -> dict:
    """The boxes of every picture of a film, by the named method. KeyError for a method that is not listed."""
    return PROPOSERS[method](film, every, model)
