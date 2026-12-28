"""One job at a time on the graphics card, and the laptop is cooled while it runs: a training that went past this ran at a third of its speed."""
import os
import pathlib
import re
import subprocess
import sys
import time

GALENA = pathlib.Path(__file__).resolve().parents[1] / 'galena'
GPU = [sys.executable, str(GALENA / 'gpu.py')]


def _env(place):
    return {**{k: v for k, v in os.environ.items() if k != 'ARATI_CARD_HELD'}, 'ARATI_CARD_PLACE': str(place)}


def test_the_cooling_is_told_as_long_as_the_job_runs_and_its_exit_code_comes_back(tmp_path):
    job = f"import pathlib, sys, time; time.sleep(3); sys.exit(7 if time.time() - pathlib.Path({str(tmp_path / 'pace')!r}).stat().st_mtime < 2.5 else 1)"
    assert subprocess.run([*GPU, sys.executable, '-c', job], env=_env(tmp_path)).returncode == 7
    was = (tmp_path / 'pace').stat().st_mtime
    time.sleep(2.5)
    assert (tmp_path / 'pace').stat().st_mtime == was, 'it goes on cooling after the job'


def test_the_second_job_waits_for_the_first(tmp_path):
    book = tmp_path / 'book'
    job = f"import time; f = open({str(book)!r}, 'a'); f.write('in '); f.flush(); time.sleep(1); f.write('out '); f.flush()"
    two = [subprocess.Popen([*GPU, sys.executable, '-c', job], env=_env(tmp_path), stdout=subprocess.DEVNULL) for _ in range(2)]
    assert [p.wait(20) for p in two] == [0, 0]
    assert book.read_text().split() == ['in', 'out', 'in', 'out']


def test_a_job_inside_a_job_does_not_wait_for_itself(tmp_path):
    assert subprocess.run([*GPU, *GPU, sys.executable, '-c', 'pass'], env=_env(tmp_path), timeout=20).returncode == 0


def test_no_script_of_galena_trains_past_it():
    for f in sorted(GALENA.glob('*.py')):
        t = f.read_text()
        if re.search(r'\.train\([^)]', t) and not re.search(r'at_full_speed|gpu\.py|from train import', t):
            raise AssertionError(f'{f.name} trains without galena/gpu.py: the laptop is not cooled and the card not shared')
