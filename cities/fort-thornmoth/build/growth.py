"""What grows: rows of `plants` for the game's own plants, thick where nobody walks, cut short where the watch must see. Nothing here is modelled."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import LineString, Point, box
from kit import *
import bluff, hill, river
from lite.plants import KINDS

WALLS = box(X0-1.6, Y0-1.6, X1+1.6, Y1+1.6)
WAYS = sh.union_all([LineString(bluff.ROAD).buffer(2.4), LineString(bluff.TOLL).buffer(2.4), bluff.QUAYS.buffer(.8), box(-219, -25.5, -205.5, -13), box(-224., -41., -212, -29).buffer(.3), box(-196.5, -32.5, -176, -17.5), box(-270.5, -41, -265, -29)])
VIEWS = [Point(e).buffer(4.) for e in ((-296, -44), (-277.5, -36.2), (-204.5, -47.5))]+[LineString([(-277.5, -36.2), (-262, -35)]).buffer(3.2), LineString([(-204.5, -47.5), (-223, -33)]).buffer(2.), LineString([(-296, -44), (-272, -35.5)]).buffer(2.8)]


def rows(p):
    r = np.random.default_rng(61); out = []; keep = sh.union_all([WAYS, *VIEWS]); sh.prepare(keep); sh.prepare(WALLS); q = []
    for n, at, yaw, sc, own in p.refs:          # nothing grows out of a stone or a wall: the feet of all that stands on the hill
        if n.startswith(('Fallen', 'House', 'Wall', 'Tower', 'Gate')) or own in ('FortToll', 'FortWest'): lo, hi = p.pieces[n].bounds(); q.append(Point(at[:2]).buffer(.36*max(hi[0]-lo[0], hi[1]-lo[1])*float(np.max(sc)))) if n.startswith('Fallen') or own else None
    stone = sh.union_all(q); sh.prepare(stone); cliffs = {k: LineString(v[0]) for k, v in bluff.CLIFFS.items()}; rock = sh.union_all([l.buffer(.9 if 'Cut' not in k else .1) for k, l in cliffs.items()]); sh.prepare(rock); taken = []
    def put(kind, x, y, tall, gap):
        k = KINDS[kind]; tall = float(np.clip(tall, k['least'], k['most'])); c = Point(x, y)
        if keep.intersects(c) or stone.intersects(c) or rock.intersects(c) or WALLS.contains(c): return False
        if any((x-a)**2+(y-b)**2 < (gap+g)**2/2 for a, b, g in taken): return False
        z = float(hill.height(x, y)); trunk = kind in ('tree', 'tallpalm', 'banana', 'slim')
        if z < .12 and not (kind == 'leafy' and z > -.35): return False
        if trunk and (keep.distance(c) < tall*.12+1.2 or z+tall > Z+(8. if x < -270 else 6. if y < -62 else 3.5) or WALLS.distance(c) < 9): return False
        w = k['spread']*tall; d = keep.distance(c)*2+.6
        if d < .6*w: return False
        taken.append((x, y, gap)); out.append(dict(kind=kind, at=(x, y, z-.03), tall=round(tall, 2), turn=round(float(r.uniform(0, 6.28)), 2), **({'wide': round(min(d, w), 2)} if d < w else {}))); return True
    # the great ones first: the jungle to the west, a few on the low ground by the river and behind
    for x0, y0, x1, y1, n in ((-291, -91, -274, -58, 26), (-291, -34, -272, 23, 34), (-291, -58, -279, -46, 7), (-274, -91, -205, -70, 40), (-268, 7, -205, 23, 30), (-204, -91, -180, -62, 16), (-215, 2, -190, 12, 6)):
        for _ in range(n*4):
            if n <= 0: break
            kind = r.choice(['tree', 'tallpalm', 'banana', 'tree', 'slim']); n -= put(kind, r.uniform(x0, x1), r.uniform(y0, y1), {'tree': r.uniform(5.5, 10), 'tallpalm': r.uniform(7, 13), 'banana': r.uniform(4.2, 6), 'slim': r.uniform(5, 8)}[kind], 2.3)
    # thickets: a palm or a bush with lesser things about it
    for _ in range(560):
        x, y = r.uniform(BOX[0]+1, BOX[2]-1), r.uniform(BOX[1]+1, BOX[3]-1); d = WALLS.distance(Point(x, y)); near = d < 8
        if near and r.random() < .6: continue
        k = r.choice(['shrub', 'fern', 'leafy']) if near else r.choice(['palm', 'shrub', 'flowering', 'shrub', 'palm', 'leafy']); t = r.uniform(.7, 1.1) if near else {'palm': r.uniform(1.4, 2.6), 'shrub': r.uniform(1., 2.1), 'flowering': r.uniform(1.2, 2.), 'leafy': r.uniform(1., 2.)}[k]
        if put(k, x, y, t, .75):
            for _ in range(int(r.integers(1, 4))): a = r.uniform(0, 6.3); e = r.uniform(.8, 1.7); put(r.choice(['fern', 'fern', 'leafy', 'shrub']), x+e*math.cos(a), y+e*math.sin(a), r.uniform(.55, .95), .42)
    # in the lee of the rock: at each cliff's foot and along its brow
    for n, (line, brow, foot, _, _, a) in bluff.CLIFFS.items():
        import rockface; _, S, Q, N = rockface._line(line, .9)
        for q, v in zip(Q, N):
            for e, ks, lo, hi in ((r.uniform(1.6, 2.6)+a.get('lean', 0), ['fern', 'leafy', 'fern', 'shrub'], .6, 1.2), (-r.uniform(1.1, 1.9), ['fern', 'shrub', 'fern'], .5, .8)):
                if r.random() < .62: put(str(r.choice(ks)), *(q+v*e+r.normal(0, .25, 2)), r.uniform(lo, hi), .45)
    # by the water, and at the foot of the walls where rain runs down
    for _ in range(700):
        x, y = r.uniform(-215, BOX[2]-1), r.uniform(-60, 22); z = float(hill.height(x, y))
        if .1 < z < 1.3: put(str(r.choice(['leafy', 'fern', 'leafy'])), x, y, r.uniform(.7, 1.5), .5)
    for i in range(4):
        a, u, n, _ = SIDES[i]
        for s in np.arange(2, 38, 1.5):
            if r.random() < .45: put(str(r.choice(['fern', 'fern', 'shrub'])), *(a+u*(s+r.uniform(-.5, .5))+n*r.uniform(1.75, 2.3)), r.uniform(.5, .8), .4)
    # inside: what comes up where the setts have parted against a wall, and what the keepers have put in jars
    for x, y, k, t in ((-262.8, -24.6, 'fern', .6), (-262.7, -39.9, 'fern', .55), (-246.6, -24.1, 'fern', .5), (-227.3, -30.1, 'fern', .6), (-229.7, -47.2, 'leafy', .7), (-262.9, -46.0, 'fern', .5), (-243.5, -46.0, 'fern', .5)): out.append(dict(kind=k, at=(x, y, Z), tall=t, wide=round(KINDS[k]['spread']*t*.7, 2), fixture='joint', why='the setts have parted here against the wall and nobody pulls it'))
    for i, (n, at, yaw, sc, own) in enumerate([v for v in p.refs if v[0] == 'PlantPot']): out.append(dict(kind=('fern', 'leafy', 'palm', 'flowering')[i % 4], at=(at[0], at[1], at[2]+SOIL), tall=(.7, .75, 1.1, .8)[i % 4], wide=1., fixture='ARGFtmPlantPot'))
    for i, v in enumerate(out): v['id'] = f'ftm-plant-{i:03d}'
    return out


SOIL = .50
POTS = [(-239.3, -23.95), (-242.6, -24.0), (-246.9, -19.4), (-243.1, -19.4), (-224.0, -28.6)]


def pot():
    """An old Legion jar with its neck broken off, planted."""
    m = mesh.Mesh(); m.lathe('tile', (0, 0, 0), [(.17, 0), (.19, .03), (.33, .30), (.31, .52), (.33, .56), (.27, .55), (.26, .48)], 10, [.6, .7, 1., .95, 1.05, .8, .4]); a = np.arange(10)*math.tau/10; m.poly('court', np.column_stack((.27*np.cos(a), .27*np.sin(a), np.full(10, SOIL))), None, (.42, .30, .20)); m.solid((0, 0, .28), (.6, .6, .56)); return m
