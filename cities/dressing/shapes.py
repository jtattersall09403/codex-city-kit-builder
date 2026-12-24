"""Every shape the kit has, and how it is asked for in a make. pieces/*.py fill SHAPES; build(word, make) gives the shaded model.

@shape('narrow wall shelf', 'WallShelf', 'hung', (.70, .24, .25), tried='...', rooms='...', hang=1.35)
def _(k): ...              # k is make.K: ask it for uprights, decks, joints and hooks, and it builds them as its people do
"""
import functools
import importlib
from pathlib import Path
import numpy as np
from make import K, WORDS
from lite import shade

SHAPES = {}
STEP = dict(arg='Arg', imp='Imp', dun='Dun', poo='Poo')
FLOOR = [[(-6, -6, 0), (6, -6, 0), (6, 6, 0)], [(-6, -6, 0), (6, 6, 0), (-6, 6, 0)]]
WALL = [[(-6, .002, -3), (6, .002, -3), (6, .002, 5)], [(-6, .002, -3), (6, .002, 5), (-6, .002, 5)]]


def shape(word, key, kind, size, tried, rooms, hang=None, stand=None, front='-y', wall=True, **more):
    """size: width, depth, height at most. hang: metres from the floor to its lowest point. stand: where a person stands to use it; None works it out;
    False: nobody uses it. wall: its back goes to a wall."""
    def keep(f):
        assert key not in {s['key'] for s in SHAPES.values()}, key
        SHAPES[word] = dict(key=key, kind=kind, size=size, tried=tried, rooms=rooms, hang=hang, stand=stand, front=front, wall=wall, make=f, file=Path(f.__code__.co_filename).stem, **more); return f
    return keep


def load():
    if not SHAPES:
        for p in sorted((Path(__file__).parent/'pieces').glob('*.py')): importlib.import_module(f'pieces.{p.stem}')
    return SHAPES


def name(word, make): return f'ARGDre{STEP[make]}{load()[word]["key"]}'


@functools.lru_cache(None)
def build(word, make, shaded=True):
    s = load()[word]; k = K(make); k.n = sum(map(ord, s['key'])) % 97; s['make'](k)
    for mat, rows in k.m.parts.items():                 # the wall and the floor cut off what a crooked pole or a turned foot would put through them
        for i, (P, U, C, N) in enumerate(rows):
            if s['wall']: P = np.where([[[False, True, False]]], np.minimum(P, 0), P)
            if s['hang'] is None: P = np.where([[[False, False, True]]], np.maximum(P, 0), P)
            rows[i] = (P, U, C, N)
    if shaded:
        hung = s['hang'] is not None; extra = ([] if hung else [FLOOR])+([WALL] if s['wall'] else [])
        shade.place({word: k.m}, [(word, (0, 0, 0), 0., 1., None)], extra, low=.46, reach=.30, near=.004)
    return k


def heads(tops):
    """Room over each flat place, up to the next one above it; None where nothing is above."""
    out = []
    for t in tops:
        a = np.array(t['box']); over = [q['z'] for q in tops if q['z'] > t['z']+.02 and min(a[2], q['box'][2])-max(a[0], q['box'][0]) > .05 and min(a[3], q['box'][3])-max(a[1], q['box'][1]) > .03]
        out.append({**t, 'head': round(min(over)-t['z']-.022, 3) if over else None})
    return out
