#!/usr/bin/env python3
"""A model for this pool, from a film of it, with nobody labelling: 21 minutes on a laptop's card.

    galena/pool.py FILM [FILM ...] --name today            label, mix, train, judge
    galena/pool.py FILM --name today --stop labels         only label; look at them (galena/review.py), then the same line without --stop

1. `label.py` labels each film with the flying detector: tracks and not single pictures, what it doubts is left out.
2. The film's pictures three times, with 2 000 of the pack, so that nothing else is forgotten.
3. Six passes on top of the flying model at a small rate.
4. The exam, against the flying model. It must not be clearly worse there; whether it is better HERE only this pool's pictures can say.

On two films of one pool that found 93 and 86 % of its flares for 64, with half as many made up or fewer; the same training without a film found no
more (ledger 227). It is the pool's model and not a better one for all pools: elsewhere it lost a little. Then `tools/bench/hailo_compile.sh`, 15 minutes.
"""
import argparse
import pathlib
import random
import shutil
import subprocess
import sys

import yaml

from common import DATA, REPO, RUNS, label_of, pictures

FLYING = REPO / 'src/arati_vision/models/gate_flare_drum_ball_v8s_dec26.pt'
TIMES, OTHERS, PASSES, RATE = 3, 2000, 6, 0.0005         # as measured in ledger 227, and nothing else has been
FEW = 40            # labelled pictures: fewer and a film says nothing


def names_of(folder: pathlib.Path) -> list:
    names = yaml.safe_load((folder / 'data.yaml').read_text())['names']
    return [names[k] for k in sorted(names)] if isinstance(names, dict) else list(names)


def mix(films: list, pack: pathlib.Path, out: pathlib.Path, classes: list, others: int = OTHERS, seed: int = 0) -> dict:
    """The set a training reads: links to the pictures, labels rewritten to `classes` by name. A class it does not have is left out."""
    if out.exists():
        raise SystemExit(f'{out} is there already: another --name')
    old = {}

    def put(picture, name, says):
        rows = []
        for row in label_of(picture).read_text().split('\n') if label_of(picture).exists() else []:
            if row.strip() and says[int(row.split()[0])] in classes:
                rows.append(' '.join([str(classes.index(says[int(row.split()[0])])), *row.split()[1:]]))
        (out / 'images/train' / (name + picture.suffix)).symlink_to(picture.resolve())
        (out / 'labels/train' / (name + '.txt')).write_text('\n'.join(rows))
    taken = [(p, names_of(f)) for f in films for p in pictures(f / 'images') if label_of(p).exists()]
    if len(taken) < FEW:
        raise SystemExit(f'{len(taken)} labelled pictures are too few: {FEW} at least. A longer film, or label it by clicks in Galena.')
    (out / 'images/train').mkdir(parents=True)
    (out / 'labels/train').mkdir(parents=True)
    pool = [p for p in pictures(pack / 'images/train')]
    for k, p in enumerate(random.Random(seed).sample(pool, min(others, len(pool)))):
        put(p, f'pack_{k:05d}', old.setdefault('pack', names_of(pack)))
    for k, (p, says) in enumerate(taken):
        for again in range(TIMES):
            put(p, f'film_{k:04d}_{again}', says)
    (out / 'data.yaml').write_text(yaml.safe_dump(dict(path=str(out), train='images/train', val='images/train', names=dict(enumerate(classes)))))
    return dict(film=len(taken), pack=min(others, len(pool)))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('films', nargs='+', type=pathlib.Path)
    ap.add_argument('--name', required=True)
    ap.add_argument('--model', type=pathlib.Path, default=FLYING, help='what labels the film and is taught further')
    ap.add_argument('--pack', type=pathlib.Path, default=RUNS / 'packs/v5')
    ap.add_argument('--stop', choices=['labels'], help='stop after this step')
    a = ap.parse_args()
    here = DATA / 'galena/pools' / a.name
    if not a.pack.exists():
        ap.error(f'{a.pack} is not here: the pack keeps the model from forgetting the rest')
    done = []
    for film in a.films:
        out = here / 'labels' / film.stem
        if not (out / 'tracks.json').exists():
            shutil.rmtree(out, ignore_errors=True)
            subprocess.run([sys.executable, str(REPO / 'galena/label.py'), str(film), '--model', str(a.model), '--out', str(out),
                            '--rate', '4', '--every', '2'], check=True)
        done.append(out)
    if a.stop == 'labels':
        print(f'look at them: galena/review.py {here / "labels"}; then this line again without --stop')
        return 0
    from ultralytics import YOLO
    net = YOLO(str(a.model))
    said = mix(done, a.pack, here / 'set', [net.names[k] for k in sorted(net.names)])
    print(f'{said["film"]} pictures of the film, {TIMES} times, and {said["pack"]} others', flush=True)
    from gpu import at_full_speed
    with at_full_speed():
        net.train(data=str(here / 'set/data.yaml'), epochs=PASSES, imgsz=640, batch=12, lr0=RATE, optimizer='SGD', warmup_epochs=0.5, seed=0,
                  deterministic=True, val=False, project=str(here), name='run', exist_ok=True, workers=4, plots=False, verbose=False)
    best = here / 'run/weights/last.pt'
    print(f'the pool\'s model: {best}', flush=True)
    return subprocess.run([sys.executable, str(REPO / 'galena/judge.py'), str(best), '--against', str(a.model), '--size', '640']).returncode


if __name__ == '__main__':
    sys.exit(main())
