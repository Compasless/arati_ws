#!/usr/bin/env python3
"""How near the hull comes to the Surfacing Square by a map somebody made from the deck. On paper: no simulator runs.

    tools/studies/the_square_by_a_map_from_the_deck.py [--runs 4000]

Each run draws an arena as the rulebook allows, a map with an error in every prop, a hull put down by hand a little crooked, and a path whose metre and
heading are a little out. The hull finds the gate and the flares, lays the map by them, and swims to the square, which no camera knows.
Written before the change it judges: worth flying if the square is within 0.6 m (a hull of 70 cm inside 2 m) clearly more often.
"""
import argparse
import math
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/arati_control'))
from arati_control import pool_fit  # noqa: E402


def one(dice, eye_m, crooked_deg, believed_m, turn_sd_deg, use):
    gate = (dice.uniform(10.4, 11.2), dice.uniform(-16, 16))
    props = {'gate': gate, **{c: (dice.uniform(12.4, 17), dice.uniform(-19, 16)) for c in 'ryb'}}
    square = (dice.uniform(5.1, 6.1), dice.uniform(-20.6, -20.2))
    off = lambda p, s: (p[0] + dice.gauss(0, s), p[1] + dice.gauss(0, s))      # noqa: E731
    told, told_square = {k: off(p, eye_m) for k, p in props.items()}, off(square, eye_m)
    turn, metre, at = math.radians(dice.gauss(0, crooked_deg)), 1 + dice.gauss(0, .01), (dice.uniform(-.25, .25), dice.uniform(-.25, .25))

    def path(p):                                    # where the hull's own path has a true place
        x, y = p[0] - at[0], p[1] - at[1]
        c, s = metre * math.cos(turn), metre * math.sin(turn)
        return c * x + s * y, c * y - s * x
    seen = {k: off(path(p), .25) for k, p in props.items() if dice.random() < .9}
    pool_fit.TURN_SD = math.radians(turn_sd_deg)
    lies = pool_fit.fit([(*told[k], *v, math.hypot(believed_m, .25)) for k, v in seen.items()] if use else [], 0.0)
    return math.dist(lies(*told_square), path(square))


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument('--runs', type=int, default=4000)
    o = a.parse_args()
    print('map off by  bow off by |  not used: median, within 0.6 m |  used, turn known to 2 deg |  used, to 4 deg')
    for eye in (.3, .5, 1., 1.5):
        for crooked in (1., 3.5, 6.):
            row = []
            for use, turn in ((False, 2.), (True, 2.), (True, 4.)):
                d = sorted(one(random.Random(k), eye, crooked, 1.5, turn, use) for k in range(o.runs))
                row.append(f'{d[len(d) // 2]:4.2f} m  {100 * sum(v < .6 for v in d) / len(d):3.0f} %')
            print(f'   {eye:.1f} m      {crooked:3.1f} deg  |   ' + '   |   '.join(row))


if __name__ == '__main__':
    main()
