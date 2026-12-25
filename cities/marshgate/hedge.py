"""The hedge in sections, SL long. A section's own frame: x along the hedge, y across it (+ to the mine), z over the water.

What a section is made of, from the ground up: arched prop roots that spring from the feet of the trunks at about 3 m, some out to the dry bank, some down into the
channel, some right across it to the trunk that stands opposite; trunks of twisted strands that lean through each other; and the crown, one closed lumpy body whose inside
is the tunnel's roof, with leaves laid over it. At both its ends every section has the same outline and is the same on both hands, so any may follow any, turned or not.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"coldbrine"))
import land  # noqa: E402
from stock import BARK, CELLS, IRON, LEAF, MASS, OLD, RUST, craft, curve, mesh, noise2, rand, tube, unit  # noqa: E402
from sheets import leaf as leafsheet  # noqa: E402

SL = (land.HLEN-4.)/10
FOOT = 1.45                     # the dry bank
CELL = leafsheet.cells(leafsheet.Leaf(plants=CELLS))
GAP_Z = 7.7                     # the underside of what lies over the gap
# the crown's outline on one side, from the tunnel's vault out, up and over: u, z
SIDE = np.array([(0, 4.55), (.9, 4.45), (1.7, 4.05), (2.3, 3.75), (2.55, 4.3), (2.7, 5.2), (3.5, 5.75), (4.7, 5.6), (5.8, 5.9), (6.5, 6.9), (6.8, 8.2), (6.7, 9.6), (6.3, 10.9), (5.5, 11.9), (4.2, 12.5), (2.6, 12.8), (1.2, 12.95), (0, 13.0)])


def loop(n=60):
    """The whole outline, from the vault's middle round by + and back by -, evenly spaced."""
    P = np.r_[SIDE, (SIDE[1:-1]*(-1, 1))[::-1], SIDE[:1]]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, L[-1], n+1)
    return np.stack([np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])], -1)


def lumps(x, u, z, seed):
    """Bosses of leaf: rounded, one against the next, with dark cracks between."""
    g = np.random.default_rng(seed)
    a = noise2(x*.85+u*.35, z*.95+u*.2, seed)+.22*noise2(x*1.9, z*1.9+u, seed+1)
    return 1-np.abs(np.clip(a, -1.3, 1.3))*1.25+g.uniform(-.1, .1)


def crown(M, seed, swell=0., cut=None, end=False, notch=False, tail=1., nx=22, nt=60, hole=None):
    """The closed body. cut: x of a face cut square (its jamb). end: it closes and falls at x=0. notch: room for the house at the cut end."""
    Q = loop(nt)
    X = np.linspace(0, SL if cut is None else cut, nx+1)
    if notch:                                               # a row of points on each side of the step, or it would slope
        X = np.sort(np.r_[X[np.abs(X-(cut-NOTCH[0])) > .22], cut-NOTCH[0]-.04, cut-NOTCH[0]+.04])
    P = np.zeros((len(X), nt+1, 3))
    C = np.zeros((len(X), nt+1))
    c0 = np.array([0, 8.6])
    for i, x in enumerate(X):
        d = min(x, SL-x)
        if cut is not None:
            d = x
        if end:
            d = SL-x
        w = land.smooth(d/1.6)
        u, z = Q[:, 0], Q[:, 1]
        own = lumps(x+seed*13.7, u*1., z*1., seed)
        com = lumps(0*z+3.1, np.abs(u), z, 77)
        k = own*w+com*(1-w)
        out = unit(Q-np.where((z < 5.3)[:, None], np.stack([u*.0, 0*z+2.], -1), c0))
        amp = np.where(z < 5.3, np.where(np.abs(u) > 1.9, .42, .16), np.where(z > 11.5, .42, .62))
        q = Q+out*(amp*(k-.45))[:, None]
        q[:, 1] += swell*w*land.smooth((z-8)/4.)*(1+.25*math.sin(x*1.1+seed))
        if end:                                             # the last tree: the body rounds off and its skirt hangs lower
            s = min(1., x/4.6)
            f = max(.02, 1-(1-s)**2.2)**.5
            up = q[:, 1] > 5.2
            q[:, 1] = np.where(up, 7.2+(q[:, 1]-7.2)*(.30+.70*f), q[:, 1])
            q[:, 0] *= .22+.78*f
        if notch and x > cut-NOTCH[0]:
            hit = (q[:, 0] > NOTCH[1]) & (q[:, 1] > GAP_Z-.05)
            wall = (q[:, 0] > -.6) & (q[:, 0] <= NOTCH[1]) & (q[:, 1] > GAP_Z)
            q[hit, 1] = GAP_Z-.05
            q[wall, 0] = np.minimum(q[wall, 0], NOTCH[1])
        P[i] = np.column_stack((np.full(nt+1, x)+(0 if cut is not None and x > cut-.3 or d < .02 else .22*np.sin(z*1.7+i*2.3+u)), q))
        tone = .62*np.clip(.50+.55*k, .32, 1.)*np.interp(q[:, 1], [3.6, 4.6, 5.6, 7.5, 12], [.80, .72, .66, .90, 1.1])
        C[i] = np.clip(tone, .12, 1.)
    P[:, -1], C[:, -1] = P[:, 0], C[:, 0]
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    UV = np.stack(np.broadcast_arrays(run[None]/3., X[:, None]/3.), -1)
    N = M.count
    M.grid(MASS, P, UV, C, True, flip=False)
    # outward or not: ask one face on the top
    A, _, _, Nn = M.parts[MASS][-1]
    top = A.mean(1)[:, 2] > 12
    if Nn[top].mean((0, 1))[2] < 0:
        M.parts[MASS].pop()
        M.grid(MASS, P, UV, C, True, flip=True)
    if end:                                                 # where the body turns to face along the hedge, its picture is laid flat from there: along x it would be drawn out in rays
        A = M.parts[MASS][-1]
        f = (np.abs(A[3].reshape(len(A[0]), -1, 3).mean(1)[:, 0]) > .42) & (A[0][..., 0].mean(1) < 5)
        A[1][f] = A[0][f][..., 1:]/3.
    if hole is not None:
        A = M.parts[MASS][-1]
        far = np.hypot(A[0][..., 0].mean(1)-hole[0], A[0][..., 1].mean(1)-hole[1]) > hole[2]
        keep = far | (A[0][..., 2].mean(1) > GAP_Z+.3)
        M.parts[MASS][-1] = tuple(q[keep] for q in A)
        t = np.linspace(0, math.tau, 11)
        R = np.array([[(hole[0]+hole[2]*1.45*math.cos(a), hole[1]+hole[2]*1.45*math.sin(a), z) for a in t] for z in (4.1, 6., GAP_Z+.05)])
        M.grid(MASS, R, np.stack(np.broadcast_arrays(t[None], np.array([0, .7, 1.4])[:, None]), -1), .28, True, flip=True)
    if end:                                                 # and its last ring is shut
        e = P[0, :-1]
        c = e.mean(0)
        A = np.stack([e, np.roll(e, -1, 0), np.repeat(c[None], len(e), 0)], 1)
        if np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]).sum(0)[0] > 0:
            A = A[:, ::-1]
        M.tris(MASS, A, A[..., 1:]/3., .45)
    if cut is not None:                                     # the square cut: a dark face of lopped leaf, and the ends of the branches that were sawn
        M.poly(MASS, P[-1, :-1] if np.cross(P[-1, 5]-P[-1, 0], P[-1, 25]-P[-1, 5])[0] > 0 else P[-1, :-1][::-1], None, .42)
    return P, C


