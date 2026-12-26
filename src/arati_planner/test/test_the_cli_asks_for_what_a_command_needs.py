"""`arati follow --way drawn` was refused for want of a depth that the command's own row calls optional (2026-12-27)."""
import pytest

from arati_control import COMMANDS
from arati_planner.cli import _build_parser, _fields_from_args


def test_a_line_needs_its_way_and_nothing_else():
    args = _build_parser().parse_args(['follow', '--way', '3,0 5,2'])
    assert _fields_from_args('follow', args)['way'] == '3,0 5,2' and 'target' not in _fields_from_args('follow', args)
    with pytest.raises(SystemExit):
        _build_parser().parse_args(['follow'])


def test_what_a_row_calls_required_is_asked_for():
    for name, spec in COMMANDS.items():
        for field in spec.get('required', []):
            if field not in spec['defaults']:
                with pytest.raises(SystemExit):
                    _build_parser().parse_args([name])
                break
