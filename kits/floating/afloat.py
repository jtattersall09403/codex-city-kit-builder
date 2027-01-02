"""What a village floats on: ground of cut reed, rafts, wells, bridges, moorings, beds, boats, and what hangs beneath. The water is z = 0.

    import afloat as A
    m = A.ground(P, outline, wells=[(x, y)], horns=[0, 3])     # an island of cut reed: any outline, counter-clockwise; its walking height is A.DECK
    m = A.raft(P, 5., 5., round=True)                           # poles bound in two courses, boarded or matted; walking height A.RAFT
    m = A.bridge(P, 5.)    A.bed(P, 5., 2.)    A.boat(P, 5.4)    A.moor(P, 3.)    A.under(P, outline)    A.well(P)

SNAP. Reed ground stands .62 over the water and is 1.7 m deep; a raft stands .46. A bridge meets either: its ends are cut to lie on both. A well is 1.24
across and takes the same collar, ladder and lid outdoors and in a room's floor. Everything lies still.
"""
import math

import numpy as np
import shapely
from shapely import Polygon
from shapely.geometry import Point

from lite import collide, cover, craft, works
from lite.mesh import Mesh
from things import WEED, lock  # noqa: E402

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])
DECK, RAFT, DEEP, WELL = .62, .46, 1.7, .62


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


def bound(m, path, r, stock, **k):
    """lite's bundle with its reed laid straight along it, stem by stem: what floats is bound tight, or it would take up water."""
    return cover.bundle(m, path, r, stock, **{"row": "reed", **k, "col": np.asarray(k.get("col", 1.))*np.array([1.20, 1.24, 1.26])})


def cut_end(m, P, at, way, r, seed=0, col=(1., .84, .58), dark=.16):
    """The cut end of a bound roll: the ends of its reeds packed side by side, each a paler ring with a dark pith, no two cut quite level. 420 triangles."""
    g, at, o = np.random.default_rng(seed+5), np.asarray(at, float), unit(way)
    x = unit(np.cross(Z, o)); y = np.cross(o, x)
    v = P.fibre.v("cane", .5)
    disc = lambda c, q, n, a=0.: [c+(x*math.cos(t)+y*math.sin(t))*q for t in np.linspace(0, TAU, n+1)[:-1]+a]
    m.poly(P.fibre.mat, disc(at+o*.035, r*.90, 12), [(.3, v)]*12, dark)
    d, vr = r*.36, P.fibre.v("reed", .5)
    for i in range(-3, 4):
        for j in range(-3, 4):
            c = V((i+.5*(j % 2))*d, j*d*.87)+g.normal(0, d*.07, 2)
            if np.hypot(*c) > r*.90: continue
            q, h = d*g.uniform(.42, .54), .045+g.uniform(.0, .035)+(g.random() < .25)*g.uniform(.02, .06)
            p, a, tone = at+x*c[0]+y*c[1]+o*h, g.uniform(0, 1), np.asarray(col)*g.uniform(.62, 1.1)
            ring, pith, foot = disc(p, q, 5, a), disc(p-o*.002, q*.45, 5, a), disc(p-o*(h-.005), q, 5, a)
            for k in range(5):
                l = (k+1) % 5
                n_ = unit(ring[k]+ring[l]-2*p)
                m.tris(P.fibre.mat, np.array([foot[k], foot[l], ring[l], foot[k], ring[l], ring[k]]), [(.3, vr), (.31, vr), (.31, vr), (.3, vr), (.31, vr), (.3, vr)], np.array([tone*.25, tone*.25, tone*.8, tone*.25, tone*.8, tone*.8]), np.tile(n_, (6, 1)))
                m.tris(P.fibre.mat, np.array([ring[k], ring[l], pith[l], ring[k], pith[l], pith[k]]), [(.3, v), (.31, v), (.31, v), (.3, v), (.31, v), (.3, v)], np.array([tone, tone, tone*.5, tone, tone*.5, tone*.5]), np.tile(o, (6, 1)))
            m.poly(P.fibre.mat, pith, [(.3, v)]*5, tone*.26)
    return m


def blob(rx, ry=None, n=18, seed=0, rough=.10, square=.0):
    """A cut island's outline round (0, 0): never a circle, never a square."""
    ry = ry or rx
    g = np.random.default_rng(seed)
    p = g.uniform(0, TAU, 3)
    out = []
    for a in np.arange(n)*TAU/n:
        c, s = math.cos(a), math.sin(a)
        k = 1+rough*(math.sin(2*a+p[0])+.7*math.sin(3*a+p[1])+.4*math.sin(5*a+p[2]))/1.6
        e = 1-.5*square
        out.append((rx*k*math.copysign(abs(c)**e, c), ry*k*math.copysign(abs(s)**e, s)))
    return np.array(out)


def _cells(shape, size, seed):
    from scipy.spatial import Voronoi
    g = np.random.default_rng(seed)
    x0, y0, x1, y1 = shape.bounds
    P = np.array([(x+g.uniform(-.35, .35)*size, y+g.uniform(-.35, .35)*size) for x in np.arange(x0-2*size, x1+2.1*size, size) for y in np.arange(y0-2*size, y1+2.1*size, size)])
    W = Voronoi(P)
    for r in W.point_region:
        q = W.regions[r]
        if q and -1 not in q:
            c = Polygon(W.vertices[q]) & shape
            for k in shapely.get_parts(c):
                if k.geom_type == "Polygon" and k.area > .02:
                    yield k


