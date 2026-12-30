"""What stands in and round the white halls: columns, free arches, causeways, shafts and round rooms, seats, basins, domes, lamps and stone furniture. Metres."""
import math

import numpy as np

import bays
from bays import H, band, block, bone, rng, root, run, shaft, spun, toward
from stock import BRONZE, COVER, DARK, PAVE, SILVER, TRIM, WELK, WHITE, jag, slab, sweep, unit
from lite import craft, parts
from lite.mesh import TILE, Face, Mesh


# ---- light ------------------------------------------------------------------------------------------------------------------------------------------------

def crystal(m, at, h=.34, r=.07, lean=(0, 0), sides=6, seed=0):
    """A welkynd crystal: a six sided stone with a slanted tip."""
    g = rng(f"crystal{seed}")
    at = np.asarray(at, float)
    A = np.arange(sides)*math.tau/sides+g.uniform(0, 1)
    ax = np.array((*lean, 1.))
    lv = [(r*.55, 0), (r, h*.22), (r*.82, h*.72)]
    R = [at+ax*z+np.stack([q*np.cos(A), q*np.sin(A), 0*A], -1) for q, z in lv]
    tip = at+ax*h+(g.uniform(-.3, .3)*r, g.uniform(-.3, .3)*r, 0)
    for a, b in zip(R, R[1:]):
        for i in range(sides):
            j = (i+1) % sides
            m.quad(WELK, a[i], a[j], b[j], b[i], [(i*.17, a[i][2]), (i*.17+.15, a[i][2]), (i*.17+.15, b[i][2]), (i*.17, b[i][2])], 1.)
    for i in range(sides):
        j = (i+1) % sides
        m.tris(WELK, [R[-1][i], R[-1][j], tip], [(i*.17, .3), (i*.17+.15, .3), (i*.17+.07, .5)], 1.)


def lamp_wall():
    """A white hand that comes out of the wall and holds a crystal point down, in bronze."""
    m = Mesh()
    spun(m, (0, .02, 0), [(.17, 0, "plain"), (.13, .06, "mould")], 10)
    P = [np.array((0, .0, -.05)), np.array((0, .20, -.12)), np.array((0, .38, .02)), np.array((0, .42, .22))]
    craft.bent(m, craft.smooth_path(P, .12), .07, .05, BRONZE, "bar", up=(1, 0, 0), arris=.006)
    for i in range(3):
        a = i*math.tau/3+.5
        c, s = math.cos(a), math.sin(a)
        craft.bent(m, [np.array((0, .42, .20))+(.02*c, .02*s, 0), np.array((0, .42, .20))+(.12*c, .12*s, .10), np.array((0, .42, .20))+(.09*c, .09*s, .28)], .022, .022, BRONZE, "bar", arris=0.)
    crystal(m, (0, .42, .20), .40, .075, seed=1)
    return m


def lamp_stand():
    """A crystal in a cup on a tall white stem: 1.7 m."""
    m = Mesh()
    spun(m, (0, 0, 0), [(.26, 0, "plain"), (.24, .10, "mould"), (.10, .20, "mould"), (.075, .30, "flutes"), (.10, 1.15, "flutes"), (.12, 1.20, "mould"), (.10, 1.24, "mould"), (.24, 1.42, "wells"), (.25, 1.46, "plain"), (.17, 1.44, "plain")], 10)
    for i, (x, y, h) in enumerate(((0, 0, .42), (.09, .04, .27), (-.06, .08, .24), (-.03, -.09, .30))):
        crystal(m, (x, y, 1.38), h, .062, (x*.9, y*.9), seed=i)
    m.solid((0, 0, .8), (.3, .3, 1.6))
    return m


def cluster(seed=0, s=1.):
    """Raw welkynd grown out of the stone: seven crystals in a patch of rubble."""
    m, g = Mesh(), rng(f"cluster{seed}")
    for i in range(7):
        a, r = g.uniform(0, math.tau), .26*s*math.sqrt(i/7)
        crystal(m, (r*math.cos(a), r*math.sin(a), -.04), s*g.uniform(.25, .62)*(1-.5*i/7), s*g.uniform(.05, .10), (r*1.6*math.cos(a), r*1.6*math.sin(a)), seed=seed*9+i)
    for i in range(5):
        a = g.uniform(0, math.tau)
        block(m, (.36*s*math.cos(a), .36*s*math.sin(a), 0), g, .16*s)
    return m


# ---- columns and arches -----------------------------------------------------------------------------------------------------------------------------------

def column(h=H, r=.27, broken=0, seed=0, lean=0., head=True):
    """A free column, its foot at the origin. broken: how much of it still stands, metres (0: whole). lean: metres its top is out of true."""
    m, g = Mesh(), rng(f"col{h}{broken}{seed}")
    p = shaft(h, r, head)
    n = 12
    if not broken:
        spun(m, (0, 0, 0), p, n)
        m.poly(WHITE, [(p[-1][0]*math.cos(a), p[-1][0]*math.sin(a), h) for a in np.linspace(0, math.tau, n+1)[:-1]])
        m.solid((0, 0, h/2), (r*2, r*2, h))
    else:
        z, s = np.array([q[1] for q in p]), np.array([q[0] for q in p])
        q = [v for v in p if v[1] < broken-.12]
        name = next(v[2] for v in p if v[1] >= broken-.12)
        rr = float(np.interp(broken, z, s))
        spun(m, (0, 0, 0), q+[(float(np.interp(broken-.1, z, s)), broken-.1, name)], n)
        A = np.linspace(0, math.tau, n+1)[:-1]
        lo = np.array([(rr*math.cos(a), rr*math.sin(a), broken-.1) for a in A])
        ring = lo+np.array([(0, 0, g.uniform(.0, .42)+.18*math.cos(a-seed)) for a in A])
        for i in range(n):
            j = (i+1) % n
            m.quad(TRIM, lo[i], lo[j], ring[j], ring[i], [(i/n*.5, .60), ((i+1)/n*.5, .60), ((i+1)/n*.5, .64), (i/n*.5, .64)])
        jag(m, WHITE, ring, (0, 0, 1), g, .22)
        m.solid((0, 0, broken/2), (r*2, r*2, broken))
    if lean:
        for rows in m.parts.values():
            for i, (P, U, C, N) in enumerate(rows):
                P = P.copy()
                P[..., 0] += lean*P[..., 2]/h
                rows[i] = (P, U, C, N)
        m.boxes = []
        k = 5
        top = broken or h
        for i in range(k):
            m.solid((lean*(i+.5)*top/k/h, 0, (i+.5)*top/k), (r*2.2, r*2.2, top/k))
    return m


