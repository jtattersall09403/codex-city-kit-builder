"""What grows and gathers in the deep: roots, creepers, glowing caps, dripstone, crystal, fallen stone, and what beasts leave. Every call adds to a Mesh M in metres.

H is the carved Hollow (kits/core/lite/hollow.py) after its cut: H.roof, H.drop and H.snap say where the rock is, so nothing hangs in the air. R is a random.Random: another seed, another plant."""
import functools
import functools
import math

import numpy as np

from stock import BARK, BLEACHED, BURN, COVER, CRACK, CRUST, CRYSTAL, EGG, DRIFT, FEATHER, FLOW, GLASS, GROW, HIDE, JUNGLE, LEAF, MOSS, REED, SHELL, STRAW, THIN, cells, ease, unit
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


# ---------------------------------------------------------------- what is laid on a drawn surface
def onto(V, P, O, off=.02, reach=.7):
    """Points moved along -O onto the surface as it is drawn (V: a Skin), `off` metres out of it; the corners of a cut lie up to a hand off the grid it was cut from, so what must lie on it asks here."""
    from scipy.spatial import cKDTree
    if not hasattr(V, "_tree"):
        V._tri = V.V[V.T]
        V._tree = cKDTree(V._tri.mean(1))
    P, O = np.atleast_2d(np.asarray(P, float)), np.atleast_2d(unit(O))
    O = np.broadcast_to(O, P.shape)
    k = V._tree.query(P, k=min(48, len(V._tri)))[1]
    A, e1, e2 = V._tri[k, 0], V._tri[k, 1]-V._tri[k, 0], V._tri[k, 2]-V._tri[k, 0]
    d = -O[:, None]
    q = np.cross(d, e2)
    a = (e1*q).sum(-1)
    a = np.where(np.abs(a) < 1e-9, 1e-9, a)
    s = P[:, None]+O[:, None]*reach-A
    u = (s*q).sum(-1)/a
    r = np.cross(s, e1)
    v = (d*r).sum(-1)/a
    t = (e2*r).sum(-1)/a
    ok = (u > -.02) & (v > -.02) & (u+v < 1.02) & (t > 0) & (t < reach*2)
    t = np.where(ok, t, np.inf).min(1)
    return np.where(np.isfinite(t)[:, None], P+O*(reach-np.where(np.isfinite(t), t, reach))[:, None]+O*off, P+O*off)


def fissure(M, V, at, heading, length, R, wide=.5, forks=4, wander=.75, fall=.0):
    """A crack with fire in it that runs over rock, turns sharply, pinches and forks, thinner at every fork. wide: its burnt lips at the widest; the fire in it is a third of that. Returns the points of its main run."""
    H = V.H
    p, d, P, N = H.snap(at, 0.), unit(heading), [], []
    base = d
    n = max(5, int(length/.24))
    turn = 0.
    for i in range(n):
        o = H.out_(p)
        P.append(p)
        N.append(o)
        if i % 3 == 0:                                                # it turns sharply, and always back to its own way
            turn = -math.copysign(1, turn or 1)*abs(R.gauss(wander, .25))
        base = unit(base-o*(base@o)+np.array([R.gauss(0, .06) for _ in range(3)]))
        side = unit(np.cross(o, base))
        d = unit(base+side*turn-UP*fall*.2)
        d = unit(d-o*(d@o))
        if forks and i > 1 and i < n-3 and R.random() < 5./n:
            forks -= 1
            fissure(M, V, p+d*.03, unit(d*.75+side*R.choice((-1, 1))*R.uniform(.55, 1.1)), length*(1-i/n)*R.uniform(.45, .85), R, wide*R.uniform(.45, .65), max(0, forks-2), wander)
        p = H.snap(p+d*.24, 0.)
    P, N = np.array(P), np.array(N)
    T = unit(np.gradient(P, axis=0))
    S = unit(np.cross(N, T))
    k = np.linspace(0, 1, n)
    w = wide*(np.minimum(1, 5*k+.25)*np.minimum(1, 2.2*(1-k)+.04))*np.array([R.uniform(.75, 1.2) for _ in range(n)])
    Q = (-.5, -.25, 0., .25, .5)
    G = np.stack([onto(V, P+S*w[:, None]*q, N, .010) for q in Q], 1)
    off = np.linalg.norm(G-np.stack([P+S*w[:, None]*q for q in Q], 1), axis=-1).max(1)
    turn = np.r_[1., (N[1:]*N[:-1]).sum(1)]
    good = (off < .22) & (turn > .70) & (np.r_[0, np.abs(np.diff(((G-P[:, None])*N[:, None]).sum(-1), axis=0)).max(1)] < .16)       # where the rock turns or steps, the crack breaks off and begins again
    s, u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))], R.random()
    i = 0
    while i < n:
        j = i+1
        while j < n and good[j]:
            j += 1
        if j-i >= 3:
            g_ = G[i:j]
            M.grid(CRACK, g_, np.array([[(u+s[q]/2., .5+e*.96) for e in Q] for q in range(i, j)]), 1., True, flip=np.cross(g_[1, 0]-g_[0, 0], g_[0, 4]-g_[0, 0])@N[i] < 0)
        i = j
    return P


