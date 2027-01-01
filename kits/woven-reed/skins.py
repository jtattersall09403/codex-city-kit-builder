"""Skins with depth: reed in bundles, split cane woven over and under, hides sewn edge to edge, tarred planks. Each covers any surface S(u, t), u along it and t up it
from the foot, and looks along out(u, t). They darken towards a damp foot and a smoked roof by themselves.

    bundled(m, S, out, P, age=.2)        the wall of a reed house: bundles as thick as an arm, side by side
    wicker(m, S, out, P, age=.2)         courses of split cane bent before one stake and behind the next
    pelts(m, S, out, P, seed=1)          hides of many beasts, lapped, puckered and stitched
    planks(m, S, out, P)                 a hull's strakes, tarred
    band(m, S, out, P, t0, t1)           a painted border: two lines, teeth, and small beasts between them
"""
import math

import numpy as np

from lite import cover, craft  # noqa: E402

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])


def V(*q): return np.array(q, float)


def _measure(S, t=.12, n=49):
    """Metres along u at the height t, and metres up at three places: the two scales of a surface."""
    U = np.linspace(0, 1, n)
    a = np.r_[0, np.cumsum([np.linalg.norm(np.asarray(S(p, t), float)-np.asarray(S(q, t), float)) for p, q in zip(U, U[1:])])]
    T = np.linspace(0, 1, n)
    b = np.r_[0, np.cumsum(np.mean([[np.linalg.norm(np.asarray(S(u, p), float)-np.asarray(S(u, q), float)) for p, q in zip(T, T[1:])] for u in (.17, .5, .83)], 0))]
    return U, a, T, b


def wet(z, x=0., y=0., high=.62, k=.62):
    """How much light a wall gives back z over its floor: dark with damp at the foot, its edge uneven."""
    h = high*(1+.38*math.sin(x*2.3+y*1.7)+.22*math.sin(x*5.1-y*4.3))
    return 1-k*max(0., 1-max(z, 0)/max(h, .05))**1.2


def smoked(z, top, k=.5):
    return 1-k*min(1., max(0., z/top-.45)/.55)**1.3


