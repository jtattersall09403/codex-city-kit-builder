"""Assemble the place: {piece: Mesh} and placements (piece, position, yaw, scale, owner). One pass, seconds."""
import json, math, sys, time
import numpy as np
import shapely as sh
from shapely.geometry import shape
import skins, plan, shell, streets, walls, landmarks, harbour, nature, props, paddies
from functools import lru_cache
from scipy.ndimage import map_coordinates
from shapely.geometry import Polygon, LineString
from lite.mesh import Mesh
from lite import shade
from ground import G, district, relief, field, SITE

UNIT = 70.


class Place:
    def __init__(self): self.pieces = {}; self.refs = []
    def piece(self, name, m): self.pieces[name] = m
    def put(self, name, at=(0, 0, 0), yaw=0., scale=1., owner=''): self.refs.append((name, tuple(map(float, at)), float(yaw), scale if np.ndim(scale) == 0 else tuple(map(float, scale)), owner))
    def world(self, name, m, owner=''):
        """A one-off mass authored in city metres: re-centre it so its file is local."""
        lo, hi = m.bounds(); c = np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]).round(2); q = Mesh().add(m, -c); self.piece(name, q); self.put(name, c, 0., 1., owner)


@lru_cache(1)
def land():
    """LAND as the game will hold it: the 128-unit grid, streets' ground sunk under the paving."""
    r = relief(); X, Y = np.meshgrid(r.east, r.north); z = r.z/70.; main = field()[3]
    # Open water in front of the hall's quay, and the fort's level yard.
    basin = sh.Polygon([(4, -97), (4, -124), (-2, -131), (10, -136), (34, -124), (40, -97)]); d = sh.distance(basin, sh.points(X, Y)); z = np.where(d < 9, np.minimum(z, -1.9+(d/9)**1.5*3.4), z)
    f = sh.distance(sh.box(-266, -56, -224, -14), sh.points(X, Y)); z = np.where(f < 14, z+(harbour.FORT_Z-.05-z)*np.clip(1-f/14, 0, 1)**1.3, z)
    inside = sh.contains_xy(main.buffer(-2.7), X, Y); z = np.where(inside, G(X, Y)-.35, z)
    isl, _ = harbour.island(); z = np.where(sh.contains_xy(isl.buffer(-1.5), X, Y), 2.1, z)
    q = sh.Polygon(harbour.QUAY); z = np.where(sh.contains_xy(q.buffer(-1.), X, Y), harbour.QUAY_Z-.35, z)
    global _rice; _rice, z = paddies.cells(X, Y, z)
    return r.east, r.north, z


def rice(): land(); return _rice


def height(x, y):
    e, n, z = land(); x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return map_coordinates(z, [((y-n[0])/(n[1]-n[0])).ravel(), ((x-e[0])/(e[1]-e[0])).ravel()], order=1, mode='nearest').reshape(x.shape)


def landmesh():
    x, y, z = land(); m = Mesh(); X, Y = np.meshgrid(x, y); P = np.stack([X, Y, z], -1); m.grid('land', P, P[..., :2]/6., 1., True, True)
    w = 900.; m.quad('water', (-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)); return m


