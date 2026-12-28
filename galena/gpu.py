"""The one way to put work on this computer's graphics card: one job at a time, and cooled.

    python3 galena/gpu.py python3 my_training.py ...      # waits for its turn, then runs it; its exit code is given back

The laptop's processor and card share one cooler. arati_sim's tools/full_speed.sh turns the fans up and holds both clocks at what they can keep, but only while the file
below is fresh. A training started without it ran at 300 MHz and 90 C, and a pass took 620 s where the first took 195 (2026-12-28). So nothing calls a trainer by itself:
train.py, trial.py and fill.py come through here, and so does any script of one's own.
"""
import contextlib
import fcntl
import os
import pathlib
import subprocess
import sys
import threading

PLACE = pathlib.Path(os.environ.get('ARATI_CARD_PLACE', '/dev/shm/arati-training'))
HELD = 'ARATI_CARD_HELD'                                  # set for what runs inside: it does not wait for itself


@contextlib.contextmanager
def at_full_speed(wait=True):
    if os.environ.get(HELD):
        yield
        return
    PLACE.mkdir(parents=True, exist_ok=True)
    with open(PLACE / 'card.lock', 'a+') as turn:
        try:
            fcntl.flock(turn, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            turn.seek(0)
            who = turn.read().strip() or 'another job'
            if not wait:
                raise RuntimeError(f'the card is taken by {who}') from None
            print(f'the card is taken by {who}: waiting', flush=True)
            fcntl.flock(turn, fcntl.LOCK_EX)
        turn.truncate(0)
        turn.write(f'{os.getpid()} {" ".join(sys.argv)[:200]}\n')
        turn.flush()
        os.environ[HELD] = '1'
        stop = threading.Event()

        def beat():
            while True:
                with contextlib.suppress(OSError):
                    (PLACE / 'pace').write_text('training\n')
                if stop.wait(2.0):
                    return
        beating = threading.Thread(target=beat, daemon=True)
        beating.start()
        try:
            yield
        finally:
            stop.set()
            beating.join(5)
            os.environ.pop(HELD, None)
            turn.truncate(0)


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 2
    with at_full_speed():
        return subprocess.run(sys.argv[1:]).returncode


if __name__ == '__main__':
    sys.exit(main())