def laid(m, P, shape, z, age=.25, seed=0, size=1.9, loose=.5, walk=None, bound_edges=False):
    """Cut reed laid by the armful, each lay its own way and age, over any outline with holes: a floor to walk on. walk: a line people tread, paler and finer."""
    g = np.random.default_rng(seed+9)
    base = shape.buffer(-.02)
    for k in shapely.get_parts(base):
        for t in shapely.constrained_delaunay_triangles(k).geoms:
            q = np.array(t.exterior.coords)[:3]
            q = q if Polygon(q).exterior.is_ccw else q[::-1]
            m.tris(P.fibre.mat, [V(*p, z-.035) for p in q], [(p[0]/2, P.fibre.v("reed", .1+.8*abs((p[1]*.9) % 2-1))) for p in q], P.age(age)*.40)
    a0_ = g.uniform(0, math.pi)                              # most lays go one way, as the layer walked: a lay across another shows a hard seam
    for i, c in enumerate(_cells(shape, size, seed)):
        a = a0_+g.normal(0, .30)+(TAU/4 if g.random() < .10 else 0)
        u, v = V(math.cos(a), math.sin(a)), V(-math.sin(a), math.cos(a))
        c = c.buffer(.09, join_style="mitre") & shape
        old = float(np.clip(age+g.choice([-.22, -.08, .04, .14], p=[.22, .3, .3, .18]), 0, 1))
        tone, h = P.age(age+(old-age)*.5)*g.uniform(.82, .94), z+g.uniform(-.010, .006)
        va, vb = P.fibre.v("thatch", .04), P.fibre.v("thatch", .96)
        w = P.fibre.tall("thatch")
        for k in shapely.get_parts(c):
            if k.geom_type != "Polygon":
                continue
            if bound_edges:
                edge = np.asarray(k.exterior.coords)
                for a,b in zip(edge,edge[1:]):
                    if np.linalg.norm(b-a) > .24 and shape.contains(Point((a+b)/2)):
                        craft.rope(m,[V(*a,h+.016),V(*b,h+.016)],.018,P.fibre,
                                   sides=3,col=tone*.64,tail=False)
            lo = min(np.array(k.exterior.coords) @ v)
            hi = max(np.array(k.exterior.coords) @ v)
            n = max(1, math.ceil((hi-lo)/w))
            far = 50.
            for j in range(n):                              # one width of the sheet at a time, so that no straw is drawn out
                s0, s1 = lo+j*w, lo+(j+1)*w
                strip = Polygon([u*-far+v*s0, u*far+v*s0, u*far+v*s1, u*-far+v*s1])
                for r in shapely.get_parts(k & strip):
                    if r.geom_type != "Polygon" or r.area < .003:
                        continue
                    f = g.random()
                    for t in shapely.constrained_delaunay_triangles(r).geoms:
                        q = np.array(t.exterior.coords)[:3]
                        q = q if t.exterior.is_ccw else q[::-1]
                        m.tris(P.fibre.mat, [V(*p, h+.006*math.sin(p[0]*2+p[1])) for p in q], [(f+(p @ u)/2, va+(vb-va)*np.clip((p @ v-s0)/w, 0, 1)) for p in q], tone, [Z]*3)
            if g.random() < loose:                          # its loose ends over the next lay
                e = np.array(k.exterior.coords)
                b = e @ u
                i0 = int(np.argmax([(b[j]+b[j+1])/2 for j in range(len(e)-1)]))
                p, q = e[i0], e[i0+1]
                n = max(1, round(np.linalg.norm(q-p)/.45))
                for j in range(n):
                    s, t = p+(q-p)*j/n, p+(q-p)*(j+1)/n
                    if shape.buffer(-.3).contains(Point(*(s+t)/2)):
                        cover.fringe(m, V(*s, h+.012), V(*t, h+.012), V(*u, -.03), .40, Z, P.fibre, tone*1.04, g, lift=.006)


def round_floor(m, P, R, wells=(), age=.25, seed=0, mat=None):
    """A round room's floor of cut reed with wells through it, solid; mat: the radius of a round mat laid where there is no well."""
    s = Point(0, 0).buffer(R+.12, quad_segs=7)
    for q in wells:
        s = s-Point(*q).buffer(WELL+.02, quad_segs=4)
    laid(m, P, s, 0., age, seed, 1.7)
    for q in collide.convex_parts(s):
        r = np.array(q.exterior.coords)[:-1, :2]
        m.hull(np.array([[*p, z] for p in r for z in (0, -.4)]))
    for i, q in enumerate(wells):
        m.add(well(P, seed=seed+i, age=age), (*q, 0))
    if mat:
        from woven import round_mat
        n = Mesh()
        round_mat(n, P, mat[1], .022, .1, seed)
        m.add(n, (*mat[0], 0))


