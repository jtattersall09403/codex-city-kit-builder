"""Assemble the place: {piece: Mesh} and placements (piece, position, yaw, scale, owner). One pass, seconds."""
import json, math, sys, time
import numpy as np
import shapely as sh
from shapely.geometry import shape
import fort, settle, props, skins, plan, shell, streets, walls, landmarks, harbour, nature, props, paddies, uses, lime
from functools import lru_cache
from scipy.ndimage import map_coordinates
from shapely.geometry import Polygon, LineString, Point
from lite.mesh import Mesh
from lite import shade, collide, faces as backs
from ground import G, district, relief, field, SITE

UNIT = 70.


class Place:
    def __init__(self): self.pieces = {}; self.refs = []
    def piece(self, name, m): self.pieces[name] = m
    def put(self, name, at=(0, 0, 0), yaw=0., scale=1., owner=''): self.refs.append((name, tuple(map(float, at)), float(yaw), scale if np.ndim(scale) == 0 else tuple(map(float, scale)), owner))
    def world(self, name, m, owner=''):
        """A one-off mass authored in city metres: re-centre it so its file is local."""
        lo, hi = m.bounds(); c = np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]).round(2); q = Mesh().add(m, -c); self.piece(name, q); self.put(name, c, 0., 1., owner)


def lane_flags(p, B, lanes=('CrownLane', 'UpperPass', 'EastWalk', 'NineWay', 'SaltSteps', 'LowerPass'), every=6.5):
    """Lines of small flags from wall to wall over the stair lanes, where nothing may stand on the ground."""
    lots = [(Polygon(l['poly']), l) for b in B.values() for l in b['lots']]; m = Mesh(); props.bunting(m, (-3, 0, 0), (3, 0, 0), .5); p.piece('LaneFlags', m); n = 0; put = [r for r in p.refs if r[0].startswith(('House', 'Mark', 'WallPylon', 'Curtain', 'GreatGate', 'StairPylon'))]; T = backs.world(p.pieces, put, ())[0]; rays = backs._scene(T)
    for k in lanes:
        g = shape(district()['spaces'][k]['footprint']); got = []; X, Y = np.meshgrid(np.arange(*g.bounds[0::2], .7), np.arange(*g.bounds[1::2], .7))
        for x, y in np.c_[X.ravel(), Y.ravel()]:
            if not g.contains(Point(x, y)) or any(np.hypot(x-u, y-v) < every for u, v in got): continue
            best = None
            for t in np.arange(8)*math.pi/8:
                e = np.array([math.cos(t), math.sin(t)]); ends = []
                for s in (-1, 1):
                    r = LineString([(x, y), (x+s*e[0]*7, y+s*e[1]*7)]); hit = [(r.intersection(q).distance(Point(x, y)), l) for q, l in lots if q.intersects(r)]; ends.append(min(hit, key=lambda h: h[0]) if hit else None)
                if all(ends) and 2.4 < sum(h[0] for h in ends) < 9.5 and (best is None or sum(h[0] for h in ends) < best[0]): best = (sum(h[0] for h in ends), e, ends)
            if best is None: continue
            L, e, ends = best; low = max(float(G(x+e[0]*o, y+e[1]*o)) for o in (-1.2, 0, 1.2)); z = [min(low+4.5+.3*(n % 3), l['eave']-.4) for _, l in ends]
            if min(z) < low+3.2: continue
            for top in np.arange(min(z), low+3.2, -.4):          # from the wall that is there at that height, not from the plan's outline: walls lean, and some houses are lower
                o = np.array([x, y, top])+np.array([*e, 0])*(ends[1][0]-ends[0][0])/2; a, b = backs.strung(rays, T, o, e)
                if min(a, b) > .5 and a+b < 10.5: got.append((x, y)); n += 1; p.put('LaneFlags', o+np.array([*e, 0])*(b-a)/2, math.atan2(e[1], e[0]), ((a+b)/6, 1., 1.), k); break
    print('lines of flags', n)