def assemble(coarse=False, green=True, shaded=True):
    p = Place(); t = time.time(); hang = []; B = plan.buildings()
    for b in B.values():
        for l in b['lots']:
            if b['kind'] in ('house', 'stilt'): m, h = shell.shell(l, coarse); p.world('House_'+l['id'].replace('.', '_'), m, l['id']); hang += [dict(q, owner=l['id']) for q in h]
    marks, mon = landmarks.build()
    for k, (m, h) in marks.items(): p.world('Mark_'+k.replace('.', '_'), m, k); hang += [dict(q, owner=k) for q in h]
    for k, (m, at) in mon.items(): p.piece(k, m); p.put(k, at, .0, 1., 'monument')
    o, h = streets.build(); hang += h; own = {k: 'streets' for k in o}
    for f in (harbour.bridge, harbour.quayside, harbour.fort): q, h = f(); o |= q; hang += h
    for k, f in (('StoneQuay', harbour.lowquay), ('StiltDeck', harbour.stilts), ('GrainYard', harbour.yard)): o[k], h = f(); hang += h
    q, h = harbour.roads(height); o |= q; hang += h
    if green:
        w, rr = paddies.build(rice()); o |= w; own.update({k: 'fields' for k in w}); [p.put(*r, owner='fields') for r in rr]
        p.put('Hist', (-181, -92, float(height(-181, -92))), 0., 1., 'Hist')
        busy = sh.union_all([q.buffer(1.) for q, _, _ in rice()]+[paddies.roads()]+[field()[3].buffer(11.), harbour.island()[0].buffer(2), sh.box(-275, -65, -215, -5), sh.Polygon(harbour.QUAY).buffer(3), sh.Point(-181, -92).buffer(11), LineString(district()['composition']['fort']['tollRoad']).buffer(4), sh.box(-14, -98, 40, -60), LineString([(-162, -60), (-196, -58)]).buffer(9), LineString([(-74.4, -155), (-77, -184)]).buffer(10)])
        for r in nature.wild(height, busy): p.put(*r, owner='wild')
    for k, m in o.items(): p.world(k, m, own.get(k, 'ground'))
    o, r = walls.build()
    for k, m in o.items(): p.world(k, m, 'curtain') if k.startswith('Curtain') else p.piece(k, m)
    for a in r: p.put(*a, owner='curtain')
    for lib in (props.kit(), nature.kit()):
        for k, m in lib.items(): p.piece(k, m)
    for h in hang:
        k = h['piece']; own = h.get('owner', 'street')
        if k == 'RoofTerrace': [p.put(*r, owner=own+'.roof') for r in props.terrace(h)]; continue
        if k == 'Awning': n = 5 if h['span'] > 4.2 else 3; p.put(f"Awning{h['colour'].title()}{n}", h['at'], h['yaw'], (h['span']/n, 1., 1.), own); continue
        p.put(k, h['at'], h['yaw'], h.get('scale', 1.), own+('|'+h['door'] if h.get('door') else ''))
    bloom(p, B); street_green(p, B); stalls(p, B)
    for x, s in ((-69.2, 1), (-52.8, 1)): p.put('StairPylon', (x, -57.9, 19.2), 0., 1., 'Hearing')
    for a, b in (((-24.6, -30., 32.), (-15.4, -58., 20.5)), ((-24.6, -30., 32.), (-33.4, -30.6, 26.)), ((-43.4, -43.4, 32.), (-33.4, -30.6, 26.))):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)[:2]); m = Mesh(); props.bunting(m, a-a, b-a); p.piece(f'Bunting{int(L)}', m); p.put(f'Bunting{int(L)}', a, 0., 1., 'shrine')
    p.hang = hang; miss = sorted({x[0] for x in p.refs}-set(p.pieces)); p.refs = [x for x in p.refs if x[0] in p.pieces]
    if miss: print('MISSING', miss)
    print('shaded', shade.place(p.pieces, p.refs, [landmesh().merged()['land'][0]], skip=('leaf', 'cloth', 'water', 'openings', 'gilt', 'sail', 'land')), 'corners', round(time.time()-t, 1), 's') if shaded else None
    print('assembled', len(p.pieces), 'pieces', len(p.refs), 'refs', sum(p.pieces[r[0]].count for r in p.refs), 'triangles', round(time.time()-t, 1), 's'); return p


def street_green(p, B):
    """Pots and bushes at the feet of walls, by corners and beside doors, clear of the way through."""
    r = plan.rnd('green')
    for b in B.values():
        for l in b['lots']:
            if l['style'] == 'imperial' and b['district'] == 'FortThornmoth': continue
            for j, e in enumerate(l['edges']):
                if ':' in e['faces'] or e['faces'] in ('curtain', 'open', 'StiltWalk') or e['length'] < 3.4 or np.ptp(e['ground']) > .9: continue
                a, c = np.array(e['a']), np.array(e['b']); n = np.array([(c-a)[1], -(c-a)[0]])/e['length']; door = [d['t'] for d in l['doors'] if d['edge'] == j]
                spots = [t+g*(1.55/e['length']) for t in door for g in (-1, 1)]+[.6/e['length'], 1-.6/e['length']]
                for t in spots:
                    if not .4/e['length'] < t < 1-.4/e['length'] or r.random() > .5 or any(abs(t-d)*e['length'] < 1.2 for d in door): continue
                    q = a+(c-a)*t+n*.52; k = ['PotPalm', 'PotPalm', 'BloomBush', 'Shrub'][int(r.integers(4))]; p.put(k, (*q, float(plan.street_level(*q))-.02), float(r.uniform(0, 6)), float(r.uniform(.6, .85)), l['id']+'.pots')


