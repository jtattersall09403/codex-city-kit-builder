"""Opaque brackish bank stock. Root positions are in the graded site frame."""
from collections import defaultdict
from functools import partial
from math import cos, sin, tau, floor
from random import Random

import numpy as np
import shapely as sh


# The dry bank is interpolated separately on the LAND grid and display
# triangles. At the tight southern creek bend their maximum measured
# downward discrepancy at a root was 285 mm. Bury the bases through both.
BASE = -.32


def _stone(f, r, scale):
    """Part buried, water-worn rubble. A low irregular crown breaks the skyline."""
    n = 4 if f.lod else 7
    bottom, rim = [], []
    for i in range(n):
        a = i*tau/n
        s = scale*r.uniform(.39, .59)
        x, y = s*cos(a), .76*s*sin(a)
        bottom.append((x, y, BASE))
        rim.append((.82*x, .82*y, scale*r.uniform(.05, .2)))
    for j in range(n):
        f.face('basalt', [bottom[j-1], bottom[j], rim[j], rim[j-1]])
        f.face('splash', [rim[j-1], rim[j], (.09, -.03, .3*scale)])


def _tuft(f, r, kind, size):
    broad = kind == 'fan'
    tall = kind == 'reed'
    n = 8 if broad else 12
    for j in range(n):
        # Every fourth leaf survives with the same bend, tip and hue at distance.
        a = j*2.4 + r.uniform(-.22, .22)
        h = size*r.uniform(.71, 1.1)*(1.55 if tall else 1. if broad else .66)
        reach = size*r.uniform(.35, .78)*(1.35 if broad else .74 if tall else 1.)
        w = size*(.195 if broad else .053)
        tip = (reach, r.uniform(-.1, .1), h*(.68 if broad else .96))
        if f.lod and j % 4:
            continue
        with f.at(a=a):
            root = (0, 0, BASE)
            mat = 'rush' if j % 5 == 3 else 'moss' if j % 3 == 1 else 'leaf'
            if f.lod:
                w *= 1.65
            left, right = (.47*reach, -w, .81*h), (.47*reach, w, .79*h)
            if broad and not f.lod:
                # A raised central vein, with the outer blades folding down.
                vein = (.46*reach, 0, .94*h)
                f.sheet(mat, [root, left, vein])
                f.sheet(mat, [vein, left, tip])
                f.sheet(mat, [root, vein, right])
                f.sheet(mat, [vein, tip, right])
            else:
                f.sheet(mat, [root, left, tip, right])
    if tall and not f.lod:
        h = 1.61*size
        f.sheet('rush', [(-.014, 0, BASE), (.014, 0, BASE), (.15, 0, h), (.12, 0, h)])
        for i in range(2):
            with f.at(.135, 0, h, i*tau/4):
                f.sheet('straw', [(0, 0, -.04), (.047, 0, .08), (.034, 0, .26), (-.043, 0, .13)])


def _batch(f, roots):
    for x, y, z, kind, size, seed in roots:
        r = Random(seed)
        with f.at(x, y, z, r.random()*tau):
            if kind == 'stone':
                _stone(f, r, size)
            else:
                _tuft(f, r, kind, size)


def _habitat(plan, land, field):
    x, y = plan['quay']
    keep = [field.required, field.protected, sh.Polygon(plan['curtain']).buffer(2),
            sh.box(x-10, y-33, x+9, y+33), sh.box(-13, -81, 42, -71)]
    if plan.get('fort'):
        fort = plan['fort']
        x, y = fort['x'], fort['y'] + fort['side']/2
        keep.append(sh.box(x-8, y-2, x+8, y+39))
    # The entire longest fan, including its drooping tip, must clear the water.
    area = land.intersection(sh.box(-235, -253, 90, 99)).buffer(-1.58)
    return area.difference(sh.union_all(keep).buffer(1.65))


def _scatter(area, zone, count, kinds, seed):
    """Draw broken colonies with many shallow outliers and a denser core."""
    rng = np.random.default_rng(seed)
    zone = area.intersection(zone)
    if zone.is_empty:
        return
    sh.prepare(zone)
    x, y, X, Y = zone.bounds
    cx, cy = rng.uniform([x, y], [X, Y], (30000, 2)).T
    centres = np.column_stack((cx, cy))[sh.contains_xy(zone, cx, cy)]
    r = Random(seed)
    for x, y in centres:
        a, size = r.random()*tau, r.uniform(.72, 1.18)
        dominant = r.choice(kinds)
        for i in range(r.randint(6, 18)):
            u, v = r.gauss(0, 2.8), r.gauss(0, 1.12)
            px, py = x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)
            if not sh.contains_xy(zone, px, py):
                continue
            kind = dominant if r.random() < .68 else r.choice(kinds)
            yield float(px), float(py), kind, size*r.uniform(.74, 1.21), r.getrandbits(32)
            count -= 1
            if not count:
                return


def install(lib, place, plan, land, field):
    """Seed silt edges, open meadow and paddy margins. No actor collision."""
    area = _habitat(plan, land, field)
    fields = sh.union_all([sh.box(x-12, y-8, x+12, y+8) for x, y in plan['paddies']])
    coast = land.boundary.buffer(12)
    bank = ['reed', 'reed', 'grass', 'fan', 'stone']
    meadow = ['grass', 'grass', 'grass', 'fan', 'reed']
    groups = [(coast, 870, bank), (fields.buffer(10), 520, meadow),
              (sh.box(-229, -33, 32, 96), 295, ['fan', 'grass', 'reed']),
              (sh.box(-222, -246, 43, -104), 265, meadow)]
    roots = [p for i, (zone, n, kinds) in enumerate(groups)
             for p in _scatter(area, zone, n, kinds, 4041+i)]
    if not roots:
        return
    x, y = np.asarray([p[:2] for p in roots]).T
    batches = defaultdict(list)
    for (x, y, kind, size, seed), z in zip(roots, field(x, y)):
        if z <= field.report['waterLocal_m']:
            continue
        batches[floor(x/32), floor(y/32)].append((x, y, float(z), kind, size, seed))
    for (i, j), items in sorted(batches.items()):
        key = f'ReedBank{i+32:02d}{j+32:02d}'
        ox, oy, oz = items[0][:3]
        lib[key] = partial(_batch, roots=tuple((x-ox, y-oy, z-oz, k, s, r)
                                              for x, y, z, k, s, r in items))
        place(key, ox, oy, oz, 0, 'Reed bank')
