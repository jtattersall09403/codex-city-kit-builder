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


def parts(g, least=.02): return [p for p in sh.get_parts(g) if p.geom_type == 'Polygon' and p.area > least]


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


NOSE = .034          # metres a tread's lip stands out over its riser


def steps(m, g, mat='setts', rise=RISE, z=G):
    """Risers follow the contours of the ground, so a lane can bend while it climbs. The ground is read on one grid for the whole city, so two squares of paving agree on their steps."""
    a, b, c, d = g.bounds; h = .4; xs = np.arange(math.floor((a-1)/h), (c+1)/h+1)*h; ys = np.arange(math.floor((b-1)/h), (d+1)/h+1)*h; X, Y = np.meshgrid(xs, ys); Z = z(X, Y)
    gen = contourpy.contour_generator(xs, ys, Z, fill_type='OuterOffset'); lo, hi = math.floor(Z.min()/rise), math.ceil(Z.max()/rise)
    for k in range(lo, hi+1):
        band = polys(gen.filled(k*rise, (k+1.35)*rise)) & g
        for p in parts(band.simplify(.07), .004):
            p = sh.orient_polygons(p); r = [np.array(q.coords)[:-1, :2] for q in (p.exterior, *p.interiors)]; flat = np.concatenate(r); t = tri2(r); top = (k+1)*rise
            crest = float(z(*sh.get_coordinates(sh.segmentize(p, .3)).T).max()); top = max(crest+.012, top-.8*rise) if crest < top-.05 and p.area < 3 else top          # the head of a flight ends level with the paving, not as a kerb across it
            P = np.column_stack((flat, np.full(len(flat), top))); T = P[t]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); t = np.where((n[:, 2] < 0)[:, None], t[:, ::-1], t)
            # A tread is one to three long stones: along the stair by its own axis, from worn front edge to back by the slope.
            d_ = flat-flat.mean(0); ax = np.linalg.eigh(d_.T @ d_)[1][:, 1]; run = d_ @ ax; w = p.area/max(np.ptp(run), .1); f_ = np.clip((z(*flat.T)-k*rise)/rise, 0, 1)
            if w < .74:          # a wider tread is paved like the lane; a metre of one smooth slab read as cloth
                n_ = max(1, round(np.ptp(run)/2.1)); cut = np.linspace(run.min(), run.max(), n_+1); o = flat.mean(0); y = np.array([-ax[1], ax[0]]); far_ = np.abs(d_ @ y).max()+1          # each stone by its own axis, so the grain runs true round a bend
                for u0, u1 in zip(cut, cut[1:]):
                    for s_ in parts(p & Polygon([o+ax*u+y*v for u, v in ((u0, -far_), (u1, -far_), (u1, far_), (u0, far_))]), .0005) if n_ > 1 else [p]:          # a thin stone left out is a hole in the step
                        s_ = sh.orient_polygons(s_); rr = [np.array(q.coords)[:-1, :2] for q in (s_.exterior, *s_.interiors)]; F_ = np.concatenate(rr)
                        if len(F_) < 3: continue
                        t = tri2(rr); P = np.column_stack((F_, np.full(len(F_), top))); T = P[t]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); t = np.where((n[:, 2] < 0)[:, None], t[:, ::-1], t); D_ = F_-F_.mean(0); A = np.linalg.eigh(D_.T @ D_)[1][:, 1]; A = A*(1 if A @ ax > 0 else -1); B_ = D_ @ [-A[1], A[0]]; f_ = np.clip((z(*F_.T)-k*rise)/rise, 0, 1); B_ = B_ if np.sum(B_*(f_-f_.mean())) >= 0 else -B_; v = COPE+.004+(B_-B_.min())/max(np.ptp(B_), .47)*.110
                        own = math.sin(k*12.99+u0*7.3)*43.7; own -= math.floor(own); m.tris('trim', P[t], np.stack([D_ @ A/4+(k*.377+u0*.61) % 1, v], -1)[t], (np.ones((len(P), 3))*np.array([1., .985+.03*own, .95+.09*own])*(shade(P)*(1.12-.34*f_)*(.80+.34*own))[:, None])[t])          # no two stones off one bed
            else: m.tris(mat, P[t], (P[:, :2]/TILE[mat])[t], (np.ones((len(P), 3))*shade(P)[:, None])[t])
            for q in r:
                e = np.roll(q, -1, 0); mid = (q+e)/2; low = np.hypot(*(e-q).T) > .02; off = (e-q)/np.maximum(np.hypot(*(e-q).T), 1e-6)[:, None]; out = np.stack([off[:, 1], -off[:, 0]], 1)
                nose = out+np.roll(out, 1, 0); nose /= np.maximum((nose*out).sum(1), .7)[:, None]; nose *= NOSE          # at a corner the lip runs on to where both edges' lips meet
                Zo = z(*(mid+out*.12).T); shut = sh.distance(sh.points(mid+out*.12), _edge['solid']) < .02
                for u in np.flatnonzero(low & ((Zo < top+.2*rise) | shut)):          # every edge but the one under the next tread; leaning walls stand clear of a step, so it closes there too
                    foot = min(top-rise, Zo[u])-.12; deep = foot if k % 6 == 3 and not shut[u] else foot-rise; dim = max(.80-.38*(top-deep)/(top-foot), .08)          # one step deeper than the tread before it, which may have been too thin to lay
                    L = np.hypot(*(e[u]-q[u]))/4; a_, b_ = ((q[u]-flat.mean(0)) @ ax)/4+k*.377 % 1, COPE+.03; L *= 1 if (e[u]-q[u]) @ ax > 0 else -1; tile = k % 6 == 3 and not shut[u]; b0, b1 = (skins.TRIM['blue'][1]-.008-.109*(top-foot)/rise, skins.TRIM['blue'][1]-.008) if tile else (b_+.044-.044*(top-deep)/(top-foot), b_+.044); a_, L = (a_*2.4, L*2.4) if tile else (a_, L); m.quad('trim', [*q[u], deep], [*e[u], deep], [*e[u], top], [*q[u], top], [(a_, b0), (a_+L, b0), (a_+L, b1), (a_, b1)], ([.42, .42, .78, .78] if tile else [dim, dim, .58, .58]) if not shut[u] else [dim, dim, .80, .80])          # every sixth riser is faced with the city's blue tile, so a long stair has its count
                    if not shut[u] or Zo[u] < top+.2*rise:          # the tread's worn lip stands a little proud of its riser, and runs on beside a leaning wall: without it the ends of the steps read as a ragged board
                        v = (u+1) % len(q); lip = 'trim' if not shut[u] else 'trim+'; w_ = COPE+.004; A_, B_, C_, D_ = [*q[u], top], [*e[u], top], [*(e[u]+nose[v]), top-.018], [*(q[u]+nose[u]), top-.018]; m.quad(lip, D_, C_, B_, A_, [(a_, w_), (a_+L, w_), (a_+L, w_+.010), (a_, w_+.010)], 1.); m.quad(lip, [*q[u], top-.085], [*e[u], top-.085], C_, D_, [(a_, w_+.012), (a_+L, w_+.012), (a_+L, w_+.034), (a_, w_+.034)], [.40, .40, .82, .82])


