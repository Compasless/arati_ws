"""`arati vision_align` typed by hand: the launch leaves the detectors paused, and nothing but a mission woke them."""
import types

import pytest

rclpy = pytest.importorskip('rclpy')
from arati_planner import cli  # noqa: E402


class Detector:
    """A node that answers for its `paused`, or does not answer at all."""

    def __init__(self, paused, there=True, takes=True):
        self.paused, self.there, self.takes, self.asked = paused, there, takes, []

    def create_client(self, kind, service):
        self.asked.append(service)

        def call(request):
            if service.endswith('get_parameters'):
                answer = types.SimpleNamespace(values=[types.SimpleNamespace(bool_value=self.paused)])
            else:
                if self.takes:
                    self.paused = request.parameters[0].value.bool_value
                answer = types.SimpleNamespace(results=[types.SimpleNamespace(successful=self.takes)])
            return types.SimpleNamespace(result=lambda: answer)
        return types.SimpleNamespace(wait_for_service=lambda timeout_sec: self.there, call_async=call)


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cli, 'AWAKE_S', 0)
    monkeypatch.setattr(cli.rclpy, 'spin_until_future_complete', lambda *a, **k: None)


def test_a_paused_detector_is_woken_and_it_is_said():
    d = Detector(paused=True)
    assert 'awake now' in cli.wake_detector(d, 'downward') and d.paused is False
    assert d.asked == ['/arati_detector_downward/get_parameters', '/arati_detector_downward/set_parameters']


def test_one_that_is_awake_is_left_alone():
    d = Detector(paused=False)
    assert cli.wake_detector(d, '') == '' and d.asked == ['/arati_detector_forward/get_parameters']


def test_no_vision_stack_and_one_that_refuses_are_said():
    assert 'vision:=true' in cli.wake_detector(Detector(True, there=False), 'forward')
    assert 'would not wake' in cli.wake_detector(Detector(True, takes=False), 'forward')
