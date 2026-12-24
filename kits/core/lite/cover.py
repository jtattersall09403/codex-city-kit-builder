"""Solved coverings: thatch, reed walls, hung mats, wattle, board floors, hanging moss. Call these first. The shape is yours, the covering is not.

    S = fibre.stock('CbFibre')                                  # your sheet, painted by fibre.sheet(your colours)
    cover.thatch_roof(m, plan, z, lambda d: d*1.1, S)           # a pitched roof over any convex outline
    cover.thatch(m, lambda u, t: point, S)                      # the same thatch on any roof shape: a hull, a dome, a horned ridge
    cover.shingles(m, lambda u, t: point, W)                    # split shingles on any roof shape
    cover.reed_wall(m, a, b, z0, 2.1, S)    cover.mat(m, a, b, z0, .9, S)    cover.wattle(m, a, b, z0, z1, S, wood)
    cover.boards(m, corner, along, across, 4., 3., z, wood)     cover.moss(m, points, 'Moss')

Each was the best of what the cities had made (tools/solved.py list). `python tools/solved.py check <city>` fails a kit that lays one of these
sheet rows by hand. What stays yours: outline, pitch, thickness, course, colours (sheets/fibre.py Fibre), wear (lite/weather.py), what ties it.
Something these cannot do yet: add it here, for every city, and not beside your model.
"""
import math

import numpy as np

from . import craft
from .mesh import inset

unit = craft.unit


def _rng(*p):
    return np.random.default_rng([int(abs(v)*53) % 65521 for v in np.ravel(p)])


def _sheet(m, mat, q, uv, col, n, back=None):
    """A quad lit along n; back: how bright its other side is, or None for one side."""
    craft._quad(m, mat, q, uv, col, [n]*4)
    if back is not None:                                        # 6 mm behind: a cut-out sheet is drawn from both sides, and two in one place flicker
        q = [np.asarray(p, float)-unit(n)*.006 for p in q]
        craft._quad(m, mat, [q[0], q[3], q[2], q[1]], [uv[0], uv[3], uv[2], uv[1]], np.asarray(col)*back, [-np.asarray(n)]*4)


# ---------------------------------------------------------------- thatch
def fringe(m, A, B, down, length, N, stock, col=1., g=None, lift=.012):
    """Loose ends over a lip from A to B: one card cut from the sheet's fringe row, hanging along `down`, looking along N."""
    g = g or _rng(A, B)
    A, B, N, down = np.asarray(A, float), np.asarray(B, float), unit(N), unit(down)
    u, k = .2*int(g.integers(5))+.004, min(1., np.linalg.norm(B-A)/.40)
    t = g.uniform(0, 1-k)
    v0, v1 = stock.v('fringe', .02+.96*t), stock.v('fringe', .02+.96*(t+k))
    a, b = -down*length*.34+N*lift, down*length*.66+N*lift
    craft._quad(m, stock.mat, [A+a, B+a, B+b, A+b], [(u, v0), (u, v1), (u+.168, v1), (u+.168, v0)], col, [N]*4)