def halved(m):
    """One mass of paving over the limit for a model, as two, parted along its longer side."""
    C = np.concatenate([np.asarray(r[0]).mean(1) for rows in m.parts.values() for r in rows]); k = int(np.ptp(C[:, 1]) > np.ptp(C[:, 0])); at = np.median(C[:, k]); two = Mesh(), Mesh()
    for mat, rows in m.parts.items():
        for r in rows:
            q = np.asarray(r[0]).mean(1)[:, k] <= at; full = [np.broadcast_to(x, (*np.shape(r[0])[:2], np.shape(x)[-1])) for x in r]
            for g, half in zip((q, ~q), two): g.any() and half.parts.setdefault(mat, []).append(tuple(x[g] for x in full))
    for b in m.boxes: two[int(b[k] > at)].boxes.append(b)
    for h in m.hulls: two[int(np.mean(h, 0)[k] > at)].hulls.append(h)
    return two


def cliffs(u, over=1.5):
    """Where the hill falls too fast for any stair: masonry stands there, never paving."""
    a, b, c, d = u.bounds; xs = np.arange(a-1, c+1.5, .25); ys = np.arange(b-1, d+1.5, .25); X, Y = np.meshgrid(xs, ys); Z = G(X, Y); gy, gx = np.gradient(Z, .25); s = np.hypot(gx, gy)
    P = parts(polys(contourpy.contour_generator(xs, ys, s, fill_type='OuterOffset').filled(over, 99.)).buffer(.35)); inside = lambda p: Z[sh.contains_xy(p, X, Y)]
    return unary_union([p for p in P if p.area > .3 and len(inside(p)) and np.ptp(inside(p)) > 1.1]) & u