def drums(n=3, r=.30, seed=0):
    """Column drums as they fell, in a loose line."""
    m, g = Mesh(), rng(f"drums{seed}")
    x = 0.
    for i in range(n):
        L = g.uniform(.6, 1.15)
        a, y = g.uniform(-.35, .35), g.uniform(-.25, .25)
        d = np.array((math.cos(a), math.sin(a), 0))
        c = np.array((x+L/2, y, r*.86))
        N = 12
        A = np.linspace(0, math.tau, N+1)
        up, side = np.array((0, 0, 1.)), np.array((-d[1], d[0], 0))
        P = np.stack([c+s*d*L/2+np.cos(A)[:, None]*side*r+np.sin(A)[:, None]*up*r for s in (-1, 1)])
        m.grid(TRIM, P, np.stack([np.stack([A/math.tau*.5+i*.2, 0*A+v], -1) for v in (.52, .73)]), .95, True)
        jag(m, WHITE, P[1, :-1], d, g, .10)
        jag(m, WHITE, P[0, :-1][::-1], -d, g, .10)
        m.solid(c, (L, r*1.7, r*1.8), a)
        x += L+g.uniform(.15, .6)
    return m


def tusk_arch(w=3., t=5.2, thick=.62, deep=.72, standing=(1., 1.), seed=0, crown=True, drop=True):
    """The free arch, their sign on a skyline: two tusks of dressed stone. standing: how much of each still stands from its foot, 1 for the whole. The way is along y."""
    m, g = Mesh(), rng(f"tusk{w}{t}{standing}")
    n = 11
    u = np.sin(np.linspace(0, math.pi/2, n+1))
    whole = min(standing) >= 1
    for q, part in ((1, standing[0]), (-1, standing[1])):
        o = bone(w+thick, t+thick*.5, n)[1:n+2]
        P = np.array([(q*x, 0, z) for x, z in o])
        k = n+1 if part >= 1 else max(3, round(part*n)+1)
        P = P[:k]
        s = np.interp(u[:k], [0, .12, .5, 1.], [1.18, .92, .98, 1.12])
        a, b = thick/2, deep/2
        ring = np.array([(-b, -a+.07), (-b+.07, -a), (b-.07, -a), (b, -a+.07), (b, a-.07), (b-.07, a), (-b+.07, a), (-b, a-.07)])
        path_up = np.array([unit((p[0]*.0+(-q if i == 0 else 0)+(P[max(i-1, 0)][2]-P[min(i+1, k-1)][2])*q, 0, abs(P[max(i-1, 0)][0]-P[min(i+1, k-1)][0])+.02)) for i, p in enumerate(P)])
        path_up = -path_up*np.sign(path_up[:, :1]*q+1e-9)*-1
        up = np.array([unit((q*(1-v), 0, v+.001)) for v in u[:k]])
        Q = sweep(m, WHITE, P, ring if q > 0 else ring, up=up, col=np.interp(u[:k], [0, .15, 1], [.66, .9, 1.]), scale=s, uv0=g.uniform(0, 3))
        if part < 1:
            r = Q[-1]
            d = unit(P[-1]-P[-2])
            m_ = r if np.cross(r[1]-r[0], r[2]-r[1]) @ d > 0 else r[::-1]
            jag(m, WHITE, m_, d, g, .35)
        for i in range(k-1):
            c = (P[i]+P[i+1])/2
            m.solid(c, (abs(P[i][0]-P[i+1][0])+thick*.8, deep, abs(P[i+1][2]-P[i][2])+.05))
        c = P[0]
        slab(m, TRIM, *sorted((c[0]-thick*.75, c[0]+thick*.75))[:1], -deep*.72, c[0]+thick*.75, deep*.72, -.6, .30, .05, row=band("mould"))
        m.solid((c[0], 0, -.15), (thick*1.5, deep*1.44, .9))
    if whole and crown:
        z = t+thick*.25
        a, b = thick*.62, deep*.62
        P = [(-a*.7, z-a), (a*.7, z-a), (a*1.15, z+a), (0, z+a*1.7), (-a*1.15, z+a)]
        for y, s in ((b, -1), (-b, 1)):
            m.poly(TRIM, [(x, y, v) for x, v in (P if s > 0 else P[::-1])], [((x+a)/4, .76+(v-z+a)/(a*2.7)*.22) for x, v in (P if s > 0 else P[::-1])], 1.)
        for i in range(5):
            p, r = P[i], P[(i+1) % 5]
            m.quad(WHITE, (r[0], -b, r[1]), (p[0], -b, p[1]), (p[0], b, p[1]), (r[0], b, r[1]), None, .9)
        if drop:
            crystal(m, (0, 0, z-a-.34), .40, .085, seed=3)
    return m


def causeway(w=5.2, t=4.6, road=3.4, state=1., seed=0, tops=True):
    """One arch of a road carried over the marsh, centre to centre w+1.1: two piers, the bone between, a parapet broken by trees, and a road of earth on it. Along x."""
    m, g = Mesh(), rng(f"cause{seed}")
    L, d, top = (w+1.1)/2, road/2+.35, t+.95
    o = bone(w, t+1.2, s=L, h=-1.2)
    for y, s in ((-d, 1), (d, -1)):
        f = Face((-L*s, y, -1.2), (L*s, y, -1.2), (-L*s, y, top), (L*s, y, top))
        q = o-(0, -1.2)
        parts.panel(m, f, WHITE, [q], tint=lambda P: np.interp(P[:, 2], [-1.2, .1, .7, 2.], [.42, .5, .82, 1.])[:, None]*np.array((1., 1.02, .99)))
        parts.band(m, f, q, .34, .09, TRIM, band("plain"))
        a = Mesh()
        run(a, bays.CORNICE, -L, L, 0, band("mould"))
        m.add(a, (0, y, top-.42), 0. if s < 0 else math.pi)
        z = top                                               # what is left of the parapet
        x = -L
        while x < L-.3:
            e = min(L, x+g.uniform(.9, 1.7))
            if g.random() < .55*state+.1:
                h = g.uniform(.35, .85)
                slab(m, WHITE, x+.02, y-.14, e-.02, y+.14, z-.02, z+h, .03)
                m.solid(((x+e)/2, y, z+h/2), (e-x, .3, h))
            x = e
    P = o[np.r_[1:len(o), 0]]
    k = TILE[WHITE]
    r = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    G = np.stack([np.stack([P[:, 0]-L, 0*r-d, P[:, 1]], -1), np.stack([P[:, 0]-L, 0*r+d, P[:, 1]], -1)], 1)
    m.grid(WHITE, G, np.stack(np.broadcast_arrays((r/k)[:, None], np.array([0, 2*d/k])[None]), -1), .55, True, back=True)
    for q in (-1, 1):
        m.quad(WHITE, (q*L, -d*q, -1.2), (q*L, d*q, -1.2), (q*L, d*q, top), (q*L, -d*q, top), None, .8)
        m.solid((q*(w/4+L/2), 0, (top-1.2)/2), (L-w/2, 2*d, top+1.2))
    m.solid((0, 0, (t+top)/2+.1), (2*L, 2*d, top-t+.2))
    earth(m, -L, -d+.14, L, d-.14, top, .28, g)
    return m


