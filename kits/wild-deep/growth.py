"""What grows and gathers in the deep: roots, creepers, glowing caps, dripstone, crystal, fallen stone, and what beasts leave. Every call adds to a Mesh M in metres.

H is the carved Hollow (kits/core/lite/hollow.py) after its cut: H.roof, H.drop and H.snap say where the rock is, so nothing hangs in the air. R is a random.Random: another seed, another plant."""
import functools
import math

import numpy as np

from stock import BARK, BLEACHED, BURN, COVER, CRYSTAL, DRIFT, FEATHER, FLOW, GLASS, GROW, HIDE, JUNGLE, LEAF, MOSS, SHELL, cells, ease, unit
from lite import craft, mesh
import paint

UP = np.array([0., 0., 1.])


def smooth(P, n):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1)+1e-6)]
    return CubicSpline(d, P, bc_type="natural")(np.linspace(0, d[-1], n)) if len(P) > 2 else P[0]+(P[-1]-P[0])*np.linspace(0, 1, n)[:, None]


def frames(P):
    """Two directions across a path at each of its points, turning no more than they must."""
    T = unit(np.gradient(P, axis=0))
    x = np.cross(T[0], UP if abs(T[0][2]) < .9 else (1., 0, 0))
    A = []
    for t in T:
        x = unit(x-t*(x@t))
        A.append(x)
    A = np.array(A)
    return A, np.cross(T, A)


def tube(M, mat, P, r, sides=6, tile=None, col=1., turn=0., flat=1., row=None, squash=None):
    """Round along a path. The picture runs along it. row: (top, foot) of a sheet of rows, laid along the whole length."""
    P = np.asarray(P, float)
    r = np.broadcast_to(np.asarray(r, float), len(P))
    A, B = frames(P)
    a = np.linspace(0, math.tau, sides+1)+turn
    Q = P[:, None]+(A[:, None]*np.cos(a)[None, :, None]+B[:, None]*np.sin(a)[None, :, None]*flat)*r[:, None, None]
    t = tile or mesh.TILE[mat]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    round_ = max(1, round(math.tau*float(r.max())/t*2))/2*np.linspace(0, 1, sides+1)
    UV = np.stack(np.broadcast_arrays(round_[None], (s/t)[:, None]) if row is None else np.broadcast_arrays(np.linspace(0, .5, sides+1)[None], 1-(row[0]+(row[1]-row[0])*(s/s[-1]))[:, None]), -1)
    c = np.asarray(col, float)
    c = c if c.ndim < 2 else np.repeat(c[:, None], sides+1, 1)
    M.grid(mat, Q, UV, c, True, flip=np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0])@(Q[0, 0]-P[0]) < 0)


def card(M, mat, a, b, down, cell, col=1., bow=.0, cut=1.):
    """A cut-out picture from edge a-b along down, bent by bow. cell: (u0, v0, u1, v1) from the sheet's top left."""
    a, b, down = (np.asarray(v, float) for v in (a, b, down))
    n = unit(np.cross(b-a, down))
    u0, v0, u1, v1 = cell
    k = np.array([0, .5, 1.])
    P = np.stack([np.stack([a+down*q*cut+n*bow*4*q*(1-q)*np.linalg.norm(down), b+down*q*cut+n*bow*4*q*(1-q)*np.linalg.norm(down)]) for q in k])
    UV = np.stack([np.stack([(u0, 1-(v0+(v1-v0)*q*cut)), (u1, 1-(v0+(v1-v0)*q*cut))]) for q in k])
    M.grid(mat, P, UV, np.asarray(col, float), True)


# ---------------------------------------------------------------- roots and leaves
def root(M, P, r0, r1, R, sides=6, n=None, col=1.):
    """One root along points, thick at its start, knotted."""
    L = np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum()
    n = n or max(4, int(L/.7)+2)
    Q = smooth(P, n)
    t = np.linspace(0, 1, n)
    r = (r0+(r1-r0)*t**.8)*(1+np.array([R.uniform(-.14, .16) for _ in range(n)]))
    tone = col*np.array([R.uniform(.72, 1.05) for _ in range(n)])
    tube(M, BARK, Q, r, sides, col=np.stack([tone]*3, -1), turn=R.uniform(0, 6))