TOE = (-42.3, -58.7, -41., -54.3, 9.05)          # by the ritual pool the wall stands upright between two houses: its battered foot showed past their corners as a leaning slab


def bank(m, g, cell=.5, stairs=None):
    """A battered retaining wall over a fall of the hill: coursed stone drawn level, with a coped parapet where people stand above it."""
    k = TILE['ashlar']; e = .2; a, b, c, d = g.bounds; slim = []
    for p in parts(g.difference(g.buffer(-.8).buffer(1.)).buffer(.01)):          # a slip of fall against a house is cut off at a man's knee: the house's own wall stands behind it, and the slip leaned up it as a loose slab
        r_ = np.array(p.minimum_rotated_rectangle.exterior.coords); s_ = min(np.hypot(*(r_[1]-r_[0])), np.hypot(*(r_[2]-r_[1]))); h_ = G(*np.array(p.exterior.coords)[:, :2].T)
        if s_ < 1.7 and p.area < 8 and np.ptp(h_) > 2.5 and p.distance(_edge['solid']) < .3: slim.append((p.buffer(.01), float(h_.min())+.5)); print('slip cut down', np.round(p.centroid.coords[0], 1).tolist(), round(p.area, 1), round(float(np.ptp(h_)), 1))
    for x in np.arange(math.floor(a/cell)*cell, c, cell):
        for y in np.arange(math.floor(b/cell)*cell, d, cell):
            for p in parts(g & box(x, y, x+cell, y+cell), .004):
                p = sh.orient_polygons(p); q = np.array(p.exterior.coords)[:-1, :2]; o = np.array([p.centroid.x, p.centroid.y]); f = np.array([float(G(o[0]+e, o[1])-G(o[0]-e, o[1])), float(G(o[0], o[1]+e)-G(o[0], o[1]-e))])
                if len(q) < 3: continue
                w = round(math.atan2(f[1], f[0])/(math.pi/4))*math.pi/4; z = G(*q.T)-.02; z = np.where((q[:, 0] > TOE[0]) & (q[:, 0] < TOE[2]) & (q[:, 1] > TOE[1]) & (q[:, 1] < TOE[3]), np.minimum(z, TOE[4]), z); z = np.where(sh.distance(stairs, sh.points(q)) < .55, np.floor(z/RISE)*RISE-.03, z) if stairs is not None else z; z = np.minimum(z, next((h_ for s_, h_ in slim if s_.contains(p.representative_point())), 999.)); t = tri2([q]); P = np.column_stack((q, z)); T = P[t]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); t = np.where((n[:, 2] < 0)[:, None], t[:, ::-1], t)
                n = (n*np.where(n[:, 2:] < 0, -1, 1)).sum(0)
                if np.hypot(*n[:2]) > np.linalg.norm(n)*.5 and abs(n[:2] @ [math.cos(w), math.sin(w)]) < .7*np.hypot(*n[:2]): w = round(math.atan2(-n[1], -n[0])/(math.pi/4))*math.pi/4          # cut back, a facet may look another way than the hill falls: its courses go by its own face, or they smear
                m.tris('ashlar', P[t], ((q if np.hypot(*f)/(2*e) < .6 or np.hypot(*n[:2]) < .35*np.linalg.norm(n) else np.column_stack((q @ [-math.sin(w), math.cos(w)], z)))/k)[t], (np.full((len(P), 3), .92)*(shade(P) if np.hypot(*f)/(2*e) >= .6 else np.ones(len(P)))[:, None])[t])          # dark in the corner where it meets a house, or it reads as a slab leaned there
    for p in parts(g):          # the cut ends have a side: seen past a house's corner a wall with none is a loose sheet of stone. What nobody sees is taken out later
        p = sh.orient_polygons(p); zs = G(*sh.get_coordinates(sh.segmentize(p, .5)).T); foot = float(zs.min())-.3
        for ring_ in (p.exterior, *p.interiors):
            q = np.array(sh.segmentize(ring_, .5).coords)[:, :2]; z = np.minimum(G(*q.T)-.02, np.array([next((h_ for s_, h_ in slim if s_.buffer(.02).contains(sh.Point(w_))), 999.) for w_ in q]))
            for u, v, zu, zv in zip(q, q[1:], z, z[1:]):
                if np.hypot(*(v-u)) > .02 and min(zu, zv) > foot+.6: lo = max(foot, min(zu, zv)-3.); m.quad('ashlar', [*u, lo], [*v, lo], [*v, zv], [*u, zu], None, .8)
    for p in parts(g):
        q = np.array(sh.orient_polygons(p.simplify(.3)).exterior.coords)[:, :2]
        for u, v in zip(q, q[1:]):
            L = np.hypot(*(v-u))
            if L < .7: continue
            n = np.array([(v-u)[1], -(v-u)[0]])/L; h = (u+v)/2; top = float(G(*(h+n*.35))); far = float(G(*(h+n*1.1)))
            if top-float(G(*(h-n*.5))) > .7 and abs(far-top) < .5 and _edge_far(h+n*.5): rail(m, u, v, n, *(float(G(*(w+n*.35))) for w in (u, v)))


