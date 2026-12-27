"""Importing the detector's library must not change OpenCV's threads while the flow computes (BUGS B-223)."""
import subprocess
import sys
import textwrap

FLOW = """
    import sys, threading, time, types
    import cv2, numpy as np
    fake = types.ModuleType('ultralytics')
    class Finder:                                   # an import that does what the real one does, over and over
        def find_spec(self, name, path=None, target=None):
            if name != 'ultralytics': return None
            import importlib.machinery
            return importlib.machinery.ModuleSpec(name, self)
        def create_module(self, spec): return types.ModuleType(spec.name)
        def exec_module(self, module):
            for k in range(3000): cv2.setNumThreads(k % 2 * 4)
            module.YOLO = 'the class'
    sys.meta_path.insert(0, Finder())
    from arati_vision.detection.yolo import _ultralytics
    had, stop = cv2.getNumThreads(), []
    a = (np.random.rand(600, 960) * 255).astype(np.uint8)
    def flow():
        while not stop: cv2.GaussianBlur(a.astype(np.uint16) * 64, (0, 0), 1.5)
    t = [threading.Thread(target=flow) for _ in range(3)]
    [x.start() for x in t]
    for _ in range(40):
        sys.modules.pop('ultralytics', None)
        assert _ultralytics() == 'the class'
        time.sleep(.01)
    stop.append(1); [x.join() for x in t]
    assert cv2.getNumThreads() == had
    cv2.setNumThreads(2); assert cv2.getNumThreads() == 2, 'and OpenCV is whole again afterwards'
"""


def test_the_flow_lives_through_the_import():
    got = subprocess.run([sys.executable, '-c', textwrap.dedent(FLOW)], capture_output=True, text=True, timeout=120)
    assert got.returncode == 0, f'exit {got.returncode} (-8 is the crash): {got.stderr[-600:]}'