def rootfall(M, H, at, R, n=11, thick=.17, spread=1.1, reach=1., splay=1.8, floor=None, up=.5, top=None):
    """Roots that have come through a roof and hang down together, twisted round one another; the longest reach the floor and run out over it. at: a point in the air under the roof.
    reach: the share of them that find the floor. floor: its height, where the water or a ledge is meant and not what lies below. top: its head, where it hangs from a rim under the open sky."""
    top = top or H.roof(at)
    low = floor if floor is not None else H.drop(at)
    if top is None or low is None:
        return
    x, y = at[0], at[1]
    turn, tight = R.choice((-1, 1))*R.uniform(.5, 1.1), R.uniform(.28, .5)
    for i in range(n):
        a = math.tau*i/n+R.uniform(-.3, .3)
        q, r = spread*R.uniform(.35, 1.1), thick*R.choice((1., .8, .6, .45, .35))
        land = R.random() < reach
        z1 = low if land else low+(top-low)*R.uniform(.15, .75)
        Z = np.linspace(top+up, z1, 7)
        k = np.linspace(0, 1, 7)
        rad = q*(1-k*(1-tight))*(1+.12*np.sin(k*7+i))
        P = [(x+rad[j]*math.cos(a+turn*k[j]*3), y+rad[j]*math.sin(a+turn*k[j]*3), Z[j]) for j in range(7)]
        if land:
            b, s = a+turn*3+R.uniform(-.4, .4), splay*R.uniform(.5, 1.25)
            for f in (.45, 1.):
                p = np.array([P[-1][0]+0, P[-1][1]+0, 0])+np.array([math.cos(b)*s*f*.8, math.sin(b)*s*f*.8, 0])
                z = H.drop((p[0], p[1], low+1.2), 4.) if floor is None else floor
                P.append((p[0], p[1], (low if z is None else z)+(r*.25 if f < 1 else -r*.5)))
        root(M, P, r, r*(.5 if land else .18), R, 6 if r > .1 else 5)
    c = cells()["beard"]
    for _ in range(n//2 if thick > .1 else 0):                           # hair roots
        a, z, w = R.uniform(0, 6.28), R.uniform(low+(top-low)*.35, top-.2), R.uniform(.35, .7)
        p = np.array([x+spread*.6*math.cos(a), y+spread*.6*math.sin(a), z])
        e = np.array([-math.sin(a), math.cos(a), 0])*w/2
        card(M, LEAF, p-e, p+e, (0, 0, -R.uniform(.7, 1.6)), c, np.array([.62, .48, .34])*R.uniform(.7, 1.), .05)


def crawl(M, H, start, heading, length, r, R, fall=.5, wander=.5, forks=1, end=.3):
    """A root that keeps to the rock: from start along heading, drawn down by `fall`, forking."""
    p, d, P = H.snap(start, r*.35), unit(heading), []
    n = max(4, int(length/.55))
    for i in range(n):
        P.append(p)
        o = H.out_(p)
        d = unit(d+np.array([R.gauss(0, wander)*.5, R.gauss(0, wander)*.5, R.gauss(0, wander)*.35-fall*.35]))
        d = unit(d-o*(d@o))
        p = H.snap(p+d*.55, r*(.35-.45*(i/n)))
        if forks and i > 1 and R.random() < .22:
            forks -= 1
            crawl(M, H, p, unit(d+np.cross(o, d)*R.choice((-1, 1))*.9), length*(1-i/n)*.8, r*.6, R, fall, wander, 0, end)
    root(M, P, r, r*end, R, 5 if r < .12 else 6, n=n)


def creeper(M, at, R, kind="curtain", wide=1.2, long=2.4, away=None, lift=.05):
    """Leaves hanging from a lip or a roof: three cards deep. away: the way from the rock into the air, level."""
    c = cells()
    for i in range(3):
        a = R.uniform(0, math.pi) if away is None else math.atan2(away[1], away[0])+math.pi/2+R.uniform(-.35, .35)
        e = np.array([math.cos(a), math.sin(a), 0])*wide*R.uniform(.38, .6)
        p = np.asarray(at, float)+(np.zeros(3) if away is None else np.asarray(away, float)*(lift+.10*i))+np.array([R.uniform(-.25, .25)*wide*abs(math.cos(a)), R.uniform(-.25, .25)*wide*abs(math.sin(a)), R.uniform(-.1, .1)])
        card(M, LEAF, p-e, p+e, (0, 0, -long*R.uniform(.6, 1.1)), c[R.choice((kind, "ivy" if kind == "curtain" else kind))], (.52+.20*i)*R.uniform(.85, 1.1), R.uniform(.02, .08))


def mosslocks(M, points, R, long=(.4, 1.2)):
    from lite import cover
    cover.moss(M, points, MOSS, seed=R.randrange(9999), long=long)


# ---------------------------------------------------------------- what glows
def _row(k):
    a, b = paint.GROWS[k]
    return a+.006, b-.006


def cap(M, at, h, r, R, lean=.12, sides=11, col=1.):
    """A glowing cap on its stem, as tall as h: a child's height or a man's."""
    at = np.asarray(at, float)
    a = R.uniform(0, 6.28)
    top = at+np.array([math.cos(a)*lean*h, math.sin(a)*lean*h, h*.86])
    P = smooth([at-(0, 0, .08*h), at+(top-at)*.45+np.array([math.cos(a), math.sin(a), 0])*lean*h*-.25, top+(0, 0, .03*h)], 5)
    s = max(.025, r*.13)
    tube(M, GROW, P, [s*1.9, s*1.15, s*.9, s*.95, s*1.3], 6, row=_row("stem")[::-1], col=col*.9)
    t = unit(P[-1]-P[-2]+(0, 0, 1.2))
    x = unit(np.cross(t, (0, 1, 0)))
    y = np.cross(t, x)
    A = np.linspace(0, math.tau, sides+1)
    wob = np.array([1+R.uniform(-.05, .05) for _ in range(sides)]+[0])
    wob[-1] = wob[0]
    bell = R.uniform(.55, 1.05)
    for row, prof in (("cap", ((.02, .52), (.38, .47), (.70, .33), (.91, .12), (1., -.06))), ("gill", ((1., -.06), (.90, .02), (.5, .14), (.12, .12)))):
        v0, v1 = _row(row)
        n = len(prof)
        G = np.array([[P[-1]+(x*math.cos(q)+y*math.sin(q))*r*f*(1+(w-1)*f)+t*r*z*bell for q, w in zip(A, wob)] for f, z in prof])
        UV = np.array([[(q/math.tau*2*max(.25, round(r*2)/2), 1-(v0+(v1-v0)*(i/(n-1) if row == "cap" else 1-i/(n-1)))) for q in A] for i in range(n)])
        o = P[-1]-t*r*.2
        k = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])@(G[1, 0]-o)*(1 if row == "cap" else -1)
        M.grid(GROW, G, UV, col, True, flip=k < 0)