def earth(m, x0, y0, x1, y1, z, h, g, row="turf", step=.75):
    """A bed of earth and turf heaped between edges."""
    nx, ny = max(2, round((x1-x0)/step)), max(2, round((y1-y0)/step))
    X, Y = np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1)
    P = np.array([[(x, y, z+.01+h*math.sin(math.pi*np.clip((j)/ny, 0, 1))**.6*(1+.35*math.sin(x*1.7+y*2.1))) for j, y in enumerate(Y)] for x in X])
    v0, v1 = (.752, .998)
    q = np.abs(((P[..., 1]/2.) % 2)-1)
    uv = np.stack([P[..., 0]/4., v0+(v1-v0)*np.clip(q, .02, .98)], -1)
    C = np.interp(P[..., 2]-z, [0, h*.7], [.45, .95])
    m.grid(COVER, P, uv, C, True, flip=True)
    if np.asarray(m.parts[COVER][-1][3])[..., 2].mean() < 0:
        m.parts[COVER].pop()
        m.grid(COVER, P, uv, C, True, back=True)


# ---- furniture --------------------------------------------------------------------------------------------------------------------------------------------

def bench(w=1.6):
    """A white bench on two shells, its seat worn hollow. Seat 0.44."""
    m = Mesh()
    for q in (-1, 1):
        P = [(-.18, 0), (.18, 0), (.12, .14), (.12, .26), (.20, .36), (-.20, .36), (-.12, .26), (-.12, .14)]
        for x, s in ((q*w*.34-.09, -1), (q*w*.34+.09, 1)):
            m.poly(TRIM, [(x, y, z) for y, z in (P if s > 0 else P[::-1])], [(y/4+.1, .40+z*.2) for y, z in (P if s > 0 else P[::-1])], .9)
        for i in range(8):
            a, b = P[i], P[(i+1) % 8]
            m.quad(WHITE, (q*w*.34-.09, *a), (q*w*.34+.09, *a), (q*w*.34+.09, *b), (q*w*.34-.09, *b), None, .85)
    n = 6
    X = np.linspace(-w/2, w/2, n+1)
    dip = .022*np.sin(np.linspace(0, math.pi, n+1))**2
    for a, b, za, zb in ((-.23, -.23, .36, .43), (-.23, -.20, .43, .445), (-.20, .20, .445, .445), (.20, .23, .445, .43), (.23, .23, .43, .36)):
        G = np.array([[(x, a, za-(d if za > .42 else 0)) for x, d in zip(X, dip)], [(x, b, zb-(d if zb > .42 else 0)) for x, d in zip(X, dip)]])
        m.grid(WHITE, G, np.stack([G[..., 0]/4, (G[..., 1]+G[..., 2])/4], -1), 1., False)
    for q in (-1, 1):
        P = [(q*w/2, y, z) for y, z in ((-.23, .36), (.23, .36), (.23, .43), (.20, .445), (-.20, .445), (-.23, .43))]
        m.poly(WHITE, P if q > 0 else P[::-1], None, .9)
    m.quad(WHITE, (-w/2, .23, .36), (w/2, .23, .36), (w/2, -.23, .36), (-w/2, -.23, .36), None, .5)
    m.solid((0, 0, .22), (w, .46, .44))
    return m


def table(w=2., d=.9, h=.86):
    """A stone table on two carved shells, a channel cut round its top."""
    m = Mesh()
    for q in (-1, 1):
        x = q*w*.33
        spun(m, (x, 0, 0), [(.30, 0, "plain"), (.28, .08, "mould"), (.15, .20, "wells"), (.17, .50, "wells"), (.36, h-.12, "wells")], 10)
        m.solid((x, 0, (h-.1)/2), (.45, .45, h-.1))
    slab(m, TRIM, -w/2, -d/2, w/2, d/2, h-.12, h, .02, row=band("knots"), under=True)
    m.solid((0, 0, h-.06), (w, d, .12))
    return m


def altar(w=2.2, d=1.05, h=1.02, glow=True):
    """An altar like a stack of wells, a hollow in its top where a great welkynd stone rests (the stone a player touches is the game's)."""
    m = Mesh()
    slab(m, TRIM, -w/2-.25, -d/2-.25, w/2+.25, d/2+.25, 0, .22, .03, row=band("mould"))
    slab(m, TRIM, -w/2+.12, -d/2+.12, w/2-.12, d/2-.12, .22, h-.16, .0, row=band("wells"))
    slab(m, TRIM, -w/2, -d/2, w/2, d/2, h-.16, h, .03, row=band("script"), under=True)
    if glow:
        spun(m, (0, 0, h), [(.36, 0, "plain"), (.33, .07, "mould"), (.25, .07, "mould"), (.20, .01, "plain"), (.01, .008, WELK)], 12)
    m.solid((0, 0, .11), (w+.5, d+.5, .22))
    m.solid((0, 0, h/2), (w, d, h))
    return m