MARKETS = dict(Market=7, GableRow=4, SaltCourt=6, Coldbrine=4, Hearing=3, WeighYard=3, Petitioners=3, FortRoad=5, Cistern=2, GrainYard=2, RushWalk=2, BarrackWalk=2, TempleWalk=2)


def stalls(p, B):
    """Stall frames along the sides of the wide streets, with a clear way past and nothing before a door."""
    d = district(); r = plan.rnd('stalls'); solid = sh.union_all([shape(q['footprint']) for q in d['plots'].values()]+[shape(d['wall'])]); bound = solid.boundary; doors = [np.array(l['edges'][x['edge']]['a'])*(1-x['t'])+np.array(l['edges'][x['edge']]['b'])*x['t'] for b in B.values() for l in b['lots'] for x in l['doors']]; used = [np.array(q[1][:2]) for q in p.refs if q[4] in ('square', 'monument', 'yard') or q[0] == 'FireBowl']
    for k, n in MARKETS.items():
        g = shape(d['spaces'][k]['footprint']); x0, y0, x1, y1 = g.bounds; got = 0
        for _ in range(500):
            q = np.array([r.uniform(x0, x1), r.uniform(y0, y1)]); pt = sh.Point(q)
            if got >= n: break
            if not g.contains(pt) or not 1.35 < solid.distance(pt) < 1.9: continue
            w = np.array(bound.interpolate(bound.project(pt)).coords[0]); f = (q-w)/np.hypot(*(q-w)); far = q+f*3.6
            if solid.distance(sh.Point(far)) < .9 or solid.distance(sh.Point(q+f*2)) < 1.8 or any(np.hypot(*(q-u)) < 4.2 for u in used) or any(np.hypot(*(q-u)) < 3. for u in doors): continue
            h = [float(G(*(q+f*a+np.array([-f[1], f[0]])*b))) for a in (-1, 1) for b in (-1.6, 1.6)]
            if np.ptp(h) > .22: continue
            used.append(q); got += 1; p.put('Stall'+['Wine', 'Ochre', 'Rust', 'Indigo', 'Wine'][int(r.integers(5))], (*q, min(h)), math.atan2(f[1], f[0])+math.pi/2, 1., 'stall:'+k)


def bloom(p, B):
    """Bougainvillea and creeper over parapets and the curtain, the stele's flowers, the squares' trees."""
    r = plan.rnd('bloom')
    for b in B.values():
        for l in b['lots']:
            if l['roof'] not in ('flat', 'barrel') or r.random() > .55: continue
            e = [q for q in l['edges'] if ':' not in q['faces'] and q['length'] > 3.5]
            if not e: continue
            e = e[int(r.integers(len(e)))]; t = r.uniform(.25, .75); a, c = np.array(e['a']), np.array(e['b']); n = np.array([(c-a)[1], -(c-a)[0]])/e['length']; h = l['eave']+.95-l['floor']; q = a+(c-a)*t-n*(.09*h-.1 if l['roof'] == 'flat' else 0)
            p.put('BloomHang' if r.random() < .72 else 'IvyHang', (*q, l['eave']+(.95 if l['roof'] == 'flat' else 0)), math.atan2(n[1], n[0])+math.pi/2, float(r.uniform(.7, 1.05)), l['id'])
    for i, w in enumerate(walls.runs()):
        if w['L'] < 7: continue
        for t in r.uniform(.12, .88, 1+int(w['L'] > 14)): q = w['a']+(w['b']-w['a'])*t-w['n']*.55; p.put(['BloomHang', 'IvyHang', 'BloomHang'][int(r.integers(3))], (*q, w['crest']), math.atan2(w['n'][1], w['n'][0])+math.pi/2, float(r.uniform(1.1, 1.7)), 'curtain')
    for (x, y, z), s in (((-57.5, -117.5, 2.4), 1.), ((-1.6, -103., harbour.QUAY_Z), .74)):
        for i, (d, h, k) in enumerate([(1.35, 8.9, 1.15), (1.5, 6.6, 1.3), (1.9, 3.6, 1.3)]):
            for j in range(4):
                if (i+j) % 3 == 1: continue
                a = j*math.pi/2; o = np.array([math.sin(a), -math.cos(a)]); p.put('BloomHang', (x+o[0]*d*s+o[1]*.5*s, y+o[1]*d*s-o[0]*.5*s, z+h*s), a, k*s, 'monument')
    for x, y in ((-74, -112), (-50, -105.5), (-52.5, -117), (-105.5, -118), (-108, -108)): p.put('TreeWide', (x, y, 2.35), x, .85, 'square')
    for x, y, c in ((-76, -106, 'Ochre'), (-70.5, -118, 'Wine'), (-64, -119.5, 'Ochre'), (-49.5, -109.5, 'Wine'), (-50.5, -113, 'Ochre'), (-69.5, -103.5, 'Rust')): p.put('Stall'+c, (x, y, 2.4), 0. if x < -60 else 1.57, 1., 'square')
    for x, y, k in ((-28, -97, 'GrainStack'), (-25, -99, 'GrainStack'), (-31, -99, 'GrainStack'), (-137, -96, 'Well'), (-133, -82, 'Well')): p.put(k, (x, y, float(G(x, y))), x, 1., 'yard')
    for a in np.arange(9)*math.tau/9: q = np.array([-35.1+7.2*math.cos(a), -54.4+7.2*math.sin(a)]); p.put(['PalmMid', 'BloomBush', 'Shrub'][int(a*2) % 3], (*q, 9.), a, .9, 'shrine')