NOTCH = (2.75, .75)             # how far the house reaches into the crown along x, and the u its back stands at


def leaves(M, P, seed, n=1060, skirt=26, vault=16, keep=lambda p: True):
    """Sprays of leaf over the crown, standing a little off it; along its lower edge they hang."""
    g = np.random.default_rng(seed)
    a, b = P.shape[0]-1, P.shape[1]-1
    N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
    mid = P.mean((0, 1))
    if ((P-mid)*N).sum(-1).mean() < 0:
        N = -N
    area = np.linalg.norm(np.cross(P[1:, :-1]-P[:-1, :-1], P[:-1, 1:]-P[:-1, :-1]), axis=-1)
    zc = P[:-1, :-1, 2]
    area = area*np.interp(zc, [4.9, 5.4, 6.2, 10.8, 12.], [0., .8, 1., 1., 1.7])
    pick = g.choice(area.size, n, p=area.ravel()/area.sum())
    for q in pick:
        i, j = divmod(q, b)
        s, t = g.random(2)
        p = P[i, j]*(1-s)*(1-t)+P[i+1, j]*s*(1-t)+P[i, j+1]*(1-s)*t+P[i+1, j+1]*s*t
        if not keep(p):
            continue
        nn = unit(N[i, j]+g.normal(0, .35, 3))
        down = np.array([g.normal(0, .35), nn[1]*.6*(nn[2] > .5), -1.])
        if nn[2] > .8:
            down = np.array([g.normal(0, 1), np.sign(p[1]+.01)*1., -.25])
        down = unit(down-nn*(down@nn)+nn*(g.uniform(.10, .75) if p[2] < 11.2 else g.uniform(.4, 1.5)))
        side = unit(np.cross(down, nn))
        w, h = g.uniform(.75, 1.25), g.uniform(.95, 1.7)
        card(M, p-down*h*.35+nn*.05, side, down, w, h, nn, ("mat", "mat2", "bush", "mat")[g.integers(4)], g.uniform(.62, 1.05)*np.interp(p[2], [5, 7.5, 12], [.55, .85, 1.05]), g.random() < .5, bow=.18)
    edge = [(i, j) for i in range(a) for j in range(b) if 5.2 < P[i, j, 2] < 6.4 and abs(P[i, j, 1]) > 3.2]
    for q in g.choice(len(edge), min(skirt, len(edge)), replace=False) if edge else ():
        i, j = edge[q]
        p = P[i, j]+[g.uniform(-.3, .3), 0, .35]
        y = np.sign(p[1])
        L = g.uniform(1.3, 2.6)
        card(M, p, np.array([1., g.normal(0, .3), 0]), np.array([0, .06*y, -1.]), L*.5, L, np.array([0, y, .3]), ("trails", "curtain", "ivy", "trails", "beard")[g.integers(5)], g.uniform(.5, .85), g.random() < .5)
    roof = [(i, j) for i in range(a) for j in range(b) if P[i, j, 2] < 4.9 and abs(P[i, j, 1]) < 2.2]
    for q in g.choice(len(roof), min(vault, len(roof)), replace=False) if roof else ():
        i, j = roof[q]
        p = P[i, j]+[0, 0, .2]
        L = g.uniform(.9, 1.7)
        an = g.uniform(0, 3.14)
        card(M, p, np.array([math.cos(an), math.sin(an), 0]), np.array([0, 0, -1.]), L*.5, L, np.array([0, 0, -1.]), ("beard", "trails", "beard", "curtain")[g.integers(4)], g.uniform(.7, 1.05), g.random() < .5)