def rail(m, a, b, n, za, zb, h=.85, t=.3):
    """A coped parapet that climbs with the lane, n toward the people."""
    if abs(za-zb) > 1.6: return          # over the fall itself nobody stands
    P = lambda q, d, z: [*(q+n*d), z]; k = TILE['trim']; L = np.hypot(*(b-a))/k; c0, c1 = COPE, COPE+.118
    m.quad('ashlar', P(a, t, za-.3), P(b, t, zb-.3), P(b, t, zb+h-.12), P(a, t, za+h-.12), None, [.7, .7, 1., 1.]) if (b-a) @ [-n[1], n[0]] > 0 else m.quad('ashlar', P(b, t, zb-.3), P(a, t, za-.3), P(a, t, za+h-.12), P(b, t, zb+h-.12), None, [.7, .7, 1., 1.])
    a, b, za, zb = (a, b, za, zb) if (b-a) @ [-n[1], n[0]] > 0 else (b, a, zb, za)
    m.quad('ashlar', P(b, 0, zb-.3), P(a, 0, za-.3), P(a, 0, za+h-.12), P(b, 0, zb+h-.12), None, .9); uv = [(0, c0), (L, c0), (L, c1), (0, c1)]
    m.quad('trim', P(a, t+.06, za+h), P(b, t+.06, zb+h), P(b, -.06, zb+h), P(a, -.06, za+h), uv); [m.quad('trim', *q, [(0, c0), (L, c0), (L, c0+.03), (0, c0+.03)], .85) for q in ((P(a, t+.06, za+h-.12), P(b, t+.06, zb+h-.12), P(b, t+.06, zb+h), P(a, t+.06, za+h)), (P(b, -.06, zb+h-.12), P(a, -.06, za+h-.12), P(a, -.06, za+h), P(b, -.06, zb+h)))]
    for q, z, g in ((a, za, 1), (b, zb, -1)): r = [P(q, 0, z-.3), P(q, t, z-.3), P(q, t, z+h-.02), P(q, 0, z+h-.02)]; m.quad('ashlar', *(r if g > 0 else r[::-1]), None, .8)
    m.hull([P(q, d, z+e) for q, z in ((a, za), (b, zb)) for d in (0, t) for e in (-.3, h)])


def newel(m, q, n, z, h=1.02, w=.44):
    """A squat stone post with a cap, where a parapet turns a corner or comes to its end."""
    c = q+n*.15; yaw = math.atan2(n[1], n[0]); m.box('ashlar', [*c, z-.3], (w, w, h+.3), yaw, .95, 1., 'bt'); m.box('ashlar', [*c, z+h], (w+.12, w+.12, .11), yaw, 1.05, 1., 'b' if False else '')


