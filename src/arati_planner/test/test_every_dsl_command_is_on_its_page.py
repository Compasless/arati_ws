"""What a mission may call is written down: every public command of `arati` and `arati.vision` stands on the DSL's page as `name(`, and nothing else does."""
import inspect
import pathlib
import re

import pytest

pytest.importorskip('rclpy')
from arati_planner.arati_dsl import AratiMission as DSL  # noqa: E402
from arati_planner.vision_dsl import _VisionDSL as Vision  # noqa: E402

PAGE = next(p for p in (q / '.claude/context/missions/client-and-dsl-api.md' for q in pathlib.Path(__file__).resolve().parents) if p.exists()).read_text()
# Public to our own modules and not meant for a mission, each with who calls it.
OURS = {
    'active_models': 'dsl_detector, after a switch', 'focal_px': 'dsl_position, for a range', 'hfov_water_deg': 'dsl_position, for a bearing', 'image_width': 'dsl_position, for a bearing',
    'named': 'go_to, search and the vision commands, for a plain name', 'tell_detections': 'the search, during a move', 'stop_telling': 'the search', 'turn_until_whole': 'the vision commands',
}


def commands(cls):
    return {n for n, f in inspect.getmembers(cls) if not n.startswith('_') and callable(f) and not inspect.isclass(f)}


def test_every_command_of_arati_is_on_the_page():
    missing = sorted(n for n in commands(DSL) if not re.search(rf'`{n}\(', PAGE) and n not in OURS)
    assert not missing, missing


def test_every_command_of_arati_vision_is_on_the_page():
    missing = sorted(n for n in commands(Vision) if not re.search(rf'vision\.{n}\(', PAGE) and n not in OURS)
    assert not missing, missing


def test_the_page_names_no_command_that_is_gone():
    rows = re.findall(r'^\| (`[^|]*`) \|', PAGE, re.M)
    named = {(v, n) for r in rows for v, n in re.findall(r'`(vision\.)?(\w+)\(', r)}
    gone = sorted(n for v, n in named if not hasattr(Vision if v else DSL, n))
    assert not gone, gone


def test_what_is_called_ours_still_exists_and_is_used():
    src = pathlib.Path(inspect.getfile(DSL)).parent
    text = '\n'.join(p.read_text() for p in src.glob('*.py'))
    assert not [n for n in OURS if not hasattr(DSL, n) or not re.search(rf'\.{n}\(', text)]