def card(M, top, side, down, w, h, N, cell, col, mirror=False, bow=0.):
    """One picture of leaves: hung from its top edge's middle. Bowed: it falls away at its lower end."""
    u0, v0, u1, v1 = CELL[cell]
    e = .004
    u0, u1, v0, v1 = u0+e, u1-e, v0+e, v1-e
    if mirror:
        u0, u1 = u1, u0
    side, down, N = unit(side), unit(down), unit(N)
    rows = [(0, 0.), (1, 0.)] if not bow else [(0, -.6*bow), (.5, .25*bow), (1, -bow)]
    R = [[top+side*(x*w)+down*(t*h)+N*(o*h) for x in (-.5, .5)] for t, o in rows]
    for (a, b), (c, d), (t0, _), (t1, _) in zip(R, R[1:], rows, rows[1:]):
        va, vb = 1-(v0+(v1-v0)*t0), 1-(v0+(v1-v0)*t1)
        q = [c, d, b, a]
        uv = [(u0, vb), (u1, vb), (u1, va), (u0, va)]
        if np.cross(q[1]-q[0], q[2]-q[0]) @ N < 0:
            q, uv = q[::-1], uv[::-1]
        nn = unit(N+np.array([0, 0, .35]))
        M.quad(LEAF, *q, uv, col, [nn]*4)


def bough(M, P, r, sides=6, col=1., first=True, last=False, **k):
    """A tube whose free ends round off and sink into what they grow from: none ever shows a sawn mouth."""
    P = np.asarray(P, float)
    r = np.array(np.broadcast_to(np.asarray(r, float), len(P)))
    c = np.asarray(col, float)
    c = np.broadcast_to(c, len(P)) if c.ndim == 0 else c
    for on, i, j, put in ((first, 0, 1, lambda a, b: np.concatenate([b[None], a])), (last, -1, -2, lambda a, b: np.concatenate([a, b[None]]))):
        if on:
            e = P[i]+unit(P[i]-P[j])*r[i]*.7
            P, c, r = put(P, e), put(c, c[i]*.8), put(r, np.asarray(r[i]*.12))
    tube(M, BARK, P, r, sides, c, **k)


def even(P, n):
    """n points of a fine curve, set close where it turns and wide where it runs straight: a knee bends round and costs no more."""
    d = np.diff(P, axis=0)
    L = np.linalg.norm(d, axis=1)
    u = d/L[:, None]
    turn = np.r_[0, np.arccos(np.clip((u[1:]*u[:-1]).sum(1), -1, 1)), 0]
    w = np.r_[0, np.cumsum(L/L.sum()*1.3+(turn[1:]+turn[:-1])/2/max(turn.sum(), 1e-6))]
    i = np.unique(np.searchsorted(w, np.linspace(0, w[-1], n)).clip(0, len(P)-1))
    return P[i], (np.r_[0, np.cumsum(L)]/L.sum())[i]


def flat_leaves(M):
    """The body's picture is laid straight on from the side wherever a face has been drawn out along it."""
    for r, (P, UV, C, N) in enumerate(M.parts[MASS]):
        P, UV = np.asarray(P), np.array(UV)
        e, t = P[:, 1:]-P[:, :1], UV[:, 1:]-UV[:, :1]
        n = np.cross(e[:, 0], e[:, 1])
        A = np.linalg.norm(n, axis=1)
        x = unit(e[:, 0]+1e-9)
        y = np.cross(unit(n+1e-12), x)
        E = np.stack([np.stack([(e[:, k]*x).sum(1), (e[:, k]*y).sum(1)], -1) for k in (0, 1)], 1)
        ok = A > 1e-5
        J = np.zeros((len(P), 2, 2))
        J[ok] = np.linalg.solve(E[ok]+0., t[ok])
        s = np.linalg.svd(J, compute_uv=False)
        bad = ok & ((s[:, 0] > 2.*s[:, 1]) | (s[:, 0] > .75) | (s[:, 1] < .17))
        ax = np.abs(n).argmax(1)
        for a, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            f = bad & (ax == a)
            UV[f] = np.stack([P[f][..., i], P[f][..., j]], -1)/3.
        M.parts[MASS][r] = (P, UV, C, N)


