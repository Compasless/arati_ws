"""The deck kutum/setup.sh writes on a fresh vehicle launches as it is.

A starter file that names an unknown key would stop the first bringup on a
test day. The blank pool course it names loads, and grades as unmeasured:
bringup_check warns and a mission refuses until the floor is surveyed.
"""
import os
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[3]
BRINGUP = ROOT / 'src' / 'arati_manager' / 'launch' / 'bringup.launch.py'


def test_the_starter_deck_launches_and_says_what_is_unmeasured(tmp_path, monkeypatch):
    from arati_runtime import launch_defaults as ld
    from arati_manager import bringup_grade as G, bringup_host as H
    deck = ROOT / 'kutum' / 'deck-bringup.yaml'
    declared = set(re.findall(r"DeclareLaunchArgument\(\s*'([a-z_0-9]+)'", BRINGUP.read_text()))
    vision_pi = ROOT / 'src' / 'arati_vision' / 'launch' / 'vision_pi.launch.py'
    declared |= set(re.findall(r"DeclareLaunchArgument\(\s*'([a-z_0-9]+)'", vision_pi.read_text()))
    values = ld.read(deck, declared)
    assert values.pop('course') == 'pool' and set(values) == {'fwd_models', 'fwd_active'}
    # every commented example key is real, so uncommenting it cannot stop a launch
    for key in re.findall(r'^# ([a-z_]+): ', deck.read_text(), re.M):
        assert key in declared, key
    monkeypatch.setenv('ARATI_COURSE_DIR', str(tmp_path))       # only the packaged pool
    verdict, msg = H.flow_height_verdict({'course': 'pool', **values})
    assert verdict == G.WARN and 'refuse' in msg
    assert H.depth_floor_verdict({}, 'pool')[0] == G.WARN
    assert os.path.isfile(ROOT / 'kutum' / 'deck-README.txt')


def test_the_deck_loads_the_detectors_the_missions_ask_for():
    """It left the old gate_sharks in place, and every SAUVC mission would have ended in ten seconds: "single-model launch loaded 'sauvc_sim'; cannot
    switch" on a laptop started the same way (simulated, 2026-12-28)."""
    import yaml
    deck = yaml.safe_load((ROOT / 'kutum' / 'deck-bringup.yaml').read_text())
    asks = (ROOT / 'src/arati_planner/arati_planner/missions/competition_config.py').read_text()
    first, square = (re.search(rf"^{name}\s*= '([^']+)'", asks, re.M)[1] for name in ('SAUVC_MODEL', 'SAUVC_SQUARE_MODEL'))
    assert deck['fwd_models'].split(',') == [first, square] and deck['fwd_active'] == first
    models = ROOT / 'src/arati_vision/models'
    assert all((models / f'{m}{end}').exists() for m in (first, square) for end in ('.hef', '.yaml'))
