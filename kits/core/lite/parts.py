"""Openings, roofs and strips shared by every light city. Cost is set here: read the segment counts."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import LineString, Polygon
from .mesh import Mesh, Face, TILE, inset, normal


def outline(shape, s, h, w, t, seg=4):
    """Opening outline in face metres, ccw from outside, starting bottom left. t is the full height."""
    l, r = s-w/2, s+w/2
    if shape == 'rect': return np.array([(l, h), (r, h), (r, h+t), (l, h+t)])
    if shape == 'round':
        k = h+t-w/2; A = np.linspace(0, math.pi, 2*seg+1)
        return np.array([(l, h), (r, h)]+[(s+w/2*math.cos(a), k+w/2*math.sin(a)) for a in A])
    if shape == 'four':         # set out from four centres: round shoulders and a low point, for a wide door or an alcove
        rise = min(t*.5, w*.55); k = h+t-rise; a = np.linspace(0, math.pi/2, 2*seg+1); y = .84*np.sin(a)**.9+.16*(1-np.cos(a))
        side = [(s+w/2*math.cos(q), k+rise*b/y[-1]) for q, b in zip(a, y)]
        return np.array([(l, h), (r, h)]+side+[(2*s-p, b) for p, b in side[-2::-1]])
    # Pointed: two arcs meeting at the crown; the spring is low, so the arch is most of the height.
    rise = min(t*.72, w*1.35); k = h+t-rise; q = np.linspace(0, 1, seg+1)
    side = [(s+w/2*(1-u**1.9), k+rise*u) for u in q]
    return np.array([(l, h), (r, h)]+side+[(2*s-a, b) for a, b in side[-2::-1]])


def opening(m, f, o, depth, reveal, back=None, rect=None, backmat='openings', col=.8, inner=.55, proud=0.):
    """Reveal and back of an opening. rect is the back's atlas cell. proud: how far its surround (`band`, the same `out`) stands off
    the wall, so that the reveal begins at the surround's own face and nobody sees in between the two."""
    n = len(o); O = f.at(o[:, 0], o[:, 1], proud); I = f.at(o[:, 0], o[:, 1], -depth); k = TILE.get(reveal, 1.); run = 0
    for i in range(n):
        j = (i+1) % n; d = math.dist(o[i], o[j])
        if d < 1e-4: continue
        m.quad(reveal, O[i], O[j], I[j], I[i], [(run/k, 0), ((run+d)/k, 0), ((run+d)/k, depth/k), (run/k, depth/k)], [col, col, inner, inner]); run += d
    if back is not False:
        lo, hi = o.min(0), o.max(0); uv = (o-lo)/(hi-lo)
        m.poly(backmat, I, rect(uv) if rect else uv, 1.)


def band(m, f, o, w, out, mat, strip, skipbase=True, col=1., edge=True):
    """Raised surround following an outline: front and outer edge. strip = (v0, v1) of the sheet."""
    pts = o if not skipbase else np.roll(o, -1, 0)      # from bottom right round to bottom left
    c = o.mean(0); n = len(pts); d = np.zeros((n, 2))
    for i in range(n):
        a = pts[max(i-1, 0)] if skipbase else pts[i-1]; b = pts[min(i+1, n-1)] if skipbase else pts[(i+1) % n]
        t = b-a; t = t/max(np.hypot(*t), 1e-9); d[i] = (t[1], -t[0])
    q = pts+d*w; k = TILE.get(mat, 1.); v0, v1 = strip
    if skipbase: q[0, 1] = pts[0, 1]; q[-1, 1] = pts[-1, 1]
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[pts, pts[:1]], axis=0).T))]
    P, Q, B = f.at(pts[:, 0], pts[:, 1], out), f.at(q[:, 0], q[:, 1], out), f.at(q[:, 0], q[:, 1])
    for i in range(n-1 if skipbase else n):
        j = (i+1) % n; a, b = run[i]/k, run[i+1]/k
        m.quad(mat, P[i], Q[i], Q[j], P[j], [(a, v0), (a, v1), (b, v1), (b, v0)], col)
        if edge: m.quad(mat, Q[i], B[i], B[j], Q[j], [(a, v1), (a, v1-.02), (b, v1-.02), (b, v1)], .7*col)