def leg(M, a, b, knee, r, R, sides=6, fork=True, col=1., foot=None, solid=True, n=3, bow=None):
    """A prop root: out of the trunk at a, up over its knee and down to b, thinning a little, and thick again where it goes in. Its foot is buried."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b-a
    k = knee
    w = np.array([-d[1], d[0], 0])*R.uniform(-.10, .10) if bow is None else np.array([bow, 0, 0])
    pts = [a, a+[d[0]*.22, d[1]*.22, k], a+[d[0]*.55, d[1]*.55, k*.72]+w, a+np.array([d[0]*.84, d[1]*.84, 0])+[0, 0, d[2]*.45+k*.2]+w*.6, b+[0, 0, .25], b-[0, 0, .35]]
    P, t = even(np.array(curve(pts, 10)), 5*n+1)
    rr = r*np.interp(t, [0, .15, .55, .85, 1], [1.25, 1., .80, .78, 1.75])*(1+.07*np.sin(t*23+R.random()*6))
    z = P[:, 2]
    c = col*np.interp(z, [-.4, .15, .55, 1.2, 3.4], [.42, .50, .95, .85, .72])[:, None]*np.where((z > .1)[:, None] & (z < .5)[:, None], (.82, 1., .62), (1., 1., 1.))
    bough(M, P, rr, sides, c, u=R.random(), lumps=.10)
    if fork and R.random() < .75:                            # a second foot from the bend
        i = int(len(P)*R.uniform(.42, .62))
        p = P[i]
        e = b+[R.uniform(-.75, .75), R.uniform(-.55, .55), 0]
        q = curve([p, p+(e-p)*[.55, .55, .12]+[0, 0, .10], e+[0, 0, .3], e-[0, 0, .3]], 2)
        bough(M, q, rr[i]*np.linspace(.72, .58, len(q)), 4, col*.8, u=R.random(), lumps=.08)
    if solid:
        chords(M, P, r*.95)
    return P, rr


def chords(M, P, r, off=.12):
    """Solids along a bent root: as few straight ones as keep within off metres of it, so that none cuts across the air under its arch."""
    todo = [(0, len(P)-1)]
    while todo:
        s, e = todo.pop()
        d = unit(P[e]-P[s])
        w = P[s:e+1]-P[s]
        g = np.linalg.norm(w-(w @ d)[:, None]*d, axis=1)
        k = s+int(g.argmax())
        if g.max() > off and s < k < e:
            todo += [(k, e), (s, k)]
        else:
            hull(M, P[s], P[e], r)


def hull(M, a, b, r):
    f, x, y = craft.frame(a, b)
    M.hull([p+(x*i+y*j)*r for p in (a, b) for i, j in ((-.8, -.8), (.8, -.8), (.8, .8), (-.8, .8))])


def shackle(M, p, out, R, chain=5, deep=.0, seed=0):
    """An iron ring that the bark has grown over: a collar of bark, half the ring, and what is left of the chain."""
    p, out = np.asarray(p, float), unit(out)
    side = unit(np.cross(out, (0, 0, 1)))
    t = np.linspace(0, math.tau, 9)
    lip = [p+out*(.035-deep*.3)+(side*math.cos(a)+np.array([0, 0, 1.])*math.sin(a))*.085 for a in t]
    tube(M, BARK, lip, .042, 5, .8, u=R.random())
    rr = .068
    c = p+out*(.055-deep*.5)-np.array([0, 0, .045])
    ring = [c+(out*math.cos(a)-np.array([0, 0, 1.])*math.sin(a))*rr for a in np.linspace(0, math.tau, 11)]
    craft.rope(M, ring, .0115, RUST, "bar", sides=5, tail=False)
    if chain:
        low = c+out*rr*.6-np.array([0, 0, rr*.85])
        craft.chain(M, [low, low+out*.05-np.array([0, 0, .09*chain])], RUST, "bar", link=.09, bar=.0095)
        q = low+out*.05-np.array([0, 0, .09*chain+.02])
        cuff = [q+side*math.cos(a)*.062-np.array([0, 0, 1.])*(math.sin(a)*.045+.055) for a in np.linspace(-.9, math.pi+.9, 10)]
        craft.rope(M, cuff, .013, RUST, "bar", sides=5)


def mussels(M, P, rr, R):
    """Shells in a crowd on a root, from the water to the old high line: blue-black, their sharp ends in the bark."""
    I = np.flatnonzero((P[:, 2] > -.05) & (P[:, 2] < 1.15))
    if len(I) < 2 or R.random() < .2:
        return
    face = -np.sign(P[I[0], 1])
    for _ in range(R.randint(7, 12)):
        z = min(R.uniform(.02, .75), R.uniform(.02, 1.1))
        i = I[np.argmin(np.abs(P[I, 2]-z))]
        j = min(i+1, len(P)-1) if P[min(i+1, len(P)-1), 2] < P[i, 2] else i-1
        k = np.clip((z-P[i, 2])/(P[j, 2]-P[i, 2]-1e-9), -.3, 1)
        a = R.gauss(0, .75)
        n = np.array([math.sin(a), face*math.cos(a), R.uniform(.0, .35)])
        n = unit(n)
        c = P[i]+(P[j]-P[i])*k+n*rr[i]*.93
        up = unit(np.array([R.gauss(0, .6), R.gauss(0, .3), 1.])*R.choice((1, -1, 1)))
        up = unit(up-n*(up@n))
        s = np.cross(up, n)
        L = R.uniform(.030, .052)
        ring = [c-up*L, c-up*L*.1+s*L*.40, c+up*L*.62+s*L*.36, c+up*L, c+up*L*.62-s*L*.36, c-up*L*.1-s*L*.40]
        top = c+n*L*.42+up*L*.25
        col = np.array([.20, .24, .36])*R.uniform(.7, 1.7)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            t = (p, q, top) if np.cross(q-p, top-p)@(p+q+top-3*c+n*.02) > 0 else (q, p, top)
            M.tris(BARK, np.array([t]), np.array([[(.1, .1), (.16, .1), (.13, .16)]]), col)


def trunks(M, seed, side, xs, top=7.4, sides=6):
    """Trunks on one hand of the channel. Each is two or three strands wound about each other; they lean, so that they cross their neighbours'."""
    R = rand(f"trunk{seed}{side}")
    feet = []
    for n, x in enumerate(xs):
        u = side*(3.15+R.uniform(-.25, .3))
        z = 2.75+R.uniform(-.1, .35)
        lean = R.choice((-1, 1))*R.uniform(.5, 1.5)
        k = R.choice((2, 3, 3))
        ph = R.uniform(0, 6)
        for q in range(k):
            t = np.array([0, .05, .16, .32, .52, .76, 1])   # their lower end draws in to a knot among the legs
            a = ph+q*math.tau/k+t*R.uniform(1.8, 3.2)
            rad = np.interp(t, [0, .12, .25, .7, 1], [.06, .20, .15, .20, .55])
            P = np.stack([x+lean*t+np.cos(a)*rad, u+side*.5*t*t+np.sin(a)*rad, z-.30+(top-z+.3)*t], -1)
            r = np.interp(t, [0, .05, .16, .3, 1], [.06, .24, .28, .215, .15])*R.uniform(.85, 1.2)
            tube(M, BARK, P, r, sides, np.interp(P[:, 2], [3, 5.2, 7], [.95, .85, .62]), u=R.random(), lumps=.10)
        hull(M, np.array([x, u, z-.3]), np.array([x+lean*.7, u+side*.25, 6.]), .36)
        feet.append((x, u, z))
    return feet