def thinplace(M, V, at, out, w, h, sheet=THIN, n=7, off=.02):
    """A picture laid over a drawn wall about a point, w by h: a thin place in black glass with the sun behind it."""
    o = unit(out)
    x = unit(np.cross(UP, o))
    y = np.cross(o, x)
    g = np.linspace(-.5, .5, n)
    P = np.array([[np.asarray(at, float)+x*a*w+y*b*h for a in g] for b in g])
    G = onto(V, P.reshape(-1, 3), o, off).reshape(n, n, 3)
    M.grid(sheet, G, np.array([[(a+.5, b+.5) for a in g] for b in g]), 1., True, flip=np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])@o < 0)


def tufts(M, spots, R, tall=(.35, .9), n=16, col=1., mat=STRAW):
    """Dry sedge and dead reed in tufts: blades that rise and lean out. spots: points of the ground."""
    for p in spots:
        h = R.uniform(*tall)
        for i in range(n):
            a = R.uniform(0, 6.28)
            d, s = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])*R.uniform(.010, .022)*(.6+h)
            q, L, b = np.asarray(p, float)+d*R.uniform(0, .10)*h, h*R.uniform(.55, 1.1), R.uniform(.15, .65)
            c = [q-(0, 0, .04), q+d*L*b*.25+UP*L*.6, q+d*L*b+UP*L*(1-.35*b)]
            u, k = R.random(), np.asarray(col, float)*R.uniform(.7, 1.15)*np.ones(3)
            M.quad(mat, c[0]-s, c[0]+s, c[1]+s*.8, c[1]-s*.8, [(u, 0), (u+.02, 0), (u+.02, .4), (u, .4)], np.clip(np.array([k*.55, k*.55, k, k]), 0, 1))
            M.tris(mat, [[c[1]-s*.8, c[1]+s*.8, c[2]]], [[(u, .4), (u+.02, .4), (u+.01, .8)]], np.clip(k*1.1, 0, 1))
            M.quad(mat, c[0]+s, c[0]-s, c[1]-s*.8, c[1]+s*.8, [(u, 0), (u+.02, 0), (u+.02, .4), (u, .4)], np.clip(np.array([k*.5, k*.5, k*.9, k*.9]), 0, 1))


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
    turn, tight = R.choice((-1, 1))*R.uniform(.35, .8), R.uniform(.30, .5)
    k = np.linspace(0, 1, 11)
    for i in range(n):
        a = math.tau*i/n+R.uniform(-.4, .4)
        q, r = spread*R.uniform(.25, 1.1), thick*R.choice((1.7, 1.25, .9, .6, .42, .3))
        land = R.random() < reach
        z1 = low if land else low+(top-low)*R.uniform(.15, .75)
        own, w1, w2 = turn*R.choice((1., 1.3, .5, -.7)), R.uniform(.05, .13)*spread, R.uniform(0, 6.28)    # each goes its own way round the rest, and over them
        foot = ease(k, .70, 1.)*splay*R.uniform(.22, .5)*land
        rad = q*(tight+(1-tight)*(1-k)**1.6)+foot
        t = a+own*k*3+R.uniform(.1, .3)*np.sin(k*R.uniform(5, 11)+w2)
        P = [(x+rad[j]*math.cos(t[j])+w1*math.sin(k[j]*13+w2), y+rad[j]*math.sin(t[j])+w1*math.cos(k[j]*11+w2), top+up+(z1-top-up)*k[j]) for j in range(11)]
        if land:
            b, s = t[-1]+R.uniform(-.4, .4), splay*R.uniform(.5, 1.25)
            for f in (.45, 1.):
                p = np.array([P[10][0], P[10][1], 0])+np.array([math.cos(b)*s*f*.8, math.sin(b)*s*f*.8, 0])
                z = H.drop((p[0], p[1], low+1.2), 4.) if floor is None else floor
                P.append((p[0], p[1], (low if z is None else z)+(r*.25 if f < 1 else -r*.5)))
        root(M, P, r, r*(.6 if land else .18), R, 7 if r > .2 else 5, n=18 if r > .1 else 12)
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