def panel(m, f, mat, holes=(), h0=None, h1=None, s0=None, s1=None, tint=None):
    """The wall plane between openings. tint(points) -> vertex colour."""
    a, b, c, d = (0 if s0 is None else s0), (f.L if s1 is None else s1), (0 if h0 is None else h0), (f.H if h1 is None else h1)
    # A door reaches the foot of its wall: that is a notch in the outline, never a hole, or the triangles run straight over it.
    left = sh.box(a, c, b, d); left = left.difference(sh.union_all([Polygon(o) for o in holes])) if len(holes) else left
    for g in sh.get_parts(left):
        if g.geom_type != 'Polygon' or g.area < 1e-5: continue
        g = sh.orient_polygons(g); R = [np.array(r.coords)[:-1] for r in (g.exterior, *g.interiors)]; q = np.concatenate(R); P = f.at(q[:, 0], q[:, 1]); i = np.cumsum([0]+[len(r) for r in R])
        m.poly(mat, P[:i[1]], f.uv(q[:, 0], q[:, 1], mat), 1. if tint is None else tint(P), [P[x:y] for x, y in zip(i[1:], i[2:])])


class Lay:
    """How a sheet that is painted as a WALL goes on a wall: its last row at the foot, its first row under the eaves.

        walled(m, f, 'plaster', holes, lay=Lay(f, 'plaster'))

    Skyrim's plaster is laid so on 15 of 15 walls measured in Whiterun and most of Solitude's, and it is what lets one
    sheet carry damp at the foot and rain from the top. A wall up to 1.45 times the sheet's height takes it once,
    stretched both ways alike. A taller one takes the foot, then the middle again and again, then the top; the middle repeats without a
    line (sheets/plaster.py paints it so). foot: where the ground meets the wall, in face metres. A storey that stands on another has
    no foot of its own: ground=False. One under another's floor has no eaves: crest=False.
    """
    BODY = (.26, .70)

    def __init__(self, f, mat, foot=0., top=None, ground=True, crest=True, stretch=1.45):
        k = TILE.get(mat, 1.); top = f.H if top is None else top; T = max(top-foot, .1); a, b = self.BODY; v0, v1 = (0. if ground else a), (1. if crest else b); one = v1-v0
        if T < .8*k*one: self.k = k; lo = v1-T/k if crest and not ground else v0; self.rows = [(foot, top, lo, lo+T/k)]          # low: a part of the sheet at its true size
        else:
            n = 0
            while T/(k*(one+n*(b-a))) > stretch: n += 1
            self.k = q = T/(k*(one+n*(b-a)))*k; self.rows = []; h = foot; v = v0
            for i in range(n+1): e = v1 if i == n else b; self.rows.append((h, h+(e-v)*q, v, e)); h += (e-v)*q; v = a
        self.cuts = [r[1] for r in self.rows[:-1]]; self.u0 = f.u0+(f.bl[0]*.37+f.bl[1]*.61+f.L*.23)          # no two walls start at the same place on the sheet

    def uv(self, s, h, mid):
        s, h = np.broadcast_arrays(np.asarray(s, float), np.asarray(h, float)); r = next((r for r in self.rows if mid < r[1]), self.rows[-1])
        return np.stack([(s+self.u0)/self.k, r[2]+(h-r[0])/self.k], -1)


def mark(m, f, mat, rect, s, h, w, t, out=.008, col=1., flip=False):
    """One cell of a cut-out sheet laid on a wall at (s, h), its lower left corner: a broken patch, a crack, a notice. Two triangles and no hole cut.
    rect and the size: sheets/plaster.py CELLS and size(). flip turns it over, so one cell is two marks."""
    a, b, c, d = rect; a, c = (c, a) if flip else (a, c)
    m.quad(mat, f.at(s, h, out), f.at(s+w, h, out), f.at(s+w, h+t, out), f.at(s, h+t, out), [(a, b), (c, b), (c, d), (a, d)], col)


