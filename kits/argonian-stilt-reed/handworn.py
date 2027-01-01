"""What is looked at from a step away and has been used for years: old brick, rusted sheet iron, knotted net, patched sailcloth, clothes on a line, flaking paint, a trodden hearth apron.

    handworn.bricks(m, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1.3, .4)     # a face of brick and mortar in relief, each brick a picture of a brick with its own ragged edge
    handworn.netsack(.2, .6)                                           # a bag of fine net on its cord with netting and floats in it
    handworn.curtain(1., 1.75, .5)                                     # sailcloth mended with patches, stained at its foot
    handworn.clothes(1.5)                                              # shirts and breeches on a line
    handworn.flakes(m, surface, out)                                   # what is left of old paint along the grain of a plank
All metres; what hangs does so from z = 0."""
import functools

import stock
import weave
from stock import *  # noqa: F403
from stock import GOODS, REED, WOOD, YARN, Mesh, V, Z, chance, cover, craft, math, mesh, np, unit, works
from lite import drape
from sheets import embers, masonry, metal, net, weathered, wild

# ------------------------------------------------------------------------------------------------- sheets
OLD = masonry.Stone(base=(104, 62, 48), pale=(126, 88, 72), joint=(112, 103, 90), others=(((122, 74, 54), .24), ((88, 54, 46), .22), ((134, 92, 72), .12), ((66, 46, 42), .12)), grain="rock_01",
                    high=(.146, .164), long=(.43, .51), chips=.75, pits=1., tool="none", vary=.35, deep=.026, corner=.018, gap=.030, crooked=.004, belly=.005, rough=.005, flush=.05, stain=.55, seed=51)          # painted at twice its size: 2 metres of wall


# the harbour's brick: one fire, one clay, its age in the joints and not in the colour of each brick
QUAY = masonry.Stone(base=(124, 74, 56), pale=(146, 96, 76), joint=(120, 110, 92), others=(((114, 68, 53), .24), ((132, 82, 62), .20), ((100, 62, 52), .05)), grain="rock_01", high=(.075, .085), long=(.21, .25), chips=.55,
                     tool="none", vary=.13, deep=.016, corner=.008, gap=.011, crooked=.0035, belly=.003, rough=.003, stain=.5, seed=52)


def rebrick(m, mat="SrQuay", was="SrBrick"):
    """The same mesh in the quay's brick."""
    for k in [k for k in m.parts if k == was]:
        m.parts.setdefault(mat, []).extend(m.parts.pop(k))
    return m


def dim(m, k, only=None):
    """The same mesh, its colours times k."""
    for n in m.parts:
        if only is None or n in only:
            m.parts[n] = [(P, U, C*np.asarray(k, float), N) for P, U, C, N in m.parts[n]]
    return m


stock.PAINT.update({
    "SrRiver": (lambda: wild.river_stone(1024, .25, .10), 2.),
    "SrQuay": (lambda: masonry.stone(QUAY, 2048), 4.),
    "SrChar": (lambda: weathered.burned(burnt=.64, deep=.52), 2.),
    "SrSear": (lambda: weathered.burned(seed=67, burnt=.40, deep=.30, ash=.06), 2.),
    "SrBlind": (weathered.blind, 1.),
    "SrHearth": (lambda: masonry.stone(OLD, 2048), 2.),
    "SrRust": (lambda: metal.metal(metal.Metal(base=(58, 50, 47), bright=(112, 98, 90), skin=(40, 33, 31), blows=0., dents=.5, drawn=.15, pits=.9, skinned=.7, rub=.15, rust=.58, gloss=.42, seed=33)), metal.METRES),
    "SrNet": (lambda: net.net(1024, twine=(116, 104, 82)), 1.),
    "SrFlake": (weathered.flaked, 2.),
    "SrCoals": (lambda: embers.embers(seed=8, heat=.56, ash=.35), 1.)})
stock.LOOKS["SrCoals"] = dict(gloss=10, spec=.05, glow=.9)
stock.SIZE.update(SrSear=2048, SrHearth=2048, SrBlind=2048, SrQuay=2048)
stock.LOOKS.update({"SrSear": dict(gloss=26, spec=.24, solid="wood"), "SrRiver": dict(gloss=30, spec=.25), "SrQuay": dict(gloss=24, spec=.22), "SrBlind": dict(gloss=20, spec=.2, solid="wood"), "SrHearth": dict(gloss=22, spec=.16), "SrRust": dict(gloss=44, spec=.45), "SrNet": dict(gloss=12, spec=.12, solid="cloth", cutout=True, two=True), "SrFlake": dict(gloss=18, spec=.15, solid="wood", cutout=True)})
stock.mesh.TILE.update({"SrSear": 2., "SrHearth": 2., "SrBlind": 1., "SrQuay": 4., "SrRiver": 2., "SrRust": .5, "SrNet": 1., "SrFlake": 2.})
RUSTY = craft.Stock("SrRust", {k: (a+.004, b-.004) for k, (a, b) in metal.ROWS.items()}, metal.METRES, "iron", whole=metal.EDGED)


SKINNED = stock.BEAST
CORK = craft.Stock("SrClay", dict(all=(.25, .37)), 4., "stone")