@lru_cache(1)
def land():
    """LAND as the game will hold it: the 128-unit grid, streets' ground sunk under the paving."""
    r = relief(); X, Y = np.meshgrid(r.east, r.north); z = r.z/70.; main = field()[3]
    # Open water in front of the hall's quay, and the fort's level yard.
    basin = sh.Polygon([(4, -97), (4, -124), (-2, -131), (10, -136), (34, -124), (40, -97)]); d = sh.distance(basin, sh.points(X, Y)); z = np.where(d < 9, np.minimum(z, -1.9+(d/9)**1.5*3.4), z)
    w_, h_ = 12.6, 5.2; d = np.hypot(np.maximum(np.abs(X-uses.SHIP['at'][0])-w_, 0), np.maximum(np.abs(Y-uses.SHIP['at'][1])-h_, 0)); z = np.where(d < 4, np.minimum(z, -2.6+(d/4)**1.5*3.2), z)          # the ship's berth, dredged so she floats
    f = sh.distance(sh.box(-266, -56, -224, -14), sh.points(X, Y)); z = np.where(f < 14, z+(harbour.FORT_Z-.05-z)*np.clip(1-f/14, 0, 1)**1.3, z); z = fort.ground(X, Y, z)
    inside = sh.contains_xy(main.buffer(-2.7), X, Y); o = np.linspace(-1.3, 1.3, 7); z = np.where(inside, np.min([G(X+i, Y+j) for i in o for j in o], 0)-.3, z)          # the lowest paving near each post of the grid, so no slope of land comes up through a stair foot
    edge = sh.contains_xy(main.buffer(-1.2), X, Y) & ~inside; z = np.where(edge, np.minimum(z, np.min([G(np.clip(X+i, *main.bounds[::2]), np.clip(Y+j, *main.bounds[1::2])) for i in o for j in o], 0)-.3), z)          # and none under the curtain's inner foot
    for b in plan.buildings().values():          # and none through a house whose back stands in the hill
        if b['district'] in ('FortThornmoth', 'Island', 'StiltRow'): continue
        for l in b['lots']:
            q = sh.Polygon(l['poly']); m = sh.distance(q, sh.points(X, Y)) < 1.5; m &= sh.contains_xy(main.buffer(.4), X, Y); z = np.where(m, np.minimum(z, l['floor']-.3), z)
    isl, _ = harbour.island(); z = np.where(sh.contains_xy(isl.buffer(-1.5), X, Y), 2.1, z)
    q = sh.Polygon(harbour.QUAY); z = np.where(sh.contains_xy(q.buffer(-1.), X, Y), harbour.QUAY_Z-.35, z)
    far = sh.distance(main, sh.points(X, Y)); out = far > 0; move = out & (far < 16); step = .55*abs(r.east[1]-r.east[0])          # outside the wall no bank steeper than 29 degrees: the high side gives way
    for _ in range(60):
        q = np.where(out, z, 99.); n = np.full_like(z, 99.); n[1:] = np.minimum(n[1:], q[:-1]); n[:-1] = np.minimum(n[:-1], q[1:]); n[:, 1:] = np.minimum(n[:, 1:], q[:, :-1]); n[:, :-1] = np.minimum(n[:, :-1], q[:, 1:]); q = np.where(move, np.minimum(z, n+step), z)
        if (q == z).all(): break
        z = q
    # The hill behind the curtain never leans out through its face: a post of the grid next to one outside stands no higher than the ground out there
    z = paddies.beside(z, sh.contains_xy(main, X, Y))
    global _rice; _rice, z = paddies.cells(X, Y, z)
    for _ in range(400):          # the game's grid can climb 14.5 m between two points at most; the high side gives way, under the walls
        q = z.copy(); q[1:] = np.minimum(q[1:], z[:-1]+14.2); q[:-1] = np.minimum(q[:-1], z[1:]+14.2); q[:, 1:] = np.minimum(q[:, 1:], z[:, :-1]+14.2); q[:, :-1] = np.minimum(q[:, :-1], z[:, 1:]+14.2)
        if (q == z).all(): break
        z = q
    return r.east, r.north, z


def solid(m, l, kind='house', foot=True):
    """A lot's walls as leaning convex blocks, a clear pocket at its door, and the way up to a raised sill. foot: out to the stone course that is drawn before the wall."""
    lean = shell.LEAN if l['style'] in ('dres', 'civic', 'velothi') and l['roof'] != 'barrel' else (.03 if l['style'] == 'imperial' else 0.); rows = []
    for d in l['doors']: e = l['edges'][d['edge']]; q, n = plan.world(e, d['t']); rows.append((q, n, d['width']+.35 if kind == 'house' else 4., l['floor'], d['height']+.2 if kind == 'house' else 4.4, .8 if kind == 'house' else 1.6))
    collide.prism(m, l['poly'], l['base']-.6, l['eave'], lean, rows, shell.footed(l) if foot else None)


@lru_cache(1)
def rice(): land(); return paddies.shored(_rice, height)


def height(x, y):
    e, n, z = land(); x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return map_coordinates(z, [((y-n[0])/(n[1]-n[0])).ravel(), ((x-e[0])/(e[1]-e[0])).ravel()], order=1, mode='nearest').reshape(x.shape)


def ground_tint(X, Y, z):
    """Land colour: dark and rich by water and in the hollows, dry on the rises, never one flat green."""
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(8); f = lambda s: (lambda n: n/n.std())(gaussian_filter(r.normal(size=z.shape), s)); a, b = f(3), f(12); wet = np.interp(z, [-.5, .2, 1.4, 6, 14], [1., .85, .35, .1, 0.]); k = np.clip(.80+.07*a+.09*b-.20*wet, .4, 1.1); return k[..., None]*(np.array([1., 1., 1.])+np.clip(b, -1.5, 1.5)[..., None]*[.10, .0, -.05]-wet[..., None]*[.14, .0, .02])


def landmesh():
    x, y, z = land(); m = Mesh(); X, Y = np.meshgrid(x, y); P = np.stack([X, Y, z], -1); m.grid('land', P, P[..., :2]/6., ground_tint(X, Y, z), True, True)
    w = 900.; m.quad('water', (-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)); return m


FAR = False          # set by coarse.mode: far cuts squeeze a wall onto one sheet