def tomb(open_=False, seed=0):
    """A lord's tomb: a chest of white stone 2.5 m long whose lid is a boat; open: the lid thrown off and broken."""
    m, g = Mesh(), rng(f"tomb{seed}")
    w, d, h = 2.5, 1.15, .95
    slab(m, TRIM, -w/2-.3, -d/2-.3, w/2+.3, d/2+.3, 0, .20, .03, row=band("mould"))
    slab(m, TRIM, -w/2, -d/2, w/2, d/2, .20, h, .0, row=band("wells"))
    m.solid((0, 0, .1), (w+.6, d+.6, .2))
    m.solid((0, 0, h/2), (w, d, h))

    def lid(x0, x1, M):
        n = 7
        A = np.linspace(-1, 1, n)
        k = 5
        X = np.linspace(x0, x1, k)
        G = np.array([[(x, a*(d/2+.08)*(1-.25*abs(x/(w/2))**4), .02+.36*(1-abs(a)**1.8)*(1-.55*abs(x/(w/2))**3)) for a in A] for x in X])
        M.grid(TRIM, G, np.stack([G[..., 0]/4+.3, .255+.115*(A[None]*.5+.5)*np.ones((k, 1))], -1), 1., True)
        if M.parts[TRIM][-1][3][..., 2].mean() < 0:
            M.parts[TRIM].pop()
            M.grid(TRIM, G, np.stack([G[..., 0]/4+.3, .255+.115*(A[None]*.5+.5)*np.ones((k, 1))], -1), 1., True, back=True)
        for e, s in ((0, -1), (-1, 1)):
            P = list(G[e])
            M.poly(WHITE, P if (s < 0) == (np.cross(P[1]-P[0], P[3]-P[0])[0] < 0) else P[::-1], None, .85)
    if not open_:
        a = Mesh()
        lid(-w/2-.08, w/2+.08, a)
        m.add(a, (0, 0, h))
        m.solid((0, 0, h+.15), (w, d*.7, .30))
    else:
        m.quad(DARK, (-w/2+.14, -d/2+.14, h+.004), (w/2-.14, -d/2+.14, h+.004), (w/2-.14, d/2-.14, h+.004), (-w/2+.14, d/2-.14, h+.004), None, .05)
        a, b = Mesh(), Mesh()
        lid(-w/2-.08, -.15, a)
        lid(.0, w/2+.08, b)
        m.add(a, (.2, d/2+.62, .05), .22)
        m.add(b, (.35, d/2+.75, .02), -.35)
        for i in range(4):
            block(m, (g.uniform(-1, 1), d/2+g.uniform(.4, 1.1), 0), g, .2)
    return m


def throne():
    """A white throne: the seat is the foot of a bone arch, its back 2.6 m high, a crystal at the crown."""
    m = Mesh()
    slab(m, TRIM, -.95, -.75, .95, .85, 0, .23, .03, row=band("mould"))
    slab(m, TRIM, -.42, -.30, .42, .42, .23, .67, .03, row=band("wells"))
    for q in (-1, 1):
        slab(m, TRIM, *(sorted((q*.42, q*.62))[0:1]), -.42, max(q*.42, q*.62), .42, .23, .98, .03, row=band("script"))
    f = Face((.70, -.42, .23), (-.70, -.42, .23), (.70, -.42, 2.9), (-.70, -.42, 2.9))
    o = bone(1.4, 2.6, s=.7)
    for y, s in ((-.42, 1), (-.66, -1)):
        P = [(.7-p[0] if s > 0 else .7-p[0], y, .23+p[1]) for p in o]
        m.poly(TRIM, P if (np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0]))[1] > 0) == (s > 0) else P[::-1], [((p[0]+.7)/4, .76+(p[2]-.23)/2.6*.23) for p in (P if (np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0]))[1] > 0) == (s > 0) else P[::-1])], 1.)
    for i in range(1, len(o)):
        a, b = o[i], o[(i+1) % len(o)]
        c = ((.7-a[0]-b[0]+.7)/2, (a[1]+b[1])/2+.23)
        toward(m, WHITE, ((.7-a[0], -.42, .23+a[1]), (.7-b[0], -.42, .23+b[1]), (.7-b[0], -.66, .23+b[1]), (.7-a[0], -.66, .23+a[1])), (c[0]*9, -.54, .5+(c[1]-.5)*9), .9)
    parts.band(m, f, o, .13, .06, TRIM, band("plain"))
    crystal(m, (0, -.40, 2.25), .34, .07, seed=5)
    m.solid((0, .05, .115), (1.9, 1.6, .23))
    m.solid((0, .06, .45), (.84, .72, .44))
    for q in (-1, 1):
        m.solid((q*.52, 0, .6), (.2, .84, .76))
    m.solid((0, -.54, 1.5), (1.3, .26, 2.6))
    return m


def plinth(w=.8, h=.9, rods=False, row="wells"):
    """A square plinth. rods: a pair of silver rods stands on it, for one of the posed dead."""
    m = Mesh()
    slab(m, TRIM, -w/2-.08, -w/2-.08, w/2+.08, w/2+.08, 0, .14, .02, row=band("mould"))
    slab(m, TRIM, -w/2+.04, -w/2+.04, w/2-.04, w/2-.04, .14, h-.10, 0, row=band(row))
    slab(m, TRIM, -w/2-.03, -w/2-.03, w/2+.03, w/2+.03, h-.10, h, .02, row=band("plain"), under=True)
    m.solid((0, 0, h/2), (w, w, h))
    if rods:
        for q in (-1, 1):
            craft.member(m, (q*.13, -.10, h), (q*.10, -.10, h+1.25), .026, .026, SILVER, "bar", arris=0.)
            craft.member(m, (q*.13, -.10, h), (q*.13, -.10, h+.05), .09, .09, SILVER, "strap", arris=.004)
        craft.member(m, (-.12, -.10, h+.86), (.12, -.10, h+.86), .02, .05, SILVER, "strap", arris=0.)
    return m