# ------------------------------------------------------------------------------------------------- hewn timber
def hewn(m, a, b, r, stock, sides=7, seed=0, taper=.92, steps=2, tip=0., pale=(1.05, .80, .56), fresh=WOOD, col=1., bow=.0, rough=.16, strips=0, rows=("beam0", "beam1"), foot=False, head=True):
    """A round timber dressed with an axe: every cut is a flat of its own width with its own piece of the grain on it, so no side is another's mirror, and the corners between them stand sharp.
    tip: how long a point it is cut to, its cuts going through to clean wood (fresh, tinted pale). strips: rags of bark still on it. 2 triangles a side a step."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    g = np.random.default_rng([61, abs(int(seed))])
    f, x, y = craft.frame(a, b)
    L = np.linalg.norm(b-a)
    A = (np.arange(sides)+g.uniform(-.24, .24, sides))*math.tau/sides+g.uniform(0, 6)
    S = np.r_[0, np.sort((np.arange(1, steps)+g.uniform(-.25, .25, steps-1))/steps), 1.]
    way = g.uniform(0, 6)
    off = bow*L*np.sin(np.pi*S)[:, None]*(math.cos(way)*x+math.sin(way)*y)
    R = r*(1-(1-taper)*S)[:, None]*(1+g.uniform(-rough, rough*.6, (len(S), sides)))
    P = a+(b-a)*S[:, None]+off
    G = P[:, None]+R[..., None]*(np.cos(A)[None, :, None]*x+np.sin(A)[None, :, None]*y)
    c = np.broadcast_to(np.asarray(col, float), 3)

    def face(mat, st, Q, tone, along=None):          # one flat, the grain up it
        w = max(np.linalg.norm(Q[0][1]-Q[0][0]), np.linalg.norm(Q[-1][1]-Q[-1][0]), .004)
        row = rows[int(g.integers(len(rows)))]
        t = min(w/st.tall(row), .9)
        v0 = g.uniform(.02, .98-t)
        u = g.random()+np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, 0], axis=0), axis=1))]/st.metres
        m.grid(mat, Q, np.array([[(q, float(st.v(row, v0))), (q, float(st.v(row, v0+t)))] for q in u]), np.broadcast_to(np.clip(tone, 0, 1.25), (len(Q), 2, 3)), False, flip=True)
    for j in range(sides):
        k = (j+1) % sides
        face(stock.mat, stock, G[:, [j, k]], c*g.uniform(.72, 1.08))
    if tip:
        o = P[-1]+f*tip+(x*g.uniform(-.2, .2)+y*g.uniform(-.2, .2))*r
        cut = [G[-1, j]+f*tip*g.uniform(-.18, .18) for j in range(sides)]
        mid = [o+(q-P[-1]-f*((q-P[-1]) @ f))*g.uniform(.26, .36)-f*tip*.34 for q in cut]          # cut twice: a long slope and a short one
        for j in range(sides):
            k = (j+1) % sides
            t = np.asarray(pale, float)*g.uniform(.62, 1.12)
            if g.random() < .18:
                t = t*.45
            face(stock.mat, stock, np.array([[G[-1, j]-f*.001, G[-1, k]-f*.001], [cut[j], cut[k]]]), c*.8)
            face(fresh.mat, fresh, np.array([[cut[j], cut[k]], [mid[j], mid[k]]]), t)
            m.tris(fresh.mat, [mid[j], mid[k], o+f*.0], [(.3, float(fresh.v("beam0", .3))), (.3, float(fresh.v("beam0", .36))), (.36, float(fresh.v("beam0", .33)))], t*1.1)
    elif head or foot:
        for on, E, n in ((head, G[-1], f), (foot, G[0], -f)):
            if on:
                q = stock.tall("end")/stock.metres*.46
                u0 = math.floor(g.random()*6)*.25*0+.5*stock.tall("end")/stock.metres
                C = P[-1] if n is f else P[0]
                uv = lambda p: (u0+(p-C) @ x/r*q, float(stock.v("end", .5+.46*np.clip((p-C) @ y/r, -1, 1))))
                for j in range(1, sides-1):
                    T = [E[0], E[j], E[j+1]]
                    T = T if np.cross(T[1]-T[0], T[2]-T[1]) @ n > 0 else T[::-1]
                    m.tris(stock.mat, T, [uv(p) for p in T], c*.95)
    for _ in range(strips):          # bark that came half away
        j, s0 = int(g.integers(sides)), g.uniform(.05, .6)
        q, e = g.uniform(.12, .34), A[j]+math.pi/sides
        d = math.cos(e)*x+math.sin(e)*y
        t = np.cross(f, d)
        w = r*g.uniform(.35, .7)
        base = [a+(b-a)*(s0+q*k/2)+off[min(1, len(off)-1)]*.8+d*r*(1.02+(.02, .03, g.uniform(.12, .5))[k]) for k in range(3)]
        Q = np.array([[p-t*w*(1, .9, .4)[k], p+t*w*(1, .8, .3)[k]] for k, p in enumerate(base)])
        for o in (False, True):
            m.grid(stock.mat, Q, np.array([[(.1+q*k/2*L/stock.metres, float(stock.v("beam1", .2+.2*i))) for i in (0, 1)] for k in range(3)]), c*(.50 if o else .72), False, flip=o)
    return G[-1]


def lashed(m, p, f, u, r, q=.030, turns=3, cord=.011, fibre=None, col=.95, seed=0, both=True):
    """A rail made fast to a post: turns of cord that go over the rail on one slant and then on the other, drawn tight to both, an end left hanging. p: where the rail's middle crosses the post's line,
    f: up the post, u: along the rail, r, q: their half thickness; the rail lies on the side of cross(u, f)."""
    fibre = fibre or stock.REED
    g = np.random.default_rng([62, abs(int(seed))])
    f, u = craft.unit(f), craft.unit(u)
    n = craft.unit(np.cross(u, f))          # from the post out to the rail
    for s in (1, -1) if both else (1,):
        for k in range(turns):
            e = (k-(turns-1)/2)*cord*1.85
            h = f*(r*.62*s)
            o = craft.unit(f-u*s)*e
            L = [p+n*(r+2*q+cord)*1.+o, p+n*(r+q*1.2)+u*(r*1.02+cord)*1+h*.9+o, p-n*(r*.35)+u*(r+cord)+h*.9+o, p-n*(r+cord)+o, p-n*(r*.35)-u*(r+cord)-h*.9+o, p+n*(r+q*1.2)-u*(r*1.02+cord)-h*.9+o]
            craft.rope(m, [*L, L[0]], cord, fibre, sides=4, tail=False, col=col*g.uniform(.82, 1.1))
    e = p+n*(r+2*q+cord)+u*r*g.uniform(-.5, .5)
    craft.rope(m, [e, e+n*.02-f*.05+u*.02, e+n*.008-f*g.uniform(.10, .18)+u*g.uniform(-.03, .04)], cord*.8, fibre, sides=4, tail=True, col=col)


# ------------------------------------------------------------------------------------------------- brick
@functools.lru_cache(1)
def cells(n=2048):
    """Where each brick of SrHearth lies, joint to joint, as field.courses laid it: [(u0, u1, v0, v1, metres long, metres high)], v from the sheet's top."""
    px = n/masonry.METRES
    g = np.random.default_rng(OLD.seed*1000)

    def cut(total, lo, hi):
        k = max(1, round(total/g.uniform(lo, hi)))
        v = g.uniform(lo, hi, k)
        return np.rint(np.concatenate([[0], np.cumsum(v)])*total/v.sum()).astype(int)
    ys = cut(n, *[q*px for q in OLD.high])
    out = []
    for r in range(len(ys)-1):
        xs = cut(n, *[q*px for q in OLD.long])
        s = g.uniform(0, n)
        for a, b in zip(xs, xs[1:]):
            a, b = a+s, b+s
            if a >= n:
                a, b = a-n, b-n
            if b < n:
                out.append((a/n, b/n, ys[r]/n, ys[r+1]/n, (b-a)/n*2, (ys[r+1]-ys[r])/n*2))
    return out


def bricks(m, at, u, v, L, H, keep=None, col=1., seed=0, out=.010, course=.077, head=.5, lost=.0):
    """Old brickwork on a face that starts at `at` and runs L along u and H along v, seen from u x v: no two bricks stand alike, their joints full of crumbled mortar. Each front is a whole brick of the
    sheet with half its joint round it, so mortar meets mortar; the front rolls back to that joint. keep(s, t): which are there. col: a colour or a function of points. 10 triangles a brick."""
    at, u, v = V(*at), unit(u), unit(v)
    n = np.cross(u, v)
    R = chance(("bricks", seed, round(L, 2), round(H, 2)))
    C = cells()
    k = max(1, round(H/course))
    h = H/k
    shade = lambda P, c: np.clip((np.asarray(col(P), float) if callable(col) else np.broadcast_to(np.asarray(col, float), (len(P), 3)))*c, 0, 1)
    for j in range(k):
        s, i = -(.115 if j % 2 else 0)-R.uniform(0, .02), 0
        while s < L-1e-6:
            c = C[R.randrange(len(C))]
            w = c[4]*R.uniform(.96, 1.04)
            a, b = max(0., s), min(L, s+w)
            if L-b < .05:
                b = L
            f0, f1 = (a-s)/w, min(1., (b-s)/w)
            s = b if b == L else s+w
            i += 1
            if b-a < .012 or keep and not keep((a+b)/2, (j+.5)*h):
                continue
            gone = R.random() < lost
            d = -.014 if gone else out*R.uniform(.45, 1.)
            t = [R.uniform(-.0035, .0035) for _ in range(4)]
            e = .011
            X = np.array([[a+(e if a > 0 else .003), b-(e if b < L else .003)], ]*2)
            Y = np.array([[j*h+e*.8]*2, [(j+1)*h-e*.8]*2])
            inner = [at+u*x+v*y+n*(d+q) for x, y, q in zip([X[0, 0], X[0, 1], X[1, 1], X[1, 0]], [Y[0, 0], Y[0, 1], Y[1, 1], Y[1, 0]], t)]
            rim = [at+u*x+v*y-n*.002 for x, y in ((a, j*h), (b, j*h), (b, (j+1)*h), (a, (j+1)*h))]
            uu = lambda p: c[0]+(c[1]-c[0])*(f0+(f1-f0)*((p-at) @ u-a)/(b-a))
            vv = lambda p: 1-(c[3]-(c[3]-c[2])*((p-at) @ v-j*h)/h)
            T = lambda P: [(uu(p), vv(p)) for p in P]
            tone = R.uniform(.78, 1.08)*np.array([1., R.uniform(.92, 1.03), R.uniform(.90, 1.03)])*(.5 if gone else 1.)
            m.quad("SrHearth", *inner, T(inner), shade(np.array(inner), tone), [n]*4)
            way = [-v, u, v, -u]
            for q in range(4):
                P = [rim[q], rim[(q+1) % 4], inner[(q+1) % 4], inner[q]]
                w_ = unit(n*.45+way[q])
                m.quad("SrHearth", *P, T(P), shade(np.array(P), tone*np.array([[.82], [.82], [1.], [1.]])), [w_, w_, n, n])


