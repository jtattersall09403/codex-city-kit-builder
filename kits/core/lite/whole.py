"""A build is whole or it is said not to be. `nif.write` works inside `writing`, and `tools/explore.py` asks `unfinished` before it draws.

A build that stopped (a model over its cost, a surface laid by hand, an error) writes nothing and leaves the models of the time before: pictures of those were judged as new
in six kits. Two builds at once in one folder leave models half written. Workers of one build may write side by side."""
import os
import time
from contextlib import contextmanager
from pathlib import Path


def _alive(pid):
    try: os.kill(pid, 0); return True
    except ProcessLookupError: return False
    except PermissionError: return True


def _marks(draft):
    for f in sorted((Path(draft)/'.build').glob('*-*')): yield f, *map(int, f.name.split('-'))


@contextmanager
def writing(paths):
    """Around whatever writes models to .../draft/Data/...: marks each draft folder while it runs and for good when it fails."""
    own = os.getpgrp(); D = {Path(*p.parts[:p.parts.index('Data')]) for p in map(Path, paths) if 'Data' in p.parts}; M = []
    for d in D:
        for f, group, pid in _marks(d):
            if group == own and pid != os.getpid() and _alive(pid): continue
            if group != own and _alive(pid): raise SystemExit(f'another build (process {pid}) is writing {d}: wait for it, or build into a folder of your own')
            f.unlink(missing_ok=True)
        (d/'.build').mkdir(parents=True, exist_ok=True); M.append(d/'.build'/f'{own}-{os.getpid()}'); M[-1].write_text(time.strftime('%d %b %H:%M'))
    yield
    for f in M: f.unlink(missing_ok=True)


def unfinished(draft):
    """A sentence when a build of this draft folder is under way or has failed, else nothing."""
    for f, _, pid in _marks(draft): return f"{draft}: the build of {f.read_text()} {'is still writing' if _alive(pid) else 'stopped before it was done, so the models are older than your change: read its last lines and build again'}"


class Pieces(dict):
    """Models by name, each made once. A second model under a name that is taken is refused: the first would win without a word, and stand in the other's place.

        P = Pieces(); P.make('LampArm', lambda: arm(1.2))          # made; again with the same shape: nothing happens; with another: it stops and says the name"""
    def make(self, name, build):
        m = build() if callable(build) else build
        if name in self and print_of(self[name]) != print_of(m): raise ValueError(f'two models are called {name}: give each its own name')
        return self.setdefault(name, m)


def print_of(mesh):
    """What tells one model from another: its triangles by material, whatever order they were laid in."""
    import numpy as np
    return sorted((k, sum(len(r[0]) for r in rows), *np.round(np.sum([np.abs(np.asarray(r[0], float)).sum((0, 1)) for r in rows], 0), 2).tolist()) for k, rows in mesh.parts.items() if rows)
