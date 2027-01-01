"""Paint, for a people who paints: planes of colour over pale hide, a razor raft, a screen, a wall of lit hide with figures. Colours are the people's own."""
import math

import numpy as np

from lite import cover, craft, works
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])


def V(*q): return np.array(q, float)


def _face(m, P, S, out, poly, col, off, seed, cells=8, foot=None):
    """One plane of paint: a polygon in (u, t) cut into small enough pieces to follow the surface."""
    from shapely import Polygon, box, get_parts, constrained_delaunay_triangles
    g = np.random.default_rng(seed)
    q = Polygon(poly).buffer(0)
    if q.is_empty:
        return
    f0 = g.random()
    x0, y0, x1, y1 = q.bounds
    for a in np.arange(math.floor(x0*8)/8, x1, 1/8):
        for b in np.arange(math.floor(y0*cells)/cells, y1, 1/cells):
            for c in get_parts(q & box(a, b, a+1/8, b+1/cells)):
                if c.geom_type != "Polygon" or c.area < 2e-7:
                    continue
                for t in constrained_delaunay_triangles(c).geoms:
                    uv = np.array(t.exterior.coords)[:3]
                    X = np.array([np.asarray(S(u, v), float)+np.asarray(out(u, v))*off for u, v in uv])
                    N = np.array([out(u, v) for u, v in uv])
                    if np.cross(X[1]-X[0], X[2]-X[0]) @ N[0] < 0:
                        X, N, uv = X[::-1], N[::-1], uv[::-1]
                    w = np.array([(f0+u*1.7, P.skin.v("hide", .08+.84*abs((v*1.3) % 2-1))) for u, v in uv])
                    m.tris(P.skin.mat, X, w, np.asarray(col)*np.array([_worn(u, v, seed, foot) for u, v in uv]), N)


def _worn(u, v, seed, foot):
    """Chalky paint: cloudy, bleached above and brown with splashed mud below. foot: how far up the mud goes, or None for paint that stands clear of the wet."""
    k = .84+.12*math.sin(7*u+5*v+seed)+.10*math.sin(23*u+2*seed)*math.sin(17*v+seed)
    q = np.array([k, k, k])
    if foot:
        w = max(0., 1-v/(foot*(1+.5*math.sin(u*31+seed)*math.sin(u*13))))
        q = q*(1-.66*w)*np.array([1., 1-.14*w, 1-.32*w])
    return q


def _pattern(name, n, g):
    """Polygons in the unit square with a colour's number each: flat planes that meet edge to edge."""
    out = []
    if name == "sails":                                     # tall triangles that lean against each other
        for i in range(n):
            a, b = i/n, (i+1)/n
            k = a+(b-a)*(.25 if i % 2 else .75)
            out += [([(a, 0), (b, 0), (k, .62)], i), ([(a, 0), (k, .62), (a, 1)], i+2), ([(b, 0), (b, 1), (k, .62)], i+4), ([(a, 1), (k, .62), (b, 1)], i+5)]
    elif name == "steps":
        R = 5
        for j in range(R):
            for i in range(n):
                a, b = (i+.5*(j % 2))/n, (i+1+.5*(j % 2))/n
                for d in (0, -1):
                    q = [(np.clip(x+d, 0, 1), y) for x, y in ((a, j/R), (b, j/R), (b, (j+1)/R), (a, (j+1)/R))]
                    if q[1][0]-q[0][0] > .01:
                        out.append((q, i+2*j+(j*j) % 3))
    elif name == "shards":
        from scipy.spatial import Voronoi
        from shapely import Polygon, box
        P = np.array([((i+g.uniform(.15, .85))/n, (j+g.uniform(.15, .85))/4) for i in range(n) for j in range(4)])
        Q = np.concatenate([P]+[P*s+o for s, o in (((-1, 1), (0, 0)), ((-1, 1), (2, 0)), ((1, -1), (0, 0)), ((1, -1), (0, 2)))])
        W = Voronoi(Q)
        for i in range(len(P)):
            q = Polygon(W.vertices[W.regions[W.point_region[i]]]) & box(0, 0, 1, 1)
            out.append((list(q.exterior.coords)[:-1], i*3+int(g.integers(2))))
    return out