def caps(M, H, at, R, n=7, tall=(.35, 1.7), spread=1.1, col=1.):
    """A family of them on the floor about a point, the tallest in the middle. Returns where the light stands."""
    best = None
    for i in range(n):
        q = spread*(i/n)**.7
        a = i*2.4+R.uniform(-.4, .4)
        p = (at[0]+q*math.cos(a), at[1]+q*math.sin(a), at[2]+.8)
        z = H.drop(p, 5.) if H is not None else at[2]
        if z is None:
            continue
        h = tall[0]+(tall[1]-tall[0])*(1-i/n)**1.6*R.uniform(.8, 1.05)
        cap(M, (p[0], p[1], z), h, h*R.uniform(.30, .44), R, R.uniform(.05, .22), 11 if h > .8 else 8 if h > .4 else 6, col*R.uniform(.85, 1.))
        best = best or (round(p[0], 2), round(p[1], 2), round(z+h*.7, 2))
    return best


def shelves(M, H, at, R, n=6, wide=.55, step=.34):
    """Orange shelf fungus up a wall: at is near the wall."""
    p = H.snap(at, 0.)
    for i in range(n):
        q = H.snap(p+np.array([R.uniform(-.3, .3), R.uniform(-.3, .3), i*step*R.uniform(.8, 1.2)]), 0.)
        o = H.out_(q)*(1, 1, 0)
        if np.linalg.norm(o) < .3:
            continue
        o = unit(o)
        s = np.array([-o[1], o[0], 0])
        w = wide*R.uniform(.5, 1.15)*(1-.05*i)
        A = np.linspace(-1.45, 1.45, 8)
        for row, z, up in (("shelf", 0., 1), ("gill", -.07, -1)):
            v0, v1 = _row(row)
            G = np.array([[q-o*.10+(o*math.cos(a)*(1.15+.08*math.sin(a*5+i))+s*math.sin(a))*w*f+UP*(z*w*(1.6-f)+.10*w*f+.05*w*math.sin(a*3+i)*f) for a in A] for f in (.02, .55, .93, 1.)])
            UV = np.array([[(a*.18+i*.3, 1-(v0+(v1-v0)*f)) for a in A] for f in (.02, .55, .93, 1.)])
            M.grid(GROW, G, UV, (np.array([1., .45, .2])*.5 if up < 0 else 1.), True, flip=np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2]*up < 0)