def glowbud(M, R, n=6):
    """A handful of small glowing caps on one foot, to be picked. Their foot is at 0."""
    for i in range(n):
        a, q = i*2.4, .035*math.sqrt(i)
        h = R.uniform(.07, .16)*(1-.05*i)
        cap(M, (q*math.cos(a), q*math.sin(a), -.01), h, h*R.uniform(.34, .46), R, R.uniform(.1, .3), 7)


def buds(s, H, at, R, n=10, spread=1.4):
    """Places `n` of the space's GlowBuds round a point, on whatever ground is there."""
    for _ in range(n):
        a, q = R.uniform(0, 6.28), spread*R.random()**.7
        x, y = at[0]+q*math.cos(a), at[1]+q*math.sin(a)
        z = H.drop((x, y, at[2]+.8), 2.4)
        if z is not None:
            s.use("GlowBuds", (x, y, z), R.uniform(0, 6.28), R.uniform(.7, 1.25))


def fallen(M, R, n=3):
    """Feathers lying as they fell, to be picked up. On the ground at 0."""
    for i in range(n):
        a, L = i*2.1+R.uniform(-.4, .4), R.uniform(.28, .45)
        c = np.array([.10*math.cos(a*1.7), .10*math.sin(a*1.7), .012+.006*i])
        feather(M, c, c+np.array([L*math.cos(a), L*math.sin(a), .03]), L*.26, R.choice((0, 1, 3, 5, 6)))


def egg(M, at, h, R, lit=True, sides=12, tip=.25):
    """A wamasu's egg, alive with sparks or gone dark."""
    a, u = R.uniform(0, 6.28), R.random()
    t = unit(np.array([math.cos(a)*tip, math.sin(a)*tip, 1.]))
    x = unit(np.cross(t, (0, 1., .1)))
    y = np.cross(t, x)
    k = np.linspace(0, 1, 12)
    k = .5-.5*np.cos(np.pi*k)
    rad = np.sqrt(np.clip(1-(2*k-1)**2, 0, 1))*(1.10-.26*k)*.37*h
    A = np.linspace(0, math.tau, sides+1)
    G = np.array([[np.asarray(at, float)+t*(q-.10)*h+(x*math.cos(b)+y*math.sin(b))*max(r, 1e-3) for b in A] for q, r in zip(k, rad)])
    UV = np.array([[((.01 if lit else .51)+.48*abs(b/math.tau*2-1), q) for b in A] for q in k])
    M.grid(EGG, G, UV, 1., True, flip=False)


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
        P = np.column_stack((p[0]+.04*L*np.sin(k*3+i), np.full(5, p[1]), z+.5-k*(L+.5)))
        tube(M, FLOW, P, r*np.array([1.5, .95, .55, .26, .02]), 7, tile=3., col=np.stack([np.linspace(.8, 1.1, 5)]*3, -1))
        if foot and L > long[1]*.45:
            f = H.drop(p)
            if f is not None and f > z-12:
                h = L*R.uniform(.35, .7)
                tube(M, FLOW, np.column_stack((np.full(4, p[0]), np.full(4, p[1]), f-.1+h*np.array([0, .3, .75, 1.]))), r*np.array([2.1, 1.3, .8, .05]), 7, tile=3.)


def straws(M, H, at, R, n=40, spread=1.2, long=(.15, .9)):
    """Stone straws: thin, straight, wet, close together under a roof."""
    for i in range(n):
        a, q = R.uniform(0, 6.28), spread*R.random()**.7
        p = (at[0]+q*math.cos(a), at[1]+q*math.sin(a), at[2])
        z = H.roof(p)
        if z is None:
            continue
        L = long[0]+(long[1]-long[0])*R.random()**2.2
        r = R.uniform(.010, .022)
        tube(M, FLOW, [(*p[:2], z+.3), (*p[:2], z-L*.4), (*p[:2], z-L)], [r*2.2, r, r*.5], 4, tile=3., col=np.array([[.75]*3, [.95]*3, [1.]*3]))


