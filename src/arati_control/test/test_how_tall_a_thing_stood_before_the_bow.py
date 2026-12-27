"""`Teller.tallest`: the most of the picture a name filled since some moment, which says a pole was there to be hit."""
import pytest

from arati_control.seen import Teller


def test_the_tallest_since_then_and_nothing_older():
    t = Teller()
    for k, h in enumerate((100, 300, 700, 650, 90)):
        t.looked([('Flare_Red ', 640, 360, 20, h, 0.8), ('drum_red', 100, 600, 80, 60, 0.7)], 720.0, 10.0 + k)
    assert t.tallest('flare_red', 10.0) == pytest.approx(700 / 720)
    assert t.tallest('flare_red', 13.5) == pytest.approx(90 / 720)
    assert t.tallest('flare_red', 20.0) == 0.0 and t.tallest('flare_blue', 0.0) == 0.0
    t.looked([('flare_red', 640, 360, 20, 900, 0.8)], 0.0, 15.0)            # a picture of no size says nothing
    t.looked([('flare_red', 640, 360, 20, 900, 0.8)], 720.0, 16.0)
    assert t.tallest('flare_red', 15.0) == 1.0