def sprouts(M, H, at, R, n=22, spread=1.2, tall=(.05, .2)):
    """Tiny caps in a drift, on whatever slope is there."""
    v0, v1 = _row("cap")
    w0, w1 = _row("stem")
    for _ in range(n):
        a, q = R.uniform(0, 6.28), spread*R.random()**.7
        p = H.snap((at[0]+q*math.cos(a), at[1]+q*math.sin(a), at[2]+R.uniform(-.3, .3)*spread), 0.)
        o = unit(H.out_(p)+UP*1.2)
        h = R.uniform(*tall)
        r = h*R.uniform(.3, .5)
        x = unit(np.cross(o, (.3, .9, .1)))
        y = np.cross(o, x)
        for k in range(5):
            b, c = math.tau*k/5, math.tau*(k+1)/5
            e, f = x*math.cos(b)+y*math.sin(b), x*math.cos(c)+y*math.sin(c)
            M.tris(GROW, [[p+o*h*1.25, p+o*h*.8+e*r, p+o*h*.8+f*r]], [[(.1, 1-v0), (k*.05, 1-v1), (k*.05+.05, 1-v1)]], 1.)
        for k in range(3):
            b, c = math.tau*k/3, math.tau*(k+1)/3
            e, f = (x*math.cos(b)+y*math.sin(b))*r*.18, (x*math.cos(c)+y*math.sin(c))*r*.18
            M.quad(GROW, p+e-o*.02, p+f-o*.02, p+f+o*h, p+e+o*h, [(0, 1-w1), (.05, 1-w1), (.05, 1-w0), (0, 1-w0)], .8)


def egg(M, at, h, R, lit=True, sides=12, tip=.25):
    """A wamasu's egg, alive with sparks or gone dark."""
    v0, v1 = _row("egg" if lit else "dead")
    a, u = R.uniform(0, 6.28), R.random()
    t = unit(np.array([math.cos(a)*tip, math.sin(a)*tip, 1.]))
    x = unit(np.cross(t, (0, 1., .1)))
    y = np.cross(t, x)
    k = np.linspace(0, 1, 9)
    k = .5-.5*np.cos(np.pi*k)
    rad = np.sqrt(np.clip(1-(2*k-1)**2, 0, 1))*(1.10-.26*k)*.37*h
    A = np.linspace(0, math.tau, sides+1)
    G = np.array([[np.asarray(at, float)+t*(q-.10)*h+(x*math.cos(b)+y*math.sin(b))*max(r, 1e-3) for b in A] for q, r in zip(k, rad)])
    UV = np.array([[(u+b/math.tau*2.*round(max(h, .5)*2)/2, 1-(v0+(v1-v0)*(1-q))) for b in A] for q in k])
    M.grid(GROW, G, UV, np.array([1., 1., 1.])*(1 if lit else .75), True, flip=False)


# ---------------------------------------------------------------- what water lays down
def icicles(M, H, at, R, n=9, spread=1.4, long=(.4, 2.2), foot=False):
    """A family of dripstone hung from the roof over a point; foot: and what has grown up under the longest."""
    for i in range(n):
        a, q = R.uniform(0, 6.28), spread*R.random()**.6
        p = (at[0]+q*math.cos(a), at[1]+q*math.sin(a), at[2])
        z = H.roof(p)
        if z is None:
            continue
        L = long[0]+(long[1]-long[0])*R.random()**2*(1-q/spread*.6)
        r = .06+.11*L*R.uniform(.7, 1.2)
        k = np.array([0, .18, .5, .82, 1.])
        P = np.column_stack((p[0]+.04*L*np.sin(k*3+i), np.full(5, p[1]), z+.25-k*(L+.25)))
        tube(M, FLOW, P, r*np.array([1.5, .95, .55, .26, .02]), 7, tile=3., col=np.stack([np.linspace(.8, 1.1, 5)]*3, -1))
        if foot and L > long[1]*.45:
            f = H.drop(p)
            if f is not None and f > z-12:
                h = L*R.uniform(.35, .7)
                tube(M, FLOW, np.column_stack((np.full(4, p[0]), np.full(4, p[1]), f-.1+h*np.array([0, .3, .75, 1.]))), r*np.array([2.1, 1.3, .8, .05]), 7, tile=3.)