def assemble(coarse=False, green=True, shaded=True, dressed=True):
    p = Place(); t = time.time(); hang = []; B = plan.city(); feet = {}
    for b in B.values():
        for l in b['lots']:
            if b['kind'] in ('house', 'stilt'): m, h = shell.shell(l, coarse); coarse or FAR or l['roof'] != 'flat' or settle.tops(m, l['eave']+.2, l['eave']+.95); coarse or FAR or l['roof'] not in ('gable', 'hip', 'barrel') or settle.tops(m, l['eave']-.5, l['eave']+.6, .10, 6., ('openings', 'gilt')); walls_ = len(m.hulls); solid(m, l, foot=False); feet['House_'+l['id'].replace('.', '_')] = (l, b['kind'], 'house', walls_, len(m.hulls)); p.world('House_'+l['id'].replace('.', '_'), m, l['id']); hang += [dict(q, owner=l['id']) for q in h]
    marks, mon = landmarks.build()
    lots = {l['id']: (l, b['kind']) for b in B.values() for l in b['lots']}
    for k, (m, h) in marks.items():
        if lots[k][1] not in ('palace', 'shrine'): walls_ = len(m.hulls); solid(m, *lots[k], foot=False); feet['Mark_'+k.replace('.', '_')] = (lots[k][0], lots[k][1], lots[k][1], walls_, len(m.hulls))
        p.world('Mark_'+k.replace('.', '_'), m, k); hang += [dict(q, owner=k) for q in h]
    for k, (m, at) in mon.items(): p.piece(k, m); p.put(k, at, .0, 1., 'monument')
    o, h = streets.build(); hang += h; rills(o); own = {k: 'streets' for k in o}
    for f in (harbour.bridge, harbour.quayside): q, h = f(); o |= q; hang += h
    for k, f in (('StoneQuay', harbour.lowquay), ('StiltDeck', harbour.stilts), ('GrainYard', harbour.yard)): o[k], h = f(); hang += h
    q, h = harbour.roads(height); o |= q; hang += h
    if green:
        w, rr = paddies.build(rice()); o |= w; own.update({k: 'fields' for k in w}); [p.put(*r, owner='fields') for r in rr]
        p.put('Hist', (-181, -92, float(height(-181, -92))), 0., 1., 'Hist')
        busy = sh.union_all([q.buffer(1.) for q, _, _ in rice()]+[paddies.roads()]+[field()[3].buffer(11.), harbour.island()[0].buffer(2), sh.box(-292, -92, -176, 24), sh.Polygon(harbour.QUAY).buffer(3), sh.Point(-181, -92).buffer(11), LineString([(-225, -22), (-176, -22)]).buffer(3.6), sh.Point(-87, -162.5).buffer(6), sh.Point(-219, -36).buffer(5), sh.Point(-171, -78).buffer(8), LineString(district()['composition']['fort']['tollRoad']).buffer(4), sh.box(-14, -98, 40, -60), LineString([(-162, -60), (-196, -58)]).buffer(9), LineString([(-74.4, -155), (-77, -184)]).buffer(10)])
        for r in nature.wild(height, busy): p.put(*r, owner='wild')
    for k, m in o.items(): p.world(k, m, own.get(k, 'ground'))
    o, r = walls.build()
    for k, m in o.items():
        if k.startswith('Curtain') and not (coarse or FAR): z = m.bounds()[1][2]; settle.tops(m, z-1.1, z)
        p.world(k, m, 'curtain') if k.startswith('Curtain') else p.piece(k, m)
        if k.startswith(('WallPylon', 'GreatGate')) and not (coarse or FAR): z = m.bounds()[1][2]; settle.tops(m, z-4.2, z-1.4, .05)
    for a in r: p.put(*a, owner='curtain')
    for lib in (props.kit(), nature.kit()):
        for k, m in lib.items(): p.piece(k, m)
    shut = sh.union_all([shape(q['footprint']) for q in district()['plots'].values()]+[shape(district()['wall'])]); sh.prepare(shut); cloths = []
    for h in hang:
        k = h['piece']; own = h.get('owner', 'street')
        if k == 'RoofTerrace': [p.put(*r, owner=own+'.roof') for r in props.terrace(h)]; continue
        if k == 'Awning':          # none where a lane is too narrow, too low, or already roofed from the other side
            y_, q_ = h['yaw'], np.array(h['at'], float); n_ = np.array([math.sin(y_), -math.cos(y_)]); s_ = np.array([-n_[1], n_[0]])*h['span']/2
            if shut.distance(sh.Point(q_[:2]+n_*3.)) < .5 or any(np.hypot(*(c-q_[:2]-n_*1.7)) < 2.9 for c in cloths) or max(float(G(*(q_[:2]+n_*o+s_*g))) for o in (.6, 1.7) for g in (-1, 0, 1)) > q_[2]-2.75: continue
            cloths.append(q_[:2]+n_*1.)
        if k == 'Awning': n = 5 if h['span'] > 4.2 else 3; p.put(f"Awning{h['colour'].title()}{n}", h['at'], h['yaw'], (h['span']/n, 1., 1.), own); continue
        p.put(k, h['at'], h['yaw'], h.get('scale', 1.), own+('|'+h['door'] if h.get('door') else ''))
    for x, s in ((-69.2, 1), (-52.8, 1)): p.put('StairPylon', (x, -55.4, 19.2), 0., 1., 'Hearing')
    bloom(p, B); street_green(p, B); stalls(p, B); coarse or FAR or free(p); coarse or FAR or fixed(p); uses.place(p, height)
    for a, b in (((-24.6, -30., 32.), (-20.6, -42.4, 25.5)), ((-24.6, -30., 32.), (-33.4, -30.6, 26.)), ((-43.4, -43.4, 32.), (-33.4, -30.6, 26.))):
        a, b = [np.array([*landmarks.TURRETS.get(q[:2], q[:2]), q[2]]) for q in (a, b)]; L = np.hypot(*(b-a)[:2]); m = Mesh(); props.bunting(m, a-a, b-a); p.piece(f'Bunting{int(L)}', m); p.put(f'Bunting{int(L)}', a, 0., 1., 'shrine')
    lane_flags(p, B)
    p.refs = [x for x in p.refs if not (x[0] in ('PotPalm', 'BloomBush', 'Shrub') and abs(x[1][2]-float(G(*x[1][:2]))) < .4 and np.ptp([float(G(x[1][0]+i, x[1][1]+j)) for i, j in ((-.6, 0), (.6, 0), (0, -.6), (0, .6))]) > .2)]          # nothing grows on a stair
    p.plants, p.wild, p.climbers = [], [], []
    if green: import green as greens; greens.rows(p); coarse or FAR or greens.climbers(p, B)
    p.hang = hang; miss = sorted({x[0] for x in p.refs}-set(p.pieces)); p.refs = [x for x in p.refs if x[0] in p.pieces]
    if miss: print('MISSING', miss)
    if dressed and green and not coarse: import dress; dress.place(p, height)
    [fitted(m) for m in p.pieces.values()]; footing(p, feet)
    [lime.settle(m, FAR) for m in p.pieces.values()]
    print('shaded', shade.place(p.pieces, p.refs, [landmesh().merged()['land'][0]], skip=('leaf', 'cloth', 'water', 'openings', 'gilt', 'land'), store=SITE.parents[1]/'work/Thorn/shade.pkl'), 'corners', round(time.time()-t, 1), 's') if shaded else None
    for k, m in p.pieces.items():          # a corner of paving is never black: the game darkens it once more itself
        if shaded and k.startswith('Pave'):
            for n in ('trim', 'setts', 'flags'):
                if n in m.parts: m.parts[n] = [(P, U, C*np.maximum(1, (.30+.40*C.mean(-1, keepdims=True))/np.maximum(C.mean(-1, keepdims=True), .05)), N) for P, U, C, N in m.parts[n]]
    merge(p, B)
    print('assembled', len(p.pieces), 'pieces', len(p.refs), 'refs', sum(p.pieces[r[0]].count for r in p.refs), 'triangles', round(time.time()-t, 1), 's'); return p