def walled(m, f, mat, holes=(), cuts=(), tint=None, sills=(), bare=(), under=None, h0=0., stain=(.80, .75, .68), dado=None, deep=.02, lay=None):
    """A wall that shows its age: cut at the given heights so a tint over height is seen, rain under each sill, plaster off to the stone.

    sills: (s0, s1, h, fall) in face metres. bare: outlines where the coat is gone, deep metres thick; under is the sheet beneath.
    dado: (height, colour) of a painted foot with a hard top edge. lay: a Lay, for a sheet painted as a wall. Every piece shares its corners with its neighbours, so no gap opens.
    """
    wall = Polygon([(0, h0), (f.L, h0), (f.L, f.H), (0, f.H)]).difference(sh.union_all([Polygon(o) for o in holes])); lines = [wall.boundary]; dark = {}
    cuts = sorted({*cuts, *([dado[0]] if dado else []), *(lay.cuts if lay else ())})
    for y in cuts:
        if h0+.1 < y < f.H-.1: lines.append(LineString([(0, y), (f.L, y)]) & wall)
    for a, b, y, fall in sills:
        for s, w in ((a+.06, .11), (b-.06, .11)):
            tip = (s+.03, max(h0+.05, y-fall)); t = LineString([(s-w, y), tip, (s+w, y), (s-w, y)]).union(LineString([(s, y), tip])); lines.append(t & wall); dark[(round(s, 3), round(y, 3))] = 1
    gone = [Polygon(b) & wall for b in bare]; gone = [g for g in gone if g.geom_type == 'Polygon' and g.area > .05]; lines += [g.boundary for g in gone]; gone_ = sh.union_all(gone) if gone else None
    for p in sh.get_parts(sh.polygonize([sh.union_all(lines, grid_size=1e-4)])):
        c = p.representative_point()
        if p.area < 1e-5 or not wall.contains(c): continue
        p = sh.orient_polygons(p); off = gone_ is not None and gone_.contains(c); R = [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]; q = np.concatenate(R); P = f.at(q[:, 0], q[:, 1], -deep if off else 0.); k = under if off else mat
        C = np.ones((len(q), 3)) if tint is None else np.array(tint(P)); C = C*[.92, .92, .92] if off else C*np.where([(round(x, 3), round(y, 3)) in dark for x, y in q], 1, 0)[:, None]*(np.array(stain)-1)+C
        if dado and c.y < dado[0] and not off: C = C*dado[1]
        i = np.cumsum([0]+[len(r) for r in R]); m.poly(k, P[:i[1]], lay.uv(q[:, 0], q[:, 1], c.y) if lay and not off else f.uv(q[:, 0], q[:, 1], k), C, [P[a:b] for a, b in zip(i[1:], i[2:])])
    for g in gone:
        r = np.array(sh.orient_polygons(g).exterior.coords)
        for a, b in zip(r, r[1:]): m.quad(mat, f.at(*a), f.at(*b), f.at(*b, -deep), f.at(*a, -deep), None, .8)


