"""One word for time in every command: `seconds`. The four it replaced on 2026-12-28 are still understood, so a mission kept on the deck goes on flying."""
import functools
import inspect

OLD = ('timeout', 'duration', 'deadline_s', 'total_s')


def _hears(fn):
    @functools.wraps(fn)
    def told(*args, **kwargs):
        for old in OLD:
            if old in kwargs:
                if 'seconds' in kwargs:
                    raise TypeError(f'{fn.__name__}: seconds and {old} say the same thing; give seconds')
                kwargs['seconds'] = kwargs.pop(old)
        return fn(*args, **kwargs)
    told.hears_old_words = True
    return told


def takes_old_words(cls):
    """Every public command of `cls` that takes `seconds` and not the old word itself also takes the old word."""
    for name in dir(cls):
        fn = inspect.getattr_static(cls, name)
        if name.startswith('_') or not inspect.isfunction(fn) or getattr(fn, 'hears_old_words', False):
            continue
        takes = inspect.signature(fn).parameters
        if 'seconds' in takes and not any(old in takes for old in OLD):
            setattr(cls, name, _hears(fn))
    return cls