def grass(M, spots, R, tall=(.4, .95), col=(1., .92, .55), n=11):
    """Long grass and sedge in tufts, blade by blade, leaning out: bright straw or, by col, green. spots: points of the ground."""
    v0, v1 = REED.rows["thatch"]
    col = np.asarray(col, float)
    for p in spots:
        h = R.uniform(*tall)
        for i in range(n):
            a, b = i*2.4+R.uniform(-.4, .4), R.uniform(.12, .62)
            d = np.array([math.cos(a), math.sin(a), 0])
            s = np.array([-d[1], d[0], 0])*R.uniform(.012, .026)*(.5+h)
            L = h*R.uniform(.6, 1.1)
            q = np.asarray(p, float)+d*R.uniform(0, .16)*h-(0, 0, .04)
            m, e = q+d*L*b*.28+UP*L*.62, q+d*L*b+UP*L*(1-.40*b)
            u, v, c = R.random(), v0+(v1-v0)*R.uniform(.1, .8), col*R.uniform(.7, 1.)
            uv = [(u, 1-v), (u, 1-v-.006), (u+L*.3, 1-v-.006), (u+L*.3, 1-v)]
            for k in (1, -1):
                M.quad(REED.mat, q-s*k, q+s*k, m+s*k*.8, m-s*k*.8, uv, np.array([c*.45, c*.45, c, c]))
                M.tris(REED.mat, [[m-s*k*.8, m+s*k*.8, e]], [[uv[3], uv[2], (u+L*.5, 1-v-.003)]], c)


def arc(M, a, b, R, r=.007, lift=.3):
    """A thread of lightning that crawls from one thing to another. It is drawn still; the game's own flicker is laid by the lamp beside it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(5, int(np.linalg.norm(b-a)/.11))
    t = np.linspace(0, 1, n)
    P = a+(b-a)*t[:, None]+UP*(lift*4*t*(1-t))[:, None]
    P[1:-1] += np.array([[R.gauss(0, .045) for _ in range(3)] for _ in range(n-2)])
    tube(M, GROW, P, r*np.array([R.uniform(.6, 1.4) for _ in range(n)]), 4, row=_row("gill"), col=1.)
    for i in range(1, n-2, 4):
        e = P[i]+np.array([R.gauss(0, .16) for _ in range(3)])
        tube(M, GROW, [P[i], (P[i]+e)/2+np.array([R.gauss(0, .03) for _ in range(3)]), e], [r*.7, r*.5, r*.2], 3, row=_row("gill"), col=1.)


def log(M, a, b, r, R, H=None, mossy=True):
    """A rotten trunk that lies where it fell, its ends torn, moss and shelf fungus on it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    P = smooth([a, a+(b-a)*.35+(0, 0, .05), a+(b-a)*.7, b], 8)
    tube(M, BARK, P, r*np.array([.35, .95, 1.05, 1., .95, .9, .85, .3]), 9, col=.8)
    d, n = unit(b-a), unit(np.cross(b-a, UP))
    c = cells()
    for i in range(9 if mossy else 0):
        p = P[1]+(P[-2]-P[1])*R.random()+UP*r*.8
        w = R.uniform(.5, .9)
        card(M, LEAF, p-d*w/2+n*.1, p+d*w/2+n*.1, n*r*R.choice((-1, 1))*1.1-UP*r*1.3, c["mat"], R.uniform(.5, .8), .25)
    for i in range(5):
        p, k = P[1]+(P[-2]-P[1])*R.random(), R.choice((-1, 1))
        w = R.uniform(.12, .26)
        A = np.linspace(-1.4, 1.4, 7)
        for row, z, up in (("shelf", 0., 1), ("gill", -.03, -1)):
            v0, v1 = _row(row)
            G = np.array([[p+n*k*r*.8+(n*k*math.cos(q)+d*math.sin(q))*w*f+UP*(z+.05*w*f) for q in A] for f in (.05, .6, 1.)])
            M.grid(GROW, G, np.array([[(q*.18+i*.3, 1-(v0+(v1-v0)*f)) for q in A] for f in (.05, .6, 1.)]), .8, True, flip=np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2]*up < 0)
    M.solid(tuple((a+b)/2), (np.linalg.norm(b-a), r*1.7, r*1.7), math.atan2(d[1], d[0]))