def ringstrip(m, ring, z0, z1, out, mat, strip, flags=None, col=1., top=True, under=True, back=.0, lean=None):
    """A projecting moulding round a ring (xy, ccw): front, top and soffit. flags picks edges.
    lean: (metres out a metre down, the height the ring is at) of a leaning wall, so that the moulding leans with it. Without it a band below the ring's height is inside the wall."""
    n = len(ring); R = np.asarray(ring, float); O = inset(R, [-out]*n); B = R if not back else inset(R, [back]*n); k = TILE.get(mat, 1.); v0, v1 = strip; run = 0
    Z0 = np.broadcast_to(z0, n) if np.ndim(z0) == 0 else np.asarray(z0); Z1 = np.broadcast_to(z1, n) if np.ndim(z1) == 0 else np.asarray(z1)
    at = (lambda out, z: inset(R, [-out-lean[0]*(lean[1]-h) for h in z])) if lean else None; low, O1, B = (at(out, Z0), at(out, Z1), at(-back, Z1)) if lean else (O, O, B); foot = at(0., Z0) if lean else R
    for i in range(n):
        j = (i+1) % n; L = np.hypot(*(R[j]-R[i]))
        if flags is None or flags[i]:
            a, b, c, d = [*low[i], Z0[i]], [*low[j], Z0[j]], [*O1[j], Z1[j]], [*O1[i], Z1[i]]
            m.quad(mat, a, b, c, d, [(run/k, v0), ((run+L)/k, v0), ((run+L)/k, v1), (run/k, v1)], col)
            if top: m.quad(mat, d, c, [*B[j], Z1[j]], [*B[i], Z1[i]], [(run/k, v1), ((run+L)/k, v1), ((run+L)/k, v1-.02), (run/k, v1-.02)], col)
            if under: m.quad(mat, [*foot[i], Z0[i]], [*foot[j], Z0[j]], b, a, [(run/k, v0), ((run+L)/k, v0), ((run+L)/k, v0+.02), (run/k, v0+.02)], .55*col)
        run += L


def fin(m, f, s, w, base, h0, h1, tip=.12, mat='plaster', col=1.):
    """Tapering buttress on a wall face."""
    q = [f.at(s-w/2, h0, 0), f.at(s-w/2, h0, base), f.at(s+w/2, h0, base), f.at(s+w/2, h0, 0)]
    t = [f.at(s-w*.36, h1, 0), f.at(s-w*.36, h1, tip), f.at(s+w*.36, h1, tip), f.at(s+w*.36, h1, 0)]
    for i in range(3): m.quad(mat, q[i], q[i+1], t[i+1], t[i], None, np.array([.72, .72, 1, 1])*col if np.ndim(col) == 0 else col)
    m.quad(mat, t[0], t[1], t[2], t[3], None, col)


def planes(poly, gables=(), bands=(0., 1.)):
    """Roof faces of a convex outline as the lower envelope of its eaves.

    Returns [(edge, polygon xy, distances)] cut at the given eave distances. Edges in gables carry no
    slope: their ends stand as gable walls. The caller lifts distance to height, so any section works.
    """
    p = np.asarray(poly, float); n = len(p); e = np.roll(p, -1, 0)-p; e /= np.linalg.norm(e, axis=1)[:, None]; m = np.stack([-e[:, 1], e[:, 0]], 1)
    use = [i for i in range(n) if i not in gables]; D = lambda i, q: (q-p[i]) @ m[i]; out = []
    def clip(q, g):
        """Keep g(q) <= 0."""
        v = g(q); r = []
        for a in range(len(q)):
            b = (a+1) % len(q)
            if v[a] <= 1e-9: r.append(q[a])
            if (v[a] < -1e-9 and v[b] > 1e-9) or (v[a] > 1e-9 and v[b] < -1e-9): r.append(q[a]+(q[b]-q[a])*v[a]/(v[a]-v[b]))
        return np.array(r).reshape(-1, 2)
    for i in use:
        q = p.copy()
        for j in use:
            if j != i and len(q) > 2: q = clip(q, lambda x: D(i, x)-D(j, x))
        if len(q) < 3: continue
        for a, b in zip(bands, bands[1:]):
            r = clip(q, lambda x: a-D(i, x)); r = clip(r, lambda x: D(i, x)-b) if len(r) > 2 else r
            if len(r) > 2: out.append((i, r, np.maximum(D(i, r), 0)))
    return out


def reach(poly, gables=()):
    """Greatest eave distance on an outline."""
    return max((d.max() for _, _, d in planes(poly, gables, (0., 1e3))), default=0.)


