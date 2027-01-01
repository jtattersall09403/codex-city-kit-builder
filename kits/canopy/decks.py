"""Everything a person walks on in the trees: ring decks, straight decks, rope bridges, stairs that wind round a trunk, notched logs, props.

    ring(t, z, wide, a0, a1)       a deck round a trunk from eighth a0 to a1, on braces that spring from the bark
    span(a, b, wide)               a straight deck between two points, on poles or braces
    bridge(a, b, sag)              planks on ropes; cut=.6 leaves the far part hanging
    winder(t, z0, z1, a0)          a stair round a trunk: kind "plank", "root" or "shelf"; gives the angle it ends at
Every rail is young root or rope on bark poles. Each piece carries its solids. Metres; z is the walked top.
"""
import math

import numpy as np
from shapely import Polygon

import rootkit as rk
from lite import cover, craft, mesh
from rootkit import FIBRE, HEART, LIVE, STRAND, WOOD, spline, tube, unit

TH = .055


def lash(M, at, axis, r, turns=4):
    craft.lashing(M, at, axis, 2*r, 2*r, turns, .020, FIBRE)


def pole(M, a, b, r, col=.85, sides=6, bark="bark"):
    """A pole with its bark on."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    n = max(2, int(L/1.2)+1)
    tube(M, a+(b-a)*np.linspace(0, 1, n)[:, None]+(0.02*np.sin(np.arange(n)*2.1+a[0]))[:, None]*np.array([1, .6, 0]), [r*1.05, r*.92], sides, STRAND, LIVE*col, tip=True, round_=.15)


def rail(M, P, high=1.0, every=1.7, seed=1, gaps=(), lash_=True):
    """Posts along P with a root led over them and a rope under it. P: the edge of the deck at its walked top. gaps: shares of its length left open, (from, to)."""
    g = rk.rng(seed)
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    at = lambda q: np.stack([np.interp(q, s, P[:, i]) for i in range(3)], -1)
    runs, c = [], 0.
    for a, b in sorted(gaps):
        runs.append((c, a*s[-1])), 0
        c = b*s[-1]
    runs.append((c, s[-1]))
    for a, b in runs:
        if b-a < .5:
            continue
        n = max(1, round((b-a)/every))
        T = []
        for q in np.linspace(a, b, n+1):
            p = at(q)
            h = high*g.uniform(.96, 1.10)
            t = p+(g.uniform(-.04, .04), g.uniform(-.04, .04), h)
            pole(M, p-(0, 0, .30), t+(0, 0, .10), g.uniform(.050, .066), g.uniform(.65, .9), 7)
            if lash_:
                craft.bind(M, t-(0, 0, .01), (0, 0, 1.), .062, 3, FIBRE, .013)
            T.append(t)
        for dz, r, w in ((0, .046, 0), (-.40, .021, 1), (-.68, .019, 1)):
            Q = [T[0]+(0, 0, dz)]
            for u, v in zip(T, T[1:]):
                Q += [(u+v)/2+(0, 0, dz-.05-.04*w), v+(0, 0, dz)]
            if w:
                rk.wand(M, spline(Q, len(Q)*2), r, row="rope", sides=5, col=.8)
            else:
                tube(M, spline(Q, len(Q)*3)+np.array([0, 0, 1.])*(.018*np.sin(np.arange(len(Q)*3)*1.9+seed))[:, None], [r, r*.85, r*1.1, r*.9, r], 7, STRAND, LIVE*.9, tip=False)
        for u, v in zip(T, T[1:]):
            m, d = (u+v)/2, v-u
            M.solid((m[0], m[1], m[2]-high/2+.05), (np.hypot(*d[:2]), .10, high+abs(d[2])), math.atan2(d[1], d[0]))


def deckboards(M, poly, way, z, seed=0):
    cover.boards_over(M, poly, way, z, WOOD, .24, TH, .82, (0, .02))


def under(M, poly, z):
    """The shaded underside of the boards."""
    q = np.asarray(poly.exterior.coords)[:-1]
    q = q if poly.exterior.is_ccw else q[::-1]
    M.poly("RooWood", np.column_stack([q[::-1], np.full(len(q), z-TH-.004)]), np.column_stack([q[::-1, 1]/2, .52+(q[::-1, 0]*.0)+(q[::-1, 0]/.24 % 1)*.0+.45*((q[::-1, 0]-q[:, 0].min())/max(1e-6, np.ptp(q[:, 0])))]), .30)
    M.poly("RooWood", np.column_stack([q, np.full(len(q), z-.030)]), np.column_stack([q[:, 1]/2, .52+.44*((q[:, 0]-q[:, 0].min())/max(1e-6, np.ptp(q[:, 0])))]), .42)          # what is seen between two boards


def ring(t, z, wide=2., a0=0, a1=8, gaps=(), brace=True, seed=1, rails=True):
    """In eighths. Its inner edge is cut to the bark, its outer is eight-sided. gaps: angles where a bridge or a stair meets it, (angle, metres)."""
    M = mesh.Mesh()
    g = rk.rng(seed)
    c = t.axis(z)
    whole = a1-a0 >= 8
    out = float(np.max(t.rad(np.linspace(-3.1, 3.1, 40), z)))+wide
    E = a0*rk.EIGHTH+np.arange(0, a1-a0+1)*rk.EIGHTH
    ro = out/math.cos(rk.EIGHTH/2)*.985
    O = [(ro*math.cos(e), ro*math.sin(e)) for e in E]
    for i in range(a1-a0):
        A = np.linspace(E[i], E[i+1], 6)
        r = t.rad(A, z)-.10
        inner = [(q*math.cos(a), q*math.sin(a)) for q, a in zip(r, A)]
        P = Polygon([O[i], O[i+1]]+inner[::-1]).buffer(0)
        P = Polygon([(x+c[0], y+c[1]) for x, y in P.exterior.coords])
        m = (E[i]+E[i+1])/2
        deckboards(M, P, (-math.sin(m), math.cos(m)), z)
        under(M, P, z)
        q = np.array(P.exterior.coords)
        M.hull(np.concatenate([np.column_stack([q, np.full(len(q), v)]) for v in (z, z-.16)]))
        a, b = np.array([*O[i], 0])+c, np.array([*O[i+1], 0])+c
        pole(M, a-(0, 0, .16)+unit(a-b)*.12, b-(0, 0, .16)+unit(b-a)*.12, .10, .75)          # the outer bearer
    for e in (E[:-1] if whole else E):
        o = np.array([math.cos(e), math.sin(e), 0])
        tip = c+o*(ro-.05)-(0, 0, .24)
        pole(M, t.point(e, z-.24, -.2), tip+o*.22, .095, .7)
        if brace:
            k = tip-o*.35
            b = t.point(e, z-1.5-.45*wide, -.25)
            tube(M, spline([b, (b+k)/2-(0, 0, .12)+o*.10, k+(0, 0, .06)], 6), [.15, .11, .085], 6, STRAND, LIVE*g.uniform(.65, .85), tip=False)
            lash(M, k-(0, 0, .03), unit(k-b), .10)
    if rails:
        L = np.vstack([O, O[:1]]) if whole else np.array(O)
        L = L[:-1] if whole else L
        P = np.column_stack([L*.97+c[:2], np.full(len(L), z)])
        for i, (u, v) in enumerate(zip(P, P[1:] if not whole else np.vstack([P[1:], P[:1]]))):
            s, G = np.linalg.norm(v-u), []
            for a, w in gaps:
                d = np.array([math.cos(a), math.sin(a)])
                e = (v-u)[:2]/s
                D = np.array([[d[0], -e[0]], [d[1], -e[1]]])
                if abs(np.linalg.det(D)) < 1e-6:
                    continue
                k, q = np.linalg.solve(D, (u-c)[:2])
                if k > 0 and -w/2 < q < s+w/2:
                    G.append((max(0, (q-w/2)/s), min(1, (q+w/2)/s)))
            rail(M, [u, v], seed=seed+i, gaps=G)
    return M


def span(a, b, wide=1.8, z=None, legs=True, foot=None, seed=1, rails=(1, 1), every=2.6, gaps=((), ())):
    """A straight deck. gaps: for its right and its left rail, the shares of its length left open. foot(x, y): where its poles stand; None and it is carried at its ends alone."""
    M, g = mesh.Mesh(), rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit((b-a)*(1, 1, 0))
    s = np.array([-f[1], f[0], 0])
    L = np.linalg.norm((b-a)[:2])
    n = max(1, round(L/3.2))
    for i in range(n):
        p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n
        if abs(b[2]-a[2]) < .02:
            P = Polygon([(p+s*wide/2)[:2], (p-s*wide/2)[:2], (q-s*wide/2)[:2], (q+s*wide/2)[:2]])
            deckboards(M, P, s[:2], a[2])
            under(M, P, a[2])
        else:
            m = max(2, round(np.linalg.norm(q-p)/.27))
            for k in range(m):
                c = p+(q-p)*(k+.5)/m
                w = wide*g.uniform(.96, 1.04)/2
                craft.member(M, c-s*w-(0, 0, TH/2), c+s*w-(0, 0, TH/2), np.linalg.norm(q-p)/m*.94, TH, WOOD, f"board{k % 4}")
        M.hull(np.array([v+s*i_*wide/2+(0, 0, w) for v in (p, q) for i_ in (-1, 1) for w in (0, -.16)]))
    for k in (-1, 1):
        pole(M, a+s*k*(wide/2-.14)-(0, 0, .16)-f*.15, b+s*k*(wide/2-.14)-(0, 0, .16)+f*.15, .09, .7)
        if rails[(k+1)//2]:
            rail(M, np.array([a+s*k*(wide/2-.05), b+s*k*(wide/2-.05)]), seed=seed+k, gaps=gaps[(k+1)//2])
    if foot:
        m = max(1, round(L/every))
        for i in range(m+1):
            c = a+(b-a)*i/m
            for k in (-1, 1):
                p = c+s*k*(wide/2-.12)
                pole(M, (*p[:2], foot(*p[:2])-.6), p-(0, 0, .06), .11, g.uniform(.6, .8), 7)
                M.solid((p[0], p[1], (p[2]+foot(*p[:2]))/2), (.2, .2, max(.1, p[2]-foot(*p[:2]))))
            pole(M, c+s*(wide/2+.12)-(0, 0, .29), c-s*(wide/2+.12)-(0, 0, .29), .085, .65)
            for k in (-1, 1):
                lash(M, c+s*k*(wide/2-.12)-(0, 0, .29), (0, 0, 1.), .11, 3)
    return M


def bridge(a, b, wide=1.15, sag=None, seed=1, cut=None, high=1.0):
    """A rope bridge. sag: how far its middle hangs (a fifteenth of its length). cut: the share left standing before the ropes were cut."""
    M, g = mesh.Mesh(), rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    sag = L/15 if sag is None else sag
    f = unit((b-a)*(1, 1, 0))
    s = np.array([-f[1], f[0], 0])
    if cut:
        k_ = np.linspace(0, 1, 20)
        c_ = a+f*np.minimum(k_*L*.12, 1.2)[:, None]-np.array([0, 0, 1.])*(k_*L*cut)[:, None]
        line = lambda t: np.stack([np.interp(t, k_, c_[:, i]) for i in range(3)], -1)
        L = L*cut
    else:
        line = lambda t: a+(b-a)*np.asarray(t)[..., None]-np.array([0, 0, 1.])*(4*sag*np.asarray(t)*(1-np.asarray(t)))[..., None]
    n = round(L/.29)
    t = np.linspace(0, 1, n+1)
    P = line(t)
    for i in range(n):
        if cut and i and i < n-1 and g.random() < .10:
            continue
        p, q = P[i], P[i+1]
        c, d = (p+q)/2, unit(q-p)
        k = s+d*g.uniform(-.05, .05)
        w = wide/2*g.uniform(.94, 1.06)
        craft.member(M, c-k*w-(0, 0, .02), c+k*w-(0, 0, .02), .23, .042, WOOD, f"board{i % 4}")
    m = max(6, n//3)
    Q = line(np.linspace(0, 1, m+1))
    for k in (-1, 1):
        rk.wand(M, Q+s*k*(wide/2-.10)-(0, 0, .070), .034, row="rope", sides=6, col=.75)
        h = high*(1-.12*np.sin(np.linspace(0, math.pi, m+1)))[:, None]
        H = Q+s*k*(wide/2+.10)+np.array([0, 0, 1.])*h
        rk.wand(M, H, .036, row="rope", sides=6, col=.85)
        rk.wand(M, Q+s*k*(wide/2+.06)+np.array([0, 0, 1.])*h*.5, .020, row="rope", sides=5, col=.75)
        for i in range(m+1):
            rk.wand(M, [Q[i]+s*k*(wide/2-.10)-(0, 0, .09), (Q[i]+H[i])/2+s*k*(wide/4-.01+g.uniform(-.02, .03)), H[i]+(0, 0, .02)], .017, row="rope", sides=4, col=.8)
            if 0 < i < m:          # knotted round the hand rope
                f_ = unit(H[min(i+1, m)]-H[i-1])
                craft.bind(M, H[i], f_, .038, 2, FIBRE, .012)
        for e in (0, -1):          # the posts it is tied to
            if cut and e:
                continue
            p = Q[e]+s*k*(wide/2+.10)
            pole(M, p-(0, 0, .5), p+(0, 0, high+.18), .085, .75, 7)
            lash(M, p+(0, 0, high-.03), (0, 0, 1.), .085, 4)
    if not cut:
        for i in range(0, m, 2):
            j = min(i+2, m)
            M.hull(np.array([Q[v]+s*k*wide/2+(0, 0, w) for v in (i, j) for k in (-1, 1) for w in (0, -.14)]))
            for k in (-1, 1):
                M.hull(np.array([Q[v]+s*k*(wide/2+w)+(0, 0, z) for v in (i, j) for w in (.05, .13) for z in (0, high)]))
    return M


def winder(t, z0, z1, a0=0., way=1, wide=1.15, kind="plank", rise=.21, going=.36, seed=1, rails=True, shelf=None):
    """A stair round the outside of a trunk. Returns (mesh, the angle its top step ends at)."""
    M, g = mesh.Mesh(), rk.rng(seed)
    n = max(2, round((z1-z0)/rise))
    a, H = a0, []
    for i in range(n):
        z = z0+(z1-z0)*(i+1)/n
        r = float(t.rad(a, z))
        da = way*going/(r+wide*.55)
        m = a+da/2
        o, f = np.array([math.cos(m), math.sin(m), 0]), way*np.array([-math.sin(m), math.cos(m), 0])
        p = t.point(m, z, 0)
        w = wide*g.uniform(.94, 1.08)
        if kind == "shelf" and shelf:
            shelf(M, p-o*.10, m, w+.05, going*1.9, seed*100+i)
        elif kind == "root":
            q = p+o*w/2
            for dz, e in ((-.05, 0),):
                b = [p-o*.35-(0, 0, .30), p-(0, 0, .16), q-(0, 0, .09), p+o*w-(0, 0, .07), p+o*(w+.10)+(0, 0, .02)]
                tube(M, spline(b, 8), [.13, .12, .10, .09, .06], 6, STRAND, LIVE*g.uniform(.75, 1.), flat=1.)
            c = q-(0, 0, .02)
            craft.member(M, p-o*.10-(0, 0, .02), p+o*w*.97-(0, 0, .02), going*.95, .06, WOOD, f"board{i % 4}")
        else:
            craft.member(M, p-o*.18-(0, 0, .035), p+o*w-(0, 0, .035), going*1.02, .07, WOOD, f"board{i % 4}")
            if i % 2 == 0:
                b = t.point(m, z-.75, -.12)
                pole(M, b, p+o*w*.80-(0, 0, .07), .055, .7, 5)
        c = p+o*w/2
        M.hull(np.array([c+o*u*w/2+f*v*going*.62+(0, 0, h) for u in (-1, 1) for v in (-1, 1) for h in (0, -.20)]))
        H.append(p+o*(w-.05))
        a += da
    if rails:
        P = np.array(H)
        T, e_ = [], [*range(0, n, 3)]
        for i in e_+([n-1] if n-1-e_[-1] > 1 else []):
            h = P[i]+(g.uniform(-.05, .05), g.uniform(-.05, .05), .98*g.uniform(.95, 1.05))
            tube(M, spline([P[i]-(0, 0, .30), P[i]+(g.uniform(-.03, .03), g.uniform(-.03, .03), .45), h+(0, 0, .09)], 6), [.062, .050, .042], 7, STRAND, LIVE*g.uniform(.66, .88), tip=True, round_=.2)
            craft.bind(M, h-(0, 0, .01), (0, 0, 1.), .050, 3, FIBRE, .012)
            T.append(h)
        if len(T) > 1:
            m_ = 6*len(T)
            Q = spline(T, m_)+np.array([0, 0, 1.])*(.024*np.sin(np.arange(m_)*1.3+seed))[:, None]
            tube(M, Q, [.054, .044, .052, .042, .050], 8, STRAND, LIVE*.9, tip=True)
            for dz in (.36, .64):
                rk.wand(M, spline(np.array(T)-(0, 0, dz), m_), .020, row="rope", sides=5, col=.8)
        for u, v in zip(P, P[1:]):
            M.hull(np.array([q+(0, 0, h) for q in (u, v) for h in (0, 1.)]+[q*np.array([1.01, 1.01, 1])+(0, 0, h) for q in (u, v) for h in (0, 1.)]))
    return M, a


def notched(a, b, r=.26, seed=1):
    """A log leant up to a door, steps notched in it."""
    M = mesh.Mesh()
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit(b-a)
    s = unit(np.cross(f, (0, 0, 1.)))
    u = np.cross(s, f)
    tube(M, [a-f*.4, (a+b)/2-(0, 0, .02), b+f*.3], [r*1.05, r, r*.95], 9, STRAND, LIVE*.8, tip=True, round_=.1)
    n = max(2, round((b-a)[2]/.25))
    for i in range(n):
        p = a+(b-a)*(i+.5)/n+u*r*.80
        craft.member(M, p-s*r*.98, p+s*r*.98, .20, .10, WOOD, "beam0")
    M.hull(np.array([p+s*k*r+u*v for p in (a, b) for k in (-1, 1) for v in (r*.9, -r*.5)]))
    return M


def prop(M, foot, head, r=.13, old=False, seed=1, carve=True):
    """A forked prop: its foot in the mud, its fork under what it holds. old: grey, split and mossed."""
    g = rk.rng(seed)
    f, h = np.asarray(foot, float), np.asarray(head, float)
    d = unit(h-f)
    s = unit(np.cross(d, (.3, 1., .1)))
    col = np.array([.62, .72, .50]) if old else LIVE*g.uniform(.85, 1.05)
    k = h-d*.55
    tube(M, spline([f-d*.6, f+(k-f)*.5+s*g.uniform(-.12, .12), k], 7), [r*1.15, r, r*.95], 7, STRAND, col, tip=False)
    for q in (-1, 1):
        tube(M, spline([k-d*.15, k+s*q*.20+d*.25, h+s*q*.32+d*.18], 5), [r*.85, r*.7, r*.45], 6, STRAND, col*.95)
    if carve:          # bands cut round it, one for each year its setter was a child
        for i in range(3+seed % 3):
            p = f+(k-f)*(.32+.06*i)
            lash(M, p, d, r*1.02, 1)
    M.hull(np.array([p+np.array([x, y, 0])*r for p in (f, h) for x in (-1, 1) for y in (-1, 1)]))