def cabinet(w=1.8, h=2.1, d=.52, shelves=4):
    """A stone press against a wall: open shelves 0.44 m deep between two half columns, for scrolls, tools and glass."""
    m = Mesh()
    slab(m, TRIM, -w/2, 0, w/2, d, 0, .16, .02, row=band("mould"))
    m.solid((0, d/2, .08), (w, d, .16))
    for q in (-1, 1):
        x0, x1 = sorted((q*w/2, q*(w/2-.14)))
        slab(m, TRIM, x0, 0, x1, d-.03, .16, h-.2, 0, row=band("flutes"))
        m.solid(((x0+x1)/2, d/2, h/2), (.14, d, h))
    m.quad(WHITE, (w/2, .03, .16), (-w/2, .03, .16), (-w/2, .03, h-.2), (w/2, .03, h-.2), None, .5)
    m.solid((0, .02, h/2), (w, .04, h))
    for i in range(1, shelves):
        z = .16+(h-.36)*i/shelves
        slab(m, TRIM, -w/2+.14, .03, w/2-.14, d-.05, z-.05, z, .008, row=band("plain"), under=True)
        m.solid((0, d/2, z-.025), (w-.28, d-.08, .05))
    slab(m, TRIM, -w/2-.05, 0, w/2+.05, d+.05, h-.2, h, .03, row=band("script"), under=True)
    m.solid((0, d/2, h-.1), (w, d, .2))
    return m


# ---- the round: seats, rims, shafts, domes ------------------------------------------------------------------------------------------------------------------

def arc(r, a0, a1, n):
    A = np.linspace(a0, a1, n+1)
    return np.stack([r*np.cos(A), r*np.sin(A)], -1)


def ringband(m, mat, r0, z0, r1, z1, a0, a1, n=2, row=None, col=1.):
    """The piece of a cone between two rings, seen from above or from within the ring."""
    p, q = arc(r0, a0, a1, n), arc(r1, a0, a1, n)
    P = np.stack([np.column_stack((p, np.full(n+1, z0))), np.column_stack((q, np.full(n+1, z1)))])
    k = TILE[mat]
    s = np.linspace(a0, a1, n+1)*max(r0, r1)/k
    L = math.hypot(r1-r0, z1-z0)
    v = (0, L/k) if row is None else row
    uv = np.stack([np.stack([s, 0*s+v[0]], -1), np.stack([s, 0*s+v[1]], -1)])
    c = np.broadcast_to(np.asarray(col, float).reshape(-1, 1) if np.ndim(col) else float(col), (2, n+1))
    m.grid(mat, P, uv, c, True)
    N = m.parts[mat][-1][3].reshape(-1, 3).mean(0)
    X = P.reshape(-1, 3).mean(0)
    want = np.array((-X[0], -X[1], 0))*(abs(z1-z0) > abs(r1-r0))+np.array((0, 0, 9.))*(abs(z1-z0) <= abs(r1-r0))
    if N @ want < 0:
        m.parts[mat].pop()
        m.grid(mat, P, uv, c, True, back=True)
    return m


def seats(rows=10, r0=7.5, deep=.80, rise=.42, span=math.pi/12, state="whole", seed=0, aisle=False):
    """A wedge of curved seats, 15 degrees about the +x axis, rising outward from the stage at z = 0. state: whole, worn, broken. aisle: a stair of half steps up its middle."""
    m, g = Mesh(), rng(f"seats{state}{seed}{aisle}")
    a0, a1 = -span/2, span/2
    n = 3
    for i in range(rows):
        r, z = r0+i*deep, i*rise
        lost = state == "broken" and g.random() < .45
        o = g.uniform(-.03, .03)*(state != "whole")
        cut = sorted((a0+span*g.uniform(.1, .5), a0+span*g.uniform(.55, .95))) if lost else None
        for b0, b1, gone in ((a0, cut[0], 0), (cut[0], cut[1], 1), (cut[1], a1, 0)) if lost else ((a0, a1, 0),):
            k = max(1, round(n*(b1-b0)/span))
            if gone:                                        # the seat has broken away to its bed of rubble
                ringband(m, COVER, r+.12, z, r+deep, z+rise*.7, b0, b1, k, (.752, .99), .7)
                for q, s in ((b0, 1), (b1, -1)):
                    d, e = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q), math.cos(q), 0))
                    toward(m, WHITE, [d*r+(0, 0, z), d*(r+deep)+(0, 0, z), d*(r+deep)+(0, 0, z+rise), d*r+(0, 0, z+rise)], d*(r+.4)+e*s*3+(0, 0, z+.3), .8)
                q = (b0+b1)/2
                block(m, (math.cos(q)*(r+.3), math.sin(q)*(r+.3), z+.05), g, .42)
                continue
            ringband(m, TRIM, r+.07, z, r+.05, z+rise*.62, b0, b1, k, band("knots") if i % 3 == 0 else (.01, .09), [.5, .74])
            ringband(m, TRIM, r+.05, z+rise*.62, r-.02+o, z+rise*.80, b0, b1, k, (.02, .05), .62)
            ringband(m, WHITE, r-.02+o, z+rise*.80, r+o, z+rise, b0, b1, k, None, .95)
            ringband(m, WHITE, r+o, z+rise, r+deep*.52, z+rise-.012*(state != "whole"), b0, b1, k, None, 1.)
            ringband(m, PAVE, r+deep*.52, z+rise-.012*(state != "whole"), r+deep+.08, z+rise-.02, b0, b1, k, None, [.9, .62])
        q = 0.
        m.solid(((r+deep/2)*math.cos(q), 0, z+rise/2-.3), (deep+.10, 2*(r+deep)*math.tan(span/2), rise+.6))
        if aisle:
            w = .55
            slab(m, PAVE, r-.42, -w, r+.02, w, z-.02, z+rise/2, .02, .95)
            slab(m, WHITE, r-.02, -w, r+deep, w, z+rise-.05, z+rise+.015, .02, .95)
            m.solid((r-.2, 0, z+rise/4), (.44, 2*w, rise/2))
        elif state != "whole" and g.random() < .25:
            root(m, [((r+.4)*math.cos(q)+.0, g.uniform(-.8, .8)+t*.25, z+rise+.02-.05*(t == 0)) for t in range(5)], .045)
    return m


def disc(r=7.5, n=48, mark=True):
    """A round paved stage with a ring of script and the well at its middle."""
    m = Mesh()
    k = TILE[PAVE]
    for r0, r1, row, mat in ((r-.02, r-.55, band("script"), TRIM), (r-.55, r*.55, None, PAVE), (r*.55, r*.55-.45, band("knots"), TRIM), (r*.55-.45, 1.3, None, PAVE), (1.3, .02, band("wells"), TRIM)) if mark else ((r, .02, None, PAVE),):
        a, b = arc(r0, 0, math.tau, n), arc(r1, 0, math.tau, n)
        P = np.stack([np.column_stack((a, 0*a[:, 0])), np.column_stack((b, 0*b[:, 0]))])
        s = np.linspace(0, max(1, round(math.tau*r0/4)), n+1)
        uv = np.stack([np.stack([s, 0*s+row[0]], -1), np.stack([s, 0*s+row[1]], -1)]) if row else P[..., :2]/k
        m.grid(mat, P, uv, .95, False)
        if m.parts[mat][-1][3][..., 2].mean() < 0:
            m.parts[mat].pop()
            m.grid(mat, P, uv, .95, False, back=True)
    for i in range(6):
        m.solid((0, 0, -.25), (2*r*math.cos(math.pi/12), 2*r*math.sin(math.pi/12), .5), i*math.pi/6)
    return m