def figtree(M, H, at, R, h=5.5, girth=1.3, reach=6.5, boughs=6, feet=16):
    """An old fig that stands on its own roots over a hole: many stems grown together, boughs that let down roots of their own, a wide low crown of leaves. at: the lip it stands on. Its roots run out over the rock."""
    x, y, z = at
    c = cells()
    for i in range(feet):                                             # the stems: each a root on its way down
        a = math.tau*i/feet+R.uniform(-.2, .2)
        k = girth*R.uniform(.55, 1.05)
        P = [(x+k*.55*math.cos(a+1.1), y+k*.55*math.sin(a+1.1), z+h), (x+k*.60*math.cos(a+.7), y+k*.60*math.sin(a+.7), z+h*.62), (x+k*.95*math.cos(a+.3), y+k*.95*math.sin(a+.3), z+h*.25)]
        q = H.snap((x+k*1.7*math.cos(a), y+k*1.7*math.sin(a), z+.2), 0.)
        root(M, [*P, q], .10, .20*R.uniform(.8, 1.3), R, 6, n=7)
        crawl(M, H, q, (math.cos(a), math.sin(a), -.2), R.uniform(3.5, 8.5), .24*R.uniform(.6, 1.2), R, .55, .35, 1)
    for i in range(boughs):
        a = math.tau*i/boughs+R.uniform(-.3, .3)
        L = reach*R.uniform(.7, 1.05)
        d = np.array([math.cos(a), math.sin(a), 0])
        s = np.array([-d[1], d[0], 0])
        P = np.array([(x, y, z+h*.80), np.array([x, y, z+h])+d*L*.25+(0, 0, .5), np.array([x, y, z+h])+d*L*.6+s*R.uniform(-.8, .8)+(0, 0, 1.0), np.array([x, y, z+h])+d*L+s*R.uniform(-1.2, 1.2)+(0, 0, 1.0)])
        root(M, P, .34, .09, R, 7, n=9)
        Q = smooth(P, 9)
        for j in (3, 4, 5, 6, 7, 8):
            e = Q[j]
            if R.random() < .55:                                      # a root let down
                g_ = H.drop(tuple(e), 14.)
                low = g_ if g_ is not None and R.random() < .55 else e[2]-R.uniform(1.4, 3.6)
                root(M, [e, (e[0]+R.uniform(-.2, .2), e[1]+R.uniform(-.2, .2), (e[2]+low)/2), (e[0]+R.uniform(-.3, .3), e[1]+R.uniform(-.3, .3), low)], .05, .035, R, 4, n=5)
            for _ in range(8 if j > 3 else 4):                        # leaf in thick clusters over the bough
                p = e+np.array([R.gauss(0, 1.0), R.gauss(0, 1.0), R.uniform(.1, 1.3)])
                b, w = R.uniform(0, 6.28), R.uniform(1.1, 1.9)
                u, v = np.array([math.cos(b), math.sin(b), R.uniform(-.2, .2)]), np.array([-math.sin(b), math.cos(b), R.uniform(-.9, -.3)])
                card(M, LEAF, p-u*w/2-v*w/2, p+u*w/2-v*w/2, v*w, c[R.choice(("mat", "mat2", "ivy"))], R.uniform(.55, 1.), .12)
            if R.random() < .4:
                creeper(M, e-(0, 0, .1), R, "beard", R.uniform(.5, .9), R.uniform(1., 2.2))
    M.hull([(x+girth*1.0*math.cos(a), y+girth*1.0*math.sin(a), z+q) for a in np.linspace(0, math.tau, 9)[:-1] for q in (-.2, h*.7)])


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
    top[:, 2] = np.where(np.abs(top[:, 2]-mid) > .8, mid, top[:, 2])
    top[:, 2] = np.polyval(np.polyfit(t, top[:, 2], 2), t)+.25          # one even hem in the roof: a roof that jumps would tear the curtain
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
        k_ = 22 if s > .3 else 11                                       # a big one is worn, a small one sharp
        P = unit(g.normal(0, 1, (k_, 3)))*g.uniform(.84 if s > .3 else .75, 1.02, (k_, 1))*s*.5*np.array([1.15, .9, .66])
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
    for i in range(n*2):                                              # small ones crowd round the feet of the great: no crystal grows alone
        q, a = spread*(.25+.75*math.sqrt((i+.5)/(n*2))), i*2.4+1.
        s = x*math.cos(a)+y*math.sin(a)
        L = tall[0]*.5+(tall[1]-tall[0])*.22*R.uniform(.3, 1.2)
        blade(M, H.snap(p+s*q, -.03), o+s*R.uniform(.1, .9), L, .015+.13*L, R, np.asarray(col)*R.uniform(.7, 1.05), 5)
    for i in range(n):
        q, a = spread*(i/n)**.7, i*2.4+R.uniform(-.3, .3)
        s = x*math.cos(a)+y*math.sin(a)
        L = tall[0]+(tall[1]-tall[0])*(1-i/n)**1.5*R.uniform(.8, 1.1)
        blade(M, H.snap(p+s*q, -.04), o+s*(.15+.8*i/n)*R.uniform(.6, 1.2), L, .05+.11*L, R, np.asarray(col)*R.uniform(.75, 1.15), 6 if L > .5 else 5)