VIEWS = dict(
    Study=dict(eye=(60, -262, 118), aim=(-66, -72, 4), lens=33), Harbour=dict(eye=(47, -128, 8.5), aim=(-34, -78, 12), lens=27), Hall=dict(eye=(17, -121, 3.6), aim=(-10, -107, 7), lens=24), Shrines=dict(eye=(-38.6, -61.3, 11.2), aim=(-24, -38, 17), lens=18), Toll=dict(eye=(-300, -72, 27), aim=(-130, -72, 12), lens=30), Dock=dict(eye=(56.3, -90, 4.3), aim=(54, -48, 6.5), lens=22), Fort=dict(eye=(-196, -58, 15), aim=(-240, -34, 13), lens=26), WestGate=dict(eye=(-186, -66, 6.5), aim=(-158, -58, 9), lens=24), SouthGate=dict(eye=(-80, -181, 5), aim=(-73, -150, 9), lens=26), Cistern=dict(eye=(-97, -107.5, 4.2), aim=(-104, -115, 4.4), lens=22), Yard=dict(eye=(-32, -100, 4.2), aim=(-19, -72, 8), lens=20), StudyNear=dict(eye=(34, -196, 58), aim=(-62, -74, 7), lens=34), Overview=dict(eye=(-52, -262, 98), aim=(-68, -82, 6), lens=34), Island=dict(eye=(96, -170, 40), aim=(-40, -80, 8), lens=30),
    West=dict(eye=(-300, -150, 42), aim=(-120, -80, 8), lens=30), Market=dict(eye=(-70, -114, 4.1), aim=(-60, -60, 13), lens=24),
    Merchants=dict(eye=(-61.5, -112.8, 4.3), aim=(-77, -94, 7.6), lens=20), Head=dict(eye=(-61, -84, 14.2), aim=(-61, -44, 29), lens=20), Court=dict(eye=(-45.5, -56.5, 21), aim=(-74, -50, 27), lens=18), Climb=dict(eye=(-61, -108, 4.1), aim=(-61, -50, 21), lens=26))


def show(p, views, out, maps=None, grey=False, size=(1500, 940), spp=20, tag=''):
    from lite.show import Stage
    s = Stage(skins.SKINS, skins.CUTOUT, maps, grey=grey); s.piece('Land', landmesh().merged()); s.place('Land'); used = {r[0] for r in p.refs}
    for k in used:
        g = p.pieces[k].merged()
        if g: s.piece(k, g)
    for k, at, yaw, sc, _ in p.refs:
        if k in s.data: s.place(k, at, yaw, sc)
    for v in views: q = dict(VIEWS[v]) if isinstance(v, str) else dict(v); name = q.pop('name', v if isinstance(v, str) else 'view'); s.shoot(f'{out}/{name}{tag}.jpg', size=size, spp=spp, **q)


if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(); a.add_argument('views', nargs='*'); a.add_argument('--coarse', action='store_true'); a.add_argument('--grey', action='store_true'); a.add_argument('--out', default='/tmp/thorn'); a.add_argument('--maps'); a.add_argument('--spp', type=int, default=16); a.add_argument('--size', default='1500x940'); a.add_argument('--tag', default=''); a = a.parse_args()
    show(assemble(a.coarse), a.views or ['Overview'], a.out, a.maps, a.grey, tuple(map(int, a.size.split('x'))), a.spp, a.tag)