def brinks():
    """(face quads, parapet lines) where a lane runs above the roof beside it: the lane's edge is walled down behind that roof and railed with stone."""
    import plan, shell
    for b in plan.buildings().values():
        for l in b['lots']:
            top = shell.top_of(l)
            for e in l['edges']:
                if ':' in e['faces'] or e['faces'] in ('curtain', 'open') or e['ground'][1] < top-.6 or l['roof'] not in ('flat', 'barrel', 'gable', 'hip', 'thatch'): continue
                a, c = np.array(e['a']), np.array(e['b']); L = np.hypot(*(c-a)); n = np.array([(c-a)[1], -(c-a)[0]])/L; k = max(1, round(L/1.2)); Q = a+(c-a)*np.linspace(0, 1, k+1)[:, None]; z = G(*(Q+n*.3).T)
                for i in range(k):
                    if max(z[i], z[i+1]) > top-.6: yield Q[i], Q[i+1], n, float(z[i]), float(z[i+1]), l['eave']-1.4


def _edge_far(q): shade(np.zeros((1, 3))); return float(sh.distance(_edge['solid'], sh.Point(*q))) > .15


def ramp(m, g, z=G):
    """What the feet meet on stepped ground: a slope through the middle of the treads."""
    collide.slab(m, g, lambda x, y: z(x, y)+.07, .6, 1.8, .95)


def crossed(side):
    """(from, to, sill) of each door that stands behind the claims stair's cheek on this side."""
    import plan
    for b in plan.buildings().values():
        for l in b['lots']:
            for d in l['doors']:
                e = l['edges'][d['edge']]
                if d['faces'] == 'ClaimsStair' and (e['a'][0] > -61) == (side > 0) and -98 < e['a'][1] < -61: c = e['a'][1]+(e['b'][1]-e['a'][1])*d['t']; yield c-d['width']/2-.3, c+d['width']/2+.3, d['sill']


def ascent():
    """The claims stair: four flights of twenty-four, eight metres wide, cheeks and bowl plinths."""
    m = Mesh(); x0, x1 = -65., -57.; y = -98.5; z = STAIR['low']; hang = []; k = TILE['ashlar']; rr = np.random.default_rng(24)
    m.solid(((x0+x1)/2, -99.25, z-.3), (9.6, 1.5, .6)); m.quad('flags', [x0-.8, -100, z], [x1+.8, -100, z], [x1+.8, y+.05, z], [x0-.8, y+.05, z])
    for f in range(4):
        for i in range(24):
            a_, b_, c_, t_, q_ = rr.random(5); c_ = .86+.2*c_
            m.quad('trim', [x0, y, z], [x1, y, z], [x1, y, z+RISE], [x0, y, z+RISE], [(a_, COPE+.04), (a_+2, COPE+.04), (a_+2, COPE+.084), (a_, COPE+.084)], np.array([.5, .5, .95, .95])*c_)
            if i % 6 == 5: v_ = skins.TRIM['blue' if f % 2 else 'wine'][:2]; m.quad('trim', [x0, y-.006, z+.012], [x1, y-.006, z+.012], [x1, y-.006, z+RISE-.02], [x0, y-.006, z+RISE-.02], [(0, v_[0]), (12, v_[0]), (12, v_[1]), (0, v_[1])])          # a glazed riser every sixth step
            z += RISE; m.quad('trim', [x0, y, z], [x1, y, z], [x1, y+.325, z], [x0, y+.325, z], [(a_, COPE), (a_+2, COPE), (a_+2, COPE+.081), (a_, COPE+.081)], np.array([1.25, 1.22, 1.15])*c_); y += .325
        end = y+1.6 if f < 3 else -60.; m.hull([[x, q, h-d] for x in (x0, x1) for q, h in ((y-7.8, z-4.2+.06), (y, z)) for d in (0, .8)]); m.solid(((x0+x1)/2, (y+end)/2, z-.3), (9.6, end-y, .6)); m.quad('flags', [x0-.8, y, z], [x1+.8, y, z], [x1+.8, end, z], [x0-.8, end, z]); y = end
    # Cheeks: a sloping wall each side, stepped at the landings, broken where the side lanes arrive.
    for side, xa, xb in ((-1, -65.8, x0), (1, x1, -56.2)):
        y = -98.5; z = STAIR['low']
        for f in range(4):
            y0, y1, z0 = y, y+7.8, z; a, b = xa, xb; full = lambda q: z0+(q-y0)/7.8*4.2; cut = [q for q in crossed(side) if y0+.5 < q[0] and q[1] < y1-.5]; ends = [y0, *[v for q in cut for v in q[:2]], y1]
            for ya, yb in zip(ends[::2], ends[1::2]):
                za, zb = full(ya), full(yb); top = lambda q: full(q)+.75
                m.quad('ashlar', [b, ya, za-.3], [b, yb, zb-.3], [b, yb, top(yb)], [b, ya, top(ya)], None, .8) if side < 0 else m.quad('ashlar', [a, yb, zb-.3], [a, ya, za-.3], [a, ya, top(ya)], [a, yb, top(yb)], None, .8)
                m.quad('ashlar', [a, yb, zb-3.], [a, ya, za-3.], [a, ya, top(ya)], [a, yb, top(yb)], None, .8) if side < 0 else m.quad('ashlar', [b, ya, za-3.], [b, yb, zb-3.], [b, yb, top(yb)], [b, ya, top(ya)], None, .8)
                m.quad('trim', [a, ya, top(ya)], [b, ya, top(ya)], [b, yb, top(yb)], [a, yb, top(yb)], [(0, .5625), (0, .6875), (2.2, .6875), (2.2, .5625)])
                m.quad('ashlar', [a, ya, za-3.], [b, ya, za-3.], [b, ya, top(ya)], [a, ya, top(ya)]); m.quad('ashlar', [b, yb, zb-.5], [a, yb, zb-.5], [a, yb, top(yb)], [b, yb, top(yb)])
                m.hull([[x, q, h] for x in (a, b) for q in (ya, yb) for h in (za-1., top(q))])          # as it is drawn: a level block stood over the lower steps
            for ya, yb, sill in cut:          # a door behind the cheek: the wall opens, and a level stone runs out to the stair
                m.quad('flags', [a, ya, sill], [b, ya, sill], [b, yb, sill], [a, yb, sill]); e_ = b if side < 0 else a; p_ = [[e_, ya, sill-1.4], [e_, yb, sill-1.4], [e_, yb, sill], [e_, ya, sill]]; m.quad('ashlar', *(p_ if side < 0 else p_[::-1]), None, .85); m.solid(((a+b)/2, (ya+yb)/2, sill-.3), (.8, yb-ya, .6))
            ya, za = y0, z0; yb, zb = y1, z0+4.2
            hang.append(dict(piece='FireBowl', at=np.array([(a+b)/2, ya+.05, za-.02]), yaw=0.))
            y = yb+1.6; z = zb
        hang.append(dict(piece='FireBowl', at=np.array([(xa+xb)/2, -59.6, 19.2]), yaw=0.))
    for f in range(4):
        pass
    return m, hang