def drapery(M, H, a, b, R, drop=1.6, folds=5):
    """A curtain of stone from one point under the roof to another: a folded sheet, thin at its lower edge, striped."""
    n = folds*4+1
    a, b = np.asarray(a, float), np.asarray(b, float)
    s = unit(np.cross(b-a, UP))
    t = np.linspace(0, 1, n)
    w = np.sin(t*folds*math.tau/2*2)*.16*np.minimum(1, 8*np.minimum(t, 1-t)+.2)
    top = []
    for i in range(n):
        p = a+(b-a)*t[i]
        z = H.roof(p)
        top.append((*(p+s*w[i]*.3)[:2], (z if z is not None else p[2])+.15))
    top = np.array(top)
    mid = np.median(top[:, 2])
    top[:, 2] = np.where(np.abs(top[:, 2]-mid) > 1.2, mid, top[:, 2])
    L = drop*(.35+.65*np.sin(np.pi*t)**.6)*(1+.12*np.sin(t*folds*math.tau+1))
    k = np.array([0, .3, .7, 1.])
    G = np.array([[top[i]+s*w[i]*(.3+.9*q)*1.4-UP*L[i]*q for i in range(n)] for q in k])
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(top, axis=0), axis=1))]
    UV = np.array([[(run[i]/3., -L[i]*q/3.) for i in range(n)] for q in k])
    for d in (.035, -.035):
        g = G+s*d*np.array([1.6, 1.2, .7, .15])[:, None, None]
        M.grid(FLOW, g, UV, np.linspace(.75, 1.15, 4)[:, None, None]*np.ones((4, n, 3)), True, flip=np.cross(g[0, 1]-g[0, 0], g[1, 0]-g[0, 0])@(s*d) < 0)


def stones(M, spots, R, mat=JUNGLE, col=.85, sink=.16):
    """Broken stone, each a sharp-cornered lump of its own. spots: (x, y, z of the ground, size)."""
    from scipy.spatial import ConvexHull
    g = np.random.default_rng(R.randrange(99999))
    for x, y, z, s in spots:
        P = unit(g.normal(0, 1, (10, 3)))*g.uniform(.75, 1.05, (10, 1))*s*.5*np.array([1.15, .9, .66])
        C = ConvexHull(P)
        a = g.uniform(0, 6.28)
        c_, s_ = math.cos(a), math.sin(a)
        T = P[C.simplices]
        n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
        w = (n*C.equations[:, :3]).sum(1) < 0
        T[w] = T[w][:, ::-1]
        Q = np.stack([T[..., 0]*c_-T[..., 1]*s_+x, T[..., 0]*s_+T[..., 1]*c_+y, T[..., 2]+z+s*sink], -1)
        k = np.abs(np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])).argmax(1)
        ij = np.array([(1, 2), (0, 2), (0, 1)])[k]
        uv = np.stack([np.take_along_axis(Q, np.repeat(ij[:, None, i:i+1], 3, 1), 2)[..., 0] for i in (0, 1)], -1)/2.2+g.random(2)
        c = g.uniform(.8, 1.15)*np.clip(.55+.6*(Q[..., 2]-z)/max(s*.5, .01), .35, 1.1)
        M.tris(mat, Q, uv, np.clip(c[..., None]*np.asarray(col, float)*np.ones(3), 0, 1))
        if s > .55:
            M.hull(np.unique(Q.reshape(-1, 3).round(3), axis=0))


def talus(M, V, R, n=120, size=(.12, .7), mat=JUNGLE, col=.85, where=None):
    """Loose stone where walls meet floors, thickest in the corners. V: the cut surface (Skin)."""
    ok = (V.up < .75) & (V.N[:, 2] > .35) & (V.N[:, 2] < .93)
    if where is not None:
        ok &= where(V.V)
    k = np.flatnonzero(ok)
    if not len(k):
        return
    stones(M, [(*(V.V[i]+(R.uniform(-.4, .4), R.uniform(-.4, .4), 0)), size[0]+(size[1]-size[0])*R.random()**3) for i in R.choices(list(k), k=n)], R, mat, col)


