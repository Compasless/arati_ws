"""galena/pool.py: the set a pool's own model is taught from."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'galena'))
np, cv2 = pytest.importorskip('numpy'), pytest.importorskip('cv2')
CLASSES = ['gate', 'flare', 'flare_orange', 'drum', 'ball']


def _folder(at, n, names, row, part=''):
    (at / 'images' / part).mkdir(parents=True)
    (at / 'labels' / part).mkdir(parents=True)
    for k in range(n):
        cv2.imwrite(str(at / 'images' / part / f'p{k:03d}.jpg'), np.zeros((16, 16, 3), np.uint8))
        (at / 'labels' / part / f'p{k:03d}.txt').write_text(row)
    (at / 'data.yaml').write_text('names:\n' + ''.join(f'  {k}: {c}\n' for k, c in enumerate(names)))
    return at


def test_the_film_counts_three_times_and_the_rest_is_not_forgotten(tmp_path):
    import pool
    film = _folder(tmp_path / 'film', 50, CLASSES, '1 .5 .5 .1 .4\n')
    pack = _folder(tmp_path / 'pack', 30, [*CLASSES, 'surfacing_square'], '5 .5 .5 .2 .2\n3 .2 .2 .1 .1\n', 'train')
    assert pool.mix([film], pack, tmp_path / 'set', CLASSES, others=20) == {'film': 50, 'pack': 20}
    labels = sorted((tmp_path / 'set/labels/train').iterdir())
    assert len(labels) == 170 and sum(p.name.startswith('film') for p in labels) == 150
    old = next(p for p in labels if p.name.startswith('pack')).read_text()
    assert old == '3 .2 .2 .1 .1', 'a class the model has not is left out and not renamed'


def test_classes_are_matched_by_name_and_a_short_film_is_refused(tmp_path):
    import pool
    pack = _folder(tmp_path / 'pack', 5, CLASSES, '0 .5 .5 .2 .2\n', 'train')
    film = _folder(tmp_path / 'film', 45, ['flare', 'gate'], '0 .5 .5 .1 .4\n')
    pool.mix([film], pack, tmp_path / 'set', CLASSES, others=5)
    assert (tmp_path / 'set/labels/train/film_0000_0.txt').read_text().startswith('1 ')
    with pytest.raises(SystemExit, match='too few'):
        pool.mix([_folder(tmp_path / 'short', 8, CLASSES, '1 .5 .5 .1 .4\n')], pack, tmp_path / 'other', CLASSES)
    assert not (tmp_path / 'other').exists()