def thatch(m, surface, stock, course=.78, sheaf=.55, thick=.15, col=1., seed=0, fine=False, under=True, out=(0, 0, 1), tint=None):
    """Reed laid in courses of sheaves, each lapping the one under it, with a ragged cut lip and loose ends.

    surface(u, t): the roof's face as a point; u 0 to 1 along it, t 0 at the eave to 1 at the ridge. It may curve both ways and narrow to a point.
    out: roughly which way is up and out, a vector or a function of (u, t). fine: every sheaf rounded, for a roof within 4 m of an eye.
    under: what is seen from below, dark reed on its battens. tint(point): a colour or a number, for soot, a new patch, a wet side.
    About 25 triangles a square metre; 45 with fine."""
    S = lambda u, t: np.asarray(surface(float(np.clip(u, 0, 1)), float(np.clip(t, 0, 1))), float)
    way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    shade = (lambda p: 1.) if tint is None else tint
    g = np.random.default_rng(seed+5)
    va, vb = stock.v('thatch', .02), stock.v('thatch', .98)
    vm = (va+vb)/2
    U = np.linspace(0, 1, 9)
    T = np.linspace(0, 1, 41)
    line = np.array([[S(u, t) for t in T] for u in (.25, .5, .75)])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=1), axis=2).mean(0))]
    K = max(2, round(arc[-1]/course))
    D = np.interp(np.linspace(0, arc[-1], K+1), arc, T)

    def normal(u, t):
        e = 1e-3
        n = np.cross(S(u+e, t)-S(u-e, t), S(u, t+e)-S(u, t-e))
        return unit(n if n @ way(u, t) > 0 else -n)
    for c in range(K):
        d0, d1 = D[c], D[c+1]
        wide = np.linalg.norm(np.diff([S(u, d0+1e-4) for u in U], axis=0), axis=1).sum()
        if wide < .08:
            continue
        N = max(1, round(wide/sheaf))
        cut = np.linspace(0, 1, N+1)
        cut[1:-1] += g.uniform(-.18, .18, N-1)/N
        th = thick*(1.25 if c == 0 else 1.)
        drop = g.uniform(0, .13, N+1)*(1.3 if c == 0 else 1.)
        for j in range(N):
            u0, u1 = cut[j], cut[j+1]
            fall = [unit(S(u, d0)-S(u, d0+.02)) for u in (u0, u1)]
            A, B = S(u0, d0)+fall[0]*drop[j], S(u1, d0)+fall[1]*(drop[j+1]+g.uniform(-.03, .03))
            E, C = S(u0, d1), S(u1, d1)
            um = (u0+u1)/2
            nn = normal(um, (d0+d1)/2)
            side = unit(B-A) if np.linalg.norm(B-A) > 1e-6 else unit(np.cross(fall[0], nn))
            lift, lo = nn*th, -nn*(.03 if c else .02)
            f, t = g.uniform(0, 1), col*g.uniform(.84, 1.10)*np.broadcast_to(np.asarray(shade((A+B)/2), float), 3)
            La = np.linalg.norm(E-A)/stock.metres+.05
            low, high = t, t*(.60 if c < K-1 else .9)              # dark where the course above shades it
            nl, nr = unit(nn-side*.35), unit(nn+side*.35)          # each sheaf is lit as if round
            mid, hi = (A+B)/2+nn*(th+.035)+(fall[0]+fall[1])*g.uniform(0, .03), (C+E)/2+nn*.03
            face = unit((fall[0]+fall[1])/2+nn*.25)                # the cut ends
            parts = [((A, B, C, E), A+lift, B+lift, va, vb, nl, nr)] if not fine else [((A, (A+B)/2, hi, E), A+lift, mid, va, vm, nl, nn), (((A+B)/2, B, C, hi), mid, B+lift, vm, vb, nn, nr)]
            for (a, b, top_r, top_l), pa, pb, v0, v1, n0, n1 in parts:
                craft._quad(m, stock.mat, [pa, pb, top_r, top_l], [(f, v0), (f, v1), (f+La, v1), (f+La, v0)], [low, low, high, high], [n0, n1, n1, n0])
                craft._quad(m, stock.mat, [a+lo, b+lo, pb, pa], [(f, v0), (f, v1), (f+.05, v1), (f+.05, v0)], [t*.45, t*.45, t*.86, t*.86], [face]*4)
            down = unit((A+B)/2-(C+E)/2)-np.array([0, 0, .16])
            edge = [A+lift, mid, B+lift] if fine or wide/N > .5 else [A+lift, B+lift]
            for x0, x1 in zip(edge, edge[1:]):
                fringe(m, x0, x1, down, .36 if c else .44, nn, stock, t*.97, g)
            if c == 0:
                fringe(m, A+lo+lift*.35, B+lo+lift*.35, down-np.array([0, 0, .6]), .40, unit(face+[0, 0, .1]), stock, t*.62, g)
        if under:
            k = max(1, round(wide/1.4))
            V = stock.v('reed', .03), stock.v('reed', .97)
            for j in range(k):
                q = [S(u, d)-normal(u, max(d, .01))*.05 for u, d in ((j/k, d0), (j/k, d1), ((j+1)/k, d1), ((j+1)/k, d0))]
                _sheet(m, stock.mat, q, [(0, V[0]), (La, V[0]), (La, V[1]), (0, V[1])], .46*col, -normal((j+.5)/k, (d0+d1)/2))
    return D