# ---------------------------------------------------------------- crystal and black glass
def blade(M, at, way, L, r, R, col, sides=6):
    """One crystal: a prism with a cut point."""
    at, way = np.asarray(at, float), unit(way)
    x = unit(np.cross(way, (.31, .87, .2)))
    y = np.cross(way, x)
    q = [(math.tau*i/sides+R.uniform(-.18, .18), R.uniform(.8, 1.12)) for i in range(sides)]
    ring = lambda s, k: [at+way*s+(x*math.cos(a)+y*math.sin(a))*r*w*k for a, w in q]
    A, B = ring(-.12*L, .92), ring(L*R.uniform(.70, .84), 1.)
    tip = at+way*L+(x*R.uniform(-.3, .3)+y*R.uniform(-.3, .3))*r
    u, c = R.random(), np.asarray(col, float)
    for i in range(sides):
        j = (i+1) % sides
        f = R.uniform(.72, 1.1)
        M.quad(CRYSTAL, A[i], A[j], B[j], B[i], [(u+i*.17, 0), (u+i*.17+.15, 0), (u+i*.17+.15, L/1.5), (u+i*.17, L/1.5)], np.clip(np.stack([c*f*.45, c*f*.45, c*f, c*f]), 0, 1))
        M.tris(CRYSTAL, [[B[i], B[j], tip]], [[(u+i*.17, 0), (u+i*.17+.15, 0), (u+i*.17+.07, .3)]], np.clip(c*f*1.15, 0, 1))


def crystals(M, H, at, R, col=(.35, .6, 1.), n=9, tall=(.25, 1.3), spread=.7, out=None):
    """A cluster growing from floor, wall or roof about a point, fanned out."""
    p = H.snap(at, -.02)
    o = H.out_(p) if out is None else unit(out)
    x = unit(np.cross(o, (.2, .3, .93)))
    y = np.cross(o, x)
    for i in range(n):
        q, a = spread*(i/n)**.7, i*2.4+R.uniform(-.3, .3)
        s = x*math.cos(a)+y*math.sin(a)
        L = tall[0]+(tall[1]-tall[0])*(1-i/n)**1.5*R.uniform(.8, 1.1)
        blade(M, H.snap(p+s*q, -.04), o+s*(.15+.8*i/n)*R.uniform(.6, 1.2), L, .05+.11*L, R, np.asarray(col)*R.uniform(.75, 1.15), 6 if L > .5 else 5)