def tread(q, z=G):
    """The top of the step under each point: what `steps` lays there."""
    q = np.atleast_2d(q); return (np.floor(z(*q.T)/RISE)+1)*RISE


def sills(deep=1.15, side=.42):
    """(plot of a landing, sill, wall point, along, out, half its width) before each door that a stair's treads would climb across."""
    import plan
    for b in plan.buildings().values():
        for l in b['lots']:
            for d in l['doors']:
                e = l['edges'][d['edge']]; a, c = np.array(e['a'])[:2], np.array(e['b'])[:2]; f = (c-a)/np.hypot(*(c-a)); n = np.array([f[1], -f[0]]); q = a+(c-a)*d['t']; w = d['width']/2
                if d['faces'] == 'ClaimsStair' or ':' in d['faces'] or tread(np.array([q+n*o+f*s*w for o in (.18, .5) for s in (-1, 0, 1)])).max() < d['sill']+.3: continue
                w += side; yield sh.orient_polygons(Polygon([q-f*w-n*.03, q+f*w-n*.03, q+f*w+n*deep, q-f*w+n*deep])), d['sill'], q, f, n, w


def landing(m, z, q, f, n, w, deep=1.15):
    """A level stone before a door on a stair: the treads end against it, uphill as a low wall of their own stone, downhill as its face."""
    at = lambda s, h: [*(q+f*s[0]+n*s[1]), h]; v0, v1 = COPE+.004, COPE+.118; k0 = (float(q[0])*.37) % 1

    def face(mat, P, uv, col, way):
        P = np.array(P); turn = np.cross(P[1]-P[0], P[2]-P[0]) @ way < 0; o = [3, 2, 1, 0] if turn else [0, 1, 2, 3]; m.quad(mat, *P[o], [uv[i] for i in o], col)
    for s0, s1 in ((-w, 0), (0, w)): face('trim', [at((s0, -.03), z), at((s1, -.03), z), at((s1, deep), z), at((s0, deep), z)], [(k0+s0/4, v1), (k0+s1/4, v1), (k0+s1/4, v0), (k0+s0/4, v0)], .95 if s0 else 1.04, [0, 0, 1])
    for A, B, out in (((-w, -.03), (-w, deep), -f), ((-w, deep), (w, deep), n), ((w, deep), (w, -.03), f)):
        A, B = np.array(A), np.array(B); k = max(1, round(np.hypot(*(B-A))/.12)); S = A+(B-A)*np.linspace(0, 1, k+1)[:, None]; u = np.hypot(*(B-A))/k/4
        for i in range(k):
            a, b = S[i], S[i+1]; c = (a+b)/2; h = float(tread(q+f*c[0]+n*c[1]+out*.05)[0]); uv = [(k0+i*u, COPE+.03), (k0+i*u+u, COPE+.03), (k0+i*u+u, COPE+.074), (k0+i*u, COPE+.074)]
            if h > z+.005: face('trim', [at(a, z-.02), at(b, z-.02), at(b, h), at(a, h)], uv, .72, [*-out, 0])
            else: face('trim', [at(a, h-.4), at(b, h-.4), at(b, z), at(a, z)], uv, .85, [*out, 0])
    m.solid((*(q+n*deep/2), z-.3), (2*w, deep, .6), math.atan2(f[1], f[0]))