def planes(m, S, out, P, seed=0, bays=4, pattern=None, off=.0, wall=False):
    """A skin of painted hide: a dark ground, and over it planes of the people's colours that leave a dark line between them."""
    from shapely import Polygon
    g = np.random.default_rng(seed+3)
    pattern = pattern or ("sails", "steps", "shards")[seed % 3]
    cover.skin(m, S, P.skin, "hide", out, wide=.8, high=.45 if wall else 1.1, col=P.paints[-1], seed=seed, off=-.06 if wall else 0.)
    C = P.paints[:-1]
    if wall:                                                # a house's skin: each plane is a hide of its own, puckered along its seams and stitched to the next
        import skins as K
        U, a, T, b = K._measure(S, .3)
        L, H = a[-1], b[-1]
        u_, t_ = lambda x: float(np.interp(x, a, U)), lambda y: float(np.interp(y, b, T))
        w_ = np.array([np.asarray(out(.5, t), float) for t in np.linspace(0, 1, 101)])          # a lip, where the shaft turns in to its roof
        turns = [float(np.interp((i+.5)/100, T, b)) for i in range(100) if w_[i] @ w_[i+1] < .8]
        Q, tones = [], []
        for poly, k in _pattern(pattern, max(3, bays), g):
            e = np.array([(np.interp(u, U, a), np.interp(t, T, b)) for u, t in poly])
            e = [p+(q-p)*f for p, q in zip(e, np.roll(e, -1, 0)) for f in np.linspace(0, 1, max(2, round(np.linalg.norm(q-p)/.45)+1))[:-1]]
            q = Polygon([(p[0]+.03*math.sin(p[1]*5+seed), p[1]) for p in e]).buffer(-.034, join_style="mitre")
            if q.geom_type != "Polygon" or q.is_empty:
                continue
            c_, r_ = np.array(q.centroid.coords[0]), g.uniform(.35, 1.2)*(1 if (k+len(Q)) % 2 else -1)          # and most are two hides, joined on a slant
            d_ = V(math.cos(r_), math.sin(r_))*30
            half = Polygon([c_-d_, c_+d_, c_+d_+V(-d_[1], d_[0]), c_-d_+V(-d_[1], d_[0])])
            for h_, (z, more) in enumerate(((q & half, 0), (q-half, 2)) if g.random() < .8 else ((q, 0),)):
                z = z.buffer(-.012, join_style="mitre")
                for z in getattr(z, "geoms", [z]):
                    if z.geom_type == "Polygon" and z.area > .04:
                        Q.append(z)
                        c_ = np.asarray(C[(k+more+seed) % len(C)])
                        if z.centroid.y < .32*H and c_[2] > 1.2*c_[0] and c_[2] > 1.2*c_[1]: c_ = np.asarray(C[(k+more+seed+1) % len(C)])          # blue over the mud's brown reads as clay
                        tones.append(c_*g.uniform(.80, 1.05))
        for _ in range(2):                                  # no hide is as tall as a tower: each broad plane is pieced from several, a shade apart
            Q2, t2 = [], []
            for q, c_ in zip(Q, tones):
                x0, y0, x1, y1 = q.bounds
                if y1-y0 < 1.25 or q.area < .45: Q2.append(q), t2.append(c_); continue
                y_, k_ = g.uniform(.38, .62)*(y1-y0)+y0, g.uniform(-.5, .5)
                lower = Polygon([(x0-1, y0-1), (x1+1, y0-1), (x1+1, y_+k_*(x1-x0)*.5), *[(x0+(x1-x0)*e, y_+k_*(x1-x0)*(e-.5)+.035*math.sin(e*9+y_*5)) for e in (.8, .6, .4, .2)], (x0-1, y_-k_*(x1-x0)*.5)]).buffer(0)
                for z, f_ in ((q & lower, g.uniform(.74, 1.0)), (q-lower, g.uniform(.90, 1.14))):
                    for z in getattr(z.buffer(-.011, join_style="mitre"), "geoms", [z.buffer(-.011, join_style="mitre")]):
                        if z.geom_type == "Polygon" and z.area > .02: Q2.append(z), t2.append(c_*f_)
            Q, tones = Q2, t2
        for x, y, r in zip(g.uniform(.05, .95, 4)*L, g.uniform(.12, .75, 4)*H, g.uniform(.28, .55, 4)):          # torn, and mended with a hide nobody painted
            w = Polygon([(x+r*k_*math.cos(q), y+1.2*r*k_*math.sin(q)) for q, k_ in zip(np.linspace(0, TAU, 9)[:-1], g.uniform(.65, 1.15, 8))]).buffer(0)
            Q, tones = [*[q-w for q in Q], w], [*tones, V(.80, .66, .48)*g.uniform(.8, 1.1)]
        n_ = max(4, round(L/.55))                           # its foot is of old brown hide, which the mud has taken: no paint lasts there, and it climbs in points
        top_ = [(L*i/n_+(g.uniform(-.12, .12) if 0 < i < n_ else 0), min(H*.30, g.uniform(.70, 1.35) if i % 2 else g.uniform(.22, .48))) for i in range(n_+1)]
        foot_ = Polygon([(0, 0), *top_, (L, 0)]).buffer(0)
        Q = [q-foot_.buffer(.014) for q in Q]
        cuts = [0, *[x for (x, y), i in zip(top_, range(n_+1)) if 0 < i < n_ and i % 2 == 0 and g.random() < .8], L]
        for x0, x1 in zip(cuts, cuts[1:]):
            Q.append(foot_ & Polygon([(x0+.014, -1), (x1-.014, -1), (x1-.014, 9), (x0+.014, 9)]))
            tones.append(V(.50, .34, .22)*g.uniform(.7, 1.15))
        flat = [(p, c) for q, c in zip(Q, tones) for p in getattr(q, "geoms", [q]) if p.geom_type == "Polygon" and p.area > .01]
        K.sewn(m, P, lambda x, y: S(u_(x), t_(y)), lambda x, y: out(u_(x), t_(y)), [p for p, _ in flat], [c for _, c in flat], seed, .36, .24, .60, .022, thread=.85, grow=1.7,
               col=lambda x, y, p: _worn(u_(x), y/H, seed, .22), lap=.012, creases=turns, proud=.013)
        return
    for i, (poly, k) in enumerate(_pattern(pattern, max(3, bays), g)):
        q = Polygon(poly).buffer(-.008, join_style="mitre")
        if not q.is_empty and q.geom_type == "Polygon":
            _face(m, P, S, out, np.array(q.exterior.coords)[:-1], np.asarray(C[(k+seed) % len(C)])*g.uniform(.86, 1.05), off+.010, seed*31+i)