def verge(m, surface, u, stock, thick=.15, col=1., steps=6, outward=None):
    """The cut end of a thatch along u = 0 or 1: the reed's thickness, dark in its heart."""
    va, vb = stock.v('thatch', .02), stock.v('thatch', .98)
    S = lambda t: np.asarray(surface(u, t), float)
    n = unit(np.asarray(surface(0., .3), float)-np.asarray(surface(1., .3), float))*(1 if u < .5 else -1) if outward is None else unit(outward)
    T = np.linspace(0, 1, steps+1)
    for a, b in zip(T, T[1:]):
        q = [S(a)-[0, 0, .06], S(b)-[0, 0, .06], S(b)+[0, 0, thick*1.05], S(a)+[0, 0, thick*1.2]]
        craft._quad(m, stock.mat, q, [(0, va), (0, vb), (.07, vb), (.07, va)], .62*col, [n]*4)


def ridge(m, path, stock, r=.21, col=1., seed=0, tie=1.):
    """Long reed rolled over a pole along a path (it may dip or rise), bound every `tie` metres, its two ends spread like a brush."""
    P = np.asarray(path, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    N = max(2, round(L[-1]/tie))*2
    s = np.linspace(0, L[-1], N+1)
    C = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    R = np.array([r*(1. if i % 2 else .84) for i in range(N+1)])
    R[0] = R[-1] = r*.92
    n, A = 7, np.linspace(0, math.tau, 8)
    va, vb = stock.v('thatch', .02), stock.v('thatch', .98)
    way = [unit(C[min(i+1, N)]-C[max(i-1, 0)]) for i in range(N+1)]
    F = [craft.frame(c, c+w)[1:] for c, w in zip(C, way)]
    ring = [[c+(x*math.cos(a)+y*math.sin(a))*q for a in A] for c, (x, y), q in zip(C, F, R)]
    for i in range(N):
        for j in range(n):
            N0, N1 = unit(ring[i][j]-C[i]), unit(ring[i][j+1]-C[i])
            v0, v1 = va+(vb-va)*(j % 3)/3, va+(vb-va)*(j % 3+1)/3
            craft._quad(m, stock.mat, [ring[i][j], ring[i+1][j], ring[i+1][j+1], ring[i][j+1]], [(s[i]/stock.metres, v0), (s[i+1]/stock.metres, v0), (s[i+1]/stock.metres, v1), (s[i]/stock.metres, v1)], col*(.95+.1*math.sin(A[j])), [N0, N0, N1, N1])
    for k, sg in ((0, -1), (N, 1)):
        tip = C[k]+way[k]*sg*r*.55
        for j in range(n):
            q, uv = [tip, ring[k][j], ring[k][j+1]], [(0, (va+vb)/2), (.06, va), (.06, vb)]
            ok = np.cross(q[1]-q[0], q[2]-q[0]) @ (way[k]*sg) > 0
            m.tris(stock.mat, q if ok else q[::-1], uv if ok else uv[::-1], .5*col)
        for j in range(n):
            fringe(m, ring[k][j], ring[k][j+1], way[k]*sg, .34, unit(ring[k][j]-C[k]), stock, .8*col)
    for i in range(2, N, 2):
        craft.turns(m, C[i], way[i], 2*R[i]*.80, 2*R[i]*.80, 3, .02, stock)


def thatch_roof(m, poly, z, section, stock, over=.6, gables=(), gable_over=.45, thick=.15, cap=True, cap_r=.21, wood=None, **k):
    """A pitched reed roof on a convex outline (counter-clockwise). section(d): height above the eave at distance d in. gables: edges that stand as gable walls.
    wood: a timber Stock, for a pole down each hip. The rest goes to `thatch`. Returns the ridge's height."""
    from .parts import planes, reach, ridges
    p = np.asarray(poly, float)
    o = inset(p, [-(gable_over if i in gables else over) for i in range(len(p))])
    R = reach(o, gables)
    faces = []
    for i, q, d in planes(o, gables, (0., 1e3)):
        a, b = o[i], o[(i+1) % len(p)]
        e = (b-a)/np.hypot(*(b-a))
        w = np.array([-e[1], e[0]])
        s, dd = (q-a) @ e, (q-a) @ w
        top = dd.max()

        def span(t, s=s, dd=dd):
            x = []
            for j in range(len(s)):
                n = (j+1) % len(s)
                if abs(dd[n]-dd[j]) < 1e-6:
                    x += [s[j], s[n]] if abs(dd[j]-t) < 2e-3 else []
                elif min(dd[j], dd[n])-1e-6 <= t <= max(dd[j], dd[n])+1e-6:
                    x.append(s[j]+(s[n]-s[j])*(t-dd[j])/(dd[n]-dd[j]))
            return (min(x), max(x)) if x else (0., 0.)

        def face(u, t, a=a, e=e, w=w, top=top, span=span):
            d = min(max(t*top, 1e-4), top-1e-4)
            l, r = span(d)
            return np.array([*(a+e*(l+(r-l)*u)+w*d), z+section(d)])
        thatch(m, face, stock, thick=thick, **k)
        faces.append((i, face))
    for i, face in faces:
        for u, near in ((0., (i-1) % len(p)), (1., (i+1) % len(p))):
            if near in gables:
                verge(m, face, u, stock, thick, k.get('col', 1.))
    if cap:
        for a, b in ridges(p, gables, over, section, z):
            a, b = np.array(a), np.array(b)
            if math.dist(a, b) < .5:
                continue
            if abs(a[2]-b[2]) < .3:
                d = unit(b-a)*(gable_over+.25 if gables else .3)
                x = np.linspace(0, 1, 7)[:, None]
                ridge(m, (a-d)+(b-a+2*d)*x+np.array([0, 0, .10])*(2*x-1)**4, stock, cap_r, k.get('col', 1.))
            elif wood is not None:
                up = np.array([0, 0, thick+.05])
                craft.member(m, a+up, b+up, .10, .10, wood, 'beam0')
                for t in (.25, .62):
                    craft.turns(m, a+(b-a)*t+up, b-a, .15, .15, 3, .018, stock)
    return z+section(R)


def shingles(m, surface, stock, course=.34, wide=.30, thick=.034, col=1., seed=0, out=(0, 0, 1), under=True):
    """Split shingles on any roof shape, each its own width, tone and drop, the rows lapping and the joints broken: a tarred hull, a turret, a lean-to.
    surface and out as in `thatch`. About 60 triangles a square metre. For flat fields of tile or slate use parts.roof with sheets/roof.py. From Coldbrine."""
    S = lambda u, t: np.asarray(surface(float(np.clip(u, 0, 1)), float(np.clip(t, 0, 1))), float)
    way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    g, T = np.random.default_rng(seed+9), np.linspace(0, 1, 41)
    line = np.array([S(.5, t) for t in T])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    K = max(2, round(arc[-1]/course))
    D, e = np.interp(np.linspace(0, arc[-1], K+1), arc, T), 1e-3

    def normal(u, t):
        n = np.cross(S(u+e, t)-S(u-e, t), S(u, t+e)-S(u, t-e))
        return unit(n if n @ way(u, t) > 0 else -n)
    for c in range(K):
        d0, d1 = D[c], min(1, D[c+1]+.18*(D[c+1]-D[c]))
        U = np.linspace(0, 1, 33)
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff([S(u, d0+1e-4) for u in U], axis=0), axis=1))]
        L = run[-1]
        if L < .1:
            continue
        N = max(1, round(L/wide))
        cut = np.r_[0, np.cumsum(g.uniform(.72, 1.28, N))]
        cut = cut/cut[-1]*L                                     # by true width, so that a drawn-in end has no wider shingles than the middle
        for s0, s1 in zip(cut, cut[1:]):
            u0, u1 = np.interp((s0+.003, s1-.003), run, U)
            um = (u0+u1)/2
            n = normal(um, (d0+d1)/2)
            fall, side = unit(S(um, d0)-S(um, d0+.02)), unit(S(u1, d0)-S(u0, d0))
            lift, t = n*(thick+g.uniform(.012, .036)), col*g.uniform(.58, 1.)*(1.25 if g.random() < .06 else 1)
            A, B = S(u0, d0)+lift+fall*g.uniform(-.012, .012), S(u1, d0)+lift+fall*g.uniform(-.012, .012)
            M, E, C = (A+B)/2+fall*.022, S(u0, d1)+n*.012, S(u1, d1)+n*.012
            row, f, r = f'board{int(g.integers(4))}', g.uniform(0, 1), np.linalg.norm(E-A)/stock.metres
            va, vb = stock.v(row, .06), stock.v(row, .06+.88*min(1, np.linalg.norm(B-A)/stock.tall(row)))
            P, uv = [A, M, B, C, E], [(f, va), (f-.01, (va+vb)/2), (f, vb), (f+r, vb), (f+r, va)]
            for i, j in ((1, 2), (2, 3), (3, 4)):
                q, w = [P[0], P[i], P[j]], [uv[0], uv[i], uv[j]]
                ok = np.cross(q[1]-q[0], q[2]-q[0]) @ n > 0
                m.tris(stock.mat, q if ok else q[::-1], w if ok else w[::-1], t, [n]*3)
            ea, eb = stock.v('end', .3), stock.v('end', .7)
            for a, b in ((A, M), (M, B)):
                craft._quad(m, stock.mat, [a-n*thick, b-n*thick, b, a], [(f, ea), (f+.05, ea), (f+.05, eb), (f, eb)], t*.45, [unit(fall+n*.2)]*4)
        if under:
            k, V = max(1, round(L/1.4)), (stock.v('board1', .05), stock.v('board1', .95))
            for j in range(k):
                q = [S(u, d)-normal(u, max(d, .01))*.02 for u, d in ((j/k, d0), (j/k, D[c+1]), ((j+1)/k, D[c+1]), ((j+1)/k, d0))]
                for w in (-1, 1):                               # the boards beneath: dark between two shingles, and a ceiling from below
                    craft._quad(m, stock.mat, [p+w*.004*normal((j+.5)/k, (d0+d1)/2) for p in q], [(j*.7, V[0]), (j*.7, V[1]), (j*.7+.7, V[1]), (j*.7+.7, V[0])], (.42 if w < 0 else .2)*col, [w*normal((j+.5)/k, (d0+d1)/2)]*4)