def closed(u, others, narrow=.32):
    """A strip narrower than a foot that no street claims is a slit in the steps: it is paved, but never over another paving."""
    return u | u.buffer(narrow/2, join_style=2).buffer(-narrow/2, join_style=2).difference(others)


def split_cells(g, size=29.257):
    """Half a game cell: one paving piece never spans more than that."""
    a, b, c, d = g.bounds
    for x in np.arange(math.floor(a/size)*size, c, size):
        for y in np.arange(math.floor(b/size)*size, d, size):
            q = g & box(x, y, x+size, y+size)
            if q.area > .5: yield (round(x/size), round(y/size)), q


def build():
    """{name: Mesh}: all public ground of the mainland city."""
    d = district(); groups = {}; import plan; grand = unary_union([Polygon(l['poly']) for b in plan.buildings().values() if b['kind'] in ('palace', 'shrine', 'gablehall', 'keep') for l in b['lots']]+[shape(d['wall'])]).buffer(.03)
    for k, s in d['spaces'].items():
        g = shape(s['footprint']).buffer(.02); g = g | (g.buffer(1.3, join_style=2) & grand)          # paved in under the great walls, which stand a little inside their plots
        if g.centroid.x > -13 or k in ('ClaimsStair', 'StoneQuay'): continue
        groups.setdefault(PAVE.get(k, 'setts'), []).append(g)
    out = {}
    pool = sh.Point(-35.1, -54.4).buffer(5.6, quad_segs=6)
    from ground import field
    ours = unary_union([q for gs in groups.values() for q in gs]); shade(np.zeros((1, 3))); lots = unary_union([Polygon(l['poly']) for b in plan.buildings().values() for l in b['lots']]); keep = unary_union([shape(d['spaces'][k]['footprint']) for k in ('ClaimsStair', 'StoneQuay')])
    left = field()[3].buffer(-3.2).difference(unary_union([ours, lots, shape(d['wall']), keep, pool])); fall = cliffs(ours.difference(pool) & box(-400, -400, -15.5, 0)).difference(grand); fall = unary_union([q for q in parts(fall) if q.area > 1.2]); held = unary_union([fall, left.buffer(.02)]); held = unary_union([q for q in parts(held) if q.area > .15]); fall = unary_union([fall]); held = held | (fall.buffer(.6) & lots)          # a retaining wall runs on into the house it meets: the house leans back from its plot line, and the wall's raw side stood open there
           # slivers no plot or street claims are walled over too
    # A sliver of fall no wider than a step, between a stair and a wall, is stair: masonry there would leave a hole in the treads.
    thin = unary_union([q for q in parts(fall.difference(fall.buffer(-.45).buffer(.55)).buffer(.01)) if q.area > .01]); flights = []; doors = list(sills()); pads = unary_union([q[0] for q in doors])
    for mat, gs in groups.items():
        u = unary_union(gs).difference(pool if mat == 'flags' else unary_union(groups.get('flags', [])).buffer(.001)).difference(fall.difference(thin))          # one paving at a time: two at one height would fight for the eye
        u = closed(u, unary_union([pool, *[q for k_, v_ in groups.items() if k_ != mat for q in v_]]))
        S_ = steep(u); S_ = unary_union([p for p in parts(S_.buffer(-.4).buffer(1.3).buffer(-.9)) if p.area > 4]) & u; S_ = unary_union([S_, *[p for p in parts(u.difference(S_)) if p.area < 3 and p.buffer(.1).intersects(S_)]]) & u          # no sliver of sloping paving left between a stair and a wall; found for the city whole, so a stair does not break off where two squares meet
        rest = u.difference(S_); S_ = unary_union([S_, *[p for p in parts(rest.difference(rest.buffer(-.26).buffer(.30, join_style=2))) if p.area > .05 and p.buffer(.05).intersection(S_).area > .2*p.area]]) & u          # nor a gutter a foot wide beside the wall, open at its ends
        S_ = unary_union([p for p in parts(S_) if np.ptp(G(*np.array(p.exterior.coords)[:, :2].T)) > (.36 if p.area > 6 else .55 if p.area > 1.6 else 1.)])          # one lone step in the middle of a yard is a splinter, not a stair
        u, S_ = u.difference(pads), S_.difference(pads)
        for (i, j), g in split_cells(u):
            m = Mesh(); s = S_ & g
            floor(m, g.difference(s.buffer(-.1)), mat, G); collide.slab(m, g.difference(s), G, .5, 3., .95)
            if s.area > 1: steps(m, s, mat); ramp(m, s); flights.append(s)
            if m.count: out[f'Pave{mat.title()}_{i+9}_{j+9}'] = m
    flights = unary_union(flights); sh.prepare(flights)          # beside a stair the masonry keeps under the treads, or crumbs of it stand between them
    held = held.difference(flights.buffer(.001)).difference(pads)
    for (i, j), g in split_cells(held, 29.5):          # on the masonry's own half-metre grid, or a strip a finger wide falls out between two squares
        k = next((q for q in (f'Pave{v}_{i+9}_{j+9}' for v in ('Flags', 'Setts')) if q in out), None)
        if k: bank(out[k], g, stairs=flights); T_ = sh.box(*TOE[:4]); collide.slab(out[k], g.difference(T_), G, .5, 1.5, .95); collide.slab(out[k], g & T_, lambda x, y: np.minimum(G(x, y), TOE[4]), .5, 1.5, .95)
    for g, *at in doors:
        i, j = int(math.floor(g.centroid.x/29.257)), int(math.floor(g.centroid.y/29.257)); k = next((q for q in (f'Pave{v}_{i+9}_{j+9}' for v in ('Flags', 'Setts')) if q in out), None)
        if k: landing(out[k], *at)
    ends = {}
    for a, b, n, za, zb, low in brinks():
        c = (a+b)/2; i, j = (int(math.floor(v/29.257)) for v in c); k = next((q for q in (f'Pave{v}_{i+9}_{j+9}' for v in ('Flags', 'Setts')) if q in out), None)
        if not k: continue
        m = out[k]; o = n*.02; m.quad('ashlar', [*(b+o), low], [*(a+o), low], [*(a+o), za+.02], [*(b+o), zb+.02], None, [.6, .6, .95, .95]); rail(m, a, b, n, za, zb)
        if abs(za-zb) <= 1.6: [ends.setdefault(tuple(np.round(q, 1)), []).append((m, q, n, z)) for q, z in ((a, za), (b, zb))]
    [newel(*g[0][:2], sum(x[2] for x in g)/len(g), max(x[3] for x in g)) for g in ends.values() if len(g) == 1 or g[0][2]@g[1][2] < .97]          # where a parapet turns or stops
    m, h = ascent(); out['ClaimsStair'] = m
    for k in [k for k, m in out.items() if k.startswith('Pave') and m.count > 5600]: out[k], out[k+'b'] = halved(out[k])
    return out, h


if __name__ == '__main__':
    import time; t = time.time(); o, h = build(); print(round(time.time()-t, 1), 's', {k: v.count for k, v in o.items()}, sum(v.count for v in o.values()))