def _loop(ring, z, step=.9):
    q = np.array(ring, float)
    q = np.r_[q, q[:1]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    n = max(8, round(s[-1]/step))
    t = np.linspace(0, s[-1], n+1)
    # rounded: a mean over a metre, so that a bundle can lie round it
    X = np.stack([np.mean([np.interp((t+d) % s[-1], s, q[:, k]) for d in (-.5, -.2, .2, .5)], 0) for k in (0, 1)], 1)
    X[-1] = X[0]
    return np.column_stack((X, np.full(len(X), z)))


def ground(P, outline, wells=(), horns=(), age=.25, seed=0, deep=DEEP, slips=(), roots=True, size=1.9, solid=True, below=True, near=True, bound_edges=False):
    """An island of cut reed. wells: (x, y) of each hole. horns: numbers of the outline's points where its edge is swept up. slips: outlines cut out of the edge for a
    boat. Its top is DECK over the water; the sides go down `deep` and rot black."""
    m, g = Mesh(), np.random.default_rng(seed+1)
    shape = Polygon(_loop(outline, 0)[:-1, :2]).buffer(0)
    for q in slips:
        shape = shapely.get_parts(shape-Polygon(q))[0]
    ring = np.array(shapely.orient_polygons(shape).exterior.coords)[:-1]
    top = shape.buffer(-.10)
    for x, y in wells:
        top = top-Point(x, y).buffer(WELL+.02, quad_segs=4)
    laid(m, P, top, DECK, age, seed, size, bound_edges=bound_edges)
    e = _loop(ring, 0, .8)
    c = np.array([*shape.centroid.coords[0], 0])
    n_ = np.array([unit(np.cross(e[(i+1) % (len(e)-1)]-e[i-1 if i else -2], Z)) for i in range(len(e)-1)])
    n_ = np.r_[n_, n_[:1]]
    wave = lambda i, k: .05*math.sin(i*1.3+k)+.03*math.sin(i*2.9+2*k)
    lift = np.zeros(len(e))                                 # the edge itself rises towards each horn
    for h in horns:
        p = np.asarray(outline[h % len(outline)], float)
        d = np.linalg.norm(e[:, :2]-p, axis=1)
        lift = np.maximum(lift, .85*np.exp(-(d/2.1)**2))
    bound(m, [p+n*(.0+.35*q)+Z*(DECK-.10+wave(i, 1)*.4+q*1.) for i, (p, n, q) in enumerate(zip(e, n_, lift))], .27, P.fibre, tie=1.0 if near else 1.35, sides=9 if near else 7, seed=seed, col=P.age(max(0, age-.2))*1.06, rope=.022)
    bound(m, [p+n*(.16+.2*q)+Z*(.13+wave(i, 2)*.4+.55*q) for i, (p, n, q) in enumerate(zip(e, n_, lift))], .31, P.fibre, tie=1.1 if near else 1.5, sides=8 if near else 6, seed=seed+1, col=P.age(age+.15)*.86, rope=.022)
    for h in horns:
        p = np.asarray(outline[h % len(outline)], float)
        i = int(np.argmin(np.linalg.norm(e[:, :2]-p, axis=1)))
        o, s = n_[i], np.cross(Z, n_[i])
        for k, (d, r, t) in enumerate(((-.42, .20, .86), (.42, .20, .90), (0, .27, 1.))):
            q = [e[i]-o*1.6+s*d*1.4+Z*(DECK-.18), e[i]-o*.5+s*d*1.1+Z*(DECK+.10), e[i]+o*.55*t+s*d*.8+Z*(DECK+.75*t), e[i]+o*1.05*t+s*d*.45+Z*(DECK+1.65*t), e[i]+o*1.05*t+s*d*.2+Z*(DECK+2.45*t), e[i]+o*.72*t+s*d*.1+Z*(DECK+2.95*t)]
            bound(m, _smooth(q, 3), [r, r, r, r*.8, r*.55, r*.3][0]*np.interp(np.linspace(0, 1, 16), [0, .5, 1], [1., .92, .28]), P.fibre, tie=.55, sides=7, seed=seed+h+k, col=P.age(max(0, age-.15)), rope=.018, brush=(True, True))
    fray(m, P, e*[1, 1, 0]+n_*.10, n_, .20, seed, .80 if near else 1.4, .55)
    tufts(m, P, e*[1, 1, 0]+n_*.26+Z*(DECK+.02), n_, 1.8 if near else 3.2, (.14, .34), seed+3, 8)          # the deck's own straw, hanging over its edge in bunches
    if below:
        A = [e-Z*.0+n_*.30, e*[1, 1, 0]+n_*.05-Z*deep*.55, e+(c-e)*[.05, .05, 0]-Z*deep]
        N_ = len(e)-1
        for a, b, ca, cb in ((A[0], A[1], .55, .34), (A[1], A[2], .34, .16)):
            I = lambda q, u: q[min(int(u*N_), N_-1)]*(1-(u*N_-min(int(u*N_), N_-1)))+q[min(int(u*N_), N_-1)+1]*(u*N_-min(int(u*N_), N_-1))
            cover.skin(m, lambda u, t: I(a, u)*(1-t)+I(b, u)*t, P.fibre, "thatch", lambda u, t: I(n_, u), wide=.4, high=2., along="t", col=lambda u, t: ca+(cb-ca)*t, seed=seed)
        low = Polygon(A[2][:-1, :2]).buffer(0)
        for x, y in wells:
            low = low-Point(x, y).buffer(WELL+.02, quad_segs=4)
        for t in shapely.constrained_delaunay_triangles(low).geoms:
            q = np.array(t.exterior.coords)[:3]
            q = q[::-1] if t.exterior.is_ccw else q
            m.tris(P.fibre.mat, [V(*p, -deep) for p in q], [(p[0]/2, P.fibre.v("reed", .05+.9*abs((p[1]*.8) % 2-1))) for p in q], .17)
        for i in range(0, len(e)-1):
            for k in range(2):
                t = g.random()
                p = e[i]*(1-t)+e[i+1]*t
                a = p+n_[i]*g.uniform(.0, .2)-Z*g.uniform(.4, deep)
                s = np.cross(n_[i], Z)*.25
                cover.fringe(m, a-s, a+s, unit(-Z+n_[i]*.12), g.uniform(.5, .9), n_[i], P.fibre, .30, g)
        if roots:
            pts = [V(x, y, -deep+.05) for x, y in g.uniform(low.bounds[:2], low.bounds[2:], (int(low.area*.5)+2, 2)) if low.contains(Point(x, y))]
            cover.moss(m, pts, P.roots, seed=seed, long=(.6, 1.9), wide=(.4, .8), col=.5)
    for x, y in wells:
        m.add(well(P, deep=deep, seed=seed, age=age), (x, y, DECK))
    if solid:
        for q in collide.convex_parts(top, slack=.99999):
            r = np.array(q.exterior.coords)[:-1] if hasattr(q, "exterior") else np.asarray(q)
            m.hull(np.array([*[V(*p[:2], DECK) for p in r], *[V(*p[:2], -.6) for p in r]]))
        for i in range(len(e)-1):                           # the rolls of its edge bear a foot too, in two steps
            for d0, d1, z in ((-.05, .24, DECK+.12), (.20, .44, .36)):
                m.hull(np.array([V(*(e[j]+n_[j]*(d+(.35*lift[j] if d > 0 else 0)))[:2], h) for j in (i, i+1) for d in (d0, d1) for h in (z+(.9*min(lift[j], .5)), -.3)]))
    return tide(m, P)


def _smooth(P, n=4):
    P = np.asarray(P, float)
    Q = np.r_[2*P[:1]-P[1:2], P, 2*P[-1:]-P[-2:-1]]
    out = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        out += [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in np.linspace(0, 1, n, endpoint=False)]
    return np.array([*out, P[-1]])


def well(P, r=WELL, deep=DEEP, seed=0, age=.25, ladder=True, lid=False, collar=.16):
    """A round hole through the floor, its floor on z = 0: a bound collar, reed sides that go dark, two poles with rungs to climb by, a lid beside it."""
    m = Mesh()
    A = np.linspace(0, TAU, 17)
    bound(m, [spin(a)*(r+.10)+Z*.07 for a in A], collar, P.fibre, tie=.62, sides=8, seed=seed, col=P.age(max(0, age-.15)), rope=0)
    from fittings import ring_ties
    ring_ties(m, P, r+.10, .07, collar*1.02, 7, seed, turns=5)
    T = [0., .35, .8, 1.]
    G = np.array([[spin(a)*r*(1+.04*math.sin(3*a+4*t))-Z*(DECK+deep)*t for a in A] for t in T])
    UV = np.array([[((DECK+deep)*t/2, P.fibre.v("reed", .05+.9*abs((i*.5) % 2-1))) for i in range(17)] for t in T])
    m.grid(P.fibre.mat, G, UV, np.array([[k]*17 for k in (.62, .40, .22, .14)]), True, flip=False)
    if ladder:
        for s in (-1, 1):
            works.pole(m, V(s*.21, r-.06, -2.6), V(s*.21, r-.02, .95), .034, P.wood, seed=seed+s, tide=-DECK)
        for i in range(9):
            z = .62-.34*i
            works.pole(m, V(-.29, r-.09, z), V(.29, r-.09, z), .024, P.wood, sides=5, seed=i)
            if i < 4:
                for s in (-1, 1):
                    craft.wrap(m, V(s*.21, r-.06, z), Z, .09, .13, 2, P.fibre, .010)
    if lid:
        m.add(cap(P, r, seed), (2*r+.42, .15, .03), .3)
    for a in np.arange(8)*TAU/8:
        m.solid(spin(a)*(r+.12)+Z*.09, (.30, .58, .20), a)
    return m


def cap(P, r=WELL, seed=0):
    """A well's lid: a woven disc on a bound rim."""
    m = Mesh()
    A = np.linspace(0, TAU, 15)
    bound(m, [spin(a)*(r+.02)+Z*.05 for a in A], .055, P.fibre, tie=.5, sides=6, seed=seed, col=P.age(.2), rope=.010)
    for z, s in ((.075, 1), (.03, -1)):
        q = [spin(a)*r+Z*z for a in A[:-1]]
        m.poly(P.fibre.mat, q if s > 0 else q[::-1], [(.4+p[0]/2, P.fibre.v("cane", .5+p[1]/r*.45)) for p in (q if s > 0 else q[::-1])], P.age(.2)*(.9 if s > 0 else .5))
    works.pole(m, V(-r+.02, 0, .10), V(r-.02, 0, .10), .030, P.wood, sides=6)
    return m


def raft(P, l=4.8, w=3.6, round=False, seed=0, age=.3, floor="boards", logs=.17, hole=None, depth=2):
    """A raft that lies still: trunks bound side by side, cross poles, and a floor of boards, mat or reed; or a round one of bundled reed. l along x. Its floor is RAFT."""
    m, g = Mesh(), np.random.default_rng(seed)
    shape = Point(0, 0).buffer(l/2, quad_segs=5) if round else shapely.box(-l/2, -w/2, l/2, w/2)
    if hole:
        shape = shape-Point(*hole).buffer(WELL+.02, quad_segs=4)
    if round:
        A = np.linspace(0, TAU, 25)
        for k in range(depth+1):
            bound(m, [spin(a)*(l/2+.12-.10*k)+Z*(RAFT-.14-.30*k) for a in A], .21, P.fibre, tie=.8, sides=7, seed=seed+k, col=P.age(age+.16*k)*(1-.22*k), rope=.018)
        fray(m, P, [spin(a)*(l/2+.02) for a in A], [spin(a) for a in A], .14, seed, .48)
        fray(m, P, [spin(a)*(l/2+.10) for a in A], [spin(a) for a in A], .16, seed+5, .85, .78, weed=False)          # and this year's ends, still gold
        tufts(m, P, [spin(a)*(l/2+.33)+Z*(RAFT-.16) for a in A], [spin(a) for a in A], .46, seed=seed)
        low = [spin(a)*(l/2-.05)-Z*.42 for a in A[:-1]]
        # Below the floor the raft is a full bed of reed, not an open tube.
        if not hole:
            m.hull(np.array([p+Z*dz for p in low for dz in (0,.33)]))
        m.poly(P.fibre.mat, low[::-1], [(p[0]/2, P.fibre.v("reed", .5+.4*math.sin(p[1]))) for p in low[::-1]], .2)
        if P.tide:                                          # the wet dark of its waterline, a few shells in it
            from lite import tideline
            tideline.pile(m, (0, 0, 0), l/2+.335, .17, crust=P.tide, leaf=P.fibre, seed=seed, shells=(.16 if l < 10 else .05), moss=(.10 if l < 10 else .02), weed=(.16 if l < 10 else .05), drift=.05 if l < 10 else 0.)
        for b0, b1 in zip(A, A[1:]):                        # the roll round its edge bears a foot
            m.hull(np.array([spin(b)*(l/2+d)+Z*h for b in (b0, b1) for d in (-.10, .28) for h in (RAFT+.05, -.15)]))
        for i in range(6):
            a = i*TAU/6+.2
            works.pole(m, spin(a)*(l/2+.30)+Z*(RAFT-.30), -spin(a)*(l/2+.30)+Z*(RAFT-.30), .06, P.wood, seed=seed+i, sides=6) if i < 3 else None
    else:
        n = max(3, int(w/(2*logs*1.04)))
        for i in range(n):
            y = -w/2+w*(i+.5)/n
            e = g.uniform(.10, .45)
            works.pole(m, (-l/2-e, y, .06+g.uniform(-.02, .02)), (l/2+g.uniform(.10, .45), y, .06), logs*g.uniform(.88, 1.06), P.wood, seed=seed+i, sides=8, taper=.9, tide=.12, col=.80)
        for x in np.linspace(-l/2+.4, l/2-.4, max(2, int(l/1.5)+1)):
            works.pole(m, (x, -w/2-.18, RAFT-.17), (x, w/2+.18, RAFT-.17), .085, P.wood, seed=seed+int(x*7), sides=7, col=.82)
            for y in np.linspace(-w/2+w/n*.5, w/2-w/n*.5, n)[::2]:
                craft.wrap(m, V(x, y, RAFT-.18), (1, 0, 0), .26, .24, 3, P.fibre, .014, up=(0, 0, 1))
    if floor == "boards":
        cover.boards_over(m, shape.buffer(.02), (0, 1), RAFT, P.wood, w=.25, thick=.05, seed=seed, over=(0, .05))
    elif floor == "reed":
        laid(m, P, shape, RAFT, age, seed, 1.5)
    else:
        S = np.array(shape.bounds)
        cover.skin(m, lambda u, t: V((S[0]+(S[2]-S[0])*u), (S[1]+(S[3]-S[1])*t), RAFT), P.fibre, "mat", (0, 0, 1), wide=1.2, col=P.age(age))
    for q in collide.convex_parts(shape):
        r = np.array(q.exterior.coords)[:-1]
        m.hull(np.array([*[V(*p[:2], RAFT) for p in r], *[V(*p[:2], -.15) for p in r]]))
    return tide(m, P) if P.fibre.mat in m.parts else m


def bridge(P, l=5., w=1.35, rise=.75, seed=0, age=.2, z0=DECK, z1=DECK, rail=True):
    """An arched bridge of bound reed from (0, 0) along +x, standing on whatever is z0 and z1 high at its ends; it laps .5 m over both. Steps of matting; rope rails."""
    m = Mesh()
    X = np.linspace(-.5, l+.5, 15)
    arc = lambda x: z0+(z1-z0)*np.clip(x/l, 0, 1)+rise*max(0, 1-(2*x/l-1)**2) if 0 <= x <= l else (z0 if x < 0 else z1)
    for s in (-1, 1):
        for d, r, c in ((0, .17, 1.), (-.24, .15, .8)):
            bound(m, [V(x, s*(w/2+.03), arc(x)+.02+d*min(1, max(.0, min(x, l-x)+.4))) for x in X], r, P.fibre, tie=.72, sides=6, seed=seed+s, col=P.age(age)*c, rope=.016 if d == 0 else 0, brush=(d == 0, d == 0))
    n = round(l/.46)
    for i in range(n+1):
        x = l*i/n
        works.pole(m, V(x, -w/2-.12, arc(x)-.02), V(x, w/2+.12, arc(x)-.02), .042, P.wood, sides=6, seed=seed+i, col=.85)
    for i in range(0, 14):
        a, b = X[i], X[i+1]
        for h, k in ((.055, .95), (-.03, .4)):
            q = [V(a, -w/2, arc(a)+h), V(b, -w/2, arc(b)+h), V(b, w/2, arc(b)+h), V(a, w/2, arc(a)+h)]
            va, vb = P.fibre.v("mat", .05), P.fibre.v("mat", .95)
            n_ = Z if h > 0 else -Z
            for j in range(3):
                e = [q[0]+(q[3]-q[0])*j/3, q[1]+(q[2]-q[1])*j/3, q[1]+(q[2]-q[1])*(j+1)/3, q[0]+(q[3]-q[0])*(j+1)/3]
                craft._quad(m, P.fibre.mat, e, [(a/2, va), (b/2, va), (b/2, vb), (a/2, vb)], P.age(age)*k*(.92 if (i+j) % 2 else .8), [n_]*4)
        lo = min(arc(a), arc(b))
        m.hull(np.array([V(x, y, arc(x)+d) for x in (a, b) for y in (-w/2, w/2) for d in (.05, -.12)]))
        del lo
    if rail:
        for s in (-1, 1):
            top = []
            for x in (-.15, l*.25, l*.5, l*.75, l+.15):
                b = V(x, s*(w/2+.12), arc(x)-.15)
                works.pole(m, b, b+Z*1.05+V(0, s*.10, 0), .034, P.wood, sides=6, seed=seed+int(x*3))
                top.append(b+Z*.98+V(0, s*.10, 0))
            for a, b in zip(top, top[1:]):
                craft.rope(m, craft.sag(a, b, .07, 5), .018, P.fibre, sides=4, tail=False)
            for a in top:
                craft.bind(m, a, Z, .036, 2, P.fibre, .012)
            for a, b in zip(top, top[1:]):
                craft.rope(m, craft.sag(a-Z*.42, b-Z*.42, .05, 4), .014, P.fibre, sides=4, tail=False)
    return m


def plank(P, l=3.4, w=.62, z0=RAFT, z1=RAFT, seed=0):
    """Two planks from raft to raft, on battens, along +x."""
    m, d = Mesh(), V(l, 0, z1-z0)
    for i in (-1, 1):
        a = V(-.35, i*w/4, z0+.05)
        craft.member(m, a, a+d+V(.7, 0, 0), w/2-.02, .055, P.wood, f"board{(seed+i) % 4}", col=.86, seed=seed+i)
    for i in range(int(l/.55)+1):
        x = i*.55
        craft.member(m, V(x, -w/2, z0+(z1-z0)*x/l+.09), V(x, w/2, z0+(z1-z0)*x/l+.09), .05, .035, P.wood, "beam1", col=.8, seed=i)
    m.hull(np.array([V(x, y, z0+(z1-z0)*np.clip(x/l, 0, 1)+h) for x in (-.35, l+.35) for y in (-w/2, w/2) for h in (.08, 0)]))
    return m


def bed(P, l=4.8, w=2.0, seed=0, age=.3, greens=False):
    """A floating garden: a frame of bound reed full of lake mud, in ridges. The plants are rows (rows()); greens: broad-leaved ones of its own, in three rows."""
    m, r = Mesh(), .22
    c = [V(-l/2, -w/2, .08), V(l/2, -w/2, .08), V(l/2, w/2, .08), V(-l/2, w/2, .08)]
    for i in range(4):
        a, b = c[i], c[(i+1) % 4]
        d = unit(b-a)*(.34 if i % 2 == 0 else -.16)          # the long rolls run past, the short ones butt between them
        bound(m, [a-d+Z*(.0 if i % 2 else .10), (a+b)/2+Z*(.0 if i % 2 else .10), b+d+Z*(.0 if i % 2 else .10)], r, P.fibre, tie=.77, sides=9, seed=seed+i, col=P.age(max(0, age-.2))*1.08, rope=.018, pinch=.95)
        for e, s_ in ((a-d, -1), (b+d, 1)) if i % 2 == 0 else ():
            cut_end(m, P, e+Z*(.0 if i % 2 else .10)+unit(b-a)*s_*.012, unit(b-a)*s_, r, seed+i*3+s_)
    n, k = max(6, round(l/.40)), max(10, round(w/.14))
    g = np.random.default_rng(seed)
    G = np.array([[V(-l/2+.05+(l-.1)*i/n, -w/2+.05+(w-.1)*j/k, .17+.05*math.cos(j/k*TAU*2.5)+g.uniform(-.015, .015)) for i in range(n+1)] for j in range(k+1)])
    m.grid(P.mud or P.earth, G, G[..., :2]/1.6, np.broadcast_to(np.array((.46, .42, .38) if P.mud else (.30, .27, .24))[None, None]*np.array([.75+.35*math.cos(j/k*TAU*2.5) for j in range(k+1)])[:, None, None], (k+1, n+1, 3)), True)
    if P.straw:                                             # cut reed let rot between the ridges
        from sheets import strewn
        strewn.lay(m, P.straw, [(g.uniform(-l*.42, l*.42), g.uniform(-w*.36, w*.36), .19) for _ in range(round(l*3))], .55, .022, seed, kinds=("wisp", "scatter"), col=(.50, .46, .38))
    if greens:                                              # young rice set out in rows, a hand of blades to a plant, the black mud seen between them
        vr = P.fibre.v("reed", .0565)
        for y_ in (-.36, -.12, .12, .36):
            for x_ in np.arange(-l/2+.42, l/2-.32, .42):
                if g.random() < .07: continue
                q, h = V(x_+g.uniform(-.05, .05), y_*w*.86+g.uniform(-.04, .04), .17), g.uniform(.30, .58)
                for _ in range(int(g.integers(5, 9))):
                    a = g.uniform(0, TAU)
                    o, t, k_ = spin(a), spin(a+TAU/4)*g.uniform(.006, .011), h*g.uniform(.6, 1.1)
                    b, e = q+o*(.03+.10*k_)+Z*k_*.62, q+o*(.05+g.uniform(.18, .55)*k_)+Z*k_*g.uniform(.78, 1.)
                    C = V(.26, .56, .12)*g.uniform(.55, 1.35)
                    for s_ in (1, -1): m.tris(P.fibre.mat, np.array([q-t*.6, q+t*.6, b+t, q-t*.6, b+t, b-t, b-t, b+t, e])[::s_], [(0, vr)]*9, np.array([C*.5, C*.5, C, C*.5, C, C, C, C, C*1.15])[::s_], np.tile(unit(Z+o*.3), (9, 1)))
    low = [p-Z*.22 for p in c]
    m.poly(P.fibre.mat, low[::-1], [(p[0]/2, P.fibre.v("reed", .5+.4*math.sin(p[1]*2))) for p in low[::-1]], .2)
    m.solid((0, 0, .05), (l+.4, w+.4, .40))
    return m


def tide(m, P, z=.24, k=(.40, .46, .30)):
    """Reed that sits in water is dark and green to a hand over it: every part of the fibre sheet below z, eased."""
    m.parts[P.fibre.mat] = [(p, uv, np.asarray(c, float)*(1-(1-np.array(k))*np.clip((z+.05*np.sin(p[..., :1]*3+p[..., 1:2]*2)-p[..., 2:3])/.16, 0, 1)), n) for p, uv, c, n in m.parts[P.fibre.mat]]
    return m


def fray(m, P, ring, out, z=.18, seed=0, each=.34, col=.62, weed=True, age=(.2, .8)):
    """Loose ends of old reed that trail from an edge into the water, and weed in them. ring: points along the edge; out: the way it looks at each."""
    g = np.random.default_rng(seed+71)
    R, O = np.asarray(ring, float), np.asarray(out, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]
    pts = []
    for k in np.arange(0, s[-1], each):
        k = k+g.uniform(0, each)
        p, o = V(*[np.interp(k, s, R[:, i]) for i in range(3)]), unit(V(*[np.interp(k, s, O[:, i]) for i in range(3)]))
        t = np.cross(o, Z)*g.uniform(.12, .24)
        d = unit(-Z*g.uniform(.5, 1.)+o*g.uniform(.25, .9)+t*g.uniform(-1.4, 1.4))
        a = p+Z*(z+g.uniform(-.10, .10))+o*g.uniform(.10, .20)
        k_ = max(.16, min(g.uniform(.26, .52), a[2]+.07))          # down to the water and no farther: what is under it nobody sees
        for _ in range(2): lock(m, P, a+t*g.uniform(-1.6, 1.6), t, o, g.uniform(.035, .085), min(k_*g.uniform(.45, 1.1), a[2]-.01 if a[2] > .12 else .11), V(.84, .88, .74)*(.50+.55*col*g.uniform(.3, 1.)), g)
        if weed and g.random() < .42:                        # sedge that has rooted in the rot
            for _ in range(2):
                b = p+Z*(z+.02)-o*g.uniform(-.06, .16)+t*g.uniform(-1, 1)
                for _ in range(4):                          # blade by blade
                    w_, e_ = unit(t)*g.uniform(.006, .011), b+t*g.uniform(-.5, .5)
                    f_, v_ = e_+(Z+o*g.uniform(-.2, .5)+unit(t)*g.uniform(-.4, .4))*g.uniform(.20, .46), P.fibre.v("reed", .5)
                    for q_ in ([e_-w_, e_+w_, f_], [f_, e_+w_, e_-w_]):
                        m.tris(P.fibre.mat, q_, [(0, v_), (.01, v_), (.005, v_)], V(.24, .36, .11)*g.uniform(.6, 1.3))
        if weed and g.random() < .60:
            pts.append(p+o*.24+Z*g.uniform(.0, .16))
    if pts:
        for p in pts:                                        # weed in narrow locks, down to the water: a wide card fills into a block when it is small in the picture
            o = unit(p*[1, 1, 0]+1e-9)
            for _ in range(1): lock(m, P, p+np.cross(o, Z)*g.normal(0, .09), np.cross(o, Z), o, g.uniform(.03, .07), max(.08, min(g.uniform(.12, .34), p[2]+.06)), WEED*g.uniform(.5, 1.1), g)
    return m


def tufts(m, P, ring, out, each=.55, long=(.20, .42), seed=0, n=13, col=(1.02, .84, .50), gaps=.25):
    """Bunches of this year's straw that hang from under an edge where its bundles are tied: stem by stem, spread at the foot, dark where the water has them. ring: points along
    the edge; out: the way it looks at each. Each stem is a narrow blade bent once, 3 triangles."""
    g = np.random.default_rng(seed+83)
    R, O = np.asarray(ring, float), np.asarray(out, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]
    from things import CANE
    at = lambda f: P.fibre.v("reed", f)
    for k in np.arange(each*.5, s[-1], each):
        if g.random() < gaps:
            continue
        k = k+g.uniform(-.3, .3)*each
        p, o = V(*[np.interp(k, s, R[:, i]) for i in range(3)]), unit(V(*[np.interp(k, s, O[:, i]) for i in range(3)]))
        t, h, w_ = unit(np.cross(o, Z)), g.uniform(*long), g.uniform(.05, .13)
        for i in range(int(n*g.uniform(.6, 1.3))):
            x = g.normal(0, 1)
            k_ = h*g.uniform(.45, 1.05)*(1-.16*abs(x))
            a = p+t*w_*.55*x+o*g.uniform(-.01, .03)
            b = a-Z*k_*.45+t*.05*x+o*g.uniform(.03, .08)
            c = a-Z*k_+t*(.11*x+g.normal(0, .02))+o*g.uniform(.0, .09)
            r = t*g.uniform(.004, .0085)
            C = np.asarray(col)*g.uniform(.62, 1.12)
            dark = 1. if c[2] > .06 else .45
            q = int(g.integers(3))*2+1
            UV = [(0, at(CANE*q-.012)), (0, at(CANE*q+.012)), (.3, at(CANE*q+.012)), (.3, at(CANE*q-.012))]
            n_ = unit(o+Z*.5+t*.4*x)
            for f in ((a-r, a+r, b+r, b-r), ):
                m.tris(P.fibre.mat, np.array([f[0], f[1], f[2], f[0], f[2], f[3], b-r, b+r, c]), [UV[0], UV[1], UV[2], UV[0], UV[2], UV[3], UV[3], UV[2], UV[2]],
                       np.array([C*.7, C*.7, C, C*.7, C, C, C, C, C*dark]), np.tile(n_, (9, 1)))
    return m


def pads(P, spread=2.4, n=26, seed=0, where=None, duckweed=True):
    """Lily leaves on still water in a loose drift about (0, 0), a few on edge, a few in flower, and duckweed between them. Low as paper: 14 triangles a leaf. A place in
    the game puts its held lilies here if it has them. where(x, y): False where none may lie."""
    m, g = Mesh(), np.random.default_rng(seed+13)
    st, done = P.skin, []
    k, n = 0, round(n*1.5)
    nests = g.normal(0, .44, (max(3, n//9), 2))*spread*(1.35, .85)          # they grow in clumps, each from one root, small young leaves among the great ones
    while len(done) < n and k < 60*n:
        k += 1
        q = nests[int(g.integers(len(nests)))]+g.normal(0, .19, 2)*spread*(1., .8)
        r = g.uniform(.055, .17) if g.random() < .8 else g.uniform(.16, .21)
        if where and not where(*q) or any(math.hypot(q[0]-x, q[1]-y) < .74*(r+s) for x, y, s in done):
            continue
        done.append((*q, r))
        a0, tip = g.uniform(0, TAU), g.random() < .14
        tone = V(.12, .24, .06)*g.uniform(.6, 1.3) if g.random() < .965 else V(.28, .25, .08)
        A = a0+np.linspace(.12, TAU-.12, 11 if r < .12 else 15)
        vein = lambda a: .88+.22*math.cos((a-a0)*8)**2          # its ribs run from the stalk, and its rim is turned up
        c, ph_ = V(*q, .018), g.uniform(0, TAU)
        rag_ = lambda a, e, ph_=ph_: 1+.018*math.sin(5*a+ph_) if e > .5 else 1.
        lift = lambda a, e: .006+(.05*max(0, math.cos(a-a0-2))**3 if tip else .010*math.sin(3*a))*e
        for a, b in zip(A, A[1:]):
            for r0, r1, k0, k1 in ((0, .62, 1.25, .98), (.62, 1., .98, .66)) if r < .15 else ((0, .55, 1.25, 1.02), (.55, .93, 1.02, .84), (.93, 1., .84, .55)):
                e = [c+spin(a)*r*r0+Z*lift(a, r0), c+spin(a)*r*r1*rag_(a, r1)+Z*(lift(a, r1)+.012*(r1 == 1)), c+spin(b)*r*r1*rag_(b, r1)+Z*(lift(b, r1)+.012*(r1 == 1)), c+spin(b)*r*r0*rag_(b, r0)+Z*lift(b, r0)]
                uv = [(e_[0]*.5, st.v("hide", .3+.2*math.sin(e_[1]*3))) for e_ in e]
                C = [tone*k0*vein(a), tone*k1*vein(a), tone*k1*vein(b), tone*k0*vein(b)]
                if r0 == 0:
                    m.tris(st.mat, e[:3], uv[:3], np.array(C[:3]), [Z]*3)
                else:
                    for i, j, h in ((0, 1, 2), (0, 2, 3)):
                        m.tris(st.mat, [e[i], e[j], e[h]], [uv[i], uv[j], uv[h]], np.array([C[i], C[j], C[h]]), [Z]*3)
        if g.random() < .09:                                # a flower, shut or open
            for j in range(9):
                a, o = j*TAU/9*2.1, .5+.5*(j > 4)
                b = c+spin(a0)*r*.4
                p = [b+Z*.02, b+spin(a-.3)*.035*o+Z*.07, b+spin(a)*.085*o+Z*(.135-.03*o), b+spin(a+.3)*.035*o+Z*.07]
                for d in (1, -1):
                    m.quad(st.mat, *(p if d > 0 else p[::-1]), [(0, st.v("bone", .3)), (.02, st.v("bone", .3)), (.02, st.v("bone", .5)), (0, st.v("bone", .5))], V(1.0, .78, .82)*(1 if d > 0 else .8))
    if duckweed:
        for i in range(n*2):
            q = g.normal(0, .60, 2)*spread*(1.35, .85)
            if where and not where(*q):
                continue
            r, a = g.uniform(.018, .045), g.uniform(0, TAU)
            e = [V(*q, .014)+spin(a+j*TAU/7)*r*g.uniform(.85, 1.12) for j in range(7)]
            m.poly(st.mat, e, [(p[0]*.5, st.v("hide", .3)) for p in e], V(.28, .42, .10)*g.uniform(.6, 1.2))
    return m


def weed(m, P, n, where, z=.014, seed=0):
    """Duckweed on still water, at the height z. where(g): (x, y)."""
    g = np.random.default_rng(seed)
    for i in range(n):
        c, r = V(*where(g), z), g.uniform(.02, .055)
        e = [c+spin(q)*r*g.uniform(.7, 1.2) for q in np.linspace(0, TAU, 7)[:-1]]
        m.poly(P.skin.mat, e, [(p[0]*.5, P.skin.v("hide", .3)) for p in e], V(.16, .34, .09)*g.uniform(.7, 1.3))
    return m


def rows(l, w, at, yaw, key, seed=0, gap=.55, kind="saltrice", high=.7, z=.18):
    """Rows for plants.json over a bed that stands at `at`, turned by yaw."""
    g, out = np.random.default_rng(seed), []
    c, s = math.cos(yaw), math.sin(yaw)
    k = max(1, round((w-.3)/.5))
    for j in range(k):
        for i in range(int((l-.4)/gap)):
            x, y = -l/2+.3+gap*(i+.5*(j % 2)), -w/2+.15+(w-.3)*(j+.5)/k
            x, y = x+g.uniform(-.07, .07), y+g.uniform(-.05, .05)
            out.append(dict(id=f"{key}-{j}-{i}", kind=kind, at=[at[0]+c*x-s*y, at[1]+s*x+c*y, at[2]+z], high=round(high*g.uniform(.8, 1.15), 2), turn=round(float(g.uniform(0, TAU)), 2)))
    return out


def boat(P, l=5.2, b=1.15, seed=0, age=.2, mat=True, rot=0.):
    """A reed boat: two great bundles laid side by side and a rail on each, drawn up at both ends into a curl. It floats at z = 0, along x."""
    m = Mesh()
    t = np.linspace(-1, 1, 15)
    keel = lambda q: .02+.10*abs(q)**2+(.95 if q > 0 else .72)*max(0, abs(q)-.52)**1.55*2.1
    shrink = lambda q: (1-abs(q)**3.2)**.60
    for s in (-1, 1):
        L = [V(q*l/2*(1-.05*abs(q)**4), s*b*.235*shrink(q)+s*.01, keel(q)) for q in t]
        bound(m, L, [b*.27*max(.16, shrink(q))**.8 for q in t], P.fibre, tie=.62, sides=9, seed=seed+s, col=P.age(age)*1.05, rope=.012)
        R = [V(q*l/2*.86, s*b*.46*shrink(q*.95), keel(q*.9)+b*.24) for q in t]
        bound(m, R, [b*.115*max(.35, shrink(q)) for q in t], P.fibre, tie=.62, sides=7, seed=seed+5+s, col=P.age(max(0, age-.15))*1.08, rope=.012)
    for q, e in ((-1, 1), (1, 1)):                          # the curl's end is one bundle, tied off
        p = V(q*l/2*.95, 0, keel(q*.985))
        bound(m, _smooth([p-V(q*.35, 0, .28), p, p+V(q*.10, 0, .30), p+V(-q*.08, 0, .52)], 3), b*.10, P.fibre, tie=.3, sides=6, seed=seed+int(q), col=P.age(max(0, age-.1)), rope=.013, brush=(False, True), taper=.5)
    if mat:
        cover.skin(m, lambda u, w: V((u-.5)*l*.56, (w-.5)*b*.72, .30+.06*(2*w-1)**2+.10*(2*u-1)**2), P.fibre, "mat", (0, 0, 1), wide=.6, col=P.age(age)*.85, seed=seed)
    m.solid((0, 0, .06), (l*.80, b*.95, .44))
    return m


def pole_rest(P, l=3.8, seed=0):
    """A boat's pole and paddle laid in her, along x."""
    m = Mesh()
    works.pole(m, (-l/2, .12, .42), (l/2, .20, .50), .026, P.wood, sides=6, seed=seed, taper=.8)
    works.pole(m, (-l*.35, -.14, .42), (l*.10, -.20, .44), .022, P.wood, sides=6, seed=seed+1)
    craft.member(m, V(l*.08, -.20, .44), V(l*.26, -.22, .45), .17, .022, P.wood, "board1", col=.9, taper=.8)
    return m


def moor(P, depth=3., h=1.3, seed=0, to=None, lamp=False):
    """A mooring stake that comes out of the water, tied off, with its line running to `to` (from the stake's own foot at z = 0)."""
    m, g = Mesh(), np.random.default_rng(seed)
    d = g.uniform(-.05, .05, 2)*(depth+h)
    works.pole(m, V(-d[0], -d[1], -depth), V(d[0]*.4, d[1]*.4, h), .095, P.wood, seed=seed, sides=7, tide=.15)
    craft.bind(m, V(d[0]*.2, d[1]*.2, h*.62), Z, .092, 7, P.fibre, .020)
    from things import tides, weed_post
    if P.tide: tides(m, P, seed=seed)
    else: weed_post(m, P, (0, 0), .100, .16, seed, n=8)
    if to is not None:
        craft.rope(m, craft.sag(V(d[0]*.2, d[1]*.2, h*.60), np.asarray(to, float), .30, 8), .020, P.fibre, sides=5)
    m.solid((0, 0, 0), (.2, .2, 2*h))
    return m


def anchor(P, depth=5., seed=0, top=-DEEP, lean=(1.2, .4)):
    """A stone on the bed with a rope up to the reed's underside, slack with weed on it."""
    m, g = Mesh(), np.random.default_rng(seed)
    b = V(*lean, -depth)
    pts = [V(*(unit(g.normal(size=3))*g.uniform(.36, .50)*[1.1, .9, .7])) for _ in range(16)]
    from scipy.spatial import ConvexHull
    H = ConvexHull(np.array(pts))
    for s, e in zip(H.simplices, H.equations):
        q = np.array(pts)[s]
        q = q if np.cross(q[1]-q[0], q[2]-q[0]) @ e[:3] > 0 else q[::-1]
        m.tris(P.earth, q+b+Z*.25, [(p[0]+p[2]*.4, p[1]+p[2]*.7) for p in q], np.array((.42, .46, .44))*g.uniform(.8, 1.1))
    craft.rope(m, [V(0, 0, top+.2), *craft.sag(V(0, 0, top), b+Z*.62, .35, 7)[1:]], .035, P.fibre, sides=5, col=np.array((.46, .52, .42)))
    for k in range(3):
        craft.wrap(m, b+Z*.27, spin(k*1.1), .92, .74, 2, P.fibre, .026, col=.5)
    cover.moss(m, [V(*(b[:2]*t), top+(b[2]-top)*t) for t in (.2, .45, .65, .8)], P.roots, seed=seed, long=(.3, .8), wide=(.2, .4), col=.6)
    return m


def hung_net(P, h=1.5, seed=0, fill="jars"):
    """What is stored cool under a house: a net of jars or shellfish on a rope, its top at z = 0."""
    from lite import wares
    m, g = Mesh(), np.random.default_rng(seed)
    craft.rope(m, [V(0, 0, 0), V(0, 0, -h+.55)], .016, P.fibre, sides=4)
    n = 3 if fill == "jars" else 6
    for i in range(n):
        a = i*TAU/n
        q = spin(a)*.17+Z*(-h-.35+.06*(i % 2))
        if fill == "jars":
            m.add(wares.jar(P.goods, f"ware{(seed+i) % 2}", .48, .15, lid=P.wood, seed=seed+i), q, a)
        else:
            from things import valve
            for j in range(4):                               # shells by the handful, each its own way
                d, e = spin(a+j*1.7), q+Z*(.06+.05*j)+spin(a+j*2.1)*.06
                valve(m, P, e, d+Z*.3*(-1)**j, spin(a+j)+Z*g.uniform(-.8, .8), g.uniform(.036, .049), seed*9+i*4+j, V(.92, .84, .76)*g.uniform(.5, 1.))
    R = [(0, .55), (.16, .30), (.30, .02), (.34, -.20), (.26, -.40), (.05, -.48)]
    k = 9
    if fill != "jars":                                      # the flat of bark they lie on
        m.lathe(P.fibre.mat, Z*(-h-.40), [(.02, .0), (.20, .03), (.27, .12)], n=12, col=V(.34, .26, .17))
    for i in range(k):                                      # the net's cords, both ways
        for s in (-1, 1):
            craft.rope(m, [spin(i*TAU/k+s*.35*j)*r+Z*(-h+z) for j, (r, z) in enumerate(R)], .008, P.fibre, sides=3, col=.7, tail=False)
    return m


def under(P, outline, depth=5., seed=0, nets=4, anchors=4):
    """The dim side of an island: ropes to its anchors, nets of jars and shellfish, round (0, 0) of its outline."""
    m, g = Mesh(), np.random.default_rng(seed)
    q = np.asarray(outline, float)
    for i in range(anchors):
        p = q[int(i*len(q)/anchors)]*.72
        m.add(anchor(P, depth, seed+i, lean=(p[0]*.28, p[1]*.28)), (*p, 0))
    for i in range(nets):
        a = i*TAU/nets+.7
        r = np.abs(q).min()*0+np.linalg.norm(q, axis=1).min()*g.uniform(.35, .75)
        m.add(hung_net(P, g.uniform(.8, 1.6), seed+i, "jars" if i % 2 else "shell"), (*(spin(a)*r)[:2], -DEEP+.1))
    return m
