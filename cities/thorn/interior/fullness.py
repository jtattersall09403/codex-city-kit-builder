"""How full each floor is beside Skyrim's rooms of its kind (docs/rooms-for-furnishing.md, "How full a room is"): the share of the floor under
standing things, and the share of the walls' length with a thing on them or within 0.45 m of them.   python fullness.py [cells]   about a minute for all"""
import json
import math
import sys
from pathlib import Path
import numpy as np
import shapely as sh
import shapely.affinity
from multiprocessing import Pool
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from shapely.geometry import LineString, Polygon
import build
import furnishing as F

STEP, REACH = .1, .45
#               floor: middle, barest tenth; walls: middle, barest tenth
MID = {'general store': (.20, .16, .62, .46), 'apothecary': (.23, .18, .60, .45), 'books and learning': (.12, .03, .43, .16), 'smith': (.21, .18, .64, .44), 'inn': (.25, .14, .61, .38), 'home': (.28, .19, .73, .55),
       'rich house': (.21, .12, .54, .44), 'temple': (.16, .09, .55, .35), 'guard room': (.23, .17, .65, .53), 'hall': (.19, .09, .57, .29), 'store or works': (.24, .17, .59, .33), 'bunkhouse': (.24, .21, .66, .49)}
OF = dict(shop='general store', store='store or works', works='store or works', hold='store or works', hall='hall', office='hall', guard='guard room', temple='temple', inn='inn', home='home')
OWN = {'ResinShop': 'apothecary', 'ResinShopReturn1': 'apothecary', 'Canal02': 'books and learning', 'ConclaveOne': 'books and learning', 'WestForge': 'smith', 'Cardruhn': 'rich house', 'Cardruhn.1': 'rich house', 'MothCaptain': 'rich house'}


def kind(rec): return OWN.get(rec['shell']) or OF[F.kind(rec)]


def placed(k, rec, things=None):
    """Every piece as it stands: {id: Laid}, in the room's own metres."""
    P = F.C.table()['pieces']; F.Floors.keep.clear(); F.Room.keep.clear(); room = F.Room(rec, F.World(np.load(F.WORK/k/'shell.npy'), F.C.read_solids(F.ROOMS/f'solids/{k}.json')), P); out = {}
    for r in things if things is not None else json.loads((F.ROOMS/f'furnish/{k}.json').read_text())['things']:
        if 'piece' not in r: continue
        try: out[r['id']] = F.C.Laid(room.put(r))
        except F.U.Unput: pass
    return out


def read(k, L=None):
    """{storey z: dict(kind, area, floor, wall, walls, rooms)}; a built hearth, counter or bench stands in the room like any other thing."""
    rec = json.loads((F.ROOMS/f'{k}.json').read_text()); c = build.make(build.layout.cells()[k]); L = placed(k, rec) if L is None else L; o = np.array(c.origin[:2]); T = np.load(F.WORK/k/'shell.npy').reshape(-1, 3, 3).astype('f4')
    scene = rs.EmbreeScene(); TriangleMesh(scene, T); out = {}
    fixed = [(q['position'][2], q['position'][2]+q['extent'][2], sh.affinity.translate(sh.affinity.rotate(sh.box(-q['extent'][0]/2, -q['extent'][1]/2, q['extent'][0]/2, q['extent'][1]/2), q['position'][3], (0, 0), True), *q['position'][:2])) for q in rec['reserves'] if q.get('built') and q['role'] != 'light']
    solid = [(t.lo, t.hi, t.layers) for t in L.values() if not t.flat]+[(a, b, [(a, b, p)]) for a, b, p in fixed]
    for r in c.rooms:
        z = round(float(r.z-c.origin[2]), 2); here = [q for q in solid if z-.2 < q[0] < z+2.2]; e = out.setdefault(z, dict(kind=kind(rec), area=0., cover=0., wall=0., used=0., rooms={}))
        floor = sh.affinity.translate(r.floor, *-o); low = sh.union_all([p for _, _, y in here for a, b, p in y if a < z+1.]) if here else Polygon(); every = sh.union_all([p for _, _, y in here for _, _, p in y]) if here else Polygon()
        area = floor.area; cover = low.intersection(floor).area; ring = list(sh.affinity.translate(r.poly, *-o).exterior.coords); wall = used = 0.; doors = [(q['position'][:2], q['width']/2+.1) for q in rec['doors'] if q['room'] == r.id]; free = []
        ccw = Polygon(ring).exterior.is_ccw
        for a, b in zip(ring, ring[1:]):
            a, b = np.array(a), np.array(b); n = np.linalg.norm(b-a)
            if n < .4: continue
            t = (b-a)/n; m = np.array([-t[1], t[0]])*(1 if ccw else -1); U = np.arange(STEP/2, n, STEP); P = a+U[:, None]*t; O = np.c_[P+m*.7, np.full(len(U), z+1.)].astype('f4'); d = scene.run(O, np.tile(np.r_[-m, 0.], (len(U), 1)).astype('f4'), query='DISTANCE')
            for u, p, w in zip(U, P, d):
                if w > 1.25 or any(math.dist(p, q) < h for q, h in doors): continue          # an opening, not a wall
                wall += STEP; on = every.intersects(LineString([p-m*.05, p+m*REACH])); used += STEP*on
        e['area'] += area; e['cover'] += cover; e['wall'] += wall; e['used'] += used; e['rooms'][r.id.split('.', 1)[1]] = (round(area, 1), round(cover/max(area, .1), 3), round(wall, 1), round(used/max(wall, .1), 3))
    return out


def job(k): return k, read(k)


if __name__ == '__main__':
    n = low = under = 0; S = {}
    with Pool(4) as p:
        for k, R in p.imap(job, sys.argv[1:] or list(build.layout.cells())):
            for z, e in R.items():
                f, w = e['cover']/max(e['area'], .1), e['used']/max(e['wall'], .1); a, b, c, d = MID[e['kind']]; n += 1; bare = f < b or w < d; low += bare; under += f < a or w < c; S.setdefault(e['kind'], []).append((f, w))
                print(f"{k:20s}{z:5.1f} m  {e['kind']:18s}{e['area']:6.0f} m2  floor {f:4.0%} of {a:.0%} ({b:.0%})  walls {w:4.0%} of {c:.0%} ({d:.0%}) {'BARE' if bare else 'under' if f < a or w < c else ''}", *(f'{r} {v[1]:.0%} {v[3]:.0%}' for r, v in e['rooms'].items()) if sys.argv[1:] else ())
    for q, v in sorted(S.items()): print(f'{q:20s}{len(v):4d} floors  middle {np.median([x[0] for x in v]):4.0%} of the floor, {np.median([x[1] for x in v]):4.0%} of the walls;  Skyrim {MID[q][0]:.0%}, {MID[q][2]:.0%}')
    print(n, 'floors;', low, 'under the barest tenth;', under, 'under the middle')