def crust(M, V, R, col, n=160, size=(.05, .28), where=None, beds=9, wide=.55):
    """Small crystal in a crust over rock, in `beds` patches that thin out at their edges: points standing off its faces. where(points) picks the ground."""
    k = np.flatnonzero(where(V.V) if where else np.ones(len(V.V), bool))
    for b in (R.choices(list(k), k=beds) if len(k) else ()):
        c, o = V.V[b], V.N[b]
        x = unit(np.cross(o, (.3, .2, .93)))
        y = np.cross(o, x)
        for i in range(n//beds):
            q, a = wide*math.sqrt((i+.5)*beds/n), i*2.4+R.uniform(-.3, .3)
            p = V.H.snap(c+x*q*math.cos(a)+y*q*math.sin(a), -.02)
            if np.linalg.norm(p-c) > wide*1.5:
                continue
            L = size[0]+(size[1]-size[0])*(1-q/wide)*R.uniform(.4, 1.1)
            blade(M, p, V.H.out_(p)+np.array([R.uniform(-.5, .5) for _ in range(3)]), L, .02+.17*L, R, np.asarray(col)*R.uniform(.7, 1.2), 5)


# ---------------------------------------------------------------- bodies, nests, skins
POSES = dict(stands=((0, 0, .92), (0, .02, 1.42), (.0, .06, 1.66), ((-.22, .0, 1.38), (-.34, .10, 1.10), (-.26, .26, .92)), ((.22, .0, 1.38), (.36, .05, 1.12), (.38, .10, .84)), ((-.1, 0, .9), (-.13, .06, .48), (-.14, 0, .05)), ((.1, 0, .9), (.16, .10, .48), (.17, .02, .05))),
             shields=((0, 0, .88), (0, .10, 1.34), (.02, .22, 1.55), ((-.2, .1, 1.3), (-.30, .42, 1.42), (-.06, .46, 1.66)), ((.2, .1, 1.3), (.34, .40, 1.30), (.12, .52, 1.60)), ((-.1, 0, .86), (-.20, .22, .50), (-.20, -.04, .05)), ((.1, 0, .86), (.14, .30, .48), (.18, .22, .05))),
             kneels=((0, 0, .52), (0, .14, .98), (0, .26, 1.18), ((-.2, .14, .94), (-.30, .34, .70), (-.12, .50, .52)), ((.2, .14, .94), (.32, .30, .66), (.20, .50, .46)), ((-.1, 0, .5), (-.16, .36, .10), (-.16, -.06, .06)), ((.1, 0, .5), (.16, .38, .42), (.17, .36, .05))),
             slumps=((0, 0, .16), (0, .16, .62), (.06, .32, .78), ((-.2, .14, .56), (-.36, .24, .28), (-.36, .46, .08)), ((.2, .14, .56), (.36, .16, .26), (.40, .36, .06)), ((-.1, .02, .14), (-.18, .46, .34), (-.20, .84, .06)), ((.1, .02, .14), (.14, .50, .12), (.18, .94, .06))))


@functools.lru_cache(32)
def limed(pose="stands", crust=.05, seed=0, tris=1500):
    """A person the lime has covered: crust from .02 (buckles still show) to .16 (only a shape). (corners, faces, tone), its feet at 0, facing +y."""
    import fast_simplification as fs
    from skimage.measure import marching_cubes
    from lite.hollow import noise
    h = .035
    ax = [np.arange(a, b, h, dtype="f4") for a, b in ((-.95, .95), (-.75, 1.35), (-.12, 2.05))]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    hip, chest, head, la, ra, ll, rl = POSES[pose]
    d = np.full(P.shape[:3], 9., "f4")
    def bone(a, b, r0, r1):
        nonlocal d
        a, b = np.array(a, "f4"), np.array(b, "f4")
        t = np.clip(((P-a)@(b-a))/max(float((b-a)@(b-a)), 1e-6), 0, 1)
        q = np.linalg.norm(P-a-t[..., None]*(b-a), axis=-1)-(r0+(r1-r0)*t)
        k = .045+crust*.6
        m = np.clip(.5+.5*(d-q)/k, 0, 1)
        d = d*(1-m)+q*m-k*m*(1-m)
    bone(hip, chest, .145, .17)
    bone(chest, head, .07, .06)
    bone(head, np.add(head, (0, .10, -.02)), .105, .075)               # the snout says whose
    for a, b, c in (la, ra):
        bone(a, b, .06, .05)
        bone(b, c, .05, .045)
    for a, b, c in (ll, rl):
        bone(a, b, .09, .065)
        bone(b, c, .062, .05)
        bone(c, np.add(c, (0, .16, -.03)), .05, .04)
    n = noise(P, seed+3, .5, 3)
    runs = noise(P*(1, 1, .16), seed+5, .22, 2)
    low = np.clip(1-P[..., 2]/1.4, 0, 1)
    d = d-crust*(1+.30*n+.40*runs)-.5*crust*low
    foot = np.hypot(P[..., 0]-hip[0], (P[..., 1]-hip[1]-.1)*.9)-(.22+2.4*crust)*(1+.12*np.sin(7*np.arctan2(P[..., 1], P[..., 0])))
    base = np.maximum(foot+.9*(P[..., 2]), -P[..., 2]-.1)
    m = np.clip(.5+.5*(d-base)/.12, 0, 1)
    d = d*(1-m)+base*m-.12*m*(1-m)
    d[..., 0] = np.maximum(d[..., 0], .05)
    V, T, *_ = marching_cubes(d, 0, spacing=(h,)*3)
    V, T = fs.simplify(V.astype("f4"), T.astype("i4"), target_count=tris)
    V = V+[a[0] for a in ax]
    c = np.clip(.72+.35*(V[:, 2]/1.8)+.15*np.sin(V[:, 0]*30), .4, 1.1)
    T = T if np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]).ravel()@(V[T[:, 0]]-V.mean(0)).ravel() > 0 else T[:, ::-1]
    return V, T, c


def dead(M, at, yaw, R, pose="stands", crust=.05, scale=1., col=(1., .97, .9)):
    from lite import cliff
    V, T, c = limed(pose, crust, R.randrange(5))
    a, b = math.cos(yaw), math.sin(yaw)
    V = (V*scale)@np.array([[a, b, 0], [-b, a, 0], [0, 0, 1]])+np.asarray(at, float)
    N, u = cliff.normals(V, T, .1)
    P = V[T]
    ang = np.arctan2(u[:, 1], u[:, 0])[:, None]
    side = P[..., 0]*-np.sin(ang)+P[..., 1]*np.cos(ang)
    M.tris(FLOW, P, np.stack([side/1.6, P[..., 2]/1.6], -1), np.clip(c[T][..., None]*np.asarray(col), 0, 1), N)
    M.hull([(at[0]+x*.28, at[1]+y*.28, at[2]+z) for x in (-1, 1) for y in (-1, 1) for z in (0, 1.6*scale)])