def sunburst(m, S, out, P, off=.0, seed=0):
    """A door's paint: wedges out of one point by the latch."""
    o = lambda u, t: V(*out)
    cover.skin(m, S, P.skin, "hide", out, wide=.4, high=.6, col=P.paints[-1], off=off)
    c = (.5, .30)
    edge = [(0, 0), (.5, 0), (1, 0), (1, .33), (1, .66), (1, .97), (.5, .97), (0, .97), (0, .66), (0, .33)]
    for i, (a, b) in enumerate(zip(edge, edge[1:]+edge[:1])):
        k = [np.asarray(q)+(np.mean([c, a, b], 0)-q)*.10 for q in (c, a, b)]
        _face(m, P, S, o, k, P.paints[(i*2+seed) % (len(P.paints)-1)], off+.006, seed+i)


def blade(P, l=3.4, w=.86, seed=0, worn=.2):
    """A razor raft: one rider's flat board, drawn to a point at the bow and notched at the stern, painted in colours that are his alone. It lies along +x, its
    deck at z = .09, and floats. Stood on its stern it is a wall's plank. Fixed: it is part of the hall it leans on."""
    m, g = Mesh(), np.random.default_rng(seed)
    x = lambda t: l*(t-.5)
    half = lambda t: w/2*(1-max(0, (t-.42)/.58)**2.1)**.8*(.80+.20*min(1, t/.3))
    T = np.linspace(0, .985, 13)
    edge = np.array([(x(t), half(t)) for t in T]+[(l/2, 0.)]+[(x(t), -half(t)) for t in T[::-1]]+[(x(.09), 0)])
    lift = lambda q: .05*((q-x(.5))/(l/2))**2+(.16*((q-x(.72))/(l*.28))**2 if q > x(.72) else 0)
    top = np.array([V(a, b, .09+lift(a)) for a, b in edge])
    low = np.array([V(a*.985, b*.94, .0+lift(a)) for a, b in edge])
    v = P.wood.v
    m.poly(P.wood.mat, low[::-1], [(p[0]/2, v("board1", .1+.8*(p[1]/w+.5))) for p in low[::-1]], .5)
    from shapely import Polygon, box, get_parts
    shape = Polygon([(a, b) for a, b in edge]).buffer(0)
    cols = [box(-l/2+l*i/12, -w, -l/2+l*(i+1)/12, w) for i in range(12)]      # in stations, so that the deck and its paint bend alike

    def flat(q, mat, z, uv, col):
        for c in cols:
            for r in get_parts(q & c):
                if r.geom_type == "Polygon" and r.area > 2e-4:
                    e = np.array(r.exterior.coords)[:-1]
                    e = e if r.exterior.is_ccw else e[::-1]
                    m.poly(mat, [V(p[0], p[1], z+lift(p[0])) for p in e], [uv(p) for p in e], col)
    flat(shape, P.wood.mat, .09, lambda p: (p[0]/2, v("board2", .1+.8*(p[1]/w+.5))), .55)
    for i in range(len(edge)):
        j = (i+1) % len(edge)
        m.quad(P.wood.mat, low[i], low[j], top[j], top[i], [(top[i][0]/2, v("edge", .2)), (top[j][0]/2+.02, v("edge", .2)), (top[j][0]/2+.02, v("edge", .8)), (top[i][0]/2, v("edge", .8))], .62)
    C = P.paints[:-1]
    k0, n = int(g.integers(len(C))), int(g.integers(4, 7))
    cut = np.r_[.0, np.sort(g.uniform(.14, .86, n-1)), 1.]
    cut = .5*cut+.5*np.linspace(0, 1, n+1)
    slant = g.uniform(-.22, .22)
    shape = shape.buffer(-.03)
    style = seed % 3
    from shapely import union_all
    split = [y+.012*math.sin(seed+y*9) for y in np.linspace(-w/2, w/2, 5)[1:-1]]          # it is four boards: the paint cracks along their joints, and flakes to bare wood
    chips = union_all([box(-l/2, y-.006, l/2, y+.006) for y in split]+[Polygon([(px+r*k*2.4*math.cos(q), py+r*k*math.sin(q)) for q, k in zip(np.linspace(0, TAU, 8)[:-1], g.uniform(.4, 1.2, 7))]).buffer(0)
                       for px, py, r in zip(g.uniform(-l*.48, l*.40, 11), [*g.choice(split, 6), *(g.choice((-1, 1), 5)*w*.40)], g.uniform(.02, .075, 11))])
    for i in range(n):
        a, b = x(cut[i])+.012, x(cut[i+1])-.012
        s = slant*l*.3 if style < 2 else .3*w*(1 if i % 2 else -1)
        bands = [[(a-s, -w), (b-s, -w), (b+s, w), (a+s, w)]] if style != 1 else [[(a-s, -w), (b-s, -w), (b, 0), (a, 0)], [(a, .015), (b, .015), (b-s, w), (a-s, w)]]
        for j, q in enumerate(bands):
            flat((shape & Polygon(q).buffer(0))-chips, P.boards.mat, .098, lambda p, i=i: (p[0]/2+seed*.137, float(P.boards.v(f"board{(seed+sum(p[1] > y for y in split)) % 4}", .04+.92*min(1, max(0, (p[1]-([-w/2, *split])[sum(p[1] > y for y in split)])/(w/4)))))), np.asarray(C[(k0+i*2+j*3) % len(C)])*V(.94, .86, .70)*g.uniform(.80, 1.05))
    for t in (.16, .52):                                    # what his feet and his line hold to
        craft.rope(m, [V(x(t), -half(t)*.99, .06), V(x(t), -half(t)*.5, .115+lift(x(t))), V(x(t), half(t)*.5, .115+lift(x(t))), V(x(t), half(t)*.99, .06)], .013, P.fibre, sides=5, col=.9)
    m.solid((0, 0, .05), (l*.9, w*.9, .10))
    return m