def fitted(m):
    """The shapes that are put on after the goods are set down. A part named `trim+` is not there for whatever looks for free ground, and one named
    `trim-` is there only for that: a step or a root can be drawn finer without one jar in a street being moved."""
    for k in [k for k in m.parts if k[-1] in '+-']:
        rows = m.parts.pop(k)
        if k[-1] == '+': m.parts.setdefault(k[:-1], []).extend(rows)
    return m


def footing(p, feet):
    """The walls' blocks widened to the stone course at their foot, once the goods are down: they look for free ground past the blocks, and a hand's breadth moved seven sets of them."""
    at = {r[0]: r for r in p.refs if r[0] in feet}
    for name, (l, _, kind, a, b) in feet.items():
        if name not in at: continue
        m = Mesh(); solid(m, l, kind); _, o, yaw, sc, *_ = at[name]; assert not yaw and np.all(np.asarray(sc) == 1.), name; H = p.pieces[name].hulls; H[a:b] = [np.asarray(h)-np.asarray(o, float) for h in m.hulls]


HOUSEHOLD = ('Pot', 'Bloom', 'Ivy', 'Shrub', 'Palm', 'Tree', 'Cypress', 'Pergola', 'Awning', 'Planter', 'WallLamp', 'HangLamp')


def merge(p, B):
    """What stands on or against a building joins its model: one thing placed and one draw a sheet, not twenty."""
    lots = {l['id'] for b in B.values() for l in b['lots']}; home = {r[4]: r for r in p.refs if r[0].startswith(('House_', 'Mark_'))}; keep = []; p.lamps = []
    for r in p.refs:
        own = r[4].split('|')[0]; own = own[:-5] if own.endswith('.roof') else own
        if 'Lamp' in r[0] or r[0] == 'FireBowl': p.lamps.append((r[0], r[1], own, r[3]))
        if own in home and '|' not in r[4] and not r[4].endswith('.pots') and r[0].startswith(HOUSEHOLD): h = home[own]; p.pieces[h[0]].add(p.pieces[r[0]], np.array(r[1])-h[1], r[2], r[3])
        else: keep.append(r)
    p.refs = keep


RILLS = [((-134, -96), (-104, -108)), ((-61, -101), (-72, -150)), ((-101, -118), (-62, -128)), ((-92, -102), (-84, -62)), ((-24, -93), (-44, -110)), ((-156, -70), (-112, -88))]


def eyes(seed=1):
    """Places a person can look from: all over the open ground at head and roof height, and round the walls."""
    r = np.random.default_rng(seed); E = []
    for k, v in district()['spaces'].items():
        f = shape(v['footprint']).buffer(-.7)
        if f.is_empty: continue
        a, b, c, d = f.bounds; m = max(8, int(f.area/8)); Q = r.uniform((a, b), (c, d), (m*4, 2)); E += [(x, y, float(plan.street_level(x, y))+h) for x, y in Q[sh.contains_xy(f, *Q.T)][:m] for h in (1.6, 6.5)]
    for t in np.arange(48)*math.tau/48: E += [(-60+q*math.cos(t), -85+.75*q*math.sin(t), h) for q, h in ((130, 9), (150, 45), (60, 60))]
    x, y = np.meshgrid(np.arange(-240, -190, 6.), np.arange(-60, -15, 6.)); E += [(a, b, float(G(a, b))+2+h) for a, b in zip(x.ravel(), y.ravel()) for h in (0, 9)]
    # And a man in a boat or a field, anywhere within 60 m of the walls: what stands in the way of him is dropped by faces.clear.
    x, y = np.meshgrid(np.arange(-300, 130, 7.)+3*r.uniform(-1, 1), np.arange(-280, 90, 7.)+3*r.uniform(-1, 1)); E += [(a, b, max(float(G(a, b)), 0.)+1.7) for a, b in zip(x.ravel(), y.ravel())]; return np.array(E)