def rim(r=12., wide=1.5, top=1., deep=2.6, span=math.pi/12, state="whole", seed=0):
    """A wedge of a basin's wall about +x: a broad rim to walk on, carved without, a drop to the basin's floor within. state broken: its lip has slid in."""
    m, g = Mesh(), rng(f"rim{state}{seed}")
    a0, a1, n = -span/2, span/2, 3
    R = r+wide
    low = .0 if state == "whole" else -.35
    ringband(m, WHITE, r, -deep, r, top+low-.12, a0, a1, n, None, [.35, .9])
    ringband(m, TRIM, r-.07, top+low-.12, r-.07, top+low, a0, a1, n, (.02, .05), .95)
    ringband(m, PAVE, r-.07, top+low, R+.07, top, a0, a1, n, None, 1.)
    for z0, z1, o0, o1, row in ((-.7, -.02, .22, .22, (.13, .24)), (-.02, .06, .22, .02, (.13, .16)), (.06, top-.14, .02, .02, band("wells")), (top-.14, top, .09, .07, (.02, .05))):      # outside
        a, b = arc(R+o0, a0, a1, n), arc(R+o1, a0, a1, n)
        P = np.stack([np.column_stack((a, 0*a[:, 0]+z0)), np.column_stack((b, 0*b[:, 0]+z1))])
        s = np.linspace(a0, a1, n+1)*R/4
        m.grid(TRIM, P, np.stack([np.stack([s, 0*s+row[0]], -1), np.stack([s, 0*s+row[1]], -1)]), [[.7]*(n+1), [1.]*(n+1)] if z0 < 0 else .97, True)
        if m.parts[TRIM][-1][3].reshape(-1, 3).mean(0)[0] < 0 and z1-z0 > .1:
            u = m.parts[TRIM].pop()
            m._put(TRIM, *[x[:, ::-1] for x in u[:3]], -u[3][:, ::-1])
    if state != "whole":
        for i in range(4):
            block(m, (r-g.uniform(.1, .7), g.uniform(-1.2, 1.2), -deep+.2), g, .6)
    m.solid((r+wide/2, 0, (top+low*.5-deep)/2), (wide+.14, 2*R*math.tan(span/2), top+low*.5+deep))
    return m


def steps(w=2.4, rise=1., tread=.32, riser=.166, cheeks=True):
    """A free flight against a wall: its top step ends at y = 0 at height `rise`, its foot is on -y."""
    m = Mesh()
    n = max(1, round(rise/riser))
    h = rise/n
    for i in range(n):
        slab(m, PAVE, -w/2, -(n-i)*tread, w/2, 0. if i == n-1 else -(n-i-1)*tread+.02, i*h-(.3 if i == 0 else .0), (i+1)*h, .015, .95)
        m.solid((0, -(n-i)*tread/2, (i+.5)*h-.1), (w, (n-i)*tread, h+.2))
    if cheeks:
        L = n*tread
        for q in (-1, 1):
            x0, x1 = sorted((q*w/2, q*(w/2+.34)))
            slab(m, TRIM, x0, -L-.1, x1, 0, -.3, .42, .02, row=band("mould"))
            slab(m, TRIM, x0, -L*.5, x1, 0, .40, rise+.12, .02, row=band("plain"))
            m.solid(((x0+x1)/2, -L/2, .05), (.34, L+.1, .74))
            m.solid(((x0+x1)/2, -L/4, rise/2), (.34, L/2, rise+.2))
    return m


SIDES_OF = {8: 3.6213, 12: 5.5981}                          # a ring of 3 m bays: how many, and how far their faces are from the middle


def round_floor(n=12, mat=PAVE, mark=True, z=0.):
    m = disc(SIDES_OF[n]/math.cos(math.pi/n)+.02, 24, mark)
    return m


def dome(n=8, high=2.8, eye=0., broken=0., seed=0):
    """The ceiling of a round room, its foot at z = 0: ribs on the piers, wells cut between. eye: radius of the opening at its crown. broken: the share of its panels gone."""
    m, g = Mesh(), rng(f"dome{n}{seed}")
    R = SIDES_OF[n]/math.cos(math.pi/n)
    lv = 5
    t = np.linspace(0, 1, lv+1)
    q = [(R*math.cos(v*math.pi/2) if not eye else eye+(R-eye)*math.cos(v*math.pi/2), high*math.sin(v*math.pi/2)) for v in t]
    for i in range(n):
        a0, a1 = (i-.5)*math.tau/n, (i+.5)*math.tau/n
        for j in range(lv):
            (r0, z0), (r1, z1) = q[j], q[j+1]
            if g.random() < broken and j > 0:
                continue
            P = [np.array((r*math.cos(a), r*math.sin(a), z)) for r, z, a in ((r0, z0, a0), (r0, z0, a1), (r1, z1, a1), (r1, z1, a0))]
            v0, v1 = band("wells")
            u = (0, .25*max(1, round(12/n)))
            toward_uv(m, TRIM, P if r1 > .05 else P[:3], (0, 0, -.5), [(u[0], v0), (u[1], v0), (u[1] if r1 > .05 else u[1]/2, v1), (u[0], v1)][:4 if r1 > .05 else 3], (.9, .85, .78, .7, .62)[j])
        craft.bent(m, [np.array(((r-.05)*math.cos(a0), (r-.05)*math.sin(a0), z-.05)) for r, z in q[:-1 if not eye else None]], .20, .22, RIB, "rib", up=(-math.sin(a0), math.cos(a0), 0), arris=0.)
    m.solid((0, 0, high+.3), (R*1.2, R*1.2, .5))
    return m


RIB = craft.Stock(TRIM, {"rib": (.89, .985), "end": (.89, .985)}, 4.)