# ---------------------------------------------------------------- reed, mats, wattle
def reed_wall(m, a, b, z0, high, stock, high1=None, col=1., seed=0, both=True, ragged=.10, lean=0., ties=(.12, .55, .9)):
    """A wall of upright reed from a to b, sewn in panels a hand wide: each its own height, uneven along the top, held by withies on both faces. 20 to 30 triangles a metre and its ties."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]
    h0, h1 = high, high if high1 is None else high1
    L = np.hypot(*(b-a))
    u = (b-a)/L
    o = np.array([u[1], -u[0]])
    n = np.array([*o, 0.])
    g = np.random.default_rng([seed, int(L*100)])
    N, z = max(1, round(L/.35)), np.broadcast_to(z0, 2)
    K = g.uniform(-ragged, ragged, N+1)
    P = lambda s, h, d=0.: np.array([*(a+u*s+o*(d+lean*max(0, h)/max(h0, h1))), z[0]+(z[1]-z[0])*s/L+h])
    H = lambda s: h0+(h1-h0)*s/L
    va, vb = stock.v('reed', .03), stock.v('reed', .97)
    for i in range(N):
        s, e = L*i/N, L*(i+1)/N
        ts, te = H(s)+K[i], H(e)+K[i]+g.uniform(-.04, .04)
        f, c = g.uniform(0, 1), col*g.uniform(.84, 1.12)
        _sheet(m, stock.mat, [P(s, -.02), P(e, -.02), P(e, te), P(s, ts)], [(f, va), (f, vb), (f+te/2, vb), (f+ts/2, va)], [np.full(3, c*k) for k in (.62, .62, 1, 1)], n, .74 if both else None)
    for t in ties:
        for d in (.028, -.028) if both else (.028,):
            craft.rope(m, [P(-.02, H(0)*t, d), P(L/2, H(L/2)*t-.015, d*1.2), P(L+.02, H(L)*t, d)], .020, stock, 'bark', sides=3, col=.8, tail=False)


def mat(m, a, b, z0, high, stock, col=1., both=True, lean=0., seed=0, row='mat', sag=.0):
    """Woven mats sewn in widths of the sheet's row one over the other, hung between two points; sag: how far the middle bellies out. 4 triangles a width, 16 with sag."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]
    L = np.hypot(*(b-a))
    u = (b-a)/L
    o = np.array([u[1], -u[0]])
    k, X = max(1, round(high/stock.tall(row))), np.linspace(0, 1, 5 if sag else 2)
    va, vb = stock.v(row, .97), stock.v(row, .03)
    z, g = np.broadcast_to(z0, 2), np.random.default_rng(seed)
    P = lambda s, t: np.array([*(a+u*L*s+o*(lean*t+sag*4*s*(1-s)*math.sin(math.pi*min(1, t+.1)))), z[0]+(z[1]-z[0])*s+high*t])
    for i in range(k):
        f, c = g.uniform(0, 1), col*g.uniform(.88, 1.08)
        for s, e in zip(X, X[1:]):
            _sheet(m, stock.mat, [P(s, i/k), P(e, i/k), P(e, (i+1)/k), P(s, (i+1)/k)], [(f+s*L/2, va), (f+e*L/2, va), (f+e*L/2, vb), (f+s*L/2, vb)], c, [*o, 0.], .7 if both else None)


