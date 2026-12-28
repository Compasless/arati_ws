"""Every Python example in the mission guides is run, against the real commands' names and arguments and with answers of the real types.

A guide told people to write `arati.calc_distance(phase='stop').final_value` where a mission gets a plain number: it would have died in the pool."""
import inspect
import math
import pathlib
import re
import textwrap

import pytest

pytest.importorskip('rclpy')
from arati_planner.dsl_around import Stands  # noqa: E402
from arati_planner.missions import competition_config  # noqa: E402
from arati_planner.dsl_detections import Where  # noqa: E402
from arati_planner.model_context import ModelRegistry  # noqa: E402
from arati_planner.run_budget import Verdict  # noqa: E402
from arati_planner.settings import settled  # noqa: E402
from arati_control.flow_path import Travel  # noqa: E402
from arati_planner import client, dry_run  # noqa: E402
from arati_planner.arati_dsl import AratiMission  # noqa: E402
from arati_planner.vision_dsl import VisionResult, _VisionDSL  # noqa: E402

GUIDES = next((p for p in (q / '.claude/context/missions' for q in pathlib.Path(__file__).resolve().parents) if p.is_dir()), None)
PAGES = ('client-and-dsl-api.md', 'mission-cookbook.md', 'command-reference.md', 'detected-paradigm.md', 'trajectories.md', 'vision-results.md',
         'precision-alignment.md', 'course-file.md')


def examples():
    for page in PAGES:
        if GUIDES is None or not (GUIDES / page).exists():
            continue
        text = (GUIDES / page).read_text()
        for m in re.finditer(r'^([ >]*)```python\n(.*?)^[ >]*```', text, re.M | re.S):
            body = re.sub(r'^' + re.escape(m[1]), '', m[2], flags=re.M)
            yield pytest.param(textwrap.dedent(body), id=f'{page}:{text[:m.start()].count(chr(10)) + 1}')


class Enough(Exception):
    """A loop that waits for the world to change has shown its commands: nothing changes here."""


class Within:
    def __init__(self, gives=None):
        self.gives = gives

    def __enter__(self):
        return self.gives

    def __exit__(self, *_):
        return False


class Asked(dict):
    """Any name a guide leaves to its reader (`gate_ahead`, `log`): there, and good for nothing but being passed on."""


class Commands:
    """Takes only what the real class takes, and answers with what it answers."""

    def __init__(self, real, answers):
        self.__dict__.update(_real=real, _answers=answers, _calls=[])

    def __getattr__(self, name):
        real = inspect.getattr_static(self._real, name, None)
        if real is None and name in dry_run.MOTION | dry_run.NOT_MOTION:          # a command the DSL passes on by its name: its fields are checked
            return lambda *a, **k: dry_run._Client().send(name, **client.by_name(name, a, k))
        if real is None and name not in self._answers:
            raise AttributeError(f'there is no {name}')
        if real is None or isinstance(real, property):
            return self._answers[name]
        sign = inspect.signature(real)

        def call(*a, **k):
            got = sign.bind(self, *a, **k).arguments
            if 'said' in sign.parameters:
                settled(name, got.get('like', ''), got.get('said', {}))
            self._calls.append(name)
            if len(self._calls) > 300:
                raise Enough
            got = self._answers.get(name)
            return got(*a, **k) if callable(got) else got
        return call


def mission():
    models = ModelRegistry()
    models(gate='gate_sharks', torpedo='torpedo_blood_hole', slalom='slalom_red_pipe')
    thing = Stands(name='flare_red', ahead_m=3., right_m=.5, sd_m=.2, ago_s=1., hits=9, mark='', number=3, x_m=0., y_m=0.)
    seen = VisionResult(True, reason='ALIGNED')
    travel = Travel(run=1, samples=9, x_m=1., y_m=0., length_m=1., blind_s=0., heading_deg=0., age_s=.1)
    answers = dict.fromkeys(('search', 'wait_for', 'detected', 'follow', 'go_to', 'fix_position', 'can_see', 'camera_usable', 'camera_available'), True)
    answers |= dict(where=Where('left'), worth_attempting=Verdict(True, 'full'), head=90., held_heading=90., travel=travel, travel_at=travel, around=[thing], remembered=thing, told=[thing], range_to=(3., .3), bearing_to=90.,
                    calc_distance=lambda phase, **_: 1. if phase == 'stop' else None, until_seen=lambda *a, **k: Within(True), task=lambda *a, **k: Within(), pose=(1., 0., -.5, 0.),
                    vision=Commands(_VisionDSL, dict.fromkeys(('align', 'move', 'through', 'touch', 'over'), seen)), flare_order=('red', 'yellow', 'blue'), log=Asked(), models=models)
    return Commands(AratiMission, answers)


@pytest.mark.parametrize('body', examples())
def test_an_example_runs(body):
    arati = mission()
    # What a guide leaves to its reader: the team's own numbers, a list, a result from the example above it.
    world = {k: v if v is not None else -1. for k, v in vars(competition_config).items() if k.isupper()}
    world |= dict(arati=arati, math=math, MoveFailed=client.MoveFailed, MoveRejected=client.MoveRejected, log=lambda *a: None, s=2., m=-1., deg=30., creep_forward=lambda: None, order=('red', 'blue'),
                  res=arati.vision.align('gate', yaw=0), detected=arati.detected)
    try:
        try:
            code = compile(body, 'example', 'exec')
        except SyntaxError as exc:
            if 'outside function' not in str(exc):
                raise
            code = compile('def run(arati):\n' + textwrap.indent(body, '    '), 'example', 'exec')      # a piece out of a mission's own function
        exec(code, world)                                              # noqa: S102 -- our own pages
        if callable(world.get('run')):
            world['run'](*(arati, world['log'])[:len(inspect.signature(world['run']).parameters)])
    except Enough:
        pass
