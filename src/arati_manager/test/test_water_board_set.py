"""The board parameters flown in water are checked, not remembered (measured-bars §124, §129)."""

from arati_manager.bringup_board import _trial_set_verdict, _water_set_verdict
from arati_manager.bringup_grade import PASS, WARN
from arati_manager.water_board_set import TRIAL_SET, WATER_SET


def _float32(x):
    import struct
    return struct.unpack('f', struct.pack('f', x))[0]


def test_the_board_as_flown_passes_even_through_float32():
    level, _, why = _water_set_verdict({k: _float32(v) for k, v in WATER_SET.items()})
    assert level == PASS and '§129' in why


def test_a_changed_gain_is_named_with_the_way_back():
    read = dict(WATER_SET, MOT_SPIN_MIN=0.15)
    level, title, why = _water_set_verdict(read)
    assert level == WARN and 'MOT_SPIN_MIN 0.15 (water 0)' in why and '--param-set' in why
    assert 'DEPTH_P' not in why


def test_a_build_without_the_depth_filter_is_called_out():
    read = dict(WATER_SET, DEPTH_FLTE=None, DEPTH_SLEW=None)
    level, _, why = _water_set_verdict(read)
    assert level == WARN and 'srot #191' in why


def test_an_unread_board_is_not_a_pass():
    level, _, _ = _water_set_verdict({k: None for k in WATER_SET})
    assert level == WARN


def test_the_set_is_the_one_in_the_ledger():
    """Every value here appears in measured-bars §124 or §129, newest first, so the two
    cannot drift apart."""
    import pathlib
    import re
    root = pathlib.Path(__file__).resolve().parents[3]
    text = (root / '.claude/context/measured-bars.md').read_text()
    secs = [text.split(f'## {n}.', 1)[1].split('\n## ', 1)[0] for n in (129, 124)]
    for name, value in WATER_SET.items():
        sec = next((s for s in secs if re.search(rf'`{re.escape(name)}`', s) or name in s), '')
        assert sec, f'{name} is not in measured-bars §124 or §129'
        num = f'{value:g}'
        assert re.search(rf'{re.escape(name)}`?\s+{re.escape(num)}\b', sec), \
            f'{name} {num} is not what the newest section naming it says'


def _trial(**over):
    read = {k: _float32(v) for k, (v, _) in TRIAL_SET.items()}
    read.update(over)
    return read


def test_a_board_on_every_trial_setting_passes_and_never_claims_water():
    level, title, why = _trial_set_verdict(_trial())
    assert level == PASS and 'never flown' in title and 'off' not in why


def test_the_ab_arm_with_the_cascade_off_is_named_not_refused():
    level, _, why = _trial_set_verdict(_trial(DEPTH_SEAT_M=0.0))
    assert level == PASS and 'DEPTH_SEAT_M 0 (trial 0.1)' in why


def test_firmware_without_the_cascade_names_the_pull_request():
    # Two trial settings are left now that the cascade flew; one unanswered names its PR.
    level, _, why = _trial_set_verdict(_trial(DEPTH_SEAT_M=None))
    assert level == WARN and 'srot #210' in why
    level, _, why = _trial_set_verdict(_trial(TURN_HOLD_I=None))
    assert level == WARN and 'srot #211' in why


def test_no_trial_setting_is_also_a_water_setting():
    assert not set(TRIAL_SET) & set(WATER_SET)


def test_a_board_with_an_empty_flash_starts_on_what_swam():
    """The firmware's own table of defaults (docs/parameter-table.md, made from its code) against WATER_SET: a board that is
    erased, or a new one, must be the board of 18 December and not an older tune."""
    import os
    import pathlib
    import re

    import pytest
    from arati_manager.water_board_set import WATER_SET
    around = [pathlib.Path(os.environ['SROT_FW_DIR'])] if os.environ.get('SROT_FW_DIR') else [p / 'Arati_others/srot-control-board' for p in pathlib.Path(__file__).resolve().parents]
    page = next((p / 'docs/parameter-table.md' for p in around if (p / 'docs/parameter-table.md').is_file()), None)
    if page is None:
        pytest.skip('the firmware is not checked out beside this repository')
    has = {m[1]: float(m[2]) for m in re.finditer(r'^\| `(\w+)` \| (-?[\d.]+(?:e-?\d+)?) \|', page.read_text(encoding='utf-8'), re.M)}
    assert len(has) > 100, 'the table was not read'
    assert {k: has.get(k) for k in WATER_SET} == {k: pytest.approx(v, rel=1e-4) for k, v in WATER_SET.items()}
