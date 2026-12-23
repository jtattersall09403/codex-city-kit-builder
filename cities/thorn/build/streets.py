"""Paving, stepped lanes, the public ascent and court floors, all on the ground field G."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import shape, Polygon, box, LineString
from shapely.ops import unary_union
import contourpy
import skins
from lite import collide
from lite.mesh import Mesh, TILE
from ground import G, district, STAIR, stairs, STEP
from plan import street_level

PAVE = dict(Hearing='flags', Market='flags', Cistern='flags', ShrineCourt='flags', WeighYard='setts', ClaimsStair=None)
RISE = .175
COPE = skins.TRIM['cope'][0]+.003


def steep(poly):
    """The part of a street too steep to walk as a ramp."""
    a, b, c, d = poly.bounds; xs = np.arange(a-1, c+1.5, .5); ys = np.arange(b-1, d+1.5, .5); X, Y = np.meshgrid(xs, ys); z = G(X, Y)
    gy, gx = np.gradient(z, .5); s = np.hypot(gx, gy); gen = contourpy.contour_generator(xs, ys, s, fill_type='OuterOffset')
    return polys(gen.filled(.24, 9.)).buffer(.3) & poly


def polys(f):
    out = []
    for pts, off in zip(*f):
        rings = [pts[a:b] for a, b in zip(off, off[1:])]
        if len(rings[0]) > 3: out.append(Polygon(rings[0], [r for r in rings[1:] if len(r) > 3]).buffer(0))
    return unary_union(out) if out else Polygon()


def parts(g): return [p for p in sh.get_parts(g) if p.geom_type == 'Polygon' and p.area > .02]


def floor(m, g, mat, z, cellsize=3., tint=1., uvrot=0.):
    """Lay a polygon on a height function in cells, so it bends with the ground."""
    a, b, c, d = g.bounds
    for x in np.arange(math.floor(a/cellsize)*cellsize, c, cellsize):
        for y in np.arange(math.floor(b/cellsize)*cellsize, d, cellsize):
            for p in parts(g & box(x, y, x+cellsize, y+cellsize)):
                p = sh.orient_polygons(p); r = [np.array(q.coords)[:-1, :2] for q in (p.exterior, *p.interiors)]
                if len(r[0]) < 3: continue
                lay = lambda q: np.column_stack((q, z(q[:, 0], q[:, 1])))
                # Ear clip in plan: the surface is a height field.
                flat = np.concatenate(r); t = tri2(r); P = lay(flat); T = P[t]
                n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); t = np.where((n[:, 2] < 0)[:, None], t[:, ::-1], t)
                C = np.full((len(P), 3), 1.)*tint*shade(P)[:, None]
                m.tris(mat, P[t], (P[:, :2]/TILE[mat])[t], C[t])


def tri2(rings):
    import mapbox_earcut as e
    return e.triangulate_float64(np.concatenate(rings), np.cumsum([len(r) for r in rings]).astype('uint32')).reshape(-1, 3).astype(int)


_edge = {}
def shade(P):
    """Worn bright crown, silted edges."""
    if 'solid' not in _edge:
        d = district(); _edge['solid'] = unary_union([shape(p['footprint']) for p in d['plots'].values()]+[shape(d['wall'])]); sh.prepare(_edge['solid'])
    q = sh.distance(sh.points(P[:, :2]), _edge['solid']); return np.interp(q, [0, .5, 1.6, 3.], [.52, .7, .93, 1.])


def steps(m, g, mat='setts', rise=RISE, z=G):
    """Risers follow the contours of the ground, so a lane can bend while it climbs."""
    a, b, c, d = g.bounds; h = .4; xs = np.arange(a-1, c+1+h, h); ys = np.arange(b-1, d+1+h, h); X, Y = np.meshgrid(xs, ys); Z = z(X, Y)
    gen = contourpy.contour_generator(xs, ys, Z, fill_type='OuterOffset'); lo, hi = math.floor(Z.min()/rise), math.ceil(Z.max()/rise)
    for k in range(lo, hi+1):
        band = polys(gen.filled(k*rise, (k+1.35)*rise)) & g
        for p in parts(band.simplify(.07)):
            p = sh.orient_polygons(p); r = [np.array(q.coords)[:-1, :2] for q in (p.exterior, *p.interiors)]; flat = np.concatenate(r); t = tri2(r); top = (k+1)*rise
            P = np.column_stack((flat, np.full(len(flat), top))); T = P[t]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); t = np.where((n[:, 2] < 0)[:, None], t[:, ::-1], t)
            # A tread is one to three long stones: along the stair by its own axis, from worn front edge to back by the slope.
            d_ = flat-flat.mean(0); ax = np.linalg.eigh(d_.T @ d_)[1][:, 1]; run = d_ @ ax; w = p.area/max(np.ptp(run), .1); f_ = np.clip((z(*flat.T)-k*rise)/rise, 0, 1)
            if w < 1.3: m.tris('trim', P[t], np.stack([run/4+k*.377 % 1, COPE+min(.118, w/4)*(.03+.94*f_)], -1)[t], (np.ones((len(P), 3))*(shade(P)*(1.12-.34*f_))[:, None])[t])
            else: m.tris(mat, P[t], (P[:, :2]/TILE[mat])[t], (np.ones((len(P), 3))*shade(P)[:, None])[t])
            for q in r:
                e = np.roll(q, -1, 0); mid = (q+e)/2; low = np.hypot(*(e-q).T) > .02; off = (e-q)/np.maximum(np.hypot(*(e-q).T), 1e-6)[:, None]; out = np.stack([off[:, 1], -off[:, 0]], 1)
                Zo = z(*(mid+out*.12).T); shut = sh.distance(sh.points(mid+out*.12), _edge['solid']) < .02
                for u in np.flatnonzero(low & ((Zo < top+.2*rise) | shut)):          # every edge but the one under the next tread; leaning walls stand clear of a step, so it closes there too
                    foot = min(top-rise, Zo[u])-.12
                    L = np.hypot(*(e[u]-q[u]))/4; a_, b_ = ((q[u]-flat.mean(0)) @ ax)/4+k*.377 % 1, COPE+.03; L *= 1 if (e[u]-q[u]) @ ax > 0 else -1; m.quad('trim', [*q[u], foot], [*e[u], foot], [*e[u], top], [*q[u], top], [(a_, b_), (a_+L, b_), (a_+L, b_+.044), (a_, b_+.044)], [.42, .42, .80, .80])


def ramp(m, g, z=G):
    """What the feet meet on stepped ground: a slope through the middle of the treads."""
    collide.slab(m, g, lambda x, y: z(x, y)+.07, .6, 1.8, .95)


def ascent():
    """The claims stair: four flights of twenty-four, eight metres wide, cheeks and bowl plinths."""
    m = Mesh(); x0, x1 = -65., -57.; y = -98.5; z = STAIR['low']; hang = []; k = TILE['ashlar']; rr = np.random.default_rng(24)
    m.solid(((x0+x1)/2, -99.25, z-.3), (8, 1.5, .6)); m.quad('flags', [x0-.8, -100, z], [x1+.8, -100, z], [x1+.8, y+.05, z], [x0-.8, y+.05, z])
    for f in range(4):
        for i in range(24):
            a_, b_, c_, t_, q_ = rr.random(5); c_ = .86+.2*c_
            m.quad('trim', [x0, y, z], [x1, y, z], [x1, y, z+RISE], [x0, y, z+RISE], [(a_, COPE+.04), (a_+2, COPE+.04), (a_+2, COPE+.084), (a_, COPE+.084)], np.array([.5, .5, .95, .95])*c_)
            if i % 6 == 5: v_ = skins.TRIM['blue' if f % 2 else 'wine'][:2]; m.quad('trim', [x0, y-.006, z+.012], [x1, y-.006, z+.012], [x1, y-.006, z+RISE-.02], [x0, y-.006, z+RISE-.02], [(0, v_[0]), (12, v_[0]), (12, v_[1]), (0, v_[1])])          # a glazed riser every sixth step
            z += RISE; m.quad('trim', [x0, y, z], [x1, y, z], [x1, y+.325, z], [x0, y+.325, z], [(a_, COPE), (a_+2, COPE), (a_+2, COPE+.081), (a_, COPE+.081)], np.array([1.25, 1.22, 1.15])*c_); y += .325
        end = y+1.6 if f < 3 else -60.; m.hull([[x, q, h-d] for x in (x0, x1) for q, h in ((y-7.8, z-4.2+.06), (y, z)) for d in (0, .8)]); m.solid(((x0+x1)/2, (y+end)/2, z-.3), (8, end-y, .6)); m.quad('flags', [x0-.8, y, z], [x1+.8, y, z], [x1+.8, end, z], [x0-.8, end, z]); y = end
    # Cheeks: a sloping wall each side, stepped at the landings, broken where the side lanes arrive.
    for side, xa, xb in ((-1, -65.8, x0), (1, x1, -56.2)):
        y = -98.5; z = STAIR['low']
        for f in range(4):
            ya, yb = y, y+7.8; za, zb = z, z+4.2
            top = lambda q: za+(q-ya)/(yb-ya)*(zb-za)+.75
            a, b = (xa, xb)
            m.quad('ashlar', [b, ya, za-.3], [b, yb, zb-.3], [b, yb, top(yb)], [b, ya, top(ya)], None, .8) if side < 0 else m.quad('ashlar', [a, yb, zb-.3], [a, ya, za-.3], [a, ya, top(ya)], [a, yb, top(yb)], None, .8)
            m.quad('ashlar', [a, yb, zb-3.], [a, ya, za-3.], [a, ya, top(ya)], [a, yb, top(yb)], None, .8) if side < 0 else m.quad('ashlar', [b, ya, za-3.], [b, yb, zb-3.], [b, yb, top(yb)], [b, ya, top(ya)], None, .8)
            m.quad('trim', [a, ya, top(ya)], [b, ya, top(ya)], [b, yb, top(yb)], [a, yb, top(yb)], [(0, .5625), (0, .6875), (2.2, .6875), (2.2, .5625)])
            m.quad('ashlar', [a, ya, za-3.], [b, ya, za-3.], [b, ya, top(ya)], [a, ya, top(ya)]); m.quad('ashlar', [b, yb, zb-.5], [a, yb, zb-.5], [a, yb, top(yb)], [b, yb, top(yb)])
            m.solid(((a+b)/2, (ya+yb)/2, (za+zb)/2+.3), (.8, 7.8, 5.4))
            hang.append(dict(piece='FireBowl', at=np.array([(a+b)/2, ya+.05, za-.02]), yaw=0.))
            y = yb+1.6; z = zb
        hang.append(dict(piece='FireBowl', at=np.array([(xa+xb)/2, -59.6, 19.2]), yaw=0.))
    for f in range(4):
        pass
    return m, hang


def split_cells(g, size=29.257):
    """Half a game cell: one paving piece never spans more than that."""
    a, b, c, d = g.bounds
    for x in np.arange(math.floor(a/size)*size, c, size):
        for y in np.arange(math.floor(b/size)*size, d, size):
            q = g & box(x, y, x+size, y+size)
            if q.area > .5: yield (round(x/size), round(y/size)), q


def build():
    """{name: Mesh}: all public ground of the mainland city."""
    d = district(); groups = {}
    for k, s in d['spaces'].items():
        g = shape(s['footprint']).buffer(.02)
        if g.centroid.x > -13 or k in ('ClaimsStair', 'StoneQuay'): continue
        groups.setdefault(PAVE.get(k, 'setts'), []).append(g)
    out = {}
    pool = sh.Point(-35.1, -54.4).buffer(5.6, quad_segs=6)
    for mat, gs in groups.items():
        u = unary_union(gs).difference(pool if mat == 'flags' else Polygon())
        for (i, j), g in split_cells(u):
            m = Mesh(); s = steep(g); s = unary_union([p for p in parts(s.buffer(-.4).buffer(.4)) if p.area > 4]) & g
            floor(m, g.difference(s.buffer(-.3)), mat, G); collide.slab(m, g.difference(s), G, .5, 3., .95)
            if s.area > 1: steps(m, s, mat); ramp(m, s)
            if m.count: out[f'Pave{mat.title()}_{i+9}_{j+9}'] = m
    m, h = ascent(); out['ClaimsStair'] = m
    return out, h


if __name__ == '__main__':
    import time; t = time.time(); o, h = build(); print(round(time.time()-t, 1), 's', {k: v.count for k, v in o.items()}, sum(v.count for v in o.values()))
