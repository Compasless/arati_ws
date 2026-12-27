"""`tools/pool/count_runs.py`: what a person saw, the mark written first, and an honest interval."""
import importlib.util
import pathlib
import subprocess
import sys

TOOL = pathlib.Path(__file__).resolve().parents[1] / 'tools/pool/count_runs.py'
spec = importlib.util.spec_from_file_location('count_runs', TOOL)
count = importlib.util.module_from_spec(spec)
spec.loader.exec_module(count)


def fly(home, said, *args, runs=3, mark='2'):
    return subprocess.run([sys.executable, str(TOOL), 'gate', '--runs', str(runs), '--mark', mark, *args, '--', 'true'], input=said, text=True, capture_output=True,
                          env={'ARATI_RUN_DIR': str(home), 'PATH': '/usr/bin:/bin', 'HOME': str(home)})


def test_ten_of_ten_is_not_a_hundred_percent():
    low, high = count.sure(10, 10)
    assert 0.71 < low < 0.73 and high == 1.0
    low, high = count.sure(5, 10)
    assert 0.23 < low < 0.25 and 0.75 < high < 0.77


def test_the_mark_comes_first(tmp_path):
    got = subprocess.run([sys.executable, str(TOOL), 'gate', '--', 'true'], capture_output=True, text=True, env={'ARATI_RUN_DIR': str(tmp_path), 'PATH': '/usr/bin:/bin'})
    assert got.returncode == 2 and 'mark' in got.stderr and not (tmp_path / 'counts.csv').exists()


def test_each_run_is_one_line_at_once_and_the_table_says_whether_the_mark_was_met(tmp_path):
    got = fly(tmp_path, 'y\n5\nn\n40\nhit the post\ny\n\n')
    assert got.returncode == 0, got.stderr
    assert len((tmp_path / 'counts.csv').read_text().splitlines()) == 4
    assert ' 2 of  3' in got.stdout and 'mark met (2 of 3)' in got.stdout and '1 x hit the post' in got.stdout and 'worst 40' in got.stdout
    assert 'mark missed' in fly(tmp_path, 'n\n\nlost it\n' * 3, '--note', 'dusk').stdout


def test_a_run_flown_again_is_kept_and_not_counted_and_stopping_keeps_the_rest(tmp_path):
    got = fly(tmp_path, 'r\ny\n3\nq\n')
    rows = (tmp_path / 'counts.csv').read_text().splitlines()
    assert len(rows) == 3 and 'not counted' in rows[1]
    assert ' 1 of  1' in got.stdout and '2 runs still to fly' in got.stdout