def crust(M, V, R, col, n=160, size=(.05, .28), where=None, beds=9, wide=.34):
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
            L = size[0]+(size[1]-size[0])*max(0., 1-q/wide)**.8*R.uniform(.35, 1.15)
            blade(M, p, V.H.out_(p)+np.array([R.uniform(-.5, .5) for _ in range(3)]), L, .02+.17*L, R, np.asarray(col)*R.uniform(.7, 1.2), 5)


# ---------------------------------------------------------------- bodies, nests, skins
MADE = dict(shields=("dead", "stands"), kneels=("dead", "kneels"), slumps=("dead", "sits"), robed=("dead", "robed"), **{k: ("kiln", k) for k in ("forge", "pans", "chimney", "rubble")}, **{k: ("roots", k) for k in ("roots", "twigs", "mossy", "bole")}, **{k: ("drips", k) for k in ("column", "drips", "eggs", "clam")}, **{k: ("seam", k) for k in ("wall", "pillar", "portal", "pane")}, **{k: ("step", k) for k in ("rims", "mound", "bank", "bridge")}, **{k: ("cove", k) for k in ("shore", "altar", "abalone", "stove")}, **{k: ("fig", k) for k in ("fig", "hut", "bunk", "hide")})


@functools.lru_cache(None)
def _figure(sheet, k):
    from lite.sculpt import figure
    from stock import HERE
    return figure(HERE/"made", sheet, k)


@functools.lru_cache(None)
def _tone(sheet):
    from PIL import Image, ImageFilter
    from stock import HERE
    d = np.asarray(Image.open(HERE/"made"/f"{sheet}_d.jpg").convert("L").resize((512, 512), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)), float)
    return d/(d[d > 12].mean()*1.05)


