"""Where the data is, and what a prop is called. One copy for every step."""
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
for part in ('tools', 'tools/studies', 'src/arati_vision'):
    sys.path.insert(0, str(REPO / part))

from pool_holdout import IMG_EXT, as_box, coarse, dhash, fine  # noqa: E402,F401  (the class words live there)

DATA = pathlib.Path(os.environ.get('ARATI_DATA', pathlib.Path.home() / 'arati_data'))
RUNS = DATA / 'training'            # every run, its log and its scores: what the app reads
KINDS = ('gate', 'flare', 'drum')


def pictures(root) -> list:
    """Every picture under `root`, in a fixed order."""
    return sorted(p for p in pathlib.Path(root).rglob('*') if p.suffix.lower() in IMG_EXT)


def label_of(picture) -> pathlib.Path:
    parts = list(pathlib.Path(picture).parts)
    for k in range(len(parts) - 1, -1, -1):
        if parts[k] == 'images':
            parts[k] = 'labels'
            break
    return pathlib.Path(*parts).with_suffix('.txt')


def boxes(label) -> list:
    """`(class number, x0, y0, x1, y1)` in shares of the picture; an outline becomes its box."""
    out = []
    if not pathlib.Path(label).exists():
        return out
    for line in pathlib.Path(label).read_text().splitlines():
        row = as_box(line)
        if row:
            x, y, w, h = map(float, row[1])
            out.append((row[0], x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    return out


def colour(name: str):
    """`red` of `flare_red`, `Red Flare` or `suar merah`; None when it names none."""
    got = fine(name) or ''
    return got.split('_')[1] if '_' in got else None


def orange(name: str) -> bool:
    """The orange flare, by any team's name for it: a class of its own, told by its cloth."""
    return colour(name) == 'orange' or name.lower() == 'flag'


def film_rate(path) -> float:
    """Pictures a second, by the stamps of the first of them: a Cockpit recording's own header says 1000 (B-114). Believed, the labeller looked at
    one picture in five seconds instead of four in one, could follow nothing, and found no flare in a film that shows 24 (ledger 223)."""
    import cv2
    cap, at = cv2.VideoCapture(str(path)), []
    while len(at) < 90 and cap.grab():
        at.append(cap.get(cv2.CAP_PROP_POS_MSEC))
    steps = sorted(b - a for a, b in zip(at, at[1:]) if b > a)
    if len(steps) >= 5:
        return min(240.0, 1000.0 * len(steps) / sum(steps))
    said = cap.get(cv2.CAP_PROP_FPS)
    return said if 1 <= said <= 240 else 30.0
