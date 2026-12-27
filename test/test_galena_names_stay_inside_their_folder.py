"""A name from a request never reaches a path outside the folder it belongs to.

Galena's pages send a pack name and a set name; the bench builds files and folders from them. Every such path goes through
galena/app/bench.py child(), and a name that is not letters, digits, _ or - (60 at most), or a path that leaves its folder once
links are followed, is refused with ValueError, which the page answers with 400. These tests try the cases that matter.
"""
from __future__ import annotations

import os
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'galena'), str(ROOT / 'galena/app')]
import bench  # noqa: E402


@pytest.mark.parametrize('name', ['../../x', '../x', 'a/b', '/etc/passwd', '..', '.', '', 'x' * 61, 'has space', 'semi;colon', None, 3])
def test_a_bad_name_is_refused(tmp_path: pathlib.Path, name) -> None:
    with pytest.raises(ValueError):
        bench.child(tmp_path, name)


def test_an_absolute_path_is_refused(tmp_path: pathlib.Path) -> None:
    with pytest.raises(ValueError):
        bench.child(tmp_path, str(tmp_path / 'inside'))


def test_a_link_out_of_the_folder_is_refused(tmp_path: pathlib.Path) -> None:
    outside = tmp_path / 'outside'
    outside.mkdir()
    folder = tmp_path / 'folder'
    folder.mkdir()
    os.symlink(outside, folder / 'pack')
    with pytest.raises(ValueError):
        bench.child(folder, 'pack')


def test_a_plain_name_is_inside(tmp_path: pathlib.Path) -> None:
    got = bench.child(tmp_path, 'pack_2026-ok')
    assert got.parent == tmp_path.resolve() and got.name == 'pack_2026-ok'


def test_export_refuses_before_it_writes_anything(tmp_path: pathlib.Path, monkeypatch) -> None:
    monkeypatch.setattr(bench.store, 'DATA', tmp_path)
    with pytest.raises(ValueError):
        bench.export('data/anything', '../../escape', 'Ana Test')
    assert not any(tmp_path.rglob('*')), 'nothing was made'
