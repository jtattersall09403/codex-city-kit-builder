"""A room's furniture as plain upright shapes, to be looked at in our own pictures: build.py CELL --view all --furnished.

The shapes are the outlines of kits/core/furnish/table.json where furnish.json has put them. The game's own pieces are finer; what these show is
where things stand, how big they are and whether the room reads as lived in. Never exported.
"""
import json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
from furnish.put import Thing, table
from lite.mesh import Mesh
MAT = dict(bed='weave', rug='reeds', container='boards', store='weave', small='bronze', station='bronze', hung='weave', over='reeds')
OWN = {'crate': 'boards', 'firewood': 'beam', 'tall jar': 'lime', 'wide jar': 'lime', 'wall shelf': 'beam', 'cloak pegs': 'beam', 'washstand': 'beam', 'scroll chest': 'boards', 'hanging lantern': 'bronze', 'wind chimes': 'bronze', 'store barrel': 'beam'}
TINT = {'drying elves ear': (.5, .62, .32), 'drying frost mirriam': (.55, .66, .4), 'sleeping pallet': (1.05, .95, .8), 'tall jar': (.95, .5, .32), 'wide jar': (1., .7, .5)}


def mesh(k):
    m = Mesh(); P = table()['pieces']; f = json.loads((Path(__file__).resolve().parents[1]/f'rooms/furnish/{k}.json').read_text())
    for r in f['things']:
        if 'pose' not in r: continue
        p = P[r['piece']]; mat = OWN.get(r['piece']) or MAT.get(p['kind'], 'beam'); col = np.array(TINT.get(r['piece'], (1., 1., 1.)))
        for lo, hi, outs in Thing(r, p, r['pose']).layers():
            for o in outs:
                q = Polygon(o).buffer(0).simplify(.012)
                for g in getattr(q, 'geoms', [q]):
                    if g.is_empty or g.area < 1e-4: continue
                    g = np.array(g.exterior.coords)[:-1]; g = g if Polygon(g).exterior.is_ccw else g[::-1]; hi = max(hi, lo+.012)
                    top = np.c_[g, np.full(len(g), hi)]; m.poly(mat, top, col=col); m.poly(mat, np.c_[g, np.full(len(g), lo)][::-1], col=col*.7)
                    for a, b in zip(g, np.roll(g, -1, 0)): m.quad(mat, [*a, lo], [*b, lo], [*b, hi], [*a, hi], col=col)
    return m