def cobbles(w=1.2, d=.5, seed=0, size=.17, col=(.50, .46, .42), litter=True):
    """A hearth's apron: stones set in the floor and worn flat, ash and crumbs trodden between them, its edge not straight. Lies on z = 0, 3 cm high."""
    import mason
    import shapely
    m = Mesh()
    g = np.random.default_rng([61, seed])
    nx, ny = max(2, round(w/size)), max(2, round(d/size))
    pts = [((i+.5*(j % 2)+g.uniform(-.24, .24))/nx*w-w/2, (j+.5+g.uniform(-.22, .22))/ny*d-d/2) for j in range(ny) for i in range(nx)]
    box = shapely.box(-w/2, -d/2, w/2, d/2)
    edge = shapely.Polygon([(w/2*(1+.06*math.sin(5*a+seed))*max(-1, min(1, 1.25*math.cos(a))), d/2*(1+.08*math.sin(7*a+seed))*max(-1, min(1, 1.25*math.sin(a)))) for a in np.linspace(0, math.tau, 40, endpoint=False)]).buffer(0)
    lie = [V(x, y, .004) for x, y in np.array(shapely.orient_polygons(edge).exterior.coords)[:-1]]
    m.poly("SrRiver", lie, [(p[0]/4+.3, p[1]/4+.6) for p in lie], (.30, .29, .27))
    for i, c in enumerate(shapely.get_parts(shapely.voronoi_polygons(shapely.MultiPoint(pts), extend_to=box))):
        c = c.intersection(edge).buffer(-.022).buffer(.012, quad_segs=2).simplify(.005)
        if c.is_empty or c.geom_type != "Polygon" or c.area < .0035:
            continue
        P = np.array(shapely.orient_polygons(c).exterior.coords)[:-1]
        mid = P.mean(0)
        hi, k = g.uniform(.018, .032), np.asarray(col, float)*g.uniform(.72, 1.1)*np.array([1., g.uniform(.94, 1.02), g.uniform(.88, 1.02)])
        u0, v0, s_ = mason.calm(chance((seed, i)), .22, .22)
        uv = lambda q: (u0+(q[0]-mid[0])/4*s_, v0+(q[1]-mid[1])/4*s_)
        top = [(mid+(p-mid)*.80) for p in P]
        slope = [V(*((p-mid)/np.linalg.norm(p-mid)), .55) for p in P]
        N = [unit(q*(1, 1, 0)*.35+Z) for q in slope]
        c0 = V(*mid, hi+.004)
        for a in range(len(P)):
            b = (a+1) % len(P)
            A, B = V(*top[a], hi), V(*top[b], hi)
            m.tris("SrWhite", [A, B, c0], [uv(A), uv(B), uv(c0)], np.array([k*.92, k*.92, k]), [N[a], N[b], Z])
            q = [V(*P[a], .002), V(*P[b], .002), B, A]
            m.quad("SrWhite", *q, [uv(p) for p in q], np.array([k*.45, k*.45, k*.92, k*.92]), [unit(slope[a]), unit(slope[b]), N[b], N[a]])
    if litter:
        crumbs(m, w*1.25, d*1.5, seed)
    return m


def crumbs(m, w, d, seed=0, n=70, z=.006, straw=.6):
    """Straws, splinters and bits of bark and coal trodden about over w by d: 2 triangles a straw, 6 a bit."""
    g = np.random.default_rng([62, seed])
    for _ in range(n):
        p = V(g.normal(0, w*.27), g.normal(0, d*.27), z+g.uniform(0, .012))
        a = g.uniform(0, math.tau)
        u, s = V(math.cos(a), math.sin(a), g.uniform(-.06, .06)), V(-math.sin(a), math.cos(a), 0)
        if g.random() < straw:
            L, r = g.uniform(.035, .12), g.uniform(.0016, .0032)
            q = [p-u*L/2-s*r, p+u*L/2-s*r, p+u*L/2+s*r, p-u*L/2+s*r]
            v = np.asarray(REED.v("bark", [.2, .2, .5, .5]))
            m.quad(REED.mat, *q, [(0, v[0]), (L/2, v[1]), (L/2, v[2]), (0, v[3])], np.array([1., .86, .58])*g.uniform(.6, 1.1))
        else:
            r = g.uniform(.006, .016)
            craft.turned(m, p-Z*z*.6, V(g.uniform(-.5, .5), g.uniform(-.5, .5), 1), [(0, r), (r*.7, r*.7), (r*.9, .002)], WOOD, "beam1", 4, np.array([1., .80, .60])*g.uniform(.2, .8), False)


# ------------------------------------------------------------------------------------------------- net
def knotted(m, P, fine=1.5, col=1., shift=0., across=None):
    """A grid of points worn as knotted net: meshes of 9 cm over `fine`, as many across a closed round as keeps them whole."""
    P = np.asarray(P, float)
    run = np.r_[0, np.linalg.norm(np.diff(P, axis=1), axis=-1).max(0).cumsum()]*fine
    down = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1).cumsum()]*fine
    if across:
        run = np.linspace(0, across/11, P.shape[1])
    m.grid("SrNet", P, np.stack(np.broadcast_arrays(run[None]+shift, down[:, None]+shift), -1), col, True)


def netsack(r=.2, h=.6, seed=0, full=.75, neck=.16, floats=4, col=(1., .94, .82), spread=None):
    """A bag of fine net hung by its neck at z = 0: what is in it (more net, folded, and floats of cork and green glass) has gone to the bottom and pulls it into a pear. spread: [(x, y)] two points its
    mouth is stretched between instead of tied, for a net slung from two hooks."""
    m = Mesh()
    g = np.random.default_rng([63, seed])
    n = 20
    A = np.linspace(0, math.tau, n+1)
    p1, p2 = g.uniform(0, 6.3, 2)
    col = np.asarray(col, float)

    def skin(t, a, k=1.):
        pear = np.interp(t, [0, .06, .2, .45, .68, .84, .94, 1.], [.05, .10, .34, .68, .97, .96, .66, .05])*k
        q = r*pear*(1+.07*math.sin(5*a+p1+3*t)*(1-.4*t)+.06*math.sin(3*a+p2))
        x, y = q*math.cos(a), q*math.sin(a)*.92
        if spread is not None:
            f = max(0., 1-t/.62)**1.3
            s = math.cos(a)
            e = V(*(spread[1] if s > 0 else spread[0]))
            x, y = x*(1-f)+e[0]*abs(s)*f, y*(1-f)+(e[1]*abs(s)+.03*math.sin(a))*f
            return V(x, y, -h*t-.06*f*(1-abs(s)))
        return V(x, y, -neck-h*t)
    T = [0, .05, .12, .22, .34, .46, .58, .70, .80, .88, .95, 1.]
    knotted(m, [[skin(t, a) for a in A] for t in T], col=col, across=max(8, round(math.tau*r*.97*22)))
    for k, (s, c) in enumerate(((.86, .70), (.66, .52))):          # the net that is stowed in it, fold on fold
        lo = 1-full*(1-.2*k)
        knotted(m, [[skin(lo+(1-lo)*t, a, s*(1+.16*math.sin(4*a+k*2+5*t)))+Z*(.03+.02*k) for a in A[::2]] for t in np.linspace(.0, .98, 7)], 1.5, col*c, .37*(k+1), across=max(7, round(math.tau*r*.8*22)))
    for k in range(floats):
        a, q = g.uniform(0, 6.3), r*.45*math.sqrt(g.random())
        p = V(q*math.cos(a), q*math.sin(a), (-neck if spread is None else 0)-h*(1-full*g.uniform(.25, .85)))
        if k % 3 == 2:
            craft.turned(m, p, Z, [(0, .004), (.006, .030), (.030, .052), (.058, .050), (.084, .024), (.090, .004)], GOODS, "glaze" if "glaze" in GOODS.rows else "sack", 10, (.34, .56, .44))
        else:
            f = unit(g.normal(0, 1, 3))
            craft.turned(m, p, f, [(0, .018), (.006, .042), (.050, .046), (.060, .020)], CORK, "all", 9, np.array([.62, .54, .42])*g.uniform(.5, 1.))
    if spread is None:
        craft.rope(m, [V(0, 0, .0), V(.004, 0, -neck*.5), V(0, 0, -neck-h*.05)], .009, REED, sides=5, tail=False, col=.9)
        craft.bind(m, (0, 0, -neck-h*.035), Z, r*.085, 4, REED, .008, sides=7)
    else:
        for e in spread:
            craft.rope(m, [V(*e, .05), V(*e, -.02)], .010, REED, sides=5, tail=False, col=.9)
        craft.rope(m, [V(*spread[0], -.01), V((spread[0][0]+spread[1][0])/2, (spread[0][1]+spread[1][1])/2+.03, -.075), V(*spread[1], -.01)], .009, REED, sides=5, tail=False, col=.9)
    return m


