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
    return loose(m, k)


CLAY, WOOD, IRON, PALE, FOOD, LEAF, RED = (.78, .42, .28), (.8, .62, .42), (.42, .43, .46), (.95, .9, .8), (.85, .55, .3), (.42, .5, .25), (.55, .16, .14)
SORT = (('Wooden|Firewood|Spigot|Flute|Lute|Doll|Ladle|Staff|Bow', 'beam', WOOD), ('Silver|Tankard|BasicPlate|Knife|Ingot|Iron|Hammer|Saw|Tongs|Lantern|Lockpick|Sword|Axe|Mace|Dagger|Arrow|Spear|Flagon|Iron|Gold|Coin', 'bronze', IRON), ('Linen|Paper|Scroll|Bone|Pearl|Salt|Shell|Egg', 'lime', PALE), ('Book|Skill', 'boards', RED),
        ('Elves|Mirriam|Moss|Thistle|Lichen|Leek|Cabbage|Fungal|Grass|Wheat|Canis', 'reeds', LEAF), ('Food|Frog|Snail|Fish|Saltrice|Marsh|Garlic|Bread|Leather|Pelt|Sap|Amber', 'lime', FOOD), ('', 'lime', CLAY))


def loose(m, k):
    """The loose things as their own bounds, round where the piece is as wide as it is deep."""
    import re, goods
    p = Path(__file__).resolve().parents[1]/f'rooms/loose/{k}.json'
    for r in json.loads(p.read_text())['loose'] if p.exists() else []:
        c, hx, hy, _, h = goods.small(r['edid']); mat, col = next((a, b) for w, a, b in SORT if re.search(w, r['edid'])); a = r['pose'][3]; z = r['pose'][2]+goods.SIZE[r['edid']]['from'][2]; mid = np.array(r['pose'][:2])+goods.turned(c, a)
        t = np.linspace(0, 2*np.pi, 11)[:-1]; own = np.c_[np.cos(t)*hx, np.sin(t)*hy] if abs(hx-hy) < .25*max(hx, hy) and 'Book' not in r['edid'] else np.array([[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]]); bottle = h > 3*max(hx, hy) and h < .6
        rings = [(z, 1.), (z+h*.6, 1.), (z+h*.78, .4), (z+h, .35)] if bottle else [(z, .7 if 'Plate' in r['edid'] or 'Bowl' in r['edid'] else 1.), (z+max(h, .012), 1.)]; R = [np.c_[goods.turned(own*s, a)+mid, np.full(len(own), zz)] for zz, s in rings]
        for A, B in zip(R, R[1:]):
            for i in range(len(own)): j = (i+1) % len(own); m.quad(mat, A[i], A[j], B[j], B[i], col=np.array(col)*.9)
        m.poly(mat, R[-1], col=np.array(col))
    return m