def wattle(m, a, b, z0, z1, stock, wood, gap=.32, col=1., seed=0, ragged=.09):
    """Stakes with split withies passed before one and behind the next, each course the other way about, the top left ragged. About 130 triangles a square metre."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]
    L = np.hypot(*(b-a))
    u = (b-a)/L
    o = np.array([u[1], -u[0]])
    g = np.random.default_rng([seed, int(L*100)])
    at = lambda s, d, z: np.array([*(a+u*s+o*d), z])
    n = max(3, round(L/gap)+1)
    X = np.linspace(.04, L-.04, n)
    for x in X:
        craft.member(m, at(x, 0, z0-.06), at(x+g.uniform(-.02, .02), 0, z1+g.uniform(.03, .14)), .044, .044, wood, 'beam1', arris=0, seed=int(g.integers(999)), ends=(False, True))
    k, z = 0, z0
    while z < z1-.03:
        h = g.uniform(.062, .088)
        S = np.r_[-g.uniform(0, ragged), np.sort(np.r_[X, (X[1:]+X[:-1])/2]), L+g.uniform(0, ragged)]
        way = [0. if i % 2 == 0 else (1 if ((i-1)//2+k) % 2 else -1) for i in range(len(S))]
        way[0], way[-1] = -way[1]*.6, -way[-2]*.6
        lift = g.uniform(-.008, .008, len(S))
        t0, tone = g.uniform(0, .45), col*np.array((1, .95, .84))*g.uniform(.62, 1.04)
        va, vb = stock.v('bark', t0), stock.v('bark', t0+.5)
        for i in range(len(S)-1):
            p, q = ((S[j], way[j]*.034, z+lift[j]) for j in (i, i+1))
            c = [tone*(.72+.28*w) for w in (way[i], way[i+1])]
            for t, w in ((.011, 1), (-.011, -1)):
                craft._quad(m, stock.mat, [at(p[0], p[1]+t, p[2]), at(q[0], q[1]+t, q[2]), at(q[0], q[1]+t*.3, q[2]+h), at(p[0], p[1]+t*.3, p[2]+h)], [(S[i]/2, va), (S[i+1]/2, va), (S[i+1]/2, vb), (S[i]/2, vb)], [c[0]*.8, c[1]*.8, c[1], c[0]], [np.array([*(o*w), .25])]*4)
        z += h*.92
        k += 1


# ---------------------------------------------------------------- boards and moss
def boards(m, corner, along, across, length, width, z, stock, wide=.24, thick=.06, col=.9, seed=0, gap=.014, over=.07, under=True):
    """Split boards side by side, each `length` long: no two of one width, tone or end; the odd one new. For a floor, a deck, a stage, a table top. 10 triangles a board."""
    g = np.random.default_rng(seed)
    n = max(1, round(width/wide))
    c = g.uniform(.74, 1.26, n)
    c = np.r_[0, np.cumsum(c)]/c.sum()*width
    flat = lambda v: np.array([*np.asarray(v, float), 0.])[:3]
    u, v = flat(along), flat(across)
    P = np.array([*np.asarray(corner, float)[:2], z])
    k = stock.metres
    for i in range(n):
        wd = c[i+1]-c[i]-gap
        o = P+v*(c[i]+c[i+1])/2-[0, 0, thick/2]+[0, 0, g.uniform(-.008, .008)]
        a, b = o-u*g.uniform(0, over), o+u*(length+g.uniform(0, over))
        t = col*g.uniform(.70, 1.02) if g.random() > .08 else col*1.28
        row, u0 = f'board{int(g.integers(4))}', g.uniform(0, 1)
        f, r, q = craft.frame(a, b)
        va, vb, e0, e1 = stock.v(row, .06), stock.v(row, .94), stock.v('edge', .1), stock.v('edge', .9)
        W, H, L = r*wd/2, q*thick/2, np.linalg.norm(b-a)/k
        craft._quad(m, stock.mat, [a-W+H, b-W+H, b+W+H, a+W+H], [(u0, va), (u0+L, va), (u0+L, vb), (u0, vb)], t, [q]*4)
        for s in (-1, 1):
            craft._quad(m, stock.mat, [a+W*s-H, b+W*s-H, b+W*s+H, a+W*s+H], [(u0, e0), (u0+L, e0), (u0+L, e1), (u0, e1)], t*.6, [r*s]*4)
        for p, s in ((a, -1), (b, 1)):
            craft._quad(m, stock.mat, [p-W-H, p+W-H, p+W+H, p-W+H], [(u0, stock.v('end', .3)), (u0+wd/k, stock.v('end', .3)), (u0+wd/k, stock.v('end', .7)), (u0, stock.v('end', .7))], t*.95, [f*s]*4)
        if under:
            craft._quad(m, stock.mat, [a-W-H, b-W-H, b+W-H, a+W-H], [(u0, va), (u0+L, va), (u0+L, vb), (u0, vb)], t*.42, [-q]*4)


def moss(m, points, mat, seed=0, long=(.35, 1.1), wide=(.30, .55), col=1.):
    """Grey moss hanging from points (a branch, an eave, a rope): locks of unlike length in drifts, two crossed cards each, from sheets/moss.py. 4 triangles a lock."""
    g = np.random.default_rng(seed)
    for p in points:
        p, turn = np.asarray(p, float), g.uniform(0, math.pi)
        L, W, cell = g.uniform(*long), g.uniform(*wide), int(g.integers(8))
        u, v = cell % 4*.25+.004, 1-cell//4*.5
        c = [np.full(3, col*k*g.uniform(.9, 1.1)) for k in (.62, .62, 1, 1)]
        for q in (turn, turn+math.pi/2):
            d = np.array([math.cos(q), math.sin(q), 0])*W/2
            sway = np.array([*g.uniform(-.05, .05, 2), 0])*L
            n = [-d[1], d[0], 0]
            craft._quad(m, mat, [p-d, p+d, p+d+sway-[0, 0, L], p-d+sway-[0, 0, L]], [(u, v-.004), (u+.242, v-.004), (u+.242, v-.488), (u, v-.488)], c, [n]*4)