def one_sided(p):
    """Every surface faces whoever can see it, and what nobody can see is left out."""
    r = np.random.default_rng(9); near = []          # and close over the goods, where a basket or an open crate shows its inside
    for k, at, yaw, *_ in p.refs:
        if not k.startswith('Dress_'): continue
        P = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for rows in p.pieces[k].parts.values() for q in rows]); P = P[r.integers(len(P), size=40)]; c, s = np.cos(yaw), np.sin(yaw); P = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])+at; a = r.uniform(0, 6.283, 40); near += list(np.column_stack((P[:, 0]+1.3*np.cos(a), P[:, 1]+1.3*np.sin(a), P[:, 2]+r.uniform(.5, 1.5, 40))))
    near = np.array(near); U = sh.union_all([shape(v['footprint']) for v in district()['spaces'].values()]).buffer(-.35); near = near[sh.contains_xy(U, *near[:, :2].T)]; near = near[[z > float(plan.street_level(x, y))+.9 for x, y, z in near]]
    t = time.time(); no = (*skins.CUTOUT, 'land'); p.eyes = backs.outside(backs.world(p.pieces, p.refs, no)[0], [*eyes(), *eyes(2), *near]); p.backs = backs.repair(p.pieces, p.refs, p.eyes, no); print('faces', p.backs, 'then', backs.mend(p.pieces, p.refs, p.eyes, no), 'given a second side', backs.seal(p.pieces, p.refs, p.eyes, no), round(time.time()-t, 1), 's')
    from lite import join, unseen; print('faces nobody can see', unseen.drop(p.pieces, p.refs, height, skip=skins.CUTOUT), round(time.time()-t, 1), 's')          # after the turning: until then a face may look the wrong way
    [skins.panes(m) for m in p.pieces.values()]; join.neighbours(p); gather(p); return p


def gather(p, most=45.):
    """The street lamps' glass in one shape a half cell, with the goods that stand there, not one more shape for every house."""
    g = [r for r in p.refs if r[0].startswith('Dress_') and len(p.pieces[r[0]].parts) < 2]; at = np.array([r[1][:2] for r in g]); use = {}
    for r in p.refs: use[r[0]] = use.get(r[0], 0)+1
    turn = lambda V, a: V@np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1.]])
    for r in p.refs:
        m = p.pieces.get(r[0])
        if not r[0].startswith(('House_', 'Mark_')) or use[r[0]] > 1 or 'lampglass' not in m.parts or not len(at): continue
        P, U, C, N = (np.concatenate([q[i] for q in m.parts['lampglass']]) for i in range(4)); W, V = turn(P, r[2])+np.array(r[1]), turn(N, r[2]); d = np.hypot(*(W.mean(1)[:, None, :2]-at).transpose(2, 0, 1)); j = d.argmin(1)
        if d.min(1).max() > most: continue
        for k in np.unique(j): q = j == k; m2 = p.pieces[g[k][0]]; m2.parts.setdefault('lampglass', []).append((turn(W[q]-np.array(g[k][1]), -g[k][2]), U[q], C[q], turn(V[q], -g[k][2])))
        del m.parts['lampglass']


RILL = []


def rills(out):
    """A stone-kerbed water channel down the middle of the wide streets, flush enough to walk over."""
    from scipy.sparse.csgraph import dijkstra
    from scipy.sparse import coo_matrix
    from scipy.ndimage import distance_transform_edt, gaussian_filter1d
    d = district(); x = np.arange(-165, -10, .5); y = np.arange(-156, -50, .5); X, Y = np.meshgrid(x, y); street = sh.union_all([shape(s['footprint']).buffer(.05) for k, s in d['spaces'].items() if k not in ('ClaimsStair', 'Hearing')]); done = []; free = sh.contains_xy(street, X, Y); D = distance_transform_edt(free)*.5; n = X.size; idx = np.arange(n).reshape(X.shape); I, J, W = [], [], []
    for a, b in ((0, 1), (1, 0), (1, 1), (1, -1)):
        A = idx[:len(y)-a, max(0, -b):len(x)-max(0, b)]; Q = idx[a:, max(0, b):len(x)-max(0, -b)]; w = math.hypot(a, b)/np.minimum(D.ravel()[A], D.ravel()[Q]).clip(.01)**2; I.append(A.ravel()); J.append(Q.ravel()); W.append(w.ravel())
    g = coo_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), (n, n)).tocsr()
    for a, b in RILLS:
        s, e = [int(np.argmin(np.hypot(X-q[0], Y-q[1])+(~free)*99)) for q in (a, b)]; _, prev = dijkstra(g, False, s, return_predecessors=True); path = [e]
        while path[-1] != s and prev[path[-1]] >= 0: path.append(prev[path[-1]])
        P = np.column_stack((X.ravel()[path], Y.ravel()[path])); P = gaussian_filter1d(P, 5, axis=0, mode='nearest')[::3]; far = [not done or min(np.hypot(*(np.concatenate(done)-q).T)) > 1.3 for q in P]; stop = next((i for i, f in enumerate(far) if not f), len(P)); P = P[:stop] if stop > 5 else P[next((i for i, f in enumerate(far) if f), 0):]; flat = np.array([np.ptp(G(q[0]+np.array([-.4, 0, .4, 0]), q[1]+np.array([0, -.4, 0, .4]))) < .16 for q in P]); cut = np.flatnonzero(np.diff(np.r_[0, flat.astype(int), 0])).reshape(-1, 2)
        for u_, v_ in cut:          # level stretches only, each closed by an end stone
            if v_-u_ >= 5: done.append(P[u_:v_])
    RILL[:] = done; lay = [T for k, q in out.items() for mat in ('setts', 'flags', 'trim', 'ashlar') for T, *_ in q.parts.get(mat, [])]; from lite import faces; S_ = faces._scene(np.concatenate(lay))
    def Z(q):          # the paving as laid, which cuts the curve of the ground
        q = np.asarray(q, float); g_ = np.maximum(np.asarray(G(q[:, 0], q[:, 1])), 0); o = np.column_stack((q[:, :2], g_+.6)).astype('f4'); h = S_.run(o, np.tile(np.array([[0, 0, -1.]], 'f4'), (len(q), 1)), query='DISTANCE'); return np.where(h < 1.2, np.maximum(g_+.6-h, g_), g_)
    for n_, P in enumerate(done, 1):
        m = out[f'Rill_{n_}'] = Mesh(); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; v = np.stack([-t[:, 1], t[:, 0]], 1); S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        prof = [(-.40, -.02, .7), (-.38, .06, 1.), (-.17, .06, .9), (-.15, .02, .4)];
        for g_ in (-1, 1):
            R = np.stack([np.column_stack((P+v*o*g_, Z(P+v*o*g_)+h)) for o, h, _ in prof], 1); m.grid('ashlar', R, np.stack(np.broadcast_arrays(np.array([0, .03, .1, .12])[None], S[:, None]/3), -1), np.broadcast_to([c for *_, c in prof], R.shape[:2]), True, g_ > 0)
        R = np.stack([np.column_stack((P+v*o, Z(P+v*o)+.022)) for o in (-.17, .17)], 1); b0, b1 = skins.TRIM['blue'][:2]; m.grid('trim', R, np.stack(np.broadcast_arrays(S[:, None]/4, np.array([b0, b1])[None]), -1), .8, True, True)          # the bed is glazed with the water sign
        for q_, d_ in ((P[0], t[0]), (P[-1], t[-1])): m.box('ashlar', (*q_, float(Z(q_[None])[0])-.1), (.24, .92, .17), math.atan2(d_[1], d_[0]), 1., .8, 'b')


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
                    q = a+(c-a)*t+n*.52
                    if np.ptp([float(G(q[0]+x_, q[1]+y_)) for x_, y_ in ((-.6, 0), (.6, 0), (0, -.6), (0, .6))]) > .22: continue          # nothing stands on steps
                    k = 'PotPalm'
                    p.put(k, (*q, float(plan.street_level(*q))-.02), float(r.uniform(0, 6)), float(r.uniform(.6, .85)), l['id']+'.pots')