def onions(m, p, n=11, r=.036, seed=0, col=(.98, .78, .56)):
    """A plait of straw from p down with onions tied round it, each with its neck, its ribs and its root. 80 triangles an onion."""
    g = np.random.default_rng([68, seed])
    p = V(*p)
    L = n*r*.62+.05
    craft.rope(m, [p, p+V(.004, 0, -L*.5), p-Z*L], .008, REED, sides=5, tail=False, col=.9)
    for k in range(n):
        a = k*2.4+g.uniform(-.3, .3)
        q = r*g.uniform(.84, 1.16)
        e = V(math.cos(a), math.sin(a), 0)
        root = p-Z*(.035+k*r*.62)
        f = unit(e*.9-Z*g.uniform(.35, .8))
        c = np.asarray(col)*g.uniform(.72, 1.08)*np.array([1., g.uniform(.86, 1.1), g.uniform(.8, 1.1)])
        craft.turned(m, root, f, [(0, q*.10), (q*.42, q*.16), (q*.66, q*.50), (q*.98, q*.90), (q*1.42, q*1.02), (q*1.84, q*.80), (q*2.12, q*.34), (q*2.18, .003)], SKINNED, "horn", 12, c)
    return L


# ------------------------------------------------------------------------------------------------- cloth
SAIL = np.array([.90, .66, .40])


def curtain(w=1., h=1.75, cover=.55, seed=0, col=SAIL, patches=8, rail=True):
    """Old sailcloth on a rail along x at z = 0, gathered to -x: seams between its cloths, patches of other sails sewn on with long stitches, a torn foot, damp and smoke up from it."""
    m = Mesh()
    g = np.random.default_rng([64, seed])
    L, col = w*cover, np.asarray(col, float)
    k = max(3, round(L/.13))
    n = k*6
    ph, amp = g.uniform(0, 6.3, 4), g.uniform(.5, 1.4, k+1)

    def at(u, t, off=0.):
        am = np.interp(u*k, np.arange(k+1), amp)*(.55+.65*t)
        f = lambda q: .036*am*(math.sin(math.tau*k*q+.8*math.sin(5*q+ph[0]))+.28*math.sin(2*math.tau*k*q+2*t+ph[1]))+.02*t*math.sin(4*q+ph[2])
        d = V(-(f(u+.004)-f(u-.004))/.008/L, 1., 0.)
        d /= np.linalg.norm(d)
        return V(-w/2+u*L*(1+.05*t*math.sin(ph[3])), f(u), -.03-h*t*(1-.012*math.sin(7*u+ph[1])*t))-d*off
    T = np.array([0, .03, .12, .26, .42, .58, .74, .87, .96, 1.])
    U = np.linspace(0, 1, n+1)
    P = np.array([[at(u, t) for u in U] for t in T])
    dirt = 1-.42*np.clip((T-.62)/.38, 0, 1)[:, None]*(1+.35*np.sin(U*17+ph[0])*np.sin(U*7+ph[1]))[None]-.12*np.exp(-(T/.08)**2)[:, None]
    blot = 1-.20*np.clip(np.sin(U[None]*9+4*T[:, None]+ph[2])*np.sin(6*T[:, None]-3*U[None]+ph[3]), 0, 1)
    cloths = np.where((U*L/.34).astype(int) % 2, 1., .90)[None]
    drape._lay(m, P, YARN, "linen", col, (0, -1, 0), two=True, shade=dirt*blot*cloths, fine=1.8)
    drape._fray(m, P[-1], -Z, YARN, col*.62, g, .06, out=(0, -1, 0))
    TONE = [np.array(c) for c in ((.66, .36, .20), (1., .92, .72), (.40, .36, .34), (.84, .60, .30), (.52, .28, .20))]
    done = []
    for j in range(patches*12):          # the mends
        u, t, a, b = g.uniform(.12, .88), g.uniform(.08, .88), g.uniform(.05, .10)/L, g.uniform(.08, .17)/h
        if len(done) >= patches or any(abs(u-q[0]) < a+q[2] and abs(t-q[1]) < b+q[3] for q in done):
            continue
        done.append((u, t, a, b))
        sk = g.uniform(-.12, .12)
        Us, Ts = np.linspace(max(0, u-a), min(1, u+a), 8), np.linspace(t-b, min(.985, t+b), 5)
        Q = np.array([[at(x+sk*(y-t)*.3, y, .0055+.002*math.sin(9*x+7*y)) for x in Us] for y in Ts])
        edge = np.ones((5, 8))
        edge[[0, -1]] = edge[:, [0, -1]] = .74
        drape._lay(m, Q, YARN, "sacking" if j % 2 else "linen", TONE[j % 5]*g.uniform(.95, 1.2), (0, -1, 0), shade=edge*(1-.25*max(0, t-.6)))
        for side in range(4):          # long stitches over its edge
            for q in np.linspace(.12, .88, 5 if side % 2 == 0 else 4):
                x, y = (Us[0]+(Us[-1]-Us[0])*q, Ts[0 if side == 0 else -1]) if side % 2 == 0 else (Us[0 if side == 1 else -1], Ts[0]+(Ts[-1]-Ts[0])*q)
                e = .012
                p0, p1 = (at(x, y-e/h, .009), at(x+.004, y+e/h, .009)) if side % 2 == 0 else (at(x-e/L, y, .009), at(x+e/L, y+.003, .009))
                s_ = unit(np.cross(p1-p0, (0, 1, 0)))*.0016
                m.quad(REED.mat, p0-s_, p1-s_, p1+s_, p0+s_, [(0, .52), (.01, .52), (.01, .53), (0, .53)], (.50, .42, .30))
    if rail:
        works.pole(m, (-w/2-.05, 0, 0), (w/2+.05, 0, 0), .016, WOOD, sides=7, col=.7)
    for i in range(k+1):          # lashed to it, a turn at each fold
        p = at(i/k, 0.)
        craft.rope(m, [p*(1, 1, 0)-Z*.045, p*(1, 0, 0)+V(.004, -.020, 0), p*(1, 0, 0)+Z*.019, p*(1, 0, 0)+V(-.004, .020, 0), p*(1, 1, 0)-Z*.045], .0045, REED, sides=4, tail=False, col=.8)
    return m


def _limb(m, A, B, ra, rb, col, g, rows=6, n=10, flat=.42, up=(0, 1, 0), tear=.02):
    """One sleeve or leg that hangs empty: a flat tube from A to B, its mouth open and ragged."""
    A, B = V(*A), V(*B)
    f = unit(B-A)
    y = unit(V(*up)-f*(V(*up) @ f))
    x = np.cross(y, f)
    p = g.uniform(0, 6.3, 3)
    P = np.array([[A+(B-A)*t*(1+(tear*math.sin(3*a+p[2]) if t > .99 else 0))+(x*math.cos(a)*(1+.10*math.sin(7*t+p[0]))+y*math.sin(a)*flat*(1+.5*math.sin(2*a+6*t+p[1])))*(ra+(rb-ra)*t)+y*.012*math.sin(8*t+p[0]) for a in np.linspace(0, math.tau, n+1)] for t in np.linspace(0, 1, rows)])
    drape._lay(m, P, YARN, "linen", col, None, wrap=True, two=False, deep=1.3)
    Q = P[-2:].copy()          # the dark of its mouth
    drape._lay(m, Q-(Q-Q.mean(1, keepdims=True))*.05, YARN, "linen", np.asarray(col)*.35, -Q.mean((0, 1))+Q[0, 0], wrap=True)
    return P