def roots(M, seed, xs=(1.35, 4.2, 7.1), way=None, cross=5, outer=(3, 4), n=2):
    """Every root of one section. way: (x, side): a gap in the roots wide enough to walk in by."""
    R = rand(f"roots{seed}")
    F = {s: trunks(M, seed, s, [x+R.uniform(-.35, .35) for x in xs]) for s in (1, -1)}
    clear = lambda x, s: way is None or s != way[1] or abs(x-way[0]) > .95
    for s, feet in F.items():
        for x, u, z in feet:
            m = R.randint(*outer)
            for q in range(m):                               # out to the dry bank: the spider's legs
                sp = (q-(m-1)/2)/max(1, (m-1)/2)
                bx = x+sp*R.uniform(1.2, 2.0)+R.uniform(-.25, .25)
                by = s*(R.uniform(5.0, 6.7)-.7*abs(sp))
                if not clear(bx, s) or not clear((bx+x)/2, s):
                    bx = way[0]+math.copysign(R.uniform(1.15, 1.5), bx-way[0])
                z0 = z+R.uniform(-.25, .35)
                leg(M, (x+sp*.18, u+s*.15, z0), (bx, by, FOOT), R.uniform(.35, .85), R.uniform(.135, .215), R, n=n)
            if clear(x, s):                                  # the first root of all, straight under the trunk: it carries it
                b = R.uniform(-.35, .35)
                P = np.array([(x, u, z+.35), (x+b*.2, u+s*.02, z-.35), (x+b*.7, u-s*.06, 1.5), (x+b, u-s*.03, .5), (x+b*1.1, u, -.5)])
                bough(M, P, np.array([.20, .25, .17, .17, .24])*R.uniform(.85, 1.1), 6, np.array([.8, .85, .9, .6, .45]), u=R.random(), lumps=.12)
            for q in range(2):                               # down into the water
                bx = x+(q-.5)*R.uniform(1.0, 2.2)
                if not clear(bx, s):
                    bx = way[0]+math.copysign(R.uniform(1.15, 1.4), bx-way[0])
                P, rr = leg(M, (x+(q-.5)*.3, u-s*.1, z+R.uniform(-.35, .1)), (bx, s*R.uniform(1.68, 1.95), -1.1), R.uniform(.30, .75), R.uniform(.12, .19), R, 6, n=2, bow=R.uniform(-.55, .55))
                mussels(M, P, rr, R)
                if q == 0 and R.random() < .72:
                    i = int(np.argmin(np.abs(P[:, 2]-R.uniform(.85, 1.35))))
                    shackle(M, P[i]-np.array([0, s*rr[i]*.86, 0]), (0, -s, 0), R, chain=R.choice((0, 0, 3, 5, 6)), deep=R.choice((0, .06, .1)))
    for q in range(cross):                                   # the ribs: right across, high over the water, into the other hand's trunks
        s = 1 if q % 2 else -1
        x, u1, z1 = F[s][(q*2+q//3) % 3]                     # out of one trunk and into another: no end is ever free
        x2, u2, z2 = F[-s][(q*2+q//3+R.choice((0, 0, 1, -1))) % 3]
        h = R.uniform(3.2, 3.75)
        P = curve([(x, u1, z1+.05), (x+.2*(x2-x), s*2.0, h-.15), (x+.5*(x2-x), 0, h+.12), (x+.8*(x2-x), -s*1.9, h-.35), (x2, u2, z2+.05)], 4)
        t = np.linspace(0, 1, len(P))
        bough(M, P, R.uniform(.17, .25)*np.interp(t, [0, .5, 1], [1.25, .82, 1.15]), 7, 1., last=True, u=R.random(), lumps=.12)
        if q == 1:                                           # a ring on its chain, at head height over a boat, and the bark grown over its staple
            i = int(np.argmin(np.abs(P[:, 1]-R.choice((-1, 1))*R.uniform(1.0, 1.5))))
            shackle(M, P[i]-[0, 0, .12], (math.copysign(1, R.random()-.5), 0, 0), R, chain=R.choice((7, 9, 10)))
        if R.random() < .8:                                  # a thin one that parted from it
            i = R.randint(5, 10)
            e = np.array([P[i, 0]+R.uniform(-1.1, 1.1), R.choice((-1, 1))*1.75, -1.1])
            q2 = curve([P[i], (P[i]+e)/2+[0, .35*np.sign(e[1]), .9], e+[0, 0, 1.2], e], 4)
            bough(M, q2, np.linspace(.085, .055, len(q2)), 5, .85, u=R.random())
    for q in range(9):                                       # new roots that hang and have not yet reached the water
        x, y = R.uniform(.3, SL-.3), R.uniform(-1.5, 1.5)
        L = R.uniform(.5, 1.6)
        P = curve([(x, y, 4.6), (x+R.uniform(-.1, .1), y+R.uniform(-.1, .1), 4.6-L*.55), (x+R.uniform(-.2, .2), y, 4.2-L)], 3)
        if P[-1, 2] > 2.35:
            tube(M, BARK, P, np.array([.034, .028, .031, .022, .024, .014, .003])[:len(P)], 4, (.62, .56, .44), u=R.random())


def bed(x0=0., x1=SL, nx=9, seed=1):
    """The channel's floor: silt with old roots lying in it, waist deep under the water. It carries who wades."""
    M = mesh.Mesh()
    X, Y = np.linspace(x0, x1, nx), np.array([-2.6, -1.9, -1.2, -.4, .4, 1.2, 1.9, 2.6])
    e = np.minimum(X-x0, x1-X)[:, None] > .01
    Z = -1.08+.05*noise2(X[:, None]*1.3, Y[None]*2, seed)*e+np.interp(np.abs(Y), [1.5, 1.95, 2.6], [0, .28, 1.0])[None]
    P = np.stack(np.broadcast_arrays(X[:, None], Y[None], Z), -1)
    M.grid(BARK, P, P[..., :2]/2., (.55, .52, .40), True, flip=True)
    M.solid(((x0+x1)/2, 0, -1.30), (x1-x0, 3.0, .45))
    for s in (-1, 1):                                        # and its sides, as they rise to the bank
        for (y0, z0), (y1, z1) in (((1.5, -1.075), (1.95, -.80)), ((1.95, -.80), (2.6, -.08))):
            M.hull([(x, s*y, z-d) for x in (x0, x1) for y, z in ((y0, z0), (y1, z1)) for d in (0., .4)])
    return M


def bars(kind="straight", L=SL, seed=1):
    """Iron bars between the roots, on the outer side: they stand in the bank with two rails across. bent: two have been forced apart, wide enough for a person."""
    M = mesh.Mesh()
    R = rand(f"bars{kind}{seed}")
    H, n = 2.75, round(L/.34)
    mid = L/2
    lift = lambda x: .10*math.sin(x*1.1+seed)
    for z in (.45, 2.35):
        pts = [np.array([x, 0, z+lift(x)]) for x in np.linspace(.02, L-.02, 9)]
        if kind == "bent" and z > 1:
            pts = [p+[0, 0, .16*math.exp(-((p[0]-mid)/.8)**2)] for p in pts]
        for a, b in zip(pts, pts[1:]):
            if kind == "bent" and z < 1 and a[0] < mid+.62 and b[0] > mid-.62:
                a, b = (a, np.array([mid-.70, .10, .16])) if a[0] < mid-.72 else (np.array([mid+.70, .06, .22]), b)
                if b[0]-a[0] < .05:
                    continue
            craft.member(M, a, b, .05, .018, RUST, "strap", arris=0., col=R.uniform(.7, 1.), ends=(False, False))
    for i in range(n):
        x = (i+.5)*L/n
        if kind != "bent" and R.random() < .05:             # rusted through and gone
            continue
        r = R.uniform(.0165, .021)
        top = H+R.uniform(-.12, .15)
        base = np.array([x, -.032, -.45])
        if kind == "bent" and abs(x-mid) < .66:
            s = math.copysign(1, x-mid)
            f = .70-abs(x-mid)*.35
            P = curve([base+[s*f*.55, 0, 0], (x+s*f*1.02, .05, .55), (x+s*f*1.18, .10*s, 1.35), (x+s*f*.75, .03, 2.05), (x+s*.02, -.03, 2.55), (x, -.032, top)], 3)
        elif R.random() < .16:
            P = curve([base, (x+R.uniform(-.05, .05), -.032+R.uniform(-.05, .05), 1.2), (x, -.032, 2.3), (x+R.uniform(-.06, .06), -.03, top)], 2)
        else:
            P = [base, (x, -.032, top)]
        tube(M, IRON, P, r, 5, R.uniform(.7, 1.05), around=.10, metres=1.)
        for rows in M.parts[IRON][-1:]:                     # lay the round bar on the rusted half of the sheet
            v = rows[1]
            v0, v1 = RUST.v("plate", 1.), RUST.v("plate", 0.)
            u = v[..., 0].copy()
            v[..., 0] = v[..., 1]+x
            v[..., 1] = min(v0, v1)+.02+(u % 1.)*(abs(v1-v0)-.13)
    if kind == "bent":
        M.solid(((mid-.95)/2, 0, 1.2), (mid-.95, .10, 2.9))
        M.solid((L-(mid-.95)/2, 0, 1.2), (mid-.95, .10, 2.9))
    else:
        M.solid((L/2, 0, 1.2), (L, .10, 2.9))
    return M


def section(seed, way=None, swell=0., n=1060):
    M = mesh.Mesh()
    P, _ = crown(M, seed, swell)
    leaves(M, P, seed, n)
    roots(M, seed, way=way)
    flat_leaves(M)
    return M


def tip(seed=41):
    """The hedge's last trees, at the water: x=0 is the open end."""
    M = mesh.Mesh()
    P, _ = crown(M, seed, end=True)
    leaves(M, P, seed, 1200, skirt=40, vault=12)
    g = np.random.default_rng(seed+9)
    n = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
    n = n*np.sign(((P-P.mean((0, 1)))*n).sum(-1).mean())
    face = [(i, j) for i in range(1, len(P)-1) for j in range(P.shape[1]-1) if P[i, j, 0] < 3.6 and P[i, j, 2] > 5.4 and n[i, j, 0] < -.3]
    for q in g.choice(len(face), 84):                        # the end itself hangs full of sprays, one over another, as the sides do
        i, j = face[q]
        o = unit(n[i, j]+g.normal(0, .18, 3))
        dn = unit(np.array([0, g.normal(0, .22), -1.])-o*(-o[2])+o*g.uniform(.05, .30))
        h = g.uniform(1.2, 2.1)
        card(M, P[i, j]+o*.10-dn*h*.4+[0, g.uniform(-.3, .3), 0], unit(np.cross(dn, o)), dn, h*g.uniform(.65, .9), h, o, ("mat", "trails", "mat2", "bush")[q % 4], g.uniform(.55, .9)*np.interp(P[i, j, 2], [5, 9], [.7, 1.05]), g.random() < .5, bow=.14)
    roots(M, seed, xs=(1.9, 4.5, 7.1), outer=(3, 4))
    R = rand(f"tip{seed}")
    for s in (1, -1):                                        # legs that stand out past the end, on both hands of the open channel
        for q in range(4):
            leg(M, (1.9, s*3.1, 3.+.1*q), (-1.7+q*.7, s*(2.7+q*.95), 1.0), .5+.12*q, .19, R)
    P = curve([(1.7, 3.2, 2.9), (.7, 1.8, 3.9), (.1, 0, 4.25), (.6, -1.8, 3.8), (1.6, -3.2, 2.9)], 6)
    bough(M, P, .20, 8, .8, last=True, lumps=.12)
    flat_leaves(M)
    return M


def clear_room(M, x0=-9.):
    """No leaf hangs into the wardens' room."""
    for i, r in enumerate(M.parts[LEAF]):
        q = r[0]
        room = ((q[..., 0] > x0) & (q[..., 1] > .95) & (q[..., 2] > 7.85) & (q[..., 2] < 10.9)).any(1)
        M.parts[LEAF][i] = tuple(v[~room] for v in r)


def jamb(seed, mirror=False, hole=None):
    """The section beside the gap: cut square at its far end, and its crown is left open there for the house."""
    M = mesh.Mesh()
    P, _ = crown(M, seed, cut=SL, notch=True, hole=hole, nx=24)
    leaves(M, P[P[:, 0, 0] <= SL-NOTCH[0]-.05], seed, 1000, skirt=0, vault=8)
    low = P[P[:, 0, 0] >= SL-NOTCH[0]-.3][:-1]
    leaves(M, low, seed+1, 260, skirt=14, vault=4, keep=lambda p: p[1] < -.3 or p[2] < 6.9)
    g = np.random.default_rng(seed+5)
    E = P[-1]                                                # all round the cut the growth turns its corner: twigs and leaves, not an edge
    rim = [i for i in range(len(E)) if abs(E[i][1]) > 3.8 and 4.8 < E[i][2] < 7.9]
    for k in range(64):
        i = g.choice(rim) if k % 2 else g.integers(len(E))
        p = E[i]
        if not 3.9 < p[2] < 8.2 or (p[1] > .4 and p[2] > GAP_Z-.2):
            continue
        y = np.sign(p[1]) if abs(p[1]) > 1.2 else g.choice((-1, 1))
        L = g.uniform(.9, 1.7)
        a = g.uniform(-.9, .9)
        card(M, p+[-.10+g.uniform(-.25, .06), -.10*y, .35], np.array([math.sin(a), math.cos(a), 0]), np.array([g.uniform(-.1, .02), g.uniform(-.2, .3)*y, -1.]), L*g.uniform(.6, .95), L, np.array([1., .4*y, .2]), ("mat", "bush", "mat2", "trails")[g.integers(4)], g.uniform(.45, .85), g.random() < .5, bow=.12)
    for k in range(16):                                      # the low corners of the cut hang down past themselves
        y = (1 if k % 4 else -1)*g.uniform(4.6, 6.3)
        L = g.uniform(1.7, 2.5)
        card(M, [SL-.16-.05*(k % 3), y, g.uniform(6.6, 7.6)], np.array([g.uniform(-.25, .25), 1., 0]), np.array([-.04, g.uniform(-.15, .15), -1.]), L*g.uniform(.5, .8), L, np.array([1., 0, .1]), ("trails", "mat", "bush")[k % 3], g.uniform(.45, .8), g.random() < .5, bow=.10)
    for k in range(34):                                      # and the whole wall of the gap is leaves and hanging twigs
        y = -6.+9.8*(k+g.uniform(0, 1))/34
        L = g.uniform(1.4, 2.3)
        card(M, [SL-.15-.04*(k % 4), y, g.uniform(7.3, 7.9)-.75*(k % 2)], np.array([g.uniform(-.2, .2), 1., 0]), np.array([-.03, g.uniform(-.12, .12), -1.]), L*g.uniform(.6, .9), L, np.array([1., 0, .1]), ("mat", "trails", "bush", "mat2")[k % 4], g.uniform(.45, .8), g.random() < .5, bow=.08)
    roots(M, seed, xs=(1.35, 4.1, 6.35), outer=(3, 4))
    clear_room(M, SL-NOTCH[0]+.12)
    # nothing may lean into the gap
    for m, rows in list(M.parts.items()):
        for i, r in enumerate(rows):
            Q = r[0]
            Q[..., 0] = np.where(Q[..., 0] > SL-.12, np.where(Q[..., 2] > 0, SL-.12-.04*(Q[..., 0] % .5), Q[..., 0]), Q[..., 0]) if m != MASS else np.minimum(Q[..., 0], SL)
    for r in M.parts[MASS]:                                  # and the body's low corner stands back behind its leaves
        Q = r[0]
        low = np.clip((8.0-Q[..., 2])/.8, 0, 1)*np.interp(Q[..., 1], [3.4, 4.], [.75, 1.])
        Q[..., 0] = np.minimum(Q[..., 0], SL-.62*low)
    R = rand(f"stub{seed}")
    g = np.random.default_rng(seed)
    for _ in range(26):                                      # branches sawn off flush with the cut
        y, z = R.uniform(-6, 6), R.uniform(5.7, 12)
        if y > .3 and z > GAP_Z-.6 or abs(y) > 5.4 and z > 11:
            continue
        r = R.uniform(.035, .10)
        A = np.linspace(0, math.tau, 8)[:-1]
        a, b = np.array([SL-.35, y+R.uniform(-.1, .1), z-.1]), np.array([SL+R.uniform(-.01, .05), y, z])
        tube(M, BARK, [a, b], r, 7, .8, u=R.random())
        e = math.floor(R.random()*8)/8
        v = 1-.9375
        M.poly(OLD, [b+[0, r*math.cos(t), r*math.sin(t)] for t in A], [(e+.0625+.05*math.cos(t), v+.05*math.sin(t)) for t in A], R.uniform(.7, 1.))
    flat_leaves(M)
    if mirror:
        flip(M)
    return M


def flip(M):
    """The same piece in a mirror across x = SL/2."""
    for rows in M.parts.values():
        for i, (P, UV, C, N) in enumerate(rows):
            P, N = P[:, ::-1].copy(), N[:, ::-1].copy()
            P[..., 0], N[..., 0] = SL-P[..., 0], -N[..., 0]
            rows[i] = (P, UV[:, ::-1], C[:, ::-1], N)
    M.boxes = [[SL-b[0], *b[1:6], -b[6]] for b in M.boxes]
    M.hulls = [np.column_stack((SL-h[:, 0], h[:, 1:])) for h in M.hulls]
    return M


def lintel(seed=61):
    """The crown over the gap, south of the house: x runs across the gap, 0 to 4."""
    M = mesh.Mesh()
    n = 40
    u = np.array([.70, .72, -.8, -2.4, -4., -5.4, -6.3, -6.7, -6.4, -5.3, -3.6, -1.8, -.4, .5, .72, .70])
    z = np.array([10.2, 7.85, 7.72, 7.75, 7.7, 7.75, 8.1, 9.2, 10.6, 11.9, 12.6, 12.9, 13., 12.7, 11.9, 10.2])
    L = np.r_[0, np.cumsum(np.hypot(np.diff(u), np.diff(z)))]
    t = np.linspace(0, L[-1], n+1)
    Q = np.stack([np.interp(t, L, u), np.interp(t, L, z)], -1)
    X = np.linspace(-.35, 4.35, 9)
    P, C = np.zeros((9, n+1, 3)), np.zeros((9, n+1))
    for i, x in enumerate(X):
        k = lumps(x+5., Q[:, 0], Q[:, 1], seed)
        out = unit(Q-[-2.8, 10.2])
        P[i] = np.column_stack((np.full(n+1, x), Q+out*(np.where(Q[:, 1] > 8, .5, .10)*(k-.55))[:, None]))
        C[i] = np.clip(.62*(.42+.55*k)*np.interp(Q[:, 1], [7.6, 8.5, 12], [.38, .8, 1.05]), .12, 1)
    P[:, -1], C[:, -1] = P[:, 0], C[:, 0]
    UV = np.stack(np.broadcast_arrays(t[None]/3., X[:, None]/3.), -1)
    M.grid(MASS, P, UV, C, True)
    A, _, _, Nn = M.parts[MASS][-1]
    if Nn[A.mean(1)[:, 2] > 12.3].mean((0, 1))[2] < 0:
        M.parts[MASS].pop()
        M.grid(MASS, P, UV, C, True, flip=True)
    leaves(M, P[1:-1], seed, 480, skirt=0, vault=0)
    g = np.random.default_rng(seed+3)
    for k in range(34):                                      # it has grown together with its neighbours: the seam on each hand is under leaves
        i = g.integers(8, n-6)
        p = P[1 if k % 2 else -2][i]
        if p[1] > -3.6 and p[2] < 8.6:
            continue
        out = unit(np.array([0, *(p[1:]-[-2.8, 10.2])]))
        dn = unit(np.array([g.normal(0, .2), 0, -1.])+out*.25)
        L = g.uniform(1.0, 1.7)
        card(M, p+out*.28+[0, 0, L*.4], np.array([1., 0, 0]), dn, L*g.uniform(.8, 1.05), L, out, ("mat", "bush", "mat2")[g.integers(3)], g.uniform(.7, 1.05), g.random() < .5, bow=.15)
    clear_room(M)
    R = rand("lintel")
    for y in (-5.6, -3.4, -1.3, .3):                         # living boughs trained straight across
        P2 = curve([(-.9, y+.2, 7.5), (1., y-.1, 7.72), (3., y+.15, 7.70), (4.9, y-.1, 7.5)], 4)
        tube(M, BARK, P2, .17, 7, .7, u=R.random(), lumps=.1)
    flat_leaves(M)
    return M


def pieces():
    from concurrent.futures import ProcessPoolExecutor
    jobs = dict(HedgeA=(section, (11,), dict(swell=.0)), HedgeB=(section, (12,), dict(swell=.95)), HedgeC=(section, (13,), dict(way=(SL/2, 1), swell=-.35)), HedgeTip=(tip, (), {}),
                HedgeJambW=(jamb, (21,), {}), HedgeJambE=(jamb, (22,), dict(mirror=True, hole=HOLE)), HedgeLintel=(lintel, (), {}),
                Bars=(bars, (), {}), BarsBent=(bars, ("bent",), {}), Bed=(bed, (), {}), BedGap=(bed, (0., 4.), dict(nx=5)))
    with ProcessPoolExecutor(4) as ex:
        F = {k: ex.submit(f, *a, **q) for k, (f, a, q) in jobs.items()}
        return {k: f.result() for k, f in F.items()}


HOLE = (SL-1.75, .15, .55)          # in the jamb before it is mirrored: where the knotted rope goes down through the leaves


def refs():
    """(piece, s, u, turn) of everything in the hedge: s is where its own x begins. A turn of 0 looks along the line, so its +y is away from the mine; 1 is about face."""
    out = []
    row = [("HedgeTip", 0), ("HedgeB", 0), ("HedgeA", 1), ("HedgeC", 1), ("HedgeJambE", 1), ("HedgeJambW", 1), ("HedgeA", 0), ("HedgeC", 0), ("HedgeB", 1), ("HedgeTip", 1)]
    for i, (k, t) in enumerate(row):
        s = i*SL+(4. if i > 4 else 0)
        out.append((k, s+(SL if t else 0), 0., t))
        out.append(("Bed", s, 0., 0))
        for side in (1, -1):
            bent = k == "HedgeC" and side == (1 if t else -1)
            if k != "HedgeTip":
                out.append(("BarsBent" if bent else "Bars", s if side < 0 else s+SL, 5.75*side, side > 0))
    out += [("HedgeLintel", 5*SL+4., 0., 1), ("BedGap", 5*SL, 0., 0)]
    return out


def site():
    out = []
    for k, s, u, t in refs():
        x, y, _ = land.hedge(s, u)
        out.append((k, x, y, land.HTURN+math.pi*t, 0., 1.))
    return out


if __name__ == "__main__":
    for k, m in pieces().items():
        print(k, m.count, {q: sum(len(r[0]) for r in v) for q, v in m.parts.items()}, len(m.hulls))