MARKETS = dict(Market=7, GableRow=4, SaltCourt=6, Coldbrine=4, Hearing=3, WeighYard=3, Petitioners=3, FortRoad=5, Cistern=2, GrainYard=2, RushWalk=2, BarrackWalk=2, TempleWalk=2)


def stalls(p, B):
    """Stall frames along the sides of the wide streets, with a clear way past and nothing before a door."""
    d = district(); r = plan.rnd('stalls'); rill = np.concatenate(RILL) if RILL else np.zeros((1, 2)); solid = sh.union_all([shape(q['footprint']) for q in d['plots'].values()]+[shape(d['wall'])]); bound = solid.boundary; doors = [np.array(l['edges'][x['edge']]['a'])*(1-x['t'])+np.array(l['edges'][x['edge']]['b'])*x['t'] for b in B.values() for l in b['lots'] for x in l['doors']]; used = [np.array(q[1][:2]) for q in p.refs if q[4] in ('square', 'monument', 'yard') or q[0] == 'FireBowl']
    for k, n in MARKETS.items():
        g = shape(d['spaces'][k]['footprint']); x0, y0, x1, y1 = g.bounds; got = 0
        for _ in range(500):
            q = np.array([r.uniform(x0, x1), r.uniform(y0, y1)]); pt = sh.Point(q)
            if got >= n: break
            if not g.contains(pt) or not 1.35 < solid.distance(pt) < 1.9: continue
            w = np.array(bound.interpolate(bound.project(pt)).coords[0]); f = (q-w)/np.hypot(*(q-w)); far = q+f*3.6
            if solid.distance(sh.Point(far)) < .9 or solid.distance(sh.Point(q+f*2)) < 1.8 or any(np.hypot(*(q-u)) < 4.2 for u in used) or any(np.hypot(*(q-u)) < 3. for u in doors): continue
            if np.hypot(*(rill-q-f*.2).T).min() < 1.75: continue
            h = [float(G(*(q+f*a+np.array([-f[1], f[0]])*b))) for a in (-1, 1) for b in (-1.6, 1.6)]
            if np.ptp(h) > .22: continue
            used.append(q); got += 1; p.put('Stall'+['Wine', 'Ochre', 'Rust', 'Indigo', 'Wine'][int(r.integers(5))], (*q, min(h)), math.atan2(f[1], f[0])+math.pi/2, 1., 'stall:'+k)


POSTS = np.array([(x, y) for x in (-1.81, 1.81) for y in (-1.45, 1.45)])