def roof(m, poly, z, section, mat, over=.5, gables=(), bands=None, lift=0., thick=.16, soffit='wood', wall=None, col=1., uvflip=False, tails=0., verge=None):
    """Pitched roof on a convex outline. section(d) gives height above the eave at distance d in.

    lift raises the eave corners. tails: metres between rafter ends under the eaves, 0 for none. wall names the material filling the gable ends; verge = (sheet, v0, v1) paints the boards along them. Returns ridge height.
    """
    p = np.asarray(poly, float); n = len(p); o = inset(p, [-over*(.6 if i in gables else 1) for i in range(n)]); R = reach(o, gables)
    bands = bands or (0., R*.33, R*.66, R+1.); k = TILE.get(mat, 1.); corner = o
    def up(q, d):
        c = np.min(np.linalg.norm(q[:, None]-corner[None], axis=2), 1); return z+np.array([section(x) for x in d])+lift*np.clip(1-c/2.2, 0, 1)**2
    for i, q, d in planes(o, gables, bands):
        e = (o[(i+1) % n]-o[i]); e = e/np.hypot(*e); s = (q-o[i]) @ e
        run = np.array([math.hypot(x, section(x)-section(0)) for x in d]); P = np.column_stack((q, up(q, d)))
        m.poly(mat, P, np.stack([s/k, run/k], 1), np.clip(.78+.22*d/max(R*.5, .1), 0, 1)*col if np.ndim(col) == 0 else col)
    for i in range(n):
        j = (i+1) % n; a, b = o[i], o[j]
        if i in gables:
            # Verge boards and the gable wall under them.
            use = [x for x in range(n) if x not in gables]
            ed = lambda r: np.min([(r-o[x]) @ np.array([-(o[(x+1) % n]-o[x])[1], (o[(x+1) % n]-o[x])[0]])/np.hypot(*(o[(x+1) % n]-o[x])) for x in use], 0)

            def turns(a_, b_):
                """Along a gable, where the slope over it bends: the board turns there and nowhere else, or a slit opens between the two."""
                t_ = np.linspace(0, 1, 2001); d_ = np.maximum(ed(a_+(b_-a_)*t_[:, None]), 0); c_ = [0., 1., t_[d_.argmax()]]
                for h_ in bands: s_ = d_-h_; k_ = np.flatnonzero((s_[:-1] < 0) != (s_[1:] < 0)); c_ += list(t_[k_]+(t_[1]-t_[0])*s_[k_]/(s_[k_]-s_[k_+1]))
                c_ = np.sort(c_); c_ = c_[np.r_[True, np.diff(c_) > .002]]; return np.r_[c_[c_ < .998], 1.]
            t = turns(a, b); q = a+(b-a)*t[:, None]; zt = up(q, np.maximum(ed(q), 0))
            for u in range(len(t)-1):
                A, B = [*q[u], zt[u]+.04], [*q[u+1], zt[u+1]+.04]; m.quad(verge[0] if verge else soffit, [*q[u], zt[u]-thick*1.6], [*q[u+1], zt[u+1]-thick*1.6], B, A, [(w_/4, v) for w_, v in zip(np.linalg.norm(b-a)*np.array([t[u], t[u+1], t[u+1], t[u]]), (verge[1], verge[1], verge[2], verge[2]))] if verge else None, .9*col)
            w_ = np.array([(b-a)[1], -(b-a)[0]])/np.hypot(*(b-a)); ins = q-w_*(over*.6+.40); zi = up(ins, np.maximum(ed(ins), 0))          # boards under the overhang, from the verge to well inside the wall, so no sky shows over its head: the slope's own underside was there only where some eye had asked for it
            for u in range(len(t)-1): m.quad(soffit, [*ins[u], zi[u]-.05], [*ins[u+1], zi[u+1]-.05], [*q[u+1], zt[u+1]-.05], [*q[u], zt[u]-.05], None, .5*col)
            if wall:
                a0, b0 = p[i], p[j]; t0 = turns(a0, b0); q0 = a0+(b0-a0)*t0[:, None]; z0 = np.maximum(up(q0, np.maximum(ed(q0), 0))-.05, z+.001)
                P = np.r_[np.column_stack((q0[[0, -1]], [z, z])), np.column_stack((q0[::-1], z0[::-1]))]
                m.poly(wall, P[np.r_[0, 1, 2:len(P)]])
        else:
            L = np.hypot(*(b-a)); v_ = (b-a)/L; w_ = np.array([v_[1], -v_[0]]); l_ = np.hypot(*(p[j]-p[i]))
            for s in np.arange(tails*.6, l_-.2, tails) if tails else ():
                q = p[i]+v_*s; m.beam(soffit, [*(q-w_*.05), z+section(over)-thick-.03], [*(q+w_*over*.93), z-thick+.03], .11, .15, .85*col, (.02, .08), True)
            if mat == 'thatch':          # the straw hangs over its cut edge in uneven tufts: no roof of reed ends on a ruled line
                g_ = np.random.default_rng(int(abs(a[0]*13+a[1]*7)*10) % 9973); x_ = np.r_[0, np.cumsum(g_.uniform(.10, .26, int(L/.18)))]; x_ = x_[x_ < L-.05]; x_ = np.r_[x_, L]; Q_ = a+v_*x_[:, None]; Z_ = up(Q_, np.zeros(len(Q_)))
                for q0, q1, z0_, z1_, x0_, x1_ in zip(Q_, Q_[1:], Z_, Z_[1:], x_, x_[1:]):
                    f_ = g_.uniform(.15, .85)          # each tuft lies close down the cut edge and hangs past its foot: standing off it, half its height, it threw a black tooth of shade on the straw behind
                    e_ = q0+(q1-q0)*f_+w_*g_.uniform(.015, .04); h_ = thick+g_.uniform(-.02, .15); m.tris(mat, np.array([[[*(q0-(q1-q0)*.55+w_*.008), z0_+.02], [*e_, (z0_+z1_)/2-h_], [*(q1+(q1-q0)*.55+w_*.008), z1_+.02]]]), np.array([[[x0_/k, 0], [(x0_+(x1_-x0_)*f_)/k, -h_/k], [x1_/k, 0]]]), np.full((1, 3, 3), .92*g_.uniform(.8, 1.08))*np.array([1., .7, 1.])[None, :, None])
            ts = [0, 1]          # the slope's edge runs straight from corner to corner, so the boards under it do too
            for u, v in zip(ts, ts[1:]):          # the wall's head, up to the underside of the slope
                qa, qb = p[i]+(p[j]-p[i])*u, p[i]+(p[j]-p[i])*v; za, zb = up(np.array([qa, qb]), [over, over])-.03; m.quad(wall or soffit, [*qa, z-.04], [*qb, z-.04], [*qb, zb], [*qa, za], None, .62*col)
            for u, v in zip(ts, ts[1:]):
                qa, qb = a+(b-a)*u, a+(b-a)*v; za, zb = up(np.array([qa, qb]), [0, 0])
                m.quad(mat if mat == 'thatch' else soffit, [*qa, za-thick], [*qb, zb-thick], [*qb, zb], [*qa, za], None, (.72 if mat == 'thatch' else .8)*col)          # straw behind the straw: a dark board showed between the tufts as black teeth
                pa, pb = p[i]+(p[j]-p[i])*u, p[i]+(p[j]-p[i])*v
                m.quad(soffit, [*pa, z+section(over)-thick], [*pb, z+section(over)-thick], [*qb, zb-thick], [*qa, za-thick], None, .5*col)
    return z+section(R), R


def ridges(poly, gables, over, section, z, bands=None):
    """Ridge and hip lines of a roof as 3D segments, for caps. Give roof()'s own bands where the section curves, so the cap bends with the slope."""
    p = np.asarray(poly, float); n = len(p); o = inset(p, [-over*(.6 if i in gables else 1) for i in range(n)]); seg = {}
    for i, q, d in planes(o, gables, bands or (0., 1e3)):
        for a in range(len(q)):
            b = (a+1) % len(q)
            if d[a] < .02 and d[b] < .02: continue
            key = tuple(sorted([tuple(np.round(q[a], 2)), tuple(np.round(q[b], 2))])); seg.setdefault(key, []).append((q[a], d[a], q[b], d[b], i))
    return [([*v[0][0], z+section(v[0][1])], [*v[0][2], z+section(v[0][3])]) for v in seg.values() if len({w[4] for w in v}) > 1]