def bundled(m, S, out, P, age=.2, seed=0, wide=.125, proud=.034, top=None, damp=True, soot=.5, foot=0., mirror=False, flood=0., row="reed", ragged=.10, bare=(9, 9)):
    """bare: heights between which no end hangs, where a head passes. ragged: how many of its ties have loose ends hanging over them, 0 to 1. flood: how high the river comes each year; below it the reed is grey with dried mud, and a brown line is left along it.
    mirror: the surface runs from foot to foot over a roof, so both its ends are damp."""
    F, g = P.fibre, np.random.default_rng(seed+5)
    U, a, T, b = _measure(S)
    n = max(3, round(a[-1]/wide))
    B = b[-1]
    up = np.r_[0, .14, .36, .70]
    up = np.r_[up[up < B*.45], np.linspace(.70, B, max(2, round((B-.7)/.85)+1))[1:]] if B > 1.5 else np.linspace(0, B, 4)
    if mirror:
        h = np.r_[0, .14, .36, .70]
        up = np.r_[h, np.linspace(.7, B-.7, max(3, round((B-1.4)/.7)+1))[1:-1], B-h[::-1]]
    if flood:
        t = float(np.interp(flood, [float(np.asarray(S(.5, q), float)[2]) for q in T], T))
        y = float(np.interp(t, T, b))
        up = np.array(sorted([*[q for q in up if abs(q-y) > .12], y-.07, y-.01, y+.05]))
    ts, us = np.interp(up, b, T), np.interp(np.linspace(0, a[-1], n+1), a, U)
    H = top or max(float(np.asarray(S(.5, t), float)[2]) for t in (.5, 1.))
    va, vb = F.v(row, .03), F.v(row, .97)
    half = min(1., wide/F.tall(row))
    X = np.array([0., .26, .74, 1.])
    D, C = np.array([0., .92, .92, 0.]), np.array([.30, .98, .90, .30])
    for i in range(n):
        q = us[i]+(us[i+1]-us[i])*X
        k = proud*g.uniform(.75, 1.25)
        r = g.random()
        tone = P.age(max(0, age-.3) if r < .10 else min(1, age+.28) if r > .84 else age)*g.uniform(.62, .98)*(V(.90, .86, .82) if row == "reed" else V(.82, .60, .40))
        W = [[np.asarray(S(u, t), float)+np.asarray(out(us[i]*.5+us[i+1]*.5, t), float)*(k*d*(1-.16*(j % 2))) for u, d in zip(q, D)] for j, t in enumerate(ts)]
        c = [[tone*e*((wet(p[2]-foot, p[0], p[1]) if damp else 1.)*smoked(p[2]-foot, H, soot)) for p, e in zip(row, C)] for row in W]
        if flood:
            c = [[q if p[2] > flood+.03 else np.asarray(q)*V(.40, .27, .18) if p[2] > flood-.04 else (V(.58, .50, .40)*(.6+.5*g.random())+.25*np.asarray(q))*e*wet(p[2]-foot, p[0], p[1], .5, .5) for q, p, e in zip(r_, row, C)] for r_, row in zip(c, W)]
        v0 = g.uniform(0, 1-half) if half < 1 else 0.
        UV = [[(r+s/F.metres, va+(vb-va)*(v0+half*x)) for x in X] for s in up]
        W = np.array(W)
        o = np.asarray(out((us[i]+us[i+1])/2, ts[1]), float)
        m.grid(F.mat, W, np.array(UV), np.array(c), True, flip=bool(np.cross(W[1, 2]-W[1, 1], W[2, 1]-W[1, 1]) @ o < 0))
        for j in range(1, len(ts)-1):                        # where its straw was cut and tied in again the ends hang out over the tie
            if g.random() < ragged and not bare[0] < float(W[j, 1][2]) < bare[1]:
                e = W[j, 1]*.5+W[j, 2]*.5+o*.006
                x_, d = unit(W[j, 2]-W[j, 1]), unit(W[j-1, 1]-W[j, 1])
                for _ in range(5):                       # stem by stem: a card of straw on a wall shows its square
                    p_, e_ = e+x_*wide*g.uniform(-.42, .42), (d+x_*g.normal(0, .16)+o*g.uniform(.03, .16))*g.uniform(.08, .24)
                    for q_ in ([p_-x_*.005, p_+x_*.005, p_+e_], [p_+e_, p_+x_*.005, p_-x_*.005]):
                        m.tris(F.mat, q_, [(0, va), (.02, va), (.01, vb)], np.asarray(c[j][1])*g.uniform(.8, 1.35))
        if g.random() < .5:                                 # a stalk or two that has sprung from the wall, still held at one end
            for _ in range(int(g.integers(1, 3))):
                j = int(g.integers(1, len(ts)-1))
                p = W[j, 1]*g.uniform(.2, .8)+W[j, 2]*.4+o*.006
                p = W[j, 1]+(W[j, 2]-W[j, 1])*g.uniform(.1, .9)+o*.008
                d, x_ = unit(W[j-1, 1]-W[j, 1]), unit(W[j, 2]-W[j, 1])
                e = p+(d+x_*g.uniform(-.28, .28))*g.uniform(.18, .46)+o*g.uniform(.01, .05)
                s_ = x_*.006
                for q in ([p-s_, p+s_, e], [e, p+s_, p-s_]):
                    m.tris(F.mat, q, [(0, va), (.02, va), (.01, vb)], np.asarray(c[j][1])*g.uniform(.9, 1.5))
    return m


def wicker(m, S, out, P, age=.2, seed=0, patches=(), foot=0.):
    """patches: (u, t, how wide, how high) in metres, mended with this year's cane."""
    U, a, T, b = _measure(S, .35)
    return _withies(m, S, out, P, age, seed, U, a, T, b, patches, foot)