def fixed(p):
    """A wall lamp or an awning is screwed to the wall that is there: many walls lean, and a plate set by the plan stood a hand's breadth off its wall."""
    here = [r for r in p.refs if r[0] in p.pieces and r[0].startswith(('House', 'Mark'))]; S = backs._scene(backs.world(p.pieces, here, ('leaf', 'cloth'))[0]); n = 0
    for i, r in enumerate(p.refs):
        up = (-.12, 0., .12) if r[0].startswith('WallLamp') else (.15,) if r[0].startswith('Awning') else ()
        if not up: continue
        out = np.array([math.sin(r[2]), -math.cos(r[2]), 0.]); side = np.array([math.cos(r[2]), math.sin(r[2]), 0.]); w = (-.08, .08) if len(up) > 1 else (-1.2, 0., 1.2); O = np.array([np.array(r[1])+out*.6+side*s+[0, 0, z] for z in up for s in w])
        d = S.run(O.astype('f4'), np.broadcast_to(-out, O.shape).astype('f4'), query='DISTANCE')-.6; d = d[np.abs(d) < .5]
        if len(d) and abs(d.max()) > .015: n += 1; p.refs[i] = (r[0], tuple(map(float, np.array(r[1])-out*(d.max()+(.01 if len(up) > 1 else .0)))), *r[2:])
    print('lamps and awnings set to their walls', n)


def free(p):
    """No post of a stall stands in a wall, a parapet, a lamp or the water channel: the stall is moved the least way that sets all four free."""
    here = [i for i, r in enumerate(p.refs) if r[0] in p.pieces]; T, who = backs.world(p.pieces, [p.refs[i] for i in here], ('land', 'water', 'cloth')); S = backs._scene(T); who = np.array([here[w[0]] for w in who]); rill = np.concatenate(RILL) if RILL else np.full((1, 2), 999.); a = np.arange(8)*math.tau/8; D = np.column_stack((np.cos(a), np.sin(a), 0*a)); moved = 0
    things = np.array([r[1][:2] for r in p.refs if r[0] in ('LampPost', 'FireBowl', 'Crane', 'Well')])
    for i, r in enumerate(p.refs):
        if not r[0].startswith('Stall'): continue
        c, s = math.cos(r[2]), math.sin(r[2]); R = np.array([[c, -s], [s, c]]); at = np.array(r[1], float); level = lambda W: np.ptp([float(plan.street_level(*w)) for w in W])

        def fits(d):
            W = POSTS@R.T+R@d+at[:2]; L = (things-at[:2]-R@d)@R if len(things) else np.zeros((0, 2))
            if ((np.abs(L[:, 0]) < 2.6) & (L[:, 1] > -1.95) & (L[:, 1] < 1.9)).any() or np.hypot(*(rill[:, None]-W[None]).transpose(2, 0, 1)).min() < .42 or level(W) > max(.22, level(POSTS@R.T+at[:2])+.02): return False
            O = np.array([[*w, at[2]+z] for w in W for z in (.25, .6, 1., 1.5, 2., 2.4)]); O, d_ = np.repeat(O, 8, 0), np.tile(D, (len(O), 1)); o = O-d_*.35; h = S.run(o.astype('f4'), d_.astype('f4')); t = S.run(o.astype('f4'), d_.astype('f4'), query='DISTANCE'); return not ((h >= 0) & (who[np.maximum(h, 0)] != i) & (t < .5)).any()
        steps_ = sorted(((x, -y) for x in np.arange(-1.2, 1.21, .15) for y in np.arange(-.3, 1.21, .15)), key=lambda v: math.hypot(*v)); d = next((np.array(v) for v in steps_ if fits(np.array(v))), None)
        if d is None: print('stall not free', r[0], at.round(1).tolist())
        elif np.hypot(*d) > .01: moved += 1; at[:2] += R@d; p.refs[i] = (r[0], tuple(map(float, at)), *r[2:])
    print('stalls moved clear', moved)


def shrubbery(p, k, q, a):
    p.put(['PalmMid', 'BloomBush', 'Shrub'][k], (*q, 9.), a, .9, 'shrine')
    if k == 0 and np.ptp([float(G(q[0]+math.cos(t), q[1]+math.sin(t))) for t in np.arange(8)*math.pi/4]) < .5: p.put('TreeRing', (*q, float(G(*q))+.05), a, .8, 'shrine')          # a palm grows from a ring of earth, never from the flags


def bloom(p, B):
    """The squares' trees, stalls and wells."""
    for x, y in ((-74, -112), (-50, -105.5), (-52.5, -117), (-105.5, -118), (-108, -108)): p.put('TreeWide', (x, y, 2.35), x, .85, 'square'); p.put('TreeRing', (x, y, 2.4), x, 1., 'square')
    for x, y, c in ((-76, -106, 'Ochre'), (-70.5, -118, 'Wine'), (-64, -119.5, 'Ochre'), (-49.5, -109.5, 'Wine'), (-50.5, -113, 'Ochre')): p.put('Stall'+c, (x, y, 2.4), 0. if x < -60 else 1.57, 1., 'square')
    for x, y, k in ((-137, -96, 'Well'), (-133, -82, 'Well')): p.put(k, (x, y, float(G(x, y))), x, 1., 'yard')
    steps = [plan.world(l['edges'][d['edge']], d['t'])[0]+1.2*plan.world(l['edges'][d['edge']], d['t'])[1] for b in plan.buildings().values() for l in b['lots'] for d in l['doors']]          # nothing grows before a door
    for a in np.arange(9)*math.tau/9: q = np.array([-35.1+7.2*math.cos(a), -54.4+7.2*math.sin(a)]); any(Polygon(l['poly']).distance(Point(q)) < 1.3 for b in plan.buildings().values() for l in b['lots']) or any(np.hypot(*(np.array(s)-q)) < 3.2 for s in steps) or shrubbery(p, int(a*2) % 3, q, a)