def toward_uv(m, mat, P, eye, uv, col):
    P = np.array(P, float)
    n = np.cross(P[1]-P[0], P[2]-P[0])
    if n @ (np.asarray(eye, float)-P[0]) < 0:
        P, uv = P[::-1], uv[::-1]
    (m.tris if len(P) == 3 else lambda k, Q, u, c: m.quad(k, *Q, u, c))(mat, P, uv, col)


def spiral_step(rise=.75, n=5, wide=1.45, ring=12):
    """The stair of a shaft, one bay of it: five steps that stand out of the wall. The bay's face is at y = 0, the room on +y; it rises towards -x, to the left of whoever faces the wall."""
    m = Mesh()
    ap = SIDES_OF[ring]
    half = math.pi/ring
    A = np.linspace(half, -half, n+1)
    pt = lambda a, r: np.array((r*math.sin(a), ap-r*math.cos(a), 0.))
    for i in range(n):
        a, b = A[i], A[i+1]
        z = rise*(i+1)/n
        ro = lambda a: ap/math.cos(a)
        P = [pt(a, ro(a)), pt(b, ro(b)), pt(b, ap-wide), pt(a, ap-wide)]
        up = [p+(0, 0, z) for p in P]
        dn = [p+(0, 0, z-.34) for p in P]
        toward(m, PAVE, up, (0, 2, 50), 1.)
        toward(m, WHITE, dn, (0, 2, -50), .5)
        toward_uv(m, TRIM, [dn[3], dn[2], up[2], up[3]], (0, ap*3, z), [(0, .13), (.12, .13), (.12, .24), (0, .24)], .95)
        toward(m, WHITE, [dn[0], dn[3], up[3], up[0]], (60, 1, z), .72)
        c = (pt((a+b)/2, ap-wide/2))
        m.solid((c[0], c[1], z-.2), (abs(P[0][0]-P[1][0])+.12, wide, .4), (a+b)/2)
    return m


def half_dome(r=8.5, foot=3.2, part=12, seed=0):
    """Half of a great white dome, split down one side: `part` wedges of 15 degrees about the middle, its broken edge ragged. Seen from both sides."""
    m, g = Mesh(), rng(f"half{seed}")
    lv = 9
    t = np.linspace(0, 1, lv+1)
    prof = [(r, 0), (r, foot)]+[(r*math.cos(v*math.pi/2)**.9, foot+r*.92*math.sin(v*math.pi/2)) for v in t[1:]]
    top = [lv+1]*(part+1)
    for i in range(part+1):
        e = min(i, part-i)
        top[i] = min(lv+1, 2+round(e*1.9+g.uniform(-.8, .8))) if e < 5 else lv+1
    a = lambda i: (i-part/2)*math.pi/12
    k = TILE[WHITE]
    for i in range(part):
        for j in range(lv+1):
            if j >= min(top[i], top[i+1])+(1 if abs(top[i]-top[i+1]) > 1 and g.random() < .5 else 0):
                continue
            (r0, z0), (r1, z1) = prof[j], prof[j+1]
            f = lambda q, v, off: np.array(((q-off)*math.cos(v), (q-off)*math.sin(v), z0 if q is r0 else z1))
            for off, eye in ((0., 1), (.55, -1)):
                P = [np.array(((q-off*(q > .5))*math.cos(v), (q-off*(q > .5))*math.sin(v), z-off*.6*(j > 1))) for q, z, v in ((r0, z0, a(i)), (r0, z0, a(i+1)), (r1, z1, a(i+1)), (r1, z1, a(i)))]
                c = sum(P)/4
                want = c+(np.array((c[0], c[1], c[2]*.8)))*eye*2
                u = [(i*r*.26/k, j*1.35/k), ((i+1)*r*.26/k, j*1.35/k), ((i+1)*r*.26/k, (j+1)*1.35/k), (i*r*.26/k, (j+1)*1.35/k)]
                if eye < 0 and j > 0:
                    toward_uv(m, TRIM, P if r1 > .1 else P[:3], want, [(i*.25, .752), (i*.25+.25, .752), (i*.25+.25, .998), (i*.25, .998)][:4 if r1 > .1 else 3], .8)
                else:
                    toward_uv(m, WHITE, P if r1 > .1 else P[:3], want, u[:4 if r1 > .1 else 3], .95 if eye > 0 else .8)
            for side in (i, i+1):                            # the thickness where it broke
                o = i-1 if side == i else i+1
                if not 0 <= o < part or j >= min(top[o], top[o+1]):
                    v = a(side)
                    P = [np.array((q*math.cos(v), q*math.sin(v), z)) for q, z in ((r0, z0), (r0-.55, z0-.33*(j > 1)), (r1-.55*(r1 > .5), z1-.33*(j > 0)), (r1, z1))]
                    toward(m, WHITE, P, np.array((r*math.cos(v), r*math.sin(v), z0))+np.array((-math.sin(v), math.cos(v), 0))*(20 if side == i+1 else -20), .72)
            if j+1 >= min(top[i], top[i+1]) and r1 > .5:
                P = [np.array((q*math.cos(v), q*math.sin(v), z1-d)) for q, v, d in ((r1, a(i), 0), (r1, a(i+1), 0), (r1-.55, a(i+1), .33), (r1-.55, a(i), .33))]
                toward(m, WHITE, P, (0, 0, 90), .85)
        v = a(i)+math.pi/24
        m.solid(((r-.28)*math.cos(v), (r-.28)*math.sin(v), foot/2+.6), (.6, 2*r*math.tan(math.pi/24), foot+1.2), v)
    for i in range(0, part+1, 2):                            # ribs without
        j1 = min(top[i], lv)
        P = [np.array(((q+.05)*math.cos(a(i)), (q+.05)*math.sin(a(i)), z)) for q, z in prof[:j1]]
        if len(P) > 1:
            craft.bent(m, P, .42, .30, RIB, "rib", up=(-math.sin(a(i)), math.cos(a(i)), 0), arris=.03)
    return m


