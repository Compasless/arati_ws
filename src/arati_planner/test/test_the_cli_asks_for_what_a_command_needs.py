"""`arati follow --way drawn` was refused for want of a depth that the command's own row calls optional (2026-12-27)."""
import pytest

from arati_control import COMMANDS
from arati_planner.cli import WAYS, _build_parser, _fields_from_args


def test_a_line_needs_its_way_and_nothing_else():
    args = _build_parser().parse_args(['follow', '--way', '3,0 5,2'])
    assert _fields_from_args('follow', args)['way'] == '3,0 5,2' and 'target' not in _fields_from_args('follow', args)
    with pytest.raises(SystemExit):
        _build_parser().parse_args(['follow'])


def test_what_a_row_calls_required_is_asked_for():
    for name, spec in COMMANDS.items():
        for field in spec.get('required', []):
            if field not in spec['defaults'] and name not in WAYS:       # a way is asked for in seconds, metres or cm, below
                with pytest.raises(SystemExit):
                    _build_parser().parse_args([name])
                break


@pytest.mark.parametrize('line, sends', [
    ('move_forward --metres 2.5', ('move_distance', 2.5, 'surge')), ('move_left --cm 15', ('move_distance', -0.15, 'sway')),
    ('move_back --cm 40', ('move_distance', -0.4, 'surge')), ('move_right --seconds 2', None), ('move_right --duration 2', None),
])
def test_a_move_is_told_in_seconds_metres_or_cm(line, sends):
    from arati_planner import cli
    parser = cli._build_parser()
    args = parser.parse_args(line.split())
    got = cli.by_distance(parser, args.cmd, args)
    assert got is None and args.duration == 2.0 if sends is None else (got[0], pytest.approx(got[1]['target']), got[1]['target_name']) == sends


@pytest.mark.parametrize('line', ['move_forward', 'move_forward --metres 1 --cm 3', 'move_forward --cm -3'])
def test_and_only_in_one_of_them(line):
    from arati_planner import cli
    parser = cli._build_parser()
    args = parser.parse_args(line.split())
    with pytest.raises(SystemExit):
        cli.by_distance(parser, args.cmd, args)