VIEWS = dict(
    Queen=dict(eye=(61.5, -39.5, 5.2), aim=(72, -51, 4.2), lens=22), QueenOut=dict(eye=(92, -72, 9), aim=(68, -50, 4), lens=28), Ferry=dict(eye=(53.6, -93.2, 4.1), aim=(59, -89.6, 3.7), lens=24), Seloth=dict(eye=(-122.2, -116.6, 4.3), aim=(-118.2, -121.4, 4.7), lens=22), TollBar=dict(eye=(-207, -52, 11), aim=(-221, -34, 12), lens=26), FortJetty=dict(eye=(-176, -36, 7), aim=(-208, -20, 5), lens=26), Labour=dict(eye=(-79, -168.5, 5.6), aim=(-87.5, -162, 4.6), lens=28), Stall=dict(eye=(-66, -112, 4.4), aim=(-56, -110, 3.8), lens=24),
    Study=dict(eye=(60, -262, 118), aim=(-66, -72, 4), lens=33), Harbour=dict(eye=(47, -128, 8.5), aim=(-34, -78, 12), lens=27), Hall=dict(eye=(17, -121, 3.6), aim=(-10, -107, 7), lens=24), Shrines=dict(eye=(-38.6, -61.3, 11.2), aim=(-24, -38, 17), lens=18), Toll=dict(eye=(-300, -72, 27), aim=(-130, -72, 12), lens=30), Dock=dict(eye=(56.3, -90, 4.3), aim=(54, -48, 6.5), lens=22), Fort=dict(eye=(-196, -58, 15), aim=(-240, -34, 13), lens=26), WestGate=dict(eye=(-186, -66, 6.5), aim=(-158, -58, 9), lens=24), SouthGate=dict(eye=(-80, -181, 5), aim=(-73, -150, 9), lens=26), Cistern=dict(eye=(-97, -107.5, 4.2), aim=(-104, -115, 4.4), lens=22), Yard=dict(eye=(-32, -100, 4.2), aim=(-19, -72, 8), lens=20), StudyNear=dict(eye=(34, -196, 58), aim=(-62, -74, 7), lens=34), Overview=dict(eye=(-52, -262, 98), aim=(-68, -82, 6), lens=34), Island=dict(eye=(96, -170, 40), aim=(-40, -80, 8), lens=30),
    West=dict(eye=(-300, -150, 42), aim=(-120, -80, 8), lens=30), Market=dict(eye=(-70, -114, 4.1), aim=(-60, -60, 13), lens=24),
    Merchants=dict(eye=(-61.5, -112.8, 4.3), aim=(-77, -94, 7.6), lens=20), Head=dict(eye=(-61, -84, 14.2), aim=(-61, -44, 29), lens=20), Court=dict(eye=(-45.5, -56.5, 21), aim=(-74, -50, 27), lens=18), Climb=dict(eye=(-61, -108, 4.1), aim=(-61, -50, 21), lens=26))


def fires(p):
    """A row for every bowl and lamp, in metres: where it burns and how wide. The flame itself is the game's (docs/fire-kit.md)."""
    out = []
    for i, (n, at, own, k) in enumerate(p.lamps):
        k = float(np.max(k)); bowl = n == 'FireBowl'; q = np.array(at, float)+np.array([0, 0, 1.27 if bowl else 2.7 if n == 'LampPost' else -.9 if n == 'HangLamp' else -.25])*k; own_ = n in ('FireBowl', 'LampPost')
        out.append(dict(kind='brazier' if bowl else 'lantern', at=q, fixture=n, belongs=own, **(dict(width=round(props.BED*k, 2)) if bowl else {})))
    return out


KEPT = SITE.parents[1]/'work/Thorn/scene.pkl'


def kept():
    """The last scene shown, whole: for when only sheets, light or the camera changed."""
    import pickle, __main__; __main__.Place = Place; return pickle.loads(KEPT.read_bytes())


def show(p, views, out, maps=None, grey=False, size=(1500, 940), spp=20, tag=''):
    from lite.show import Stage
    s = Stage(skins.SKINS, skins.CUTOUT, maps, grey=grey, sky=2.6, sun=(36, 146)); s.s.view_settings.look = 'None'; s.s.view_settings.exposure = .45; s.piece('Land', landmesh().merged()); s.place('Land'); used = {r[0] for r in p.refs}
    for k in used:
        q = p.pieces[k]; m = Mesh(); [m.parts.setdefault(skins.GLASS.get(n, n), []).extend(rows) for n, rows in q.parts.items()]; g = m.merged()
        if g: s.piece(k, g)
    for k, at, yaw, sc, _ in p.refs:
        if k in s.data: s.place(k, at, yaw, sc)
    from lite import fire; fire.draw(s.b, fires(p), scene=s.s)
    from lite import plants; plants.draw(s.b, [*p.plants, *p.wild], scene=s.s)          # stand-ins: the game's own plants grow here
    for v in views: q = dict(VIEWS[v]) if isinstance(v, str) else dict(v); name = q.pop('name', v if isinstance(v, str) else 'view'); s.shoot(f'{out}/{name}{tag}.jpg', size=size, spp=spp, **q)


if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(); a.add_argument('views', nargs='*'); a.add_argument('--coarse', action='store_true'); a.add_argument('--grey', action='store_true'); a.add_argument('--kept', action='store_true'); a.add_argument('--out', default='/tmp/thorn'); a.add_argument('--maps'); a.add_argument('--spp', type=int, default=16); a.add_argument('--size', default='1500x940'); a.add_argument('--tag', default=''); a = a.parse_args()
    import pickle; p = kept() if a.kept else assemble(a.coarse); KEPT.write_bytes(pickle.dumps(p))
    show(p, a.views or ['Overview'], a.out, a.maps, a.grey, tuple(map(int, a.size.split('x'))), a.spp, a.tag)
