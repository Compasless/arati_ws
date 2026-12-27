"""`arati.go_to('gate')` with a detector that says 'final_gate' (dsl_heading.named)."""
import types

import pytest

from arati_planner import dsl_heading
from arati_planner.dsl_heading import is_called

SAYS = {'final_gate', 'qual_gate', 'flare_red', 'flare_yellow', 'flare_blue', 'flare', 'orange_flare', 'drum_red', 'drum_blue', 'drum', 'ball'}


@pytest.mark.parametrize('asked, called', [
    ('gate', 'final_gate'), ('qual_gate', 'qual_gate'), ('flare_red', 'flare_red'), ('drum', 'drum'), ('shark', 'shark')])
def test_a_plain_name_is_the_detectors_own(asked, called):
    assert is_called(asked, SAYS) == called


def test_a_flare_is_never_the_orange_one():
    assert is_called('flare', SAYS) == 'flare' and is_called('flare', SAYS - {'flare'}) == 'flare'


def test_it_is_said_once_and_asked_again_until_a_detector_has_spoken():
    said, known = [], [None]
    mission = next(c for c in vars(dsl_heading).values() if isinstance(c, type) and hasattr(c, 'named'))
    m = types.SimpleNamespace(camera='forward', log=types.SimpleNamespace(info=said.append), model_classes=lambda _c: known[0])
    assert mission.named(m, 'Gate') == 'gate' and not said
    known[0] = SAYS
    assert [mission.named(m, 'gate') for _ in range(3)] == ['final_gate'] * 3 and len(said) == 1