def _withies(m, S, out, P, age, seed, U, a, T, b, patches, foot, size=1.7):
    """The weave itself is on the sheet, each withy as thick as two thumbs; the mesh gives what a hand-made wall has besides: broad swellings between its stakes, courses that
    sag, a thick cord of three withies every metre, ends that have sprung, and patches of this year's cane."""
    g, F = np.random.default_rng(seed+9), P.fibre
    n, k = max(12, round(a[-1]/.42)), max(5, round(b[-1]/.34))
    us, ts = np.interp(np.linspace(0, a[-1], n+1), a, U), np.interp(np.linspace(0, b[-1], k+1), b, T)
    ph = g.uniform(0, 6, 4)
    lap = max(1, round(a[-1]/size))                             # a whole number of sheets, so that a round wall closes
    H = max(float(np.asarray(S(.5, t), float)[2]) for t in (.5, .95))
    def at(u, t, d=0.):
        q = u*TAU
        s = .035*math.sin(q*5+ph[0]+t*4)*math.sin(t*9+ph[1])+.020*math.sin(q*11+ph[2])*math.sin(t*17+ph[3])
        return np.asarray(S(u, t), float)+np.asarray(out(u, t), float)*(.03+s*math.sin(math.pi*min(1, 5*t, 5*(1-t))/2)+d)
    def tone(u, t):
        p = np.asarray(S(u, t), float)
        w = .84+.17*math.sin(u*TAU*3+ph[1]+t*5)+.10*math.sin(u*TAU*8+ph[0])*math.sin(t*11)
        return P.age(age)*V(1.42, 1.34, 1.22)*w*wet(p[2]-foot, u*40, t*9, .8, .45)*smoked(p[2]-foot, H, .40)
    X = np.array([[at(u, t) for u in us] for t in ts])
    f = bool(np.cross(X[1, 1]-X[1, 0], X[2, 0]-X[1, 0]) @ np.asarray(out(us[0], ts[1]), float) < 0)
    m.grid(P.wicker, X, np.array([[(i/n*lap, j/k*b[-1]/size) for i in range(n+1)] for j in range(k+1)]), np.clip([[tone(u, t) for u in us] for t in ts], 0, 1.2), True, flip=f)
    for j in range(1, int(b[-1]/1.15)+1):                       # the binding courses
        t = float(np.interp(j*1.15, b, T))
        for d in (-.030, .022):
            cover.bundle(m, [at(u, min(1, t+d/b[-1]), .012+.012*math.sin(i*math.pi/2+(d > 0)*2)) for i, u in enumerate(np.linspace(0, 1, 2*n//3+1))], .030, F, tie=9, sides=4, row="bark", col=P.age(age)*.80, rope=0, pinch=1., seed=seed+j)
    for i in range(60):                                         # ends that have sprung out of the weave
        u, t = g.random(), g.uniform(.05, .92)
        p, o = at(u, t), np.asarray(out(u, t), float)
        w = at(min(1, u+.004), t)-p
        w = unit(w)*g.choice((-1, 1))
        cover.bundle(m, [p-o*.01, p+w*.14+o*.05, p+w*g.uniform(.24, .42)+o*g.uniform(.08, .16)+Z*g.uniform(-.06, .08)], [.012, .010, .004], F, tie=9, sides=3, row="bark", col=P.age(age*.6)*g.uniform(.6, 1.1), rope=0, pinch=1.)
    for pu, pt, pw, ph_ in patches:                             # let in this year, wider apart and pale
        for i in range(int(pw/.055)):
            x = pu+(i*.055-pw/2+g.uniform(-.01, .01))/a[-1]
            h = ph_/2*(1-.5*abs(2*i*.055/pw-1)**3)*g.uniform(.85, 1.1)
            q = [at(x+.003*math.sin(z*9), float(np.clip(pt+z*h/b[-1], 0, 1)), .045+.012*(-1)**(i+s)) for s, z in enumerate(np.linspace(-1, 1, 8))]
            cover.bundle(m, q, .014, F, tie=9, sides=3, row="cane", col=P.age(0)*g.uniform(.85, 1.15), rope=0, pinch=1.)
        for i in range(int(ph_/.075)):
            y = float(np.clip(pt+(i*.075-ph_/2+g.uniform(-.01, .01))/b[-1], 0, 1))
            w = pw/2*(1-.4*abs(2*i*.075/ph_-1)**3)*g.uniform(.9, 1.12)
            q = [at(pu+z*w/a[-1], y, .058-.012*(-1)**(i+s)) for s, z in enumerate(np.linspace(-1, 1, 9))]
            cover.bundle(m, q, .015, F, tie=9, sides=3, row="cane", col=P.age(0)*g.uniform(.75, 1.10), rope=0, pinch=1.)
    return m


# ------------------------------------------------------------------------------------------------ hides
def _wander(q, s):
    """A cut edge wavers, and two hides that meet waver alike: by the place, never by the piece."""
    x, y = q
    return V(x+.050*math.sin(y*7.1+s)+.032*math.sin(y*17.3+2*s+x*3), y+.050*math.sin(x*6.3+s*1.7)+.032*math.sin(x*15.1+s+y*4))


def _hides(L, H, size, seed, shape=None):
    """A rectangle of L by H metres cut into hides."""
    from scipy.spatial import Voronoi
    from shapely import Polygon, box
    g = np.random.default_rng(seed)
    n, k = max(1, round(L/size[0])), max(1, round(H/size[1]))
    Q = np.array([((i+.5*(j % 2)+g.uniform(.12, .88))*L/n, (j+g.uniform(.15, .85))*H/k) for j in range(-1, k+1) for i in range(-1, n+1)])
    W = Voronoi(np.concatenate([Q, [(-9*L, -9*H), (10*L, -9*H), (-9*L, 10*H), (10*L, 10*H)]]))
    whole = shape if shape is not None else box(0, 0, L, H)
    out = []
    for i in range(len(Q)):
        r = W.regions[W.point_region[i]]
        if -1 in r or not r:
            continue
        p = W.vertices[r]
        e = [a+(b-a)*f for a, b in zip(p, np.roll(p, -1, 0)) for f in np.linspace(0, 1, max(2, round(np.linalg.norm(b-a)/.22)+1))[:-1] if np.linalg.norm(b-a) < 60]
        if len(e) < 3:
            continue
        q = Polygon([_wander(v, seed) for v in e]).buffer(0) & whole
        if q.geom_type == "Polygon" and q.area > .02:
            out.append(q)
    return out


def sewn(m, P, at, way, polys, tones, seed=0, cell=.34, stitch=.13, edge=.52, pucker=.016, mat=None, col=None, thread=.62, lap=.018, grow=1., creases=(), seams=None, proud=0.):
    """Pieces of hide, each a shapely polygon in metres, sewn along their edges. at(x, y): the point; way(x, y): the way it looks. col(x, y, p): a further shade. creases: heights where what lies under turns sharply, as at a lip: an edge runs along each and no stitch stands on it. seams: the pieces as they were cut, where `polys` lap one another."""
    from shapely import box, constrained_delaunay_triangles, get_parts, points as pts, distance, contains
    g = np.random.default_rng(seed+61)
    st = P.skin
    for i, (q, tone) in enumerate(zip(polys, tones)):
        rim, f0, f1, off = q.exterior, g.random(), g.uniform(0, 1), g.uniform(min(.004, lap), lap)
        ph = g.uniform(0, TAU)
        x0, y0, x1, y1 = q.bounds
        nx, ny = max(1, round((x1-x0)/cell)), max(1, round((y1-y0)/cell))
        Q = []
        fold = [(k_-f1)/1.45 for k_ in range(math.ceil(y0*1.45+f1), math.floor(y1*1.45+f1)+1)]          # where the sheet turns back: an edge there, or the grain smears over the turn
        fold += [k_+d_ for k_ in creases for d_ in (-.05, .05) if y0 < k_+d_ < y1]
        Y = np.array(sorted([*[y for y in np.linspace(y0, y1, ny+1) if all(abs(y-k_) > .55*cell for k_ in fold) or y in (y0, y1)], *fold]))
        for a, b in zip(np.linspace(x0, x1, nx+1), np.linspace(x0, x1, nx+1)[1:]):
            for c, d in zip(Y, Y[1:]):
                for r in get_parts(q & box(a, c, b, d)):
                    if r.geom_type == "Polygon" and r.area > 1e-4:
                        Q += [np.array(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(r).geoms]
        if not Q:
            continue
        Q = np.array(Q)
        flat = Q.reshape(-1, 2)
        d = distance(pts(flat), rim)
        A = np.arctan2(flat[:, 1]-q.centroid.y, flat[:, 0]-q.centroid.x)
        N = np.array([unit(np.asarray(way(x, y), float)) for x, y in flat])
        X = np.array([np.asarray(at(x, y), float) for x, y in flat])+N*(off+pucker*np.exp(-d/.10)*np.sin(A*13+ph)+.012*np.sin(flat[:, 0]*4+ph)*np.sin(flat[:, 1]*5))[:, None]
        k = edge+(1-edge)*(1-np.exp(-d/.075))
        k = k*(1+.13*np.sin(flat[:, 0]*3.1+ph)*np.sin(flat[:, 1]*2.7+2*ph)+.07*np.sin(flat[:, 0]*9+flat[:, 1]*7))
        C = np.asarray(tone, float)[None]*k[:, None]
        if col is not None:
            C = C*np.array([np.ones(3)*col(x, y, p) for (x, y), p in zip(flat, X)])
        UV = np.column_stack((f0+flat[:, 0]/st.metres*1.6, st.v("hide", .06+.88*np.abs(((flat[:, 1]*1.45+f1) % 2)-1))))          # small beasts: their grain is finer than the sheet's own scale
        for t in range(0, len(flat), 3):
            s = slice(t, t+3)
            if np.cross(X[t+1]-X[t], X[t+2]-X[t]) @ N[t] < 0:
                X[s], C[s], UV[s], N[s] = X[s][::-1].copy(), C[s][::-1].copy(), UV[s][::-1].copy(), N[s][::-1].copy()
        m.tris(mat or st.mat, X, UV, C, N)
    if not stitch:
        return m
    from shapely import STRtree, Point
    polys = seams if seams is not None else polys          # where each hide ended before it was lapped: one row of stitches to a seam
    done, pitch, near = set(), stitch*.62, STRtree(polys)
    lo_, hi_ = min(q.bounds[1] for q in polys), max(q.bounds[3] for q in polys)
    for i, q in enumerate(polys):
        L = q.exterior.length
        for s in np.arange(g.uniform(0, pitch), L, pitch):
            p, r = np.array(q.exterior.interpolate(s).coords[0]), np.array(q.exterior.interpolate(min(L, s+.02)).coords[0])
            key = (round(p[0]/pitch*1.1), round(p[1]/pitch*1.1))
            if key in done or np.linalg.norm(r-p) < 1e-4 or g.random() < .05:
                continue
            if grow > 2 and not lo_+.07 < p[1] < hi_-.07 or any(abs(p[1]-k_) < .14 for k_ in creases):          # nor along its foot and its rim
                continue
            if len(near.query(Point(p), 'dwithin', .02 if grow < 2 else .11)) < 2:          # an outer edge is sewn to nothing
                continue
            done.add(key)
            f = (r-p)/np.linalg.norm(r-p)
            c = V(-f[1], f[0])*g.uniform(.020, .031)*grow+f*g.uniform(.006, .016)*grow          # every stitch leans the same way, as a hand sews
            a, b, w = p-c, p+c, f*.0052*grow
            n = unit(np.asarray(way(*p), float))
            E = [np.asarray(at(*v), float)+n*(lap+proud+h) for v, h in ((a-w, .001), (a+w, .001), (b+w, .001), (b-w, .001))]
            M = [np.asarray(at(*(p+k*w*1.1)), float)+n*(lap+proud+.016) for k in (-1, 1)]
            fv = P.fibre.v("rope", .3), P.fibre.v("rope", .7)
            for quad in ((E[0], E[1], M[1], M[0]), (M[0], M[1], E[2], E[3])):
                ok = np.cross(quad[1]-quad[0], quad[2]-quad[0]) @ n > 0
                m.quad(P.fibre.mat, *(quad if ok else quad[::-1]), [(0, fv[0]), (0, fv[1]), (.03, fv[1]), (.03, fv[0])], P.age(.35)*thread*g.uniform(.8, 1.3))
    return m


HIDES = ((.46, .29, .17), (.30, .17, .09), (.17, .10, .06), (.60, .44, .30), (.27, .19, .13), (.40, .20, .09), (.13, .085, .06), (.66, .50, .36), (.52, .36, .22))


def pelts(m, S, out, P, seed=0, age=.4, size=(1.15, .95), tones=HIDES, shape=None, foot=0., bays=0, stitch=.20, damp=True, sag=.07, cell=.34):
    """bays: ribs behind it, between which it is drawn in. shape(L, H): the part of the rectangle that is covered, in metres."""
    U, a, T, b = _measure(S, .3)
    L, H = a[-1], b[-1]
    u_, t_ = lambda x: float(np.interp(x, a, U)), lambda y: float(np.interp(y, b, T))
    way = lambda x, y: np.asarray(out(u_(x), t_(y)), float)

    def at(x, y):
        u, t = u_(x), t_(y)
        p = np.asarray(S(u, t), float)
        return p-np.asarray(out(u, t), float)*sag*abs(math.sin(math.pi*u*bays))**.8*min(1, 4*t) if bays else p
    g = np.random.default_rng(seed+3)
    q = _hides(L, H, size, seed, shape(L, H) if shape else None)
    back = shape(L, H) if shape else __import__("shapely").box(0, 0, L, H)          # an old hide behind them all, so that no gap shows the day
    sewn(m, P, at, way, [back.buffer(-.004)], [np.array((.10, .065, .04))], seed, .55, 0, .9, 0, lap=-.012)
    c = [np.asarray(tones[int(g.integers(len(tones)))])*g.uniform(.66, 1.38)*(1-.22*age) for _ in q]
    bite = lambda p: p+V(.016*math.sin(p[1]*37+p[0]*11)+.010*math.sin(p[1]*83), .016*math.sin(p[0]*41+p[1]*13)+.010*math.sin(p[0]*79))          # each laps the next, and its edge was torn, not ruled
    from shapely import Polygon
    seams = q
    lapped = [Polygon([bite(np.array(p)) for p in e.buffer(.030, join_style="mitre").segmentize(.30).exterior.coords]).buffer(0) & back for e in q]
    q = [n if n.geom_type == "Polygon" else e for n, e in zip(lapped, q)]
    return sewn(m, P, at, way, q, c, seed, cell, stitch*1.1, lap=.030, grow=1.55, thread=.95, seams=seams, col=(lambda x, y, p: V(1., .95, .88)**(wet(p[2]-foot, p[0], p[1], .7, .6) < .8)*wet(p[2]-foot, p[0], p[1], .7, .6)) if damp else None)


def planks(m, S, out, P, seed=0, wide=.27, tone=.078, long=1.6, foot=0., slime=True, lift=.022):
    """Strakes along u, each lapping the one below it a finger's breadth, tar in the seams, green where the bilge has stood."""
    st, g = P.wood, np.random.default_rng(seed+21)
    U, a, T, b = _measure(S, .3)
    n, k = max(2, round(a[-1]/long)), max(3, round(b[-1]/wide))
    us = np.interp(np.linspace(0, a[-1], n+1), a, U)
    for j in range(k):
        t = np.interp(b[-1]*np.array([j, j+.10, j+.90, j+1])/k, b, T)
        row, f, c0 = f"board{int(g.integers(4))}", g.random(), tone*g.uniform(.58, 1.30)
        va, vb = st.v(row, .06), st.v(row, .94)
        d, hue, green = g.uniform(.0, lift), V(1, *g.uniform(.90, 1.06, 2)), g.uniform(0, 6)
        W = np.array([[np.asarray(S(u, q), float)+np.asarray(out(u, q), float)*(h+d) for u in us] for q, h in zip(t, (-.012, .012, .016, -.010))])
        C = np.array([[V(1.18, .84, .58)*hue*c0*e*(1-V(.52, .30, .62)*max(0, math.sin(p[0]*1.3+green)*math.sin(p[0]*3.7+j*2+green)-.15))*(.72+.40*math.sin(p[0]*1.9+j*2.3)**2)*(V(.66, .92, .58) if slime and p[2]-foot < .55+.2*math.sin(p[0]*3) else V(1, 1, 1))*wet(p[2]-foot, p[0], p[1], .7, .5) for p in r] for r, e in zip(W, (.18, 1., 1., .18))])
        UV = np.array([[(f+x/st.metres, v) for x in np.linspace(0, a[-1], n+1)] for v in (va, va+.1*(vb-va), va+.9*(vb-va), vb)])
        o = np.asarray(out(us[0], t[1]), float)
        m.grid(st.mat, W, UV, C, True, flip=bool(np.cross(W[1, 1]-W[1, 0], W[2, 0]-W[1, 0]) @ o < 0))
    return m


# ------------------------------------------------------------------------------------------------ a painted border
BEASTS = dict(fish=[[(-.42, 0), (-.15, .20), (.18, .17), (.36, 0), (.18, -.17), (-.15, -.20)], [(-.36, 0), (-.56, .20), (-.52, 0), (-.56, -.20)]],
              boat=[[(-.50, .12), (-.30, -.14), (.30, -.14), (.50, .12), (.24, -.02), (-.24, -.02)], [(-.03, 0), (.03, 0), (.03, .42), (-.03, .42)], [(.05, .06), (.30, .10), (.05, .40)]],
              heron=[[(-.26, -.02), (.04, .12), (.14, -.06), (-.10, -.16)], [(.02, .08), (.10, .10), (.20, .36), (.44, .32), (.18, .44), (.10, .38)], [(-.06, -.14), (-.02, -.14), (-.02, -.46), (-.06, -.46)], [(.04, -.12), (.08, -.12), (.10, -.46), (.06, -.46)]],
              reader=[[(-.12, -.45), (.12, -.45), (.10, .12), (-.10, .12)], [(-.08, .14), (.08, .14), (.12, .30), (0, .40), (-.12, .30)], [(.08, .04), (.36, -.08), (.38, .02), (.10, .12)], [(.28, -.02), (.54, .02), (.52, .18), (.26, .14)], [(-.10, -.40), (-.44, -.42), (-.14, -.24)]])


def band(m, S, out, P, t0, t1, seed=0, n=None, tones=None, off=.012, plain=False):
    """A border painted right round a clay wall between the heights t0 and t1: a broad line over it and under it, a field between with a hill to every second bay and
    small people, fish, birds and boats walking round it. The paint is thin, on the wall's own clay, and has flaked. plain: no beasts."""
    from dataclasses import replace

    from shapely import Polygon, union_all
    from paint import _face
    g = np.random.default_rng(seed+41)
    U, a, T, b = _measure(S, (t0+t1)/2)
    L, H = a[-1], (t1-t0)*b[-1]
    C = tones or (P.paints[:-1] if P.paints else ((.78, .40, .24), (.90, .80, .58), (.34, .24, .18)))
    C = [np.asarray(C[k % len(C)], float) for k in range(6)]
    red, teal, gold, plum, blue = C[0], C[1], C[2]*.5+V(.80, .66, .40)*.5, C[3], C[4]
    thin = craft.Stock(P.skin.mat, {**P.skin.rows, "hide": P.skin.rows["bone"]}, P.skin.metres)          # the smoothest pale row of the sheet, with fine cracks
    Q = replace(P, skin=thin)
    n = n or max(6, round(L/.62))
    X = lambda x, y: (x/L, t0+(t1-t0)*y)
    chips = union_all([Polygon([(x+r*k*1.5*math.cos(q), y+r*k*math.sin(q)/H) for q, k in zip(np.linspace(0, TAU, 9)[:-1], g.uniform(.4, 1.2, 8))]).buffer(0) for x, y, r in zip(g.uniform(0, L, 5*n), g.uniform(0, 1, 5*n), g.uniform(.008, .040, 5*n))])
    def put(q, c, d):
        for r in getattr(Polygon(q).buffer(0)-chips, "geoms", None) or [Polygon(q).buffer(0)-chips]:
            if r.geom_type == "Polygon" and r.area > 1e-5:
                _face(m, Q, S, out, [X(*p) for p in list(r.exterior.coords)[:-1]], np.asarray(c, float)*g.uniform(.86, 1.02), off+d, int(g.integers(9999)))
    e = lambda x, y, rx, ry, k=9, a0=0.: [(x+rx*math.cos(q+a0), y+ry*math.sin(q+a0)/H) for q in np.linspace(0, TAU, k+1)[:-1]]
    def person(x, y, s, c):
        put([(x-.055*s, y-.17*s/H), (x+.055*s, y-.17*s/H), (x+.028*s, y+.07*s/H), (x-.028*s, y+.07*s/H)], c, .007)          # a robe, two arms, a head
        put([(x-.026*s, y+.055*s/H), (x-.085*s, y+.005*s/H), (x-.075*s, y-.012*s/H), (x-.02*s, y+.03*s/H)], c, .007)
        put([(x+.026*s, y+.055*s/H), (x+.095*s, y+.075*s/H), (x+.092*s, y+.055*s/H), (x+.02*s, y+.03*s/H)], c, .007)
        put(e(x, y+.105*s/H, .026*s, .030*s, 7), c, .007)
    def fish(x, y, s, c, d):
        q = [(-.15, 0), (-.08, .036), (.0, .048), (.08, .036), (.13, .006), (.19, .046), (.175, 0), (.19, -.046), (.13, -.008), (.07, -.034), (-.01, -.042), (-.09, -.028)]
        put([(x+d*u*s, y+v*s/H) for u, v in q], c, .007)
        put([(x+d*(-.02)*s, y+.044*s/H), (x+d*.05*s, y+.078*s/H), (x+d*.055*s, y+.036*s/H)], c, .007)
    for i in range(n):
        x0, x1 = L*i/n, L*(i+1)/n
        w, c = x1-x0, (x0+x1)/2
        put([(x0, .16), (x1, .16), (x1, .80), (x0, .80)], gold, .0)
        put([(x0, .0), (x1, .0), (x1, .15), (x0, .15)], blue, .001)
        put([(x0, .86), (x1, .86), (x1, 1), (x0, 1)], red, .001)
        put([(x0, .81), (x1, .81), (x1, .85), (x0, .85)], teal, .001)
        if i % 2 == 0:                                      # a hill, and the sky let down on both sides of it
            put([(c-.15, .165), (c+.15, .165), (c, .66)], red, .003)
            for s_ in (-1, 1):
                put([(c+s_*.10, .795), (c+s_*.24, .795), (c+s_*.17, .55)], teal, .003)
        if plain:
            continue
        for j, u in enumerate((-.34, .34) if i % 2 == 0 else (-.30, .02, .33)):
            k, x, t = (i*3+j+seed) % 5, c+u*w, (red, blue*1.3, plum, red, teal*.8)[(i*2+j) % 5]
            if k in (0, 3): person(x, .44, H*1.35, t)
            elif k in (1, 4): fish(x, .48+.06*(j % 2), .62*H/.4, t, 1 if i % 4 < 2 else -1)
            else:
                for q in BEASTS["boat" if (i+j) % 2 else "heron"]:
                    put([(x+a_*H*.42, .46+b_*.42) for a_, b_ in q], t, .007)
    return m
