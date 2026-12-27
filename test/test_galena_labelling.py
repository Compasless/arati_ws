"""A set made from a film in Galena: what a training reads of it.

Three things were wrong on 2026-12-26 (arati-cjz6): the set's data.yaml named its own pictures as validation, so a
run was judged on what it learnt from; pictures a model proposed and no person had checked were trained on, with
no word said; and a set was trained on alone, so one film was all the model saw. These tests build a small film
and a small set, then check what a training would read.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import numpy as np
import pytest
import yaml

GALENA = pathlib.Path(__file__).resolve().parents[1] / 'galena'
sys.path.insert(0, str(GALENA))
sys.path.insert(0, str(GALENA / 'app'))

cv2 = pytest.importorskip('cv2')


def _film(folder: pathlib.Path, frames: int = 1200, every: int = 30) -> pathlib.Path:
    """A film of noise with a box in it, 30 frames a second, and the model's boxes for each frame it went through."""
    folder.mkdir(parents=True)
    path = folder / 'film.avi'
    w = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'MJPG'), 30, (160, 120))
    rng = np.random.default_rng(0)
    for _ in range(frames):
        w.write((rng.random((120, 160, 3)) * 255).astype(np.uint8))
    w.release()
    rows = [[['flare_orange', 0.9, 0.3, 0.3, 0.6, 0.6]] for _ in range(frames // every + 1)]
    (folder / 'boxes.json').write_text(json.dumps(dict(fps=30 / every, width=160, height=120, rows=rows)))
    (folder / 'asked.json').write_text(json.dumps(dict(at=str(path), every=every, model='test')))
    return path


def _harvest(tmp: pathlib.Path, name: str = 'film_a') -> pathlib.Path:
    import eyes
    job = tmp / 'job'
    film = _film(job)
    out = tmp / 'labelled' / name
    (job / 'harvest.json').write_text(json.dumps(dict(path=str(film), every=30, name=name, out=str(out), bar=.3, most=300, apart=0)))
    # the picture fingerprints must differ, or the second is taken for a copy: noise does that
    eyes.harvest(job)
    return out


def _checked(out: pathlib.Path, first: int) -> list:
    """A person has checked the first `first` pictures of a set (in film order); the rest still wait for it."""
    waiting = sorted((out / 'proposed.txt').read_text().split())
    left = waiting[first:]
    (out / 'proposed.txt').write_text(''.join(f'{n}\n' for n in left))
    return waiting[:first]


def test_a_set_never_names_its_own_pictures_as_validation(tmp_path):
    """Before the fix, data.yaml read `val: images`: the set's pictures were the training's own validation."""
    out = _harvest(tmp_path)
    data = yaml.safe_load((out / 'data.yaml').read_text())
    assert data.get('val') != data.get('train'), 'validation is the training pictures'
    assert 'val' not in data, 'a set holds no validation of its own: prepare.py makes the split'


def test_unchecked_pictures_are_left_out_of_training_by_default(tmp_path):
    import prepare
    out = _harvest(tmp_path)
    proposed = (out / 'proposed.txt').read_text().split()
    assert len(proposed) >= 4, 'a film of noise makes several moments'
    checked = _checked(out, 12)
    made = prepare.make(out, tmp_path / 'ready')
    trained = {p.name for d in ('train', 'val') for p in (tmp_path / 'ready' / 'images' / d).iterdir()}
    trained = {n.removeprefix(f'set_{out.name}_') for n in trained}
    assert made['waiting'] == len(proposed) - 12 and made['checked'] == 12
    assert trained and trained <= set(checked), f'trained on unchecked pictures: {sorted(trained - set(checked))}'
    assert made['left_out_unchecked'] == made['waiting']


def test_validation_is_held_out_by_time_with_a_gap(tmp_path):
    import prepare
    out = _harvest(tmp_path)
    _checked(out, 40)
    made = prepare.make(out, tmp_path / 'ready')
    frame = lambda n: int(n.rsplit('_', 1)[1].split('.')[0])   # noqa: E731
    val = [frame(p.name) for p in (tmp_path / 'ready' / 'images' / 'val').iterdir()]
    train = [frame(p.name) for p in (tmp_path / 'ready' / 'images' / 'train').iterdir()]
    assert val and train, 'both sides hold pictures'
    assert made['gap_frames'] == prepare.GAP
    nearest = min(abs(t - v) for t in train for v in val)
    assert nearest >= prepare.GAP, f'a training picture {nearest} frames from a validation one'


def test_a_main_pack_can_be_mixed_in_and_its_classes_must_match(tmp_path):
    import prepare
    out = _harvest(tmp_path)
    _checked(out, 12)
    pack = tmp_path / 'pack'
    for part in ('train', 'val'):
        (pack / 'images' / part).mkdir(parents=True)
        (pack / 'labels' / part).mkdir(parents=True)
    cv2.imwrite(str(pack / 'images/train/curtis_000001.jpg'), np.zeros((32, 32, 3), np.uint8))
    (pack / 'labels/train/curtis_000001.txt').write_text('0 .5 .5 .2 .2\n')
    cv2.imwrite(str(pack / 'images/val/curtis_000002.jpg'), np.zeros((32, 32, 3), np.uint8))
    (pack / 'labels/val/curtis_000002.txt').write_text('0 .5 .5 .2 .2\n')
    (pack / 'data.yaml').write_text('names:\n  0: gate\n  1: flare\n  2: flare_orange\n  3: drum\n  4: ball\n')
    made = prepare.make(out, tmp_path / 'mixed', pack=pack)
    assert made['pack_train'] == 1 and made['pack_val'] == 1
    names = yaml.safe_load((tmp_path / 'mixed' / 'data.yaml').read_text())['names']
    assert names == {0: 'gate', 1: 'flare', 2: 'flare_orange', 3: 'drum', 4: 'ball'}
    assert (tmp_path / 'mixed/images/train/pack_curtis_000001.jpg').exists(), 'the pack is kept in the mix'
    # a set name the pack does not have is refused, not guessed at
    (out / 'data.yaml').write_text('names: {0: gate, 1: pumpkin}\n')
    with pytest.raises(ValueError, match='pumpkin'):
        prepare.make(out, tmp_path / 'bad', pack=pack)


def test_the_cli_says_how_many_are_checked_and_waiting(tmp_path):
    out = _harvest(tmp_path)
    _checked(out, 12)
    r = subprocess.run([sys.executable, str(GALENA / 'prepare.py'), str(out), '--out', str(tmp_path / 'cli')], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert 'waiting' in r.stdout and 'left out' in r.stdout


def test_a_gate_s_post_is_no_flare_and_a_pole_is_boxed_once():
    """8 of the 13 wrong boxes in two unseen films were the gate's own red post, 3 were one pole boxed twice (ledger 223)."""
    import numpy as np
    label = pytest.importorskip('label')
    gate = ('gate', .9, np.array([100, 100, 500, 500.]))
    post, behind, foot = ('flare', .6, np.array([480, 90, 530, 505.])), ('flare', .6, np.array([290, 200, 305, 290.])), ('flare', .5, np.array([286, 198, 309, 296.]))
    got = label.agreed([[gate, post, behind, foot]])
    assert sorted(g[0] for g in got) == ['flare', 'gate']
    assert abs(next(g for g in got if g[0] == 'flare')[2][0] - 288) < 5, 'the one behind the gate stays'
    assert len(label.agreed([[post]])) == 1, 'with no gate in the picture it cannot be told'


def test_a_film_s_rate_is_measured_when_its_header_lies(monkeypatch):
    import cv2
    common = pytest.importorskip('common')

    class Film:                                       # 30 a second by its stamps, 1000 by its header
        def __init__(self, _): self.k = -1
        def grab(self): self.k += 1; return True
        def get(self, what): return 1000.0 if what == cv2.CAP_PROP_FPS else self.k * 1000 / 30
    monkeypatch.setattr(cv2, 'VideoCapture', Film)
    assert abs(common.film_rate('x.mkv') - 30) < .1