def panel(P, w=2., h=1.8, seed=0, pattern=None, feet=True):
    """A painted screen: hide laced into a frame of poles, planes of colour on both faces. It stands along x on two feet, or hangs."""
    m = Mesh()
    r = .034
    for x in (-w/2, w/2):
        works.pole(m, (x, 0, 0 if feet else .1), (x, 0, h+.12), r, P.wood, seed=seed)
    for z in (.16, h):
        works.pole(m, (-w/2-.05, 0, z), (w/2+.05, 0, z), r*.9, P.wood, seed=seed+2)
        for x in (-w/2, w/2):
            craft.wrap(m, (x, 0, z), Z, .10, .10, 3, P.fibre, .010)
    S = lambda u, t: V(-w/2+.07+(w-.14)*u, .015*math.sin(3*u+2*t), .23+(h-.30)*t)
    for y in (-1, 1):
        planes(m, S, lambda u, t, y=y: V(0, y, 0), P, seed=seed+(y > 0), bays=max(3, round(w/.55)), pattern=pattern, off=.012)
    g = np.random.default_rng(seed)
    for i in range(round(w/.22)):
        x = -w/2+.12+(w-.24)*(i+.5)/round(w/.22)
        for a, b in ((h, h-.09), (.16, .25)):
            craft.rope(m, [V(x-.03, -.02, a), V(x+g.uniform(-.02, .03), -.024, b)], .006, P.fibre, sides=3, tail=False)
    if feet:
        for x in (-w/2, w/2):
            works.pole(m, (x, -.30, .03), (x, .30, .03), .036, P.wood, sides=6, seed=seed+5)
    m.solid((0, 0, h/2), (w, .10, h))
    return m


