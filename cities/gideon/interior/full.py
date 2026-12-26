"""How full each room is beside Skyrim's rooms of its kind: python cities/gideon/interior/full.py [ROOM...]

Floor covered: the share of the floor a person could stand on (1.8 m clear over it) that furniture stands on, rugs left out. Walls used: the share of the
wall's length with a thing on it or within 0.45 m of it. Both over all of a room's floors together. The figures to come near are the table in
docs/rooms-for-furnishing.md, "How full a room is": the middle room of a kind is the aim and no quota, the barest tenth is the least."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'kits/core'))
from furnish import check as fc                                         # noqa: E402

CELL = .1
MARK = {'general store': (20, 16, 62, 46), 'apothecary': (23, 18, 60, 45), 'books and learning': (12, 3, 43, 16), 'smith': (21, 18, 64, 44), 'inn': (25, 14, 61, 38), 'home': (28, 19, 73, 55),
        'rich house': (21, 12, 54, 44), 'temple': (16, 9, 55, 35), 'guard room': (23, 17, 65, 53), 'hall': (19, 9, 57, 29), 'store or works': (24, 17, 59, 33), 'bunkhouse': (24, 21, 66, 49)}


def grounds(rec, w):
    """For each level of the room: (height, corner of the grid, cells a person could stand on, those of them beside a wall)."""
    out, levels = [], {}
    for z in rec['zones']:
        levels.setdefault(round(z['lo'][2] * 5) / 5, []).append(z)
    for _, Z in sorted(levels.items()):
        fl = Z[0]['lo'][2]
        lo, hi = np.min([z['lo'][:2] for z in Z], 0) - .3, np.max([z['hi'][:2] for z in Z], 0) + .3
        n = np.ceil((hi - lo) / CELL).astype(int)
        p = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 2) * CELL + lo + CELL / 2
        at = lambda h: np.column_stack((p, np.full(len(p), fl + h)))
        ok = (np.abs(w.cast(at(.9), [0, 0, -1]) - .9) < .12) & (w.cast(at(.9), [0, 0, 1]) > .9)
        near = np.zeros(len(p), bool)
        for d in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]):       # beside a wall: something 0.25 m away or less, at knee and at eye
            near |= (w.cast(at(.5), d) < .25) & (w.cast(at(1.6), d) < .30)
        ok = ok.reshape(n)
        lab, k = ndi.label(ok)
        if k:
            size = ndi.sum(ok, lab, range(1, k + 1))
            ok = np.isin(lab, 1 + np.flatnonzero(size >= 300))         # three square metres and more
        out.append((fl, lo, ok, ok & near.reshape(n)))
    return out


def full(rec, room, w):
    """(square metres, share of the floor covered, share of the walls used)"""
    import shapely
    area = cover = run = on = 0
    S = [(o, a, b) for i, k, o, a, b in fc.shapes(room) if k != 'rug']
    for fl, lo, ok, wall in grounds(rec, w):
        x, y = (np.indices(ok.shape).reshape(2, -1).T * CELL + lo + CELL / 2).T
        here = [(shapely.Polygon(o), a) for o, a, b in S if fl - .2 < a < fl + 2.2]
        low, any_ = shapely.unary_union([o for o, a in here if a < fl + 1.]), shapely.unary_union([o for o, a in here]).buffer(.40)
        c, u = shapely.contains_xy(low, x, y).reshape(ok.shape), shapely.contains_xy(any_, x, y).reshape(ok.shape)
        area += ok.sum(); cover += (ok & c).sum(); run += wall.sum(); on += (wall & u).sum()
    return area * CELL ** 2, cover / max(area, 1), on / max(run, 1)


def of(name):
    d = HERE / 'rooms' / name
    rec, fit = json.loads((d / 'room.json').read_text()), json.loads((d / 'furnish.json').read_text())
    T = np.load(d / 'shell.npy')
    _, room = fc.check(rec, fit, fc.read_solids(d / 'solids.json'), drawn=T)
    return name, fit.get('use') or fit['kind'], *full(rec, room, fc.Drawn(T, fc.read_solids(d / 'solids.json')))


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as p:
        for n, k, a, f, w in p.map(of, sys.argv[1:] or sorted(q.name for q in (HERE / 'rooms').iterdir())):
            print(f'{n:26} {k:12} {a:6.1f} m2   floor {f:4.0%}   walls {w:4.0%}', flush=True)
