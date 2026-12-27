"""The click-once page's server side refuses a job id that is not a job, a box of an unknown class, and a click outside its scene.

It runs on a scratch folder (the library and the data are not read): a job with two scenes and no pictures.
"""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'galena'), str(ROOT / 'galena/app')]
import scenes  # noqa: E402
import store  # noqa: E402


@pytest.fixture
def job(tmp_path, monkeypatch):
    monkeypatch.setattr(store, 'DATA', tmp_path)
    monkeypatch.setattr(scenes, 'ROOT', tmp_path / 'galena/scenes')
    folder = tmp_path / 'galena/scenes' / 'a1b2c3d4e5f6'
    folder.mkdir(parents=True)
    (folder / 'scenes.json').write_text(json.dumps({'scenes': [{'start': 0, 'end': 10, 'look': 5}, {'start': 10, 'end': 20, 'look': 15}]}))
    return folder


@pytest.mark.parametrize('bad', ['../../x', '/etc', 'A1B2C3D4E5F6', 'a1b2c3d4e5f', '', None])
def test_a_job_id_must_be_a_job(job, bad):
    with pytest.raises(ValueError):
        scenes.folder(bad)


def test_a_box_of_an_unknown_class_is_refused(job):
    with pytest.raises(ValueError):
        scenes.click('a1b2c3d4e5f6', 0, 3, [[10, 10, 80, 80, 'shark']])


def test_a_click_outside_its_scene_is_refused(job):
    with pytest.raises(ValueError):
        scenes.click('a1b2c3d4e5f6', 0, 12, [[10, 10, 80, 80, 'gate']])


def test_a_click_in_its_scene_is_kept_and_an_empty_one_is_no_prop(job):
    scenes.click('a1b2c3d4e5f6', 1, 16, [[10, 10, 80, 80, 'drum']])
    assert json.loads((job / 'clicks.json').read_text())['clicks'][0]['scene'] == 1
    scenes.click('a1b2c3d4e5f6', 1, 16, [])
    assert json.loads((job / 'clicks.json').read_text())['clicks'] == [], 'no prop in a scene is written as no click'