def keystone(live=True):
    """A keystone on its stand: a tall wedge of white stone that hangs in a bone of bronze over a glowing well."""
    m = Mesh()
    slab(m, TRIM, -.62, -.62, .62, .62, 0, .18, .02, row=band("mould"))
    slab(m, TRIM, -.44, -.44, .44, .44, .18, .62, 0., row=band("wells"))
    slab(m, TRIM, -.50, -.50, .50, .50, .62, .72, .02, row=band("plain"))
    o = bone(1.0, 1.75, 8)
    for y in (-.20, .20):
        craft.bent(m, [np.array((x, y, .72+z)) for x, z in o[1:]]+[np.array((o[0][0], y, .72))], .05, .06, BRONZE, "strap", up=(0, 1, 0), arris=.006)
    P = [(-.17, 1.95), (.17, 1.95), (.11, 1.18), (0, 1.02), (-.11, 1.18)]
    mat = WELK if live else WHITE
    for y, s in ((-.12, -1), (.12, 1)):
        toward(m, mat, [(x, y, z) for x, z in P[:4]], (0, s*9, 1.5))
        toward(m, mat, [(x, y, z) for x, z in (P[0], P[3], P[4])], (0, s*9, 1.5))
    for i in range(5):
        a, b = P[i], P[(i+1) % 5]
        toward(m, mat, [(a[0], -.12, a[1]), (b[0], -.12, b[1]), (b[0], .12, b[1]), (a[0], .12, a[1])], ((a[0]+b[0])*20, 0, 1.55+((a[1]+b[1])/2-1.55)*20), .9)
    if not live:
        for q in range(3):
            craft.member(m, np.array((-.1+q*.08, .122, 1.2+q*.1)), np.array((.02+q*.05, .122, 1.75)), .012, .012, BRONZE, "bar", arris=0.)
    spun(m, (0, 0, .72), [(.24, .0, "plain"), (.21, .05, "plain"), (.02, .02, WELK if live else "plain")], 10)
    m.solid((0, 0, .36), (1., 1., .72))
    m.solid((0, 0, 1.6), (.9, .45, 1.8))
    return m


def sluice(open_=.25):
    """A gate that opens only inward: a round white stone in a slot between two half columns, silted to its middle."""
    m = Mesh()
    for q in (-1, 1):
        slab(m, TRIM, *sorted((q*1.15, q*1.65))[:1], -.25, max(q*1.15, q*1.65), .45, 0, 3.6, .03, row=band("flutes"))
        m.solid((q*1.4, .1, 1.8), (.5, .7, 3.6))
    slab(m, TRIM, -1.8, -.3, 1.8, .55, 3.6, 4.1, .04, row=band("script"), under=True)
    m.solid((0, .1, 3.85), (3.6, .8, .5))
    n = 20
    A = np.linspace(0, math.tau, n+1)
    c = np.array((open_*2, .05, 1.42))
    for y, s in ((.20, 1), (-.10, -1)):
        for r0, r1, row in ((1.40, 1.05, band("knots")), (1.05, .42, band("wells")), (.42, .01, band("plain"))):
            G = np.stack([np.stack([c[0]+r*np.cos(A), 0*A+c[1]+y, c[2]+r*np.sin(A)], -1) for r in (r0, r1)])
            uv = np.stack([np.stack([A/math.tau*2, 0*A+v], -1) for v in row])
            m.grid(TRIM, G, uv, .95, True)
            if m.parts[TRIM][-1][3][..., 1].mean()*s < 0:
                m.parts[TRIM].pop()
                m.grid(TRIM, G, uv, .95, True, back=True)
    G = np.stack([np.stack([c[0]+1.4*np.cos(A), 0*A+c[1]+y, c[2]+1.4*np.sin(A)], -1) for y in (-.10, .20)])
    m.grid(WHITE, G, np.stack([np.stack([A*.35, 0*A+v], -1) for v in (0, .08)]), .8, True)
    m.solid((c[0], .10, 1.42), (2.4, .3, 2.7))
    return m


def silt(x0, y0, x1, y1, high, seed=0, edge=.02):
    """A drift of grey silt over a floor or a fen. high(x, y): how deep it lies."""
    m, g = Mesh(), rng(f"silt{seed}")
    nx, ny = max(2, round((x1-x0)/1.0)), max(2, round((y1-y0)/1.0))
    X, Y = np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1)
    P = np.array([[(x, y, high(x, y)+(.05*math.sin(x*2.3)*math.sin(y*1.9) if high(x, y) > .1 else 0)) for y in Y] for x in X])
    C = np.clip(.62+.25*np.clip(P[..., 2], 0, 1.4)+g.uniform(-.06, .06, P.shape[:2]), .3, 1.)
    m.grid(SILT, P, P[..., :2]/TILE[SILT], C, True)
    if m.parts[SILT][-1][3][..., 2].mean() < 0:
        m.parts[SILT].pop()
        m.grid(SILT, P, P[..., :2]/TILE[SILT], C, True, back=True)
    from lite import collide
    for h in collide.follow(m.parts[SILT][-1][0], skin=.2, pitch=.5):
        m.hull(h)
    return m


def stake(h=2.3, seed=0, carved=True):
    """A ward-stake of the Veesa-Teeleel, driven in and leaning; carved: a face looks out of it."""
    from stock import F, W
    m, g = Mesh(), rng(f"stake{seed}")
    lean = np.array((g.uniform(-.06, .06), .22, 1.))
    a = np.array((0, 0, -.4))
    P = [a+lean*t for t in np.linspace(0, h+.4, 6)]
    craft.bent(m, P, .17, .15, W, "beam0", arris=.03, taper=.7, col=.85)
    top = P[-1]
    craft.bent(m, [top-(0, 0, .05), top+(0, .12, .20), top+(0, .30, .26)], .10, .08, W, "beam1", arris=.02, taper=.3, col=.9)
    if carved:
        for q in (-1, 1):
            c = a+lean*(h*.92)+(q*.05, .085, 0)
            craft.member(m, c, c+(q*.02, .03, .10), .05, .05, W, "edge", arris=.01, col=1.1)
            craft.member(m, a+lean*(h*.80)+(q*.075, .07, 0), a+lean*(h*.84)+(q*.02, .13, 0), .03, .03, W, "edge", arris=0., col=1.1)
    craft.lashing(m, a+lean*(h*.62), lean, .17, .15, 5, .016, F)
    for i in range(3):
        p = a+lean*(h*.60)
        craft.rope(m, [p+(.09*(i-1), .09, 0), p+(.10*(i-1), .12, -.22-.06*i), p+(.11*(i-1), .11, -.40-.10*i)], .012, F, sides=4)
    m.solid((0, .22*h/2, h/2), (.2, .4, h))
    return m