def shirt(m, at, w=.46, h=.56, col=SAIL, seed=0):
    """A shirt hung over a line by its shoulders' middle: a body with its folds, two sleeves that hang, a neck, a torn hem."""
    g = np.random.default_rng([65, seed])
    at, p = V(*at), g.uniform(0, 6.3, 3)
    col = np.asarray(col, float)
    A = np.linspace(0, math.tau, 31)
    T = [0, .05, .14, .28, .46, .64, .82, 1.]

    def body(t, a):
        half = w/2*np.interp(t, [0, .05, .14, .3, 1], [.60, .92, 1., .90, .98])
        y = .034*np.interp(t, [0, .05, .3, 1], [.35, .8, 1.2, 1.5])*math.sin(a)*(1+.3*math.sin(3*a+p[0]))
        fold = .026*(.15+t**.6)*math.sin(11*math.cos(a)+p[1]+2*t)
        return at+V(half*math.cos(a), y+fold, .012-h*t-.022*math.sin(4*math.cos(a)+p[2])*(t > .9)-.030*(1-abs(math.cos(a)))*(t == 0)*0)
    P = np.array([[body(t, a) for a in A] for t in T])
    stain = 1-.25*np.clip((np.array(T)-.5)/.5, 0, 1)[:, None]*(1+.5*np.sin(3*A+p[0]))[None]
    drape._lay(m, P, YARN, "linen", col, None, wrap=True, two=True, deep=1.3, shade=stain)
    drape._fray(m, P[-1], -Z, YARN, col*.7, g, .035)
    for s in (-1, 1):
        _limb(m, at+V(s*w*.47, 0, -.035), at+V(s*(w*.56+g.uniform(0, .04)), g.uniform(-.02, .02), -h*g.uniform(.70, .86)), .062, .046, col*.94, g)


def breeches(m, at, w=.36, h=.62, col=(.42, .46, .50), seed=0):
    """Breeches pegged by their band: a seat with its folds and two legs of unequal hang."""
    g = np.random.default_rng([66, seed])
    at = V(*at)
    col = np.asarray(col, float)
    A = np.linspace(0, math.tau, 25)
    p = g.uniform(0, 6.3, 2)
    P = np.array([[at+V(w/2*(1+.06*t)*math.cos(a), .036*math.sin(a)*(1+.4*math.sin(3*a+p[0]))+.016*math.sin(9*math.cos(a)+p[1]+t), .010-h*.36*t) for a in A] for t in (0, .12, .5, 1.)])
    drape._lay(m, P, YARN, "linen", col, None, wrap=True, two=True, deep=1.3, shade=np.array([.7, 1., 1., .95])[:, None])
    for s in (-1, 1):
        _limb(m, at+V(s*w*.25, 0, -h*.30), at+V(s*(w*.27+g.uniform(0, .03)), g.uniform(-.02, .02), -h*g.uniform(.90, 1.04)), w*.265, w*.19, col*g.uniform(.9, 1.), g, 7)


def clothes(w=1.5, what=("shirt", "breeches", "rag", "shirt"), seed=0, sag=.06):
    """A line along x from z = 0, with somebody's washing on it, pegged."""
    m = Mesh()
    g = np.random.default_rng([67, seed])
    at = lambda t: V((t-.5)*w, 0, -4*sag*t*(1-t))
    craft.rope(m, [at(t) for t in np.linspace(0, 1, 9)], .007, REED, sides=4, tail=False, col=.9)
    dye = [np.array(c) for c in ((1., .74, .44), (.42, .52, .62), (1., .88, .68), (.80, .52, .30), (.62, .36, .28))]
    size = dict(shirt=.56, breeches=.36, rag=.26, sheet=.92)
    gap = (w*.94-sum(size[q] for q in what))/max(1, len(what))
    s = .03*w+gap/2
    for i, q in enumerate(what):
        p = at((s+size[q]/2)/w)
        c = dye[(i+seed) % 5]*g.uniform(.85, 1.05)
        if q == "shirt":
            shirt(m, p, .40, g.uniform(.46, .56), c, seed*7+i)
        elif q == "breeches":
            breeches(m, p, .33, g.uniform(.56, .66), c, seed*7+i)
        elif q == "sheet":
            drape.over(m, p-V(.44, 0, 0), p+V(.44, 0, 0), g.uniform(.62, .80), YARN, c, seed+i, "linen", .012, .85, 5., None, .04)
        else:
            drape.over(m, p-V(.11, 0, 0), p+V(.11, 0, 0), g.uniform(.24, .36), YARN, c, seed+i, "linen", .008, .5, 6., None, .03)
        if q not in ("rag", "sheet"):
            for k in (-1, 1):          # a split peg at each side
                craft.member(m, p+V(k*size[q]*.30, -.004, -.045), p+V(k*size[q]*.30, .0, .030), .012, .016, WOOD, "beam0", arris=0, col=(1., .86, .62))
        s += size[q]+gap
    return m