def lit_wall(m, S, out, P, bays, seed=0, order=(5, 0, 5, 1, 5, 2, 5, 3, 5, 4), t0=0., t1=1., part=(0., 1.)):
    """Panels of oiled hide with the lamp behind them, or before them: one figure to every other bay. The sheet is sheets/hide.py panels. For a wall's two faces
    call it twice with the same order, the second with `out` turned. part: how much of a tall panel's height is shown, from its top, for a screen that is no taller than a man."""
    for i in range(bays):
        k = order[(i+seed) % len(order)]
        two = getattr(P, "lit2", "")                         # two sheets of four tall panels, or one of six: leviathan, heron, tree, plain; boat, fish, plain, plain
        mat, cell = ((P.lit, (0, 1, None, None, 2, 3)[k]) if k in (0, 1, 4) or k == 5 and i % 3 else (P.lit2, {2: 0, 3: 1, 5: 2+(i//3) % 2}[k])) if two else (P.lit, None)
        x0, y0 = (k % 3)/3, 1-(k//3)/2
        tu, tv = bool((i//len(order)+i//2) % 2) and k in (3, 5), k == 5 and (i//2) % 2 == 1          # a plain hide hangs either way round, a shoal swims either way
        n, h, g = 6, 9, np.random.default_rng(seed*97+i+int(order[0])*13)
        dark, warm, a_, b_ = g.uniform(.72, 1.05), g.uniform(-.06, .10), g.uniform(0, 6), g.uniform(0, 6)          # each hide is its own: how thick, how smoked, where it was stained
        tone = lambda u, t: np.array([1., .93-warm, .86-1.6*warm])*dark*(.46+.54*math.sin(math.pi*u)**.6)*(.50+.50*min(1, t/.16))*(.55+.45*min(1, (1-t)/.14))*(1-.22*max(0, math.sin(u*5+a_)*math.sin(t*7+b_)))
        P_ = np.array([[np.asarray(S((i+u)/bays, t0+(t1-t0)*t), float)+np.asarray(out((i+u)/bays, t))*-.05*math.sin(math.pi*u) for u in np.linspace(0, 1, n+1)] for t in np.linspace(0, 1, h+1)])
        N = np.asarray(out((i+.5)/bays, .5), float)
        f = np.cross(P_[0, 1]-P_[0, 0], P_[1, 0]-P_[0, 0]) @ N < 0
        UV = np.array([[((cell+.016+.968*(1-u if tu else u))/4, 1-(part[0]+(t if tv else 1-t)*(part[1]-part[0]))*.994-.003) if two else (x0+(.012+.976*(1-u if tu else u))/3, y0-((t if tv else 1-t))*.494-.003) for u in np.linspace(0, 1, n+1)] for t in np.linspace(0, 1, h+1)])
        m.grid(mat, P_, UV, np.array([[tone(u, t) for u in np.linspace(0, 1, n+1)] for t in np.linspace(0, 1, h+1)]), True, flip=bool(f))
    if t0 == 0. and t1 == 1. and bays > 1: lit_seams(m, S, out, P, seed)


def lit_seams(m, S, out, P, seed=0, size=(1.55, 1.35)):
    """Where the hides of a lit wall meet: one lapped over the next in a dark lip, and thread drawn across it stitch by stitch. Modelled, for a seam in a picture that glows goes soft."""
    import skins as K
    U, a, T, b = K._measure(S, .3)
    L, H = a[-1], b[-1]
    u_, t_ = lambda x: float(np.interp(x, a, U)), lambda y: float(np.interp(y, b, T))
    at, way = lambda x, y: np.asarray(S(u_(x), t_(y)), float), lambda x, y: np.asarray(out(u_(x), t_(y)), float)
    Q = K._hides(L, H, size, seed+5)
    from shapely import line_merge, set_precision
    from shapely.ops import unary_union
    v, edges = P.skin.v("hide", .5), line_merge(unary_union([set_precision(q.exterior.simplify(.02), .02) for q in Q]))
    for line in getattr(edges, "geoms", [edges]):
        e = np.array(line.segmentize(.42).coords)
        for p, r in zip(e, e[1:]):
            c = (p+r)/2
            if min(c[0], L-c[0], c[1], H-c[1]) < .05 or np.linalg.norm(r-p) < .012: continue
            d = (r-p)/np.linalg.norm(r-p)
            n = V(-d[1], d[0])
            w0, w1 = (.020+.008*math.sin(k[0]*9+k[1]*7) for k in (p, r))
            N = unit(way(*c))
            G = np.array([[at(*(k-n*w))+N*.003, at(*(k+n*w*.2))+N*.015, at(*(k+n*w))+N*.004] for k, w in ((p-d*.006, w0), (r+d*.006, w1))])
            m.grid(P.skin.mat, G, np.array([[(k, v), (k, v+.01), (k, v+.02)] for k in (0, .1)]), np.array([[V(.20, .115, .055), V(.34, .20, .10), V(.085, .05, .025)]]*2), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ N < 0))
    K.sewn(m, P, at, way, [], [], seed, stitch=.215, seams=Q, grow=1.15, lap=.012, thread=.80)
