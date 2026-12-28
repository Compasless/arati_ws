"""A vision command shows what a mission decides; the rest is in competition_config.py, the one file of the pool (2026-12-28)."""
import inspect

import pytest

from arati_planner.missions import competition_config as file
from arati_planner.settings import settled
from arati_planner.vision_dsl import _VisionDSL


@pytest.mark.parametrize('command,most', [('align', 10), ('move', 7)])
def test_a_command_shows_few_settings_and_the_file_holds_the_rest(command, most):
    shown = set(inspect.signature(getattr(_VisionDSL, command)).parameters) - {'self', 'said'}
    held = set(getattr(file, 'VISION_' + command.upper()))
    assert len(shown) <= most and not shown & held, shown & held


def test_the_call_wins_over_the_way_and_the_way_over_the_file():
    assert settled('align', '', {})['err'] == file.ALIGN_ERR_PX
    assert settled('align', 'shot', {})['err'] == file.FINE_ERR_PX
    assert settled('align', 'shot', {'err': 9})['err'] == 9 and settled('align', 'shot', {'err': 9})['lock_on'] is True


def test_the_file_is_read_at_the_call(monkeypatch):
    monkeypatch.setitem(file.VISION_ALIGN, 'gain', 17)
    assert settled('align', '', {})['gain'] == 17


def test_a_word_nobody_knows_is_refused_and_the_right_one_named():
    with pytest.raises(TypeError, match='gain'):
        settled('align', '', {'gian': 3})
    with pytest.raises(ValueError, match='shot'):
        settled('align', 'shoot', {})


def test_every_way_is_made_of_settings_that_exist():
    for name in file.VISION_WAYS:
        settled('align', name, {})
