"""What a vision command does when the mission does not say: read from missions/competition_config.py, the one file that is changed at the pool.

A command shows what a mission decides (where, how far, how long) and takes every other setting by its name. `like='shot'` takes a whole
set of them from VISION_WAYS. What the call says wins over the way, the way over the file's own values. A word nobody knows is refused.
"""
import difflib


def settled(command: str, like: str, said: dict) -> dict:
    from .missions import competition_config as file           # read at the call: the file is reloaded between runs
    known = dict(getattr(file, 'VISION_' + command.upper()))
    way = {}
    if like:
        if like not in file.VISION_WAYS:
            raise ValueError(f'vision.{command}: no way called {like!r}; there are {", ".join(sorted(file.VISION_WAYS))} (VISION_WAYS in competition_config.py)')
        way = file.VISION_WAYS[like]
    for name in (*way, *said):
        if name not in known:
            near = difflib.get_close_matches(name, known, 1)
            raise TypeError(f'vision.{command} has no setting {name!r}' + (f'; {near[0]!r} is meant?' if near else f'; it has {", ".join(sorted(known))}'))
    return known | way | said