def made(M, name, at=(0, 0, 0), yaw=0., tall=None, wide=1., col=1., solid=True, low=1., deep=None, roll=0, lay=False, mat=None, below=None, face=None, ground=None, edge=0., tile=None):
    """A sculpt of made/ (kits/core/lite/sculpt.py), facing -y before yaw, its foot at `at`. tall: its height in metres, or as it was made; wide: how much broader than it was made for its height; deep: the same for its depth.
    low: how dark its foot is. For a slab of rock: roll, quarter turns in its own plane, so that one sculpt is four; lay, on its back with its face up. mat: another material than its sheet's. below: only what lies under this share of its height; face: only what lies in this share of its depth at its front, for a slab let into a wall. ground: a carved space whose floor it follows, as a bank does. edge: metres that its rim is bent back into what it lies on, so that no square shows. tile: (material, metres): that sheet laid over it at its own scale, with the sculpt's own light and dark kept at the corners, for what is much bigger than a man."""
    import stock
    sheet, k = MADE[name]
    P, N, U = _figure(sheet, k)
    P, N = P.copy(), N.copy()
    if below:
        q = P[..., 2].max(1) < below*P[..., 2].max()
        P, N, U = P[q], N[q], U[q]
    if face:
        q = P[..., 1].mean(1) < P[..., 1].min()+face*np.ptp(P[..., 1])
        P, N, U = P[q], N[q], U[q]
    for _ in range(roll % 4):
        P, N = P[..., [2, 1, 0]]*(1, 1, -1), N[..., [2, 1, 0]]*(1, 1, -1)
    if roll % 4:
        P = P-np.array([(P[..., 0].min()+P[..., 0].max())/2, 0, P[..., 2].min()])
    if lay:                                                            # -1: on its face, as part of a roof
        q = (1, 1, -1) if lay > 0 else (1, -1, 1)
        P, N = P[..., [0, 2, 1]]*q, N[..., [0, 2, 1]]*q
        P = P-np.array([0, (P[..., 1].min()+P[..., 1].max())/2, P[..., 2].min()])
    top = P[..., 2].max()
    z = tall/top if tall else 1.
    S = np.array([z*wide, z*(deep or wide), z])
    a, b = math.cos(yaw), math.sin(yaw)
    T = np.array([[a, b, 0], [-b, a, 0], [0, 0, 1]])
    c = (low+(1-low)*np.clip(P[..., 2:]/top*2.4, 0, 1))*np.asarray(col, float)*np.ones(3)
    Q = P*S
    if edge:
        x, w = (0, 1 if lay else 2), 2 if lay else 1
        half = np.array([np.ptp(Q[..., i])/2 for i in x])
        mid = np.array([(Q[..., i].min()+Q[..., i].max())/2 for i in x])
        q = np.clip((np.abs(Q[..., x]-mid)/half).max(-1)-.62, 0, .38)/.38
        Q[..., w] += edge*q**2*(-1 if lay == 1 else 1)
    if tile:
        d = _tone(sheet)
        n = len(d)
        c = c*np.clip(d[np.clip(((1-U[..., 1])*n).astype(int), 0, n-1), np.clip((U[..., 0]*n).astype(int), 0, n-1)], .3, 1.35)[..., None]
        f = np.abs(np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])).argmax(-1)
        U = np.where((f == 0)[:, None, None], Q[..., [1, 2]], np.where((f == 1)[:, None, None], Q[..., [0, 2]], Q[..., [0, 1]]))/tile[1]
        mat = tile[0]
    W = Q@T+np.asarray(at, float)
    if ground is not None:
        lo, hi = W.min((0, 1)), W.max((0, 1))
        gx, gy = np.linspace(lo[0], hi[0], 14), np.linspace(lo[1], hi[1], 14)
        F = np.array([[(lambda f: at[2] if f is None else f)(ground.drop((x, y, at[2]+1.2), 5.)) for y in gy] for x in gx])
        F = np.clip(F, at[2]-1.5, at[2]+1.)
        i, j = np.clip((W[..., 0]-lo[0])/(hi[0]-lo[0])*13, 0, 12.999), np.clip((W[..., 1]-lo[1])/(hi[1]-lo[1])*13, 0, 12.999)
        a_, b_ = i.astype(int), j.astype(int)
        u, v = i-a_, j-b_
        W[..., 2] += F[a_, b_]*(1-u)*(1-v)+F[a_+1, b_]*u*(1-v)+F[a_, b_+1]*(1-u)*v+F[a_+1, b_+1]*u*v-at[2]
    M.tris(mat or {v: q for q, v in stock.MADE.items()}[sheet], W, U, np.clip(c, 0, 1), unit(N/S)@T)
    if solid:
        r = np.percentile(np.abs(Q[..., :2]), 82, axis=(0, 1))
        M.hull([np.array([x*r[0], y*r[1], q])@T+np.asarray(at, float) for x in (-1, 1) for y in (-1, 1) for q in (0, Q[..., 2].max()*.96)])
    return Q


def panel(M, name, at, n, tall, wide=1., deep=1.8, let=.1, **k):
    """A slab of made/ let into a wall: at, its foot on the wall; n, the way out of the wall; let: how far its middle lies inside."""
    n = unit(np.asarray(n, float)*(1, 1, 0))
    made(M, name, np.asarray(at, float)-n*let, math.atan2(n[0], -n[1]), tall, wide, deep=deep, solid=False, **k)


def dead(M, at, yaw, R, pose="stands", scale=1., col=(1., .97, .9)):
    """A traveller the lime has covered. pose: shields (an arm before the eyes), kneels, slumps (sits), robed (long since covered)."""
    from lite.sculpt import figure
    from stock import HERE
    made(M, pose, at, yaw, figure(HERE/"made", *MADE[pose])[0][..., 2].max()*scale, col=col, low=.62)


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


def skylight(M, at, r, wide=None, n=12):
    """The sky at the head of a hole, seen from below."""
    from stock import shine
    shine(M, [(at[0]+r*math.cos(a), at[1]+(wide or r)*math.sin(a), at[2]) for a in np.linspace(0, -math.tau, n, endpoint=False)], "sky")