def nest(M, at, r, R, sticks=110, deep=.34, feathers=9):
    """A hackwing's nest: sticks laid round and round and stuck out over the edge, a trodden middle, feathers."""
    x, y, z = at
    for i in range(sticks):
        a = R.uniform(0, 6.28)
        k = R.random()
        q = r*(.62+.42*k)
        L = R.uniform(.35, .75)*r*(1.3 if R.random() < .15 else 1.)
        b = a+math.pi/2+R.uniform(-.5, .5)
        p = np.array([x+q*math.cos(a), y+q*math.sin(a), z+deep*r*(k**1.5)*R.uniform(.3, 1.35)+.03])
        e = np.array([math.cos(b), math.sin(b), R.uniform(-.12, .28)])*L
        tube(M, DRIFT, np.array([p-e, p+e*.2+(0, 0, .03), p+e]), r*R.uniform(.012, .034)*np.array([1., .9, .5]), 3, col=R.uniform(.45, .95))
    A = np.linspace(0, math.tau, 13)
    G = np.array([[(x+r*f*math.cos(a), y+r*f*math.sin(a), z+h*r) for a in A] for f, h in ((.02, .06), (.45, .07), (.78, .20))])
    M.grid(FEATHER, G, np.array([[(a/math.tau*3, .02+.20*f) for a in A] for f in (.0, .5, 1.)]), .62, True)
    plumes(M, [(x+r*R.uniform(.2, 1.05)*math.cos(b), y+r*R.uniform(.2, 1.05)*math.sin(b), z+deep*r*R.uniform(.5, 1.)) for b in [R.uniform(0, 6.28) for _ in range(feathers)]], R)


def feather(M, a, tip, w, k, col=1.):
    """One feather from its quill to its tip. k 0..7: bone, black, red, sand, blue, brown, white, dark red."""
    a, tip = np.asarray(a, float), np.asarray(tip, float)
    d = tip-a
    s = np.cross(d, (.2, .3, .93))
    s = unit(s if np.linalg.norm(s) > 1e-4 else np.cross(d, (1., 0, 0)))*w/2
    card(M, FEATHER, a-s, a+s, d, (k/8+.004, .01, (k+1)/8-.004, .70), col, .06)


def plumes(M, spots, R, size=(.35, .7), kinds=(0, 1, 3, 5, 6)):
    for p in spots:
        L, b = R.uniform(*size), R.uniform(0, 6.28)
        feather(M, p, np.asarray(p)+np.array([math.cos(b), math.sin(b), R.uniform(-.1, .5)])*L, L*.26, R.choice(kinds))


def castskin(M, P, r, R, flat=.35, col=(1., .95, .82)):
    """A long shed skin: a slack, half flattened tube of pale hide, torn at its head."""
    Q = smooth(P, max(8, int(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum()/.45)))
    n = len(Q)
    t = np.linspace(0, 1, n)
    q = r*(.35+.65*np.sin(np.pi*np.clip(t*.94+.04, 0, 1))**.6)*(1+.10*np.sin(t*40))
    tube(M, HIDE, Q, q, 8, tile=1.1, col=np.stack([np.clip(np.asarray(col)*(.86+.12*math.sin(i*1.9)), 0, 1) for i in range(n)]), flat=flat)


def waterfall(M, top, foot, wide, turn, R, sheets=4):
    """The body of a fall, still: sheets of falling strands one behind another, narrow at the lip and torn wide at the foot. The game's own moving water is laid over it. turn: the way its breadth runs."""
    from stock import FALL
    top, foot = np.asarray(top, float), np.asarray(foot, float)
    d, n = np.array([math.cos(turn), math.sin(turn), 0]), np.array([math.sin(turn), -math.cos(turn), 0])
    H = top[2]-foot[2]
    t = np.linspace(0, 1, 9)
    for i in range(sheets):
        w, y, u = wide*(1-.12*i)*R.uniform(.85, 1.), .10+.24*i, R.random()
        G = np.array([[top+(foot-top)*np.array([q**.5, q**.5, q])+n*y*(.3+q)+d*w*(k-.5)*(.86+.42*q**2)+n*.12*math.sin(k*9+i*2+q*5) for k in np.linspace(0, 1, 5)] for q in t])
        UV = np.array([[(u+k*w/2.4, 1-(u+q*H/5.)) for k in np.linspace(0, 1, 5)] for q in t])
        M.grid(FALL, G, UV, np.linspace(.86, 1.05, 9)[:, None, None]*np.ones((9, 5, 3)), True)


def skylight(M, at, r, wide=None, n=12):
    """The sky at the head of a hole, seen from below."""
    from stock import shine
    shine(M, [(at[0]+r*math.cos(a), at[1]+(wide or r)*math.sin(a), at[2]) for a in np.linspace(0, -math.tau, n, endpoint=False)], "sky")