def awning(w=2.8, l=2.0, high=2.6, fall=.40, seed=0, col=(.66, .60, .49), patches=7, bury=.02, sag=.30):
    """An old sail made fast over a stall: four crooked poles with rails lashed to them, the cloth bellied between its corners by its own weight and last night's rain, pulled to a point and tied at each,
    its front edge hanging in scallops with a torn end, cloths of two tones sewn together, patches of other sails stitched over the worn places. Front to -y, lower by `fall`. 2,600 triangles."""
    m = Mesh()
    g = np.random.default_rng([79, seed])
    x, y = w/2, l/2
    H = {-1: high-fall, 1: high}
    for sx in (-1, 1):
        for sy in (-1, 1):
            lean = g.uniform(-.05, .05, 2)
            h = H[sy]+g.uniform(.10, .26)
            hewn(m, (sx*(x+.05)+lean[0], sy*(y+.03)+lean[1], -bury), (sx*x, sy*y, h), .045, WOOD, sides=6, seed=seed*9+sx+3*sy, taper=.82, steps=3, bow=.008, col=np.array([1., .90, .76])*g.uniform(.66, .95))
            m.solid((sx*x, sy*y, high/2), (.16, .16, high))
            craft.bind(m, (sx*x, sy*y, H[sy]-.03), Z, .046, 4, REED, .0115, col=.8)
    for sy in (-1, 1):
        hewn(m, (-x-.20, sy*(y-.055), H[sy]-.035), (x+.22, sy*(y-.055), H[sy]-.02), .032, WOOD, sides=6, seed=seed+sy+40, col=np.array([1., .90, .76])*.8, taper=.8, bow=.006, steps=3, foot=True)
    nx, ny = 29, 17
    U, T = np.linspace(-1, 1, nx), np.linspace(0, 1, ny)
    ph = g.uniform(0, 6.3, 5)
    e = .045

    def at(u, t, off=0.):          # u across, t from the back edge to the front one
        pull = (1-u*u)*.055*w*(abs(2*t-1)**2)          # edges draw in between the corners
        side = (1-(2*t-1)**2)*.06*w
        X = u*(x-e)-math.copysign(side, u)*abs(u)**3
        Y = (y-e)*(1-2*t)+(pull if t > .5 else -pull)*abs(2*t-1)
        belly = sag*(1-abs(u)**2.4)*(.35+.65*math.sin(math.pi*min(1., t*.95+.02)))
        fold = .016*math.sin(7*u+3.1*t+ph[0])*(1-.5*abs(u))+.011*math.sin(13*u*t+ph[1])+.012*math.sin(9*t+4*u+ph[2])
        rays = .020*math.sin(11*math.atan2(1.02-t, 1.05-abs(u))+ph[3])*max(0., 1-math.hypot(1-abs(u), min(t, 1-t)*1.6)/.9)          # creases that run from each corner
        return V(X, Y, high-.01-fall*t-belly-fold-rays+off)
    P = np.array([[at(u, t) for u in U] for t in T])
    c = np.asarray(col, float)
    widths = np.where((np.arange(nx)//7) % 2, 1., .88)[None]
    damp = 1-.30*np.clip(np.sin(3*U[None]+5*T[:, None]+ph[4])*np.sin(7*T[:, None]-2*U[None]+ph[0]), 0, 1)-.20*np.exp(-((T[:, None]-.6)/.22)**2)*np.exp(-(U[None]/.5)**2)
    drape._lay(m, P, YARN, "linen", c, (0, 0, 1), two=True, shade=widths*damp, fine=1.6)
    F = P[-1]          # the valance: what hangs over the front rail
    d = np.array([.02, .5, 1.])
    drop = .20*(.55+.45*np.abs(np.sin(U*math.pi*2.5+.4)))*(1+.5*(U > .55)*np.sin(U*40))
    G = np.array([[p+V(0, -.030-.030*math.sin(9*u+ph[2])*q, -q*k) for p, u, k in zip(F, U, drop)] for q in d])
    drape._lay(m, G, YARN, "linen", c*.92, (0, -1, 0), two=True, shade=np.array([.8, 1., .8])[:, None]*widths, fine=1.6)
    drape._fray(m, G[-1], -Z, YARN, c*.7, g, .05, out=(0, -1, 0))
    for sx in (-1, 1):          # its four corners, each drawn to its pole with three turns and an end
        for t, sy in ((0., 1), (1., -1)):
            p, q = at(sx, t), V(sx*x, sy*y, H[sy]+.03)
            craft.rope(m, [p, p+(q-p)*.5+Z*.012, q], .009, REED, sides=4, tail=False, col=.8)
            craft.rope(m, [q, q+V(.02*sx, -.03, -.10), q+V(.045*sx, -.035, -g.uniform(.22, .40))], .007, REED, sides=4, tail=True, col=.75)
    TONE = [np.array(a) for a in ((.52, .36, .24), (.80, .74, .62), (.36, .38, .38), (.60, .50, .34), (.44, .28, .20))]
    done = []
    for _ in range(patches*14):
        u, t, a, b = g.uniform(-.8, .8), g.uniform(.10, .90), g.uniform(.10, .24)/w*2, g.uniform(.10, .22)/l
        if len(done) >= patches or any(abs(u-q[0]) < a+q[2] and abs(t-q[1]) < b+q[3] for q in done):
            continue
        done.append((u, t, a, b))
        sk = g.uniform(-.3, .3)
        Us, Ts = np.linspace(u-a, u+a, 7), np.linspace(t-b, t+b, 6)
        Q = np.array([[at(min(1, max(-1, i+sk*(j-t))), min(1, max(0, j)), .010) for i in Us] for j in Ts])
        edge = np.ones((6, 7))
        edge[[0, -1]] = edge[:, [0, -1]] = .70
        drape._lay(m, Q, YARN, "linen", TONE[len(done) % 5]*g.uniform(.8, 1.1), (0, 0, 1), shade=edge, fine=1.6)
        drape._lay(m, Q-Z*.022, YARN, "linen", TONE[len(done) % 5]*.55, (0, 0, -1), shade=edge, fine=1.6)          # it shows below as well, where people stand
        ring = [*Q[0], *Q[1:, -1], *Q[-1, -2::-1], *Q[-2:0:-1, 0]]
        for i in range(0, len(ring), 2):
            p, q = ring[i], ring[(i+1) % len(ring)]
            o = craft.unit(np.cross(q-p, Z))*.012
            craft.rope(m, [(p+q)/2-o, (p+q)/2+Z*.005, (p+q)/2+o], .0028, REED, sides=3, tail=False, col=.5)
    return m


def slungnet(a, b, drop=1.9, sag=.7, seed=0, col=(.62, .54, .42)):
    """A seine hung from two points to dry: gathered where it is held, falling in deep folds between, its foot uneven, its head rope with corks. Fine knotted net in two thicknesses."""
    m = Mesh()
    a, b = np.asarray(a, float), np.asarray(b, float)
    g = np.random.default_rng([80, seed])
    L = np.linalg.norm((b-a)[:2])
    u = craft.unit((b-a)*(1, 1, 0))
    n = np.cross(u, Z)
    ph = g.uniform(0, 6.3, 6)
    k = max(4, round(L*1.3))
    S, T = np.linspace(0, 1, k*6+1), np.array([0, .05, .14, .26, .40, .56, .72, .88, 1.])
    head = lambda s: a+(b-a)*s-Z*sag*4*s*(1-s)*(1+.10*math.sin(7*s+ph[0]))
    for layer in (0, 1):
        def at(s, t):
            deep = .05+.20*t*(1-.3*t)
            f = math.sin(math.tau*k*s+ph[1]+layer*2.+.9*math.sin(5*s+ph[2])+.7*t)+.35*math.sin(math.tau*k*.5*s+ph[3])
            long = drop*(.55+.45*math.sin(math.pi*min(1, max(0, s)))**.6)*(1+.20*math.sin(4.3*s*math.pi+ph[4]+layer)+.07*math.sin(17*s+ph[5]))*(1-.25*layer)
            return head(s)+n*(f*deep+.02*layer)+u*.10*math.sin(3*t+6*s+ph[3])*t-Z*t*long
        G = np.array([[at(s, t) for s in S] for t in T])
        knotted(m, G, 1.0, np.asarray(col)*(1., .70)[layer], .3*layer)
    craft.rope(m, [head(s)+Z*.01 for s in np.linspace(0, 1, 19)], .020, REED, sides=5, tail=False, col=.8)
    for i in range(round(L*2.2)):
        s = (i+.5)/round(L*2.2)
        p, q = head(s-.01), head(s+.01)
        f = craft.unit(q-p)
        craft.turned(m, p-f*.03, f, [(0, .020), (.014, .042), (.085, .042), (.10, .020)], CORK, "all", 7, np.array([1., .72, .46])*g.uniform(.6, 1.))
    return m


# ------------------------------------------------------------------------------------------------- a smith's room
GLEED = embers.stock("SrCoals")          # coals burnt low: red where SrEmber is yellow
BLIND = craft.Stock("SrBlind", dict(cane=(0., 1.)), 1., "fibre")


def lining(m, a, b, z0, z1, out, col=1., seed=0, off=.0):
    """Stitched cane hung down a wall from a to b as seen from inside (out points away from the eye): it bellies between its laths, its ends hang ragged over a rod at each side, and a cane or two has sprung."""
    g = np.random.default_rng([71, abs(int(seed))])
    a, b, o = np.asarray(a, float)[:2], np.asarray(b, float)[:2], V(*np.asarray(out, float)[:2], 0)
    L, H = np.hypot(*(b-a)), z1-z0
    u = V(*((b-a)/L), 0)
    nx, nz = max(3, round(L/.22)+1), max(3, round(H/.34)+1)
    X, T = np.linspace(-.004, L+.004, nx), np.linspace(0, 1, nz)
    p = g.uniform(0, 6.3, 3)
    bow = lambda x, t: .012*math.sin(math.pi*min(max(x/L, 0), 1))*(1+.5*math.sin(5*t+p[0]))+.005*math.sin(7*x+p[1]+4*t)
    G = np.array([[V(*a, z0+H*t)+u*x-o*(off+bow(x, t)) for x in X] for t in T])
    s0, t0 = g.random(2)
    UV = np.array([[(s0+x, t0+H*t) for x in X] for t in T])
    c = np.asarray(col, float)*np.ones(3)*(np.interp(T*H, [0, .18, .5, 3], [.62, .9, 1., 1.])[:, None]*(1+.06*g.uniform(-1, 1, (nz, nx))))[..., None]
    way = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ -o
    m.grid(BLIND.mat, G if way > 0 else G[:, ::-1], UV if way > 0 else UV[:, ::-1], c if way > 0 else c[:, ::-1], True)
    for k in range(round(L*H*5)):          # a cane that has sprung out of its stitches
        x, t, l = g.uniform(0, L), g.uniform(.05, .95), g.uniform(.12, .40)
        e = min(L, x+l)
        craft.rope(m, [V(*a, z0+H*t)+u*x-o*(off+bow(x, t)+.002), V(*a, z0+H*t+g.uniform(-.008, .008))+u*(x+e)/2-o*(off+.022), V(*a, z0+H*t+g.uniform(-.025, .02))+u*e-o*(off+.018+g.uniform(0, .02))], .0034, REED, "bark", sides=3, tail=False, col=np.asarray(col, float)*g.uniform(.6, 1.)*np.array([1., .86, .66]))


def stone(m, p, r, col=.6, seed=0, squash=.7, mat="SrRiver"):
    """A river stone with no corner on it, sooty at its foot. About 110 triangles."""
    g = np.random.default_rng([72, abs(int(seed))])
    f = g.uniform(0, 6.3, 4)
    A, B = np.linspace(0, math.tau, 11), np.linspace(-.42*math.pi, .5*math.pi, 6)
    k = V(1., g.uniform(.74, .95), squash)
    c, s = math.cos(f[3]), math.sin(f[3])
    q = lambda a, b: r*(1+.07*math.sin(2*a+f[0]+b)+.05*math.sin(3*a+f[1])*math.cos(b)+.05*math.sin(3*b+f[2]))
    G = np.array([[q(a, b)*k*V(math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)) for a in A] for b in B])
    G = V(*p)+np.stack([G[..., 0]*c-G[..., 1]*s, G[..., 0]*s+G[..., 1]*c, G[..., 2]], -1)
    uv = np.stack([np.broadcast_to(f[0]+A*r/2, G.shape[:2]), np.broadcast_to((.3+f[1]+B*r/2)[:, None], G.shape[:2])], -1)
    m.grid(mat, G, uv, np.minimum(1, 1.9*np.asarray(col, float))*np.ones(3)*np.interp(B, [-1.3, -.2, .6, 1.6], [.35, .7, 1., 1.05])[:, None, None]*np.ones((6, 11, 1)), True)


def coalbed(m, w, d, z, seed=0, n=90, heat=.55, small=1.):
    """A bed of broken charcoal alight from under: a bowl of embers, and over it pieces that lie every way, red where they touch, grey where they have gone out. 12 triangles a piece."""
    from stock import DARK
    g = np.random.default_rng([73, seed])
    A, K = np.linspace(0, math.tau, 21), (1., .7, .35, .01)
    G = np.array([[V(w/2*k*math.cos(a), d/2*k*math.sin(a), z-.025+.022*(1-k*k)) for a in A] for k in K])
    v = lambda y: np.asarray(GLEED.v("coals", .05+.9*np.abs((y*2.1+.2) % 2-1)))
    hot = np.array([.10, .30, .62, .8])*heat
    m.grid(GLEED.mat, G, np.stack([G[..., 0]*1.6+.3, v(G[..., 1])], -1), hot[:, None, None]*np.array([1., .34, .22])*np.ones((4, 21, 1)), True)
    for i in range(n):
        a, q = g.uniform(0, math.tau), math.sqrt(g.random())*.97
        r = g.uniform(.012, .030)*small
        c = V(w/2*q*math.cos(a), d/2*q*math.sin(a), z+.016*(1-q*q)+g.uniform(-.006, .018))
        t = g.uniform(0, math.tau)
        f = unit(V(math.cos(t), math.sin(t), g.uniform(-.45, .45)))
        x = unit(np.cross(f, V(0, 0, 1)))
        y = np.cross(x, f)
        l = r*g.uniform(1.1, 2.1)
        hull = lambda e, s: [c+f*e*l+(x*sx*g.uniform(.75, 1.1)+y*sy*g.uniform(.6, 1.))*r*s for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        P, Q = hull(-1, .8), hull(1, .8)
        lit = (1-q)*.8+g.uniform(-.35, .35)
        ash = g.random() < .25
        for j in range(4):
            k = (j+1) % 4
            under = j != 2
            if lit > .22 and under:
                e = g.random(2)
                m.quad(GLEED.mat, P[j], Q[j], Q[k], P[k], [(e[0], float(v(e[1]))), (e[0]+.06, float(v(e[1]))), (e[0]+.06, float(v(e[1]+.02))), (e[0], float(v(e[1]+.02)))], np.array([1., .32, .20])*heat*min(1., .25+lit))
            else:
                m.quad("SrRiver", P[j], Q[j], Q[k], P[k], None, np.array([.20, .18, .17])*g.uniform(.8, 1.1) if ash and j == 2 else np.array([.075, .060, .055])*g.uniform(.5, 1.6))
        m.quad("SrRiver", *P, None, .09)
        m.quad("SrRiver", *Q[::-1], None, .09)


def smithfire(w=1.1, d=.85, seed=0):
    """riverside.firebasin's tray and irons, with round river stones in the lee of its rim and a bed of broken charcoal alight in it."""
    import riverside
    was = riverside.boulder, riverside.coals
    laid = []
    try:
        riverside.boulder = lambda m, p, r, s=0, col=.6, squash=.72: laid.append((p, r, s, col))
        riverside.coals = lambda m, *a: None
        m = riverside.firebasin(w, d, seed)
    finally:
        riverside.boulder, riverside.coals = was
    g = np.random.default_rng([74, seed])
    for p, r, s, col in laid:
        stone(m, np.asarray(p)+Z*.02, r*g.uniform(.85, 1.35), np.asarray(col)*(.34, .29, .24), s, .78)
    coalbed(m, w*.66, d*.62, .125, seed, 210, .46, small=.78)
    return m


def kindling(n=13, l=.95, r=.085, seed=0):
    """A ragged bundle stood on its end: branches broken off anyhow, crooked, forked and forked again, some burnt, tied twice with cord."""
    from lite import grown
    m = Mesh()
    g = np.random.default_rng([75, seed])

    def stick(P, q0, q1, S, c, deep):
        P = np.array(P)
        grown.root(m, P, q0, q1, S, "beam0", None, c, seed=int(g.integers(9999)), sides=6 if deep else 4, tip=True)
        for _ in range(int(g.integers(1, 4)) if deep else 0):
            k = int(g.integers(len(P)//2, len(P)-1))
            a, e = g.uniform(0, math.tau), g.uniform(.35, .9)
            d = unit(unit(P[k+1]-P[k])+V(math.cos(a), math.sin(a), 0)*e)
            L = l*g.uniform(.12, .30)
            o = V(*g.normal(0, .12, 2), .10)
            stick([P[k], P[k]+d*L*.5, P[k]+unit(d+o)*L], q0*.5, q1*.6, S, c, False)
    for i in range(n):
        a, q = i*2.4, r*.9*math.sqrt((i+.3)/n)
        foot, k, L = V(q*math.cos(a), q*math.sin(a), 0), g.uniform(1.4, 3.2), l*g.choice([.55, .75, .95, 1.15])*g.uniform(.9, 1.1)
        S = (stock.CHAR, stock.SEAR, WOOD, stock.SEAR)[i % 4]
        bend = g.normal(0, .018, (6, 2))
        bend[0] = 0
        P = [foot*(1+(k-1)*t**1.6)+V(*bend[j], L*t) for j, t in enumerate(np.linspace(0, 1, 6))]
        stick(P, g.uniform(.010, .019), .004, S, np.array([.95, .80, .64])*g.uniform(.55, 1.05), True)
    for z, e in ((.25, 1.05), (.47, 1.22)):
        craft.bind(m, (0, 0, l*z), Z, r*e, 3, REED, .0075, sides=10, col=.75)
    m.solid((0, 0, l*.4), (2*r, 2*r, l*.8))
    return m


def links(m, path, link=.095, bar=.0112, col=(.30, .24, .22), stuff=None):
    """A chain of forged links along a path, each a long ring of eight by five sides set square to the next: fine and round where it is looked at from a step away. 80 triangles a link."""
    stuff = stuff or stock.IRON
    P = np.asarray(path, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(1, round(s[-1]/(link*.70)))
    at = lambda q: np.array([np.interp(q, s, P[:, i]) for i in range(3)])
    A, B = np.linspace(0, math.tau, 9), np.linspace(0, math.tau, 6)
    v = np.asarray(stuff.v("bar", .2+.6*np.abs(np.linspace(-1, 1, 6))))
    for i in range(n):
        q = (i+.5)*s[-1]/n
        c = at(q)
        f, x, y = craft.frame(c, c+unit(at(min(s[-1], q+.03))-at(max(0, q-.03))))
        x, y = (x+y, y-x) if i % 2 else (x-y, x+y)
        x, y = unit(x), unit(y)
        G = []
        for a in A:          # an oval ring: two long sides, two round ends
            mid = f*(math.copysign(min(1., abs(math.cos(a))*1.25), math.cos(a))*(link/2-bar))+x*math.sin(a)*link*.30
            o = unit(f*math.cos(a)*.8+x*math.sin(a))
            G.append([c+mid+(o*math.cos(b)+y*math.sin(b))*bar*(.9 if abs(math.sin(a)) > .5 else 1.05) for b in B])
        G[-1] = G[0]
        m.grid(stuff.mat, np.array(G), np.stack(np.broadcast_arrays((A*link*.5/stuff.metres+i*.13)[:, None], v[None]), -1), np.asarray(col, float)*(.85+.3*((i*7) % 5)/4), True, flip=True)


def quench(r=.27, h=.34, seed=0):
    """A half cask full of water: staves with a dark joint between, two rusty hoops, a worn rim, the water a hand under it."""
    m = Mesh()
    g = np.random.default_rng([76, seed])
    n, k = 15, 3
    rad = lambda z: r*(.84+.20*math.sin(math.pi*(.12+.55*z/h)))
    A = np.linspace(0, math.tau, n*k+1)
    Zo = (0., h*.33, h*.66, h)
    for i in range(n):
        a = A[i*k:i*k+k+1]
        row = works.BOARDS[(i*3) % 4]
        t, dz, u0 = g.uniform(.72, 1.15)*np.array([1., .82, .62]), g.uniform(-.006, .007), g.random()
        v = [float(WOOD.v(row, .06+.88*j/k)) for j in range(k+1)]
        rim = lambda z, e=0.: [V((rad(z)+e-(.004 if j in (0, k) else 0))*math.cos(q), (rad(z)+e-(.004 if j in (0, k) else 0))*math.sin(q), z+(dz if z == h else 0)) for j, q in enumerate(a)]
        edge = np.array([.40, 1., 1., .40])[:, None]*t
        m.grid(WOOD.mat, np.array([rim(z) for z in Zo]), np.array([[(u0+z/2, q) for q in v] for z in Zo]), np.stack([edge*c for c in (.45, .8, .95, 1.05)]), True)
        m.grid(WOOD.mat, np.array([rim(h), rim(h, -.024)]), np.array([[(u0+z/2, q) for q in v] for z in (h, h+.024)]), np.stack([edge*1.1]*2), True)
        m.grid(WOOD.mat, np.array([rim(h, -.024), rim(h*.66, -.024)]), np.array([[(u0+z/2, q) for q in v] for z in (h, h*.66)]), np.stack([edge*.7, edge*.3]), True)
    for z in (.20, .74):
        q = rad(h*z)
        craft.turned(m, V(0, 0, h*z-.016), Z, [(0, q-.001), (.002, q+.0055), (.030, q+.0065), (.032, q-.001)], RUSTY, "strap", sides=30, col=(.62, .52, .46), cap=False)
    B = np.linspace(0, math.tau, 25)
    w = h*.80
    G = np.array([[V(q*(rad(w)-.022)*math.cos(a), q*(rad(w)-.022)*math.sin(a), w+.0025*math.sin(5*a+6*q)*(q > .1)) for a in B] for q in (1., .62, .28, .001)])
    m.grid("SrGlass", G, np.broadcast_to(np.array([.5, .2995]), (4, 25, 2)), np.array([.030, .045, .042])*np.array([.55, .9, 1.25, 1.1])[:, None, None]*(1+.35*np.sin(3*B+1))[None, :, None]*np.ones((4, 25, 3)), True)
    m.solid((0, 0, h/2), (1.7*r, 1.7*r, h))
    return m


def bedding(l=1.94, w=.86, col=(.40, .09, .05), seed=0, pushed=.7, tick=(.64, .52, .34), sheet=(.72, .66, .55), boards=0.):
    """A bed made up whole, for a bunk's boards (z = 0) or its own low boards on the floor: a tick of straw that bulges and shows its stitched edge, a pillow with a head's hollow in it, a blanket over
    `pushed` of it from the foot, turned back. Nothing lies in anything else. Head at +x."""
    m = Mesh()
    g = np.random.default_rng([78, seed])
    if boards:
        cover.boards(m, (-l/2-.04, -w/2-.03), (1, 0), (0, 1), l+.08, w+.06, boards, stock.DARK, wide=.19, thick=.035, seed=seed, col=.95)
        for x in (-l/2+.10, 0, l/2-.10):
            craft.member(m, (x, -w/2-.02, boards/2-.02), (x, w/2+.02, boards/2-.02), .09, boards-.036, stock.DARK, "beam1", arris=.006, col=.8)
        for y in (-w/2-.035, w/2+.035):
            craft.member(m, (-l/2-.05, y, boards-.055), (l/2+.05, y, boards-.055), .04, .13, stock.DARK, "beam0", arris=.006, col=.9)
        m.solid((0, 0, boards/2), (l+.1, w+.1, boards))
    drape.bed(m, (0, 0, boards), l, w, YARN, np.asarray(col), np.asarray(sheet), np.asarray(tick), 0., .13 if not boards else .10, .135, seed, part=pushed)
    for y in (-1, 1):          # the tick's edge, sewn over with twine where no blanket hides it
        for x in np.arange(-l/2+l*pushed+.06, l/2-.06, .085):
            q = V(x, y*(w/2+.004), boards+.075)
            craft.rope(m, [q+V(-.010, -y*.004, .022), q+V(.010, -y*.004, -.022)], .0035, REED, sides=3, tail=False, col=.7)
    return m


def apron(w=.46, h=.86, col=(.34, .17, .095), seed=0):
    """A smith's leather apron on a nail: a bib, a skirt that has taken the shape of him, straps, a scorched hem."""
    m = Mesh()
    g = np.random.default_rng([77, seed])
    T = [0, .08, .20, .30, .36, .50, .68, .86, 1.]
    half = [.30, .36, .42, .60, .86, .96, 1., .97, .92]
    S = np.linspace(-1, 1, 17)
    p = g.uniform(0, 6.3, 3)
    col = np.asarray(col, float)
    P = np.array([[V(s*w/2*q*(1-.06*math.sin(3*t+p[0])), -.030-.030*t-.046*t*math.sin(5.2*s+p[1]+1.5*t)-.016*math.sin(9*s+p[2]+2*t)*t, -.14-h*t-.018*math.sin(4*s+p[2])*(t == 1)-.012*abs(s)*(t == 0)) for s in S] for t, q in zip(T, half)])
    shade = np.array([1., 1., .95, .9, 1., 1., .92, .74, .42])[:, None]*(1+.10*np.sin(4*S+p[0])+.30*np.cos(5.2*S+p[1]))[None]
    uv = np.stack([P[..., 0]/4+.3, np.broadcast_to(np.asarray(SKINNED.v("scraped", np.linspace(.1, .8, len(T))))[:, None], P.shape[:2])], -1)
    c = np.clip(col*shade[..., None], 0, 1)
    m.grid(SKINNED.mat, P, uv, c, True)
    m.grid(SKINNED.mat, (P+V(0, .005, 0))[:, ::-1], uv[:, ::-1], c[:, ::-1]*.6, True)
    for e in (P[:, 0], P[:, -1], P[0]):          # a turned edge, sewn
        craft.rope(m, list(e), .0055, SKINNED, "scraped", sides=4, tail=False, col=col*.62)
    for s in (0, -1):
        craft.rope(m, [P[0, s], V(P[0, s, 0]*.5, -.022, -.05), V(0, -.018, .0)], .006, SKINNED, "scraped", sides=4, tail=False, col=col*.7)
        craft.rope(m, [P[4, s], P[4, s]+V(.03*(1 if s else -1), -.01, -.12), P[4, s]+V(.01*(1 if s else -1), -.02, -.34)], .005, SKINNED, "scraped", sides=4, tail=False, col=col*.7)
    craft.pin(m, V(0, .01, .0), V(0, -.045, .006), .006, RUSTY, "bar")
    return m


# ------------------------------------------------------------------------------------------------- paint
def flakes(m, G, strip=0, col=1., u0=0.):
    """Old paint over a grid of points [2, n] laid a hair over a plank, foot row first: one strip of SrFlake, which is four planks high."""
    G = np.asarray(G, float)
    s = np.r_[0, np.linalg.norm(np.diff(G[0], axis=0), axis=1).cumsum()]/2+u0
    v = 1-(np.array([strip+.985, strip+.015]) % 4.0001)/4
    m.grid("SrFlake", G, np.stack(np.broadcast_arrays(s[None], v[:, None]), -1), col, True)
