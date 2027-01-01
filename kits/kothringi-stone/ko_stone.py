"""Kothringi stone: round walls, domes, towers, terraces, steps, columns, pillars, blades, cairns and standing stones.

Metres. Angles are degrees, counter-clockwise from east. Every function takes a Mesh first or gives one back; the foot of each piece is z = 0.
One state setting stands for whole, worn and broken: `top`, the height of a wall round its circle, and `gone`, the part of a roof that has fallen.
"""
import math

import numpy as np
import shapely as sh
from shapely.geometry import box, Polygon

from ko_base import (COAL, TILES, UNDER, chips, BEAD, CARVE, CLAY, COPPER, FIELD, IRON, NEW, OLD, PALE, PAVE, ROCK, STONE, TIMBER, Mesh, arch, cord, craft, cuboid, heap, reveal, rng_s, skin,  # noqa: F401
                     stones, surround, tone, turn, wave)
from lite import cover

SNAP = 15                                   # every curved piece begins and ends on a turn of 15 degrees
RADII = (2.4, 3.3, 4.5, 7.5)                # inside radius of a store, a house, a workshop or great room, a hall
WALL = .6                                   # a house wall's thickness; .9 for a hall, a terrace or a tower's foot
D = math.pi/180


def flatten(f, xs, zs):
    """The face f(s, z, d) as it is built: straight between the cuts xs and zs. What is set in a wall is set in these planes, for the face itself lies up to a hand off them."""
    xs, zs = np.asarray(xs, float), np.asarray(zs, float)
    S_, Z_ = np.meshgrid(xs, zs)
    G_ = np.asarray(f(S_, Z_), float)
    def at(s, z, d=0.):
        s, z = np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(z, float))
        i, j = np.clip(np.searchsorted(xs, s)-1, 0, len(xs)-2), np.clip(np.searchsorted(zs, z)-1, 0, len(zs)-2)
        u, v = ((s-xs[i])/(xs[i+1]-xs[i]))[:, None], ((z-zs[j])/(zs[j+1]-zs[j]))[:, None]
        P = (G_[j, i]*(1-u)+G_[j, i+1]*u)*(1-v)+(G_[j+1, i]*(1-u)+G_[j+1, i+1]*u)*v
        N = np.asarray(f(s, z, .1), float)-np.asarray(f(s, z, 0.), float)
        return P+N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]*np.reshape(d, (-1, 1))
    return at


def cells(region, cell):
    """The cuts that `skin` makes in an outline."""
    x0, z0, x1, z1 = region.bounds
    return np.linspace(x0, x1, max(1, math.ceil((x1-x0)/cell))+1), np.linspace(z0, z1, max(1, math.ceil((z1-z0)/cell))+1)


def string(r, z, seed=0, size=.62, inner=True, high=.17):
    """A course of dressed stones round a room where its wall ends and its vault begins, standing a hand out of both."""
    m, g = Mesh(), np.random.default_rng(seed)
    k = round(math.tau*r/size)
    q = r-.03 if inner else r+.03
    C = [cuboid((q*math.cos(a), q*math.sin(a), z-high/2), (.30, math.tau*r/k*.985, high*g.uniform(.94, 1.06)), a) for a in np.linspace(0, math.tau, k+1)[:-1]]
    stones(m, C, STONE, tone(g, k, .74, .98), .025, .008, g)
    return m


# ---------------------------------------------------------------- round walls
def broken(seed, high, low, frm, to, step=.28):
    """`top` for a wall that has fallen between two angles: down to `low` in the middle of the gap, stepped by courses."""
    g = np.random.default_rng(seed)
    jag = g.uniform(-.5, .5, 90)
    def top(a):
        a = np.asarray(a, float) % 360
        span, mid = ((to-frm) % 360)/2, (frm+((to-frm) % 360)/2) % 360
        d = np.abs((a-mid+180) % 360-180)/max(span, 1)
        k = np.clip((1.25-d)/.9, 0, 1)
        z = high-(high-low)*k*k*(3-2*k)+.45*jag[(a//4).astype(int) % 90]*np.clip(k*3+.35, 0, 1)
        return np.maximum(low*.8, np.round(z/step)*step)
    return top


def drum(r, h, t=WALL, holes=(), top=None, side="both", batter=.05, seam=None, seed=0, wet=None, moss=.35, cap=None, foot=True, frames=True, mat=FIELD, a0=0., a1=360., solid=True, lime=0., proud=.8, glass=(), near=None):
    """A round wall, inside radius r. holes: dicts of a (degrees), w, h, z, square, and frame=False for a plain one. top(a): its height round the circle, or None for h.
    side: 'out', 'in' or 'both' faces. a0, a1: a part of the ring only. wet: the height a flood has darkened it to. lime: the height its inside is limed to, 0 for bare stone. cap: stones along its head (as is for a wall with no roof).
    near: (outside, inside), each True, 'far', 'afar' or False as in `skin`: False, the painted sheet with single stones standing out of it, for what is one of many in a view."""
    m, g = Mesh(), np.random.default_rng(seed+11)
    near = near or ("afar", True if side == "in" else False)
    full = a1-a0 >= 359.9
    R = r+t/2
    seam = (a0 if not full else (holes[0]["a"]+180+7 if holes else 0)) if seam is None else seam
    lo, hi = seam*D*R, (seam+(a1-a0))*D*R
    ruin = top is not None                                   # its head has come down: what lies along it is rubble, worn and slipped, and no longer a course
    top = top or (lambda a: np.full(np.shape(a), float(h)))
    A = np.arange(lo, hi+1e-6, .36)
    A = np.r_[A[A < hi-.1], hi]
    Z = np.asarray(top(A/R/D), float)
    if full:
        Z[-1] = Z[0]
    region = Polygon(np.concatenate([[(hi, 0), (hi, Z[-1])], np.column_stack((A, Z))[::-1][1:], [(lo, 0)]])[::1]).buffer(0)
    O = []
    if ruin: holes = [q for q in holes if q.get("z", 0.) < .3 or min(np.asarray(top(np.array([q["a"]+e for e in (-9., -4., 0., 4., 9.)])), float)) > q["z"]+q["h"]+.30]          # a window goes with the wall it was in
    for q in holes:
        s = seam*D*R+((q["a"]-seam) % 360)*D*R
        o = arch(s, q.get("z", 0.), q["w"], q["h"], q.get("seg", 8), q.get("square", False))
        if q.get("z", 0.) <= 0:
            o[:2, 1] = -.05
        O.append((q, o))
        region = region-Polygon(o)
    bump = lambda s, z, k: .045*wave(np.stack([np.cos(s/R)*R, np.sin(s/R)*R, z], -1), 1.1, seed+k)
    def fo(s, z, d=0.):
        s, z = np.asarray(s, float), np.asarray(z, float)
        q = r+t+batter*(h-z)*.6+bump(s, z, 1)+d
        return np.stack([q*np.cos(s/R), q*np.sin(s/R), z], -1)
    def fi(s, z, d=0.):
        s, z = np.asarray(s, float), np.asarray(z, float)
        q = r+bump(s, z, 2)-d
        return np.stack([q*np.cos(s/R), q*np.sin(s/R), z], -1)
    def shade(P, s, z):
        c = .86+.14*np.clip(z/.8, 0, 1)
        c = c*(1+.08*wave(P, 2.6, seed+4))
        c = np.stack([c, c, c], 1)
        k = np.clip(wave(P, 1.9, seed+5)*.8+moss*1.3-.35-.12*z/max(h, 1), 0, 1)[:, None]*min(1, moss*2)
        c = c*(1-k*np.array([.42, .30, .62]))
        if wet is not None:
            w = np.clip((wet+.15*wave(P, .8, 9)-z)/.25, 0, 1)[:, None]
            c = c*(1-w*np.array([.52, .44, .50]))
        return c
    run = max(1, round((hi-lo)/4.))*4./(hi-lo) if full else 1.      # the picture closes on itself: no seam where the ring does
    if side != "in":
        skin(m, mat, region, fo, .8, tint=shade, proud=proud, seed=seed, grain=run, near=near[0], wrap=hi-lo if full and near[0] else None)
    if side != "out" and not lime:
        skin(m, mat, region, fi, .8, flip=True, tint=shade, uv0=(1.7, .9), proud=proud, seed=seed+1, grain=run, near=near[1], wrap=hi-lo if full and near[1] else None)
    if side != "out" and lime:                               # lime to a man's height and over, its edge brushed by hand; the old stone bare above it
        X = np.linspace(lo, hi, 60)
        Y = np.minimum(lime+.09*np.sin(X*1.1+seed)+.05*np.sin(X*3.7), h-.05)
        Y[-1] = Y[0]
        low = Polygon(np.concatenate([[(lo, -.01), (hi, -.01)], np.column_stack((X, Y))[::-1]]))
        skin(m, mat, region-low, fi, .8, flip=True, tint=shade, uv0=(1.7, .9), proud=0, seed=seed+1, grain=run)          # above the lime no stone stands out: one alone there reads as stuck on
        skin(m, CLAY, region & low, lambda s, z: fi(s, z, .022), .8, flip=True, tint=lambda P, s, z: np.outer((.78+.22*np.clip(z/.5, 0, 1))*(1+.05*wave(P, 1.4, seed+8)), (1., .97, .90)))
    for a, b, z0, z1, n, sd in glass:                        # beads: (degrees from, to, height from, to, how many, seed), on each face that is drawn
        t0 = seam*D*R+((a-seam) % 360)*D*R
        for F_, on in ((fo, side != "in"), (fi, side != "out")):
            if on:
                beads(m, flatten(F_, *cells(region, .8)), t0, t0+(b-a)*D*R, z0, z1, n, sd)
    for q, o in O:
        reveal(m, mat, o, fo if side != "in" else (lambda s, z: (np.asarray(fo(s, z))+np.asarray(fi(s, z)))/2), fi if side != "out" else (lambda s, z: (np.asarray(fo(s, z))+np.asarray(fi(s, z)))/2), .9, foot=q.get("z", 0.) > .05, inner=.72)
        if frames and q.get("frame", True):
            w = min(.34, .16+q["w"]*.16)
            if side != "in":
                surround(m, fo, o, w, .07, .14, .36, g=g)
            if side != "out":
                surround(m, fi, o, w*.8, .05, .12, .40, g=g)
        if side == "in" and .3 < q["w"] < 1.6 and q.get("z", 0.) > .5 and q.get("day", True) and t > .3:
            import ko_dress
            ko_dress.day(m, lambda s, z: np.asarray(fo(s, z, -.04)), q["w"]*1.02, q["h"]*1.02, (o[:, 0].min()+o[:, 0].max())/2, q["z"])
            if not q.get("square"):
                ko_dress.lattice(m, lambda s, z: (np.asarray(fo(s, z))+np.asarray(fi(s, z)))/2, q["w"], q["h"], (o[:, 0].min()+o[:, 0].max())/2, q["z"], 1 if q["w"] < .5 else 2)
    fine_ = near[0] and r < 6                                # a great ring is never seen whole from near: its head and foot are plainer
    if cap if cap is not None else side == "both":
        C, s = [], lo
        while s < hi-.12:
            L = min(g.uniform(.34, .62)*(1.35 if r > 6 and not fine_ else 1.), hi-s)
            c = s+L/2
            z = float(min(np.interp(v, A, Z) for v in (s+.03, c, s+L-.03)))
            up = float(max(np.interp(v, A, Z) for v in (s-.12, c, s+L+.12)))-z
            for k in range(2 if t < .8 or not fine_ else 3):
                n = 2 if t < .8 or not fine_ else 3
                q = r+(k+.5)*t/n+(batter*(h-z)*.6)*k/n
                if ruin and g.random() < .14:
                    continue
                C.append(cuboid((q*math.cos(c/R), q*math.sin(c/R), z-(.34 if ruin else .22)-g.uniform(0, .10)), (t/n*(g.uniform(.84, .98) if ruin else g.uniform(1., 1.25)), L*g.uniform(.98, 1.08)*q/R, (g.uniform(.36, .52) if ruin else g.uniform(.30, .46))+up), c/R+(g.normal(0, .22) if ruin else 0), lean=tuple(g.normal(0, .035, 2)) if ruin else (0, 0), top=g.uniform(.70, .9) if ruin else .9))
            s += L
        C, K = np.array(C), tone(g, len(C), .62 if ruin else .70, .98)*(1-moss*.25*np.array([.5, .3, .9]))
        if not fine_:                                      # of a wall that is one of many: every third stone keeps its arris, the rest slope a little more
            q = np.arange(len(C)) % (3 if r < 6 else 5) > 0
            D_ = C[q]
            mid = D_[:, 4:].mean(1, keepdims=True)
            D_[:, 4:] = mid+(D_[:, 4:]-mid)*.86
            chips(m, D_, K[q], g=g)
            C, K = C[~q], K[~q]
        stones(m, C, STONE, K, .095 if ruin else .05, .035 if ruin else .02, g, skip=(0,))
    if foot and side != "in":
        C, s = [], lo
        while s < hi-.2:
            L = g.uniform(.4, .8)
            c = s+L/2
            s += L
            if any(abs(c-o[:, 0].mean()) < q["w"]/2+L/2+.1 and q.get("z", 0.) < .3 for q, o in O) or g.random() < .25:
                continue
            q = r+t+batter*h*.6+.02
            C.append(cuboid((q*math.cos(c/R), q*math.sin(c/R), -.2), (.24, L*.96, g.uniform(.34, .58)), c/R, top=.88))
        K = tone(g, len(C), .62, .9)*(1-moss*.3*np.array([.5, .3, .9]))
        if fine_:
            stones(m, C, STONE, K, .05, .02, g, skip=(0,))
        else:
            chips(m, C, K, g=g)
    if solid:
        n = max(3, round((hi-lo)/R/(SNAP*D)))
        E = np.linspace(lo, hi, n+1)
        cut = sorted({*E, *(v for q, o in O if q.get("z", 0.) < h and q["w"] > .5 for v in (o[:, 0].min(), o[:, 0].max()))})
        for a, b in zip(cut, cut[1:]):
            if b-a < .02:
                continue
            z = float(np.min(np.interp([a, (a+b)/2, b], A, Z)))
            hole = next((o for q, o in O if q["w"] > .5 and o[:, 0].min()-1e-6 <= a and b <= o[:, 0].max()+1e-6), None)
            for z0, z1 in ([(-.3, z)] if hole is None else [(hole[:, 1].max(), z)]+([(-.3, hole[:, 1].min())] if hole[:, 1].min() > .1 else [])):
                if z1-z0 > .08:
                    m.hull([(q*math.cos(v/R), q*math.sin(v/R), w) for v in (a, b) for q in (r, r+t+batter*h*.3) for w in (z0, z1)])
    return m


def disc(m, r, z=0., mat=PAVE, hole=0., a0=0., a1=360., seed=0, cell=1.1, thick=.3, solid=True, tint=None, up=True, near=True):
    """A round floor or a part of one, its edge at r, gently uneven."""
    g = Polygon([(r*math.cos(a), r*math.sin(a)) for a in np.linspace(a0*D, a1*D, max(8, round((a1-a0)/9)+1))][:None if a1-a0 < 359 else -1]+([(0, 0)] if a1-a0 < 359 and not hole else []))
    if hole:
        g = g-sh.Point(0, 0).buffer(hole, quad_segs=6) if a1-a0 > 359 else Polygon([(q*math.cos(a), q*math.sin(a)) for q, S in ((r, 1), (hole, -1)) for a in np.linspace(a0*D, a1*D, max(4, round((a1-a0)/9)+1))[::S]])
    f = lambda x, y: np.stack([x, y, z+((.018 if near != "body" else .007)*wave(np.stack([x, y, 0*x], -1), 1.4, seed) if thick else 0*x)], -1)
    skin(m, mat, g, f, cell, flip=not up, tint=tint or (lambda P, s, v: .88+.10*wave(P, 2.2, seed+1)), uv0=(seed*.7, seed*.3), near=near, seed=seed)
    if solid:
        n = max(2, round((a1-a0)/30))
        for a, b in zip(np.linspace(a0, a1, n+1), np.linspace(a0, a1, n+1)[1:]):
            m.hull([(q*math.cos(v*D), q*math.sin(v*D), w) for v in (a, (a+b)/2, b) for q in ((hole, r) if hole else (0., r)) for w in (z-max(thick, .1), z)])
    return m


def cobbled(c, wide, ragged, g, size=(.43, .34)):
    """Where the cobbles of a way lie: rows across it, each row with its own stones, the edge frayed and some long gone. Gives middles [n, 2] and (length, width, turn) [n, 3]."""
    X, T = [], []
    s = 0.
    while s < c.length:
        row = size[1]*g.uniform(.78, 1.25)
        p, q = (np.array(c.interpolate(v).coords[0]) for v in (max(0, s-.1), min(c.length, s+.1)))
        d = (q-p)/max(np.linalg.norm(q-p), 1e-9)
        o, mid, w = np.array([-d[1], d[0]]), (p+q)/2, wide/2
        x = -w+g.uniform(-ragged, ragged*.7)
        end = w+g.uniform(-ragged*.7, ragged)
        while x < end:
            l = size[0]*g.uniform(.62, 1.35)
            if g.random() > .02+.5*max(0., (abs(x+l/2)-w*.80)/(w*.4)):
                X.append(mid+o*(x+l/2)+d*g.uniform(-.03, .03))
                T.append((l*1.03, row*1.04, math.atan2(o[1], o[0])+g.normal(0, .07)))
            x += l
        s += row
    return np.array(X), np.array(T)


def cobbles(m, X, T, gz, g, lift=.035, mat=STONE, col=None):
    """Cobbles bedded in the ground: each a low worn cushion of six sides, no two alike, mossed down its flanks. 18 triangles each."""
    n, k = len(X), 6
    A = np.linspace(0, math.tau, k+1)[:-1]+g.uniform(0, 1, (n, 1))
    R = g.uniform(.93, 1.05, (n, k))
    sq = lambda v: np.sign(v)*np.abs(v)**.42                        # a worn block, never an egg
    u, v = sq(np.cos(A))*R*T[:, :1]*.58, sq(np.sin(A))*R*T[:, 1:2]*.585
    c, s = np.cos(T[:, 2:]), np.sin(T[:, 2:])
    z0 = gz(X[:, 0], X[:, 1])+lift+g.normal(0, .010, n)
    lean = g.normal(0, .05, (n, 2))
    def ring(q, h):
        a, b = u*q, v*q
        return np.stack([X[:, :1]+c*a-s*b, X[:, 1:]+s*a+c*b, z0[:, None]+h+a*lean[:, :1]+b*lean[:, 1:]], -1)
    O, I = ring(1.0, -.045), ring(.86, .0)
    M = np.stack([X[:, 0], X[:, 1], z0+.016], -1)
    tone_ = tone(g, n, .62, .96)*np.array([.98, 1., .93]) if col is None else np.broadcast_to(np.asarray(col, float), (n, 3))
    off, kt = g.random((n, 1, 2))*3, TILES.get(mat, 1.)
    uv = lambda P: (P[..., :2]+(P[..., :2]-X[:, None])*(np.clip(z0[:, None]-P[..., 2], 0, 1)*6)[..., None])/kt+off          # a flank takes its own stretch of the picture, and is not drawn out over it
    I2, O2 = np.roll(I, -1, 1), np.roll(O, -1, 1)
    up = np.array([0, 0, 1.])
    def nrm(P):
        d = P-M[:, None]
        d[..., 2] = 0
        d = d/np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9)
        return d
    Ni, No = nrm(I)*.45+up, nrm(O)+up*.45
    Ni, No = (q/np.linalg.norm(q, axis=-1, keepdims=True) for q in (Ni, No))
    Ni2, No2 = np.roll(Ni, -1, 1), np.roll(No, -1, 1)
    Mm, Un = np.repeat(M[:, None], k, 1), np.broadcast_to(up, I.shape)
    t = tone_[:, None]
    wet = t*np.array([.40, .46, .26])
    full = lambda q: np.broadcast_to(q, I.shape)
    for P, N, C in (((Mm, I, I2), (Un, Ni, Ni2), (t*1.04, t*.96, t*.96)), ((I, O, O2), (Ni, No, No2), (t*.96, wet, wet)), ((I, O2, I2), (Ni, No2, Ni2), (t*.96, wet, t*.96))):
        m.tris(mat, np.stack(P, 2).reshape(-1, 3, 3), np.stack([uv(q) for q in P], 2).reshape(-1, 3, 2), np.clip(np.stack([full(q) for q in C], 2), 0, 1).reshape(-1, 3, 3), np.stack(N, 2).reshape(-1, 3, 3))


def way(line, wide, ground, seed=0, lift=.042, ragged=.35, size=(.43, .34)):
    """A cobbled way laid on the land along points (x, y): it follows ground(x, y), and its edges run out among the grass stone by stone. Foot: the scene's own height."""
    m, g = Mesh(), np.random.default_rng(seed)
    c = sh.LineString(np.asarray(line, float))
    gz = np.vectorize(lambda x, y: float(ground(x, y)))
    X_, T_ = cobbled(c, wide, ragged, g, size)
    n = max(2, round(c.length/1.1)); S_ = np.linspace(0, c.length, n+1); rows = []          # what lies between the stones: trodden earth, broken flags and moss, its edge lost among the cobbles
    for i, s in enumerate(S_):
        p, q = (np.array(c.interpolate(v).coords[0]) for v in (max(0, s-.1), min(c.length, s+.1))); d = (q-p)/max(np.linalg.norm(q-p), 1e-9); o = np.array([-d[1], d[0]]); w = wide*(.46+.07*math.sin(s*2.3+seed))
        rows.append([(p+q)/2+o*v for v in (-w, -w*.4, w*.4, w*(.94+.1*math.sin(s*3.1)))])
    B = np.array(rows); Z = gz(B[..., 0], B[..., 1])+np.array([-.05, lift-.006, lift-.006, -.05])
    m.grid(PAVE, np.concatenate([B, Z[..., None]], -1), B/2.2, np.array([.46, .50, .36])*np.array([.8, 1., 1., .8])[None, :, None]*np.ones((n+1, 4, 3)), True)
    cobbles(m, X_, T_, gz, g, lift)
    return m


def bench(m, r, a0, a1, h=.44, deep=.46, seed=0, z=0.):
    """A stone bench round the inside of a wall, dished by five hundred years of sitting."""
    g, n = np.random.default_rng(seed), max(2, round((a1-a0)*D*r/.8))
    E = np.linspace(a0, a1, n+1)*D
    C, F = [], []
    for a, b in zip(E, E[1:]):
        k = (r-deep/2)*(b-a)
        C.append(cuboid(((r-deep/2+.02)*math.cos((a+b)/2), (r-deep/2+.02)*math.sin((a+b)/2), z+h-.13), (deep+.06, k*1.03, .13), (a+b)/2))
        for i in range(2):
            v = a+(b-a)*(i+.5)/2
            F.append(cuboid(((r-deep/2+.06)*math.cos(v), (r-deep/2+.06)*math.sin(v), z-.02), (deep-.08, k*.5*.99, h-.10), v))
        m.hull([(q*math.cos(v), q*math.sin(v), w) for v in (a, b) for q in (r-deep, r) for w in (z, z+h)])
    stones(m, C, STONE, tone(g, len(C), .86, 1.), .025, .006, g)
    stones(m, F, STONE, tone(g, len(F), .62, .86), .04, .015, g, skip=(0, 1, 4))
    return m


# ---------------------------------------------------------------- roofs
def _crown(r, z, rise, full=.965):
    """A dome's face: point(a in radians, t from eave to crown). It stands steep at the eave and closes round, never to a spike."""
    def p(a, t):
        q = t*math.pi/2*full
        x = r*math.cos(q)**1.04
        return np.array([x*math.cos(a), x*math.sin(a), z+rise*math.sin(q)**1.12])
    return p


def dome(r, z, rise, gone=(), stock=OLD, seed=0, poles=True, under=True, knot=True, course=.56, thick=.13, inside=False, patch=(), beam=False, fine=True):
    """A domed thatch whose eave is a circle of radius r at height z. gone: (from, to, t0, t1) parts that have fallen, degrees and shares from eave to crown;
    the bent poles stay. beam: a ring beam at the eave and cord at the laths, for a dome seen from inside (or the beam's radius). patch: (from, to, t0, t1) mended in the Chime-Keepers' new reed."""
    m, S = Mesh(), _crown(r, z, rise)
    way = lambda a, t: np.array([math.cos(a)*(1.05-t), math.sin(a)*(1.05-t), .35+t])
    def lay(a0, a1, t0, t1, st, k, out=0.):
        f = lambda u, t: S(a0+(a1-a0)*u, t0+(t1-t0)*t)+way(a0+(a1-a0)*u, t0+(t1-t0)*t)*out
        if beam:                                             # from inside nobody sees the coat, only what hangs under it: thick bundles with a closed foot, one course over the head of the next
            nn = lambda u, t: (lambda w: w/np.linalg.norm(w))(way(a0+(a1-a0)*u, t0+(t1-t0)*t))
            up_ = np.array([S(0., t0+(t1-t0)*q) for q in np.linspace(0, 1, 12)])
            n_ = max(1, round(float(np.linalg.norm(np.diff(up_, axis=0), axis=1).sum())/.40))
            for q in np.array_split(np.arange(4), 4):        # a quarter at a time, so the bundles follow the round
                u0, u1 = q[0]/4, (q[0]+1)/4
                cover.soffit(m, lambda u, t, u0=u0: f(u0+(u-.0)*.25, t), lambda u, t, u0=u0: nn(u0+u*.25, t), UNDER, np.linspace(0, 1, n_+1), col=(.92, .88, .80) if st is NEW else (.62, .60, .56), seed=seed+k*4+int(q[0]), loose=.6, sheaf=.22, step=.055, hang=.012, belly=.055, rolls=.8, age=.35 if st is NEW else .9)
            return
        if not fine:                                         # a roof that nobody comes near
            from lite import reed
            reed.coat(m, f, st, course=.72*course, thick=thick, seed=seed+k, under=under, out=lambda u, t: way(a0+(a1-a0)*u, t0+(t1-t0)*t), fine=False)
            return
        cover.thatch(m, f, st, course=course, sheaf=.62, thick=thick, seed=seed+k, out=lambda u, t: way(a0+(a1-a0)*u, t0+(t1-t0)*t), under=under)
    L_ = np.array([S(0., t) for t in np.linspace(0, .97, 40)])
    N_ = max(2, round(float(np.linalg.norm(np.diff(L_, axis=0), axis=1).sum())/course))
    snap = lambda t: 0. if t <= 0 else 1. if t >= .97 else round(t/.97*N_)*.97/N_          # a hole ends where a course does, so the courses of two lengths run on into each other
    gone = [(a, b, snap(p), snap(q)) for a, b, p, q in gone]
    E = sorted({0., 360., *(v % 360 for q in gone for v in q[:2])})
    for i, (a, b) in enumerate(zip(E, E[1:])):
        if b-a < 1:
            continue
        T = [(0., .97)]
        for f, e, t0, t1 in gone:
            if e-f >= 360 or ((a+b)/2-f) % 360 < (e-f) % 360:
                T = [w for p, q in T for w in ((p, min(q, t0)), (max(p, t1), q)) if w[1]-w[0] > .06]
        n = max(1, round((b-a)/130))
        for j in range(n):
            for k, (p, q) in enumerate(T):
                lay((a+(b-a)*j/n-1.3*(b-a < 359))*D, (a+(b-a)*(j+1)/n+1.3*(b-a < 359))*D, p, q, stock, 20*i+5*j+k, .012*((i+j) % 2))      # each length laps the next, so no step runs up the roof
    for i, (a, b, p, q) in enumerate(patch):
        lay(a*D, b*D, p, q, NEW, 90+i, .10)
    if poles:
        n = max(8, round(math.tau*r/1.25))
        for i in range(n):
            a = i*math.tau/n+.1
            L = [S(a, t)-way(a, t)*.12 for t in np.linspace(.0, .99, 6)]
            craft.rope(m, L, .055, craft.Stock(TIMBER.mat, {"rope": TIMBER.rows["beam0"]}, 2.), sides=5, col=.62, tail=False)
        for t in np.linspace(.13, .88, max(5, round(rise/.55))):
            craft.rope(m, [S(a, t)-way(a, t)*.06 for a in np.linspace(0, math.tau, max(12, n)+1)], .026, craft.Stock(TIMBER.mat, {"rope": TIMBER.rows["beam1"]}, 2.), sides=4, col=.72, tail=False)
        if beam:                                             # the ring beam that the poles stand on, and red cord where pole and lath cross
            q = r-.62 if beam is True else beam
            k = max(9, round(math.tau*q/1.1))
            P = [np.array([q*math.cos(a), q*math.sin(a), z+.04]) for a in np.linspace(0, math.tau, k+1)]
            for a, b in zip(P, P[1:]):
                craft.member(m, a-(b-a)*.04, b+(b-a)*.04, .20, .17, TIMBER, "beam1", arris=.02, col=.95)
            wood_ = craft.Stock(TIMBER.mat, {"rope": TIMBER.rows["beam1"]}, 2.)
            g_ = np.random.default_rng(seed+5)
            for i in range(n):                               # two withies to a bay, crossing from pole to pole, tied in red where they meet: a cap of reed is woven before it is thatched
                for s_ in (-1, 1):
                    a = lambda t: (i+.5)*math.tau/n+.1+s_*math.tau/n*(t/.30-.5)*.98
                    for lo_, hi_ in ((.03, .33), (.33, .63)):
                        craft.rope(m, [S(a(t-lo_), t)-way(a(t-lo_), t)*(.095+.018*(s_ > 0)) for t in np.linspace(lo_, hi_, 5)], .017*g_.uniform(.85, 1.15), wood_, sides=4, col=g_.uniform(.7, .95), tail=False)
                for t in (.18, .48):
                    c_ = S((i+.5)*math.tau/n+.1, t)-way((i+.5)*math.tau/n+.1, t)*.105
                    cord(m, c_, S((i+.5)*math.tau/n+.1, t+.02)-S((i+.5)*math.tau/n+.1, t-.02), .065, .065, 3, .009, **({} if stock is NEW else dict(col=(.62, .54, .40))))
            T_ = np.linspace(.13, .88, max(5, round(rise/.55)))
            for t0_, t1_ in zip(T_, T_[1:]):                 # and a thin lath between each two
                t = (t0_+t1_)/2
                craft.rope(m, [S(a, t)-way(a, t)*.075 for a in np.linspace(0, math.tau, max(12, n)+1)], .017, wood_, sides=3, col=.84, tail=False)
            for i in range(n):
                for t in T_:
                    a = i*math.tau/n+.1
                    cord(m, S(a, t)-way(a, t)*.11, S(a, t+.02)-S(a, t-.02), 0.145, .145, 3, .017, **({} if stock is NEW else dict(col=(.62, .54, .40))))
    if knot and not any(q[3] > .95 for q in gone):
        c = S(0, 1.)*[0, 0, 1]
        def cap(u, t):                                     # one last sheaf bound over the crown, drawn in at a neck and let out in a tuft
            a, q = math.tau*u, float(np.interp(t, (0, .35, .62, .75, 1), (1.0, .56, .24, .29, .03)))
            return c+np.array([q*math.cos(a), q*math.sin(a), float(np.interp(t, (0, .35, .62, .75, 1), (-.22, .12, .42, .56, 1.0)))])
        cover.thatch(m, cap, stock, course=.45, sheaf=.5, thick=.09, seed=seed+7, under=False, out=lambda u, t: (math.cos(math.tau*u), math.sin(math.tau*u), .6))
        craft.bind(m, c+[0, 0, .40], (0, 0, 1), .24, 3, stock, .018)
    return m


def mend(r, z, rise, seed=0, fine=True):
    """A Chime-Keepers' cap: new reed over an old wall, its eave tied with red cord. The line between old and new is plain."""
    m = dome(r, z, rise, stock=NEW, seed=seed, fine=fine)
    S = _crown(r, z, rise)
    for t in (.10, .62):
        craft.rope(m, [S(a, t)*[1.035, 1.035, 1]+[0, 0, .10] for a in np.linspace(0, math.tau, 33)], .028, NEW, sides=5, col=(.80, .26, .18), tail=False)
    return m


def corbel(r, z, rise, rings=10, side="both", eye=0., thick=.45, seed=0, door=None, mat=FIELD, seg=28):
    """A dry-stone dome of rings, each standing a little in over the last. eye: the hole left at the top. The kit's vault below ground, its kilns and its cellars."""
    m = Mesh()
    E = np.linspace(0, 1, rings+1)
    R = lambda t: max(eye, r*math.sqrt(max(0., 1-(t*.985)**2.1)))
    A = np.linspace(0, math.tau, seg+1)
    def ringface(q0, z0, q1, z1, inn, col):
        P = np.stack([np.stack([q*np.cos(A), q*np.sin(A), np.full(seg+1, w)], -1) for q, w in ((q0, z0), (q1, z1))])
        P[..., :2] += .02*wave(P, .7, seed)[..., None]*P[..., :2]/max(r, 1)
        k = 4.
        L = math.hypot(q1-q0, z1-z0)
        off = z0+seed*.7                                    # the picture runs on from ring to ring
        U = np.stack([np.stack([A/math.tau*max(1, round(math.tau*r/4.)), np.full(seg+1, (off+w)/k)], -1) for w in (0, L)])
        m.grid(mat, P, U, col, True, back=inn)
    laid = mat == FIELD and side != "out"                     # its inside is laid stone in relief, in three rises with a dressed course between them; the plain rings lie behind it
    if laid:
        for i, (a, b) in enumerate(((0., .42), (.42, .78), (.78, 1.))):
            T_ = np.linspace(a, b, 24)
            Q_, Z_ = np.array([max(eye, R(t)) for t in T_]), z+rise*T_
            V_ = np.r_[0, np.cumsum(np.hypot(np.diff(Q_), np.diff(Z_)))]
            W_ = math.tau*(Q_[0]*.6+Q_[-1]*.4)
            def f(s_, v_, Q_=Q_, Z_=Z_, V_=V_, W_=W_):
                s_, v_ = np.broadcast_arrays(np.asarray(s_, float), np.asarray(v_, float))
                an, q, h = s_/W_*math.tau, np.interp(v_, V_, Q_), np.interp(v_, V_, Z_)
                return np.stack([q*np.cos(an), q*np.sin(an), h], -1)
            n = max(1, round(W_/4.))
            skin(m, mat, box(0, 0, W_, V_[-1]), f, .5, flip=True, tint=lambda P, s_, v_: (.95-.20*np.clip((P[:, 2]-z)/rise, 0, 1))*(1+.08*wave(P, 1.9, seed)), uv0=(seed*.7, i*1.3), grain=n*4./W_, near=True if z < 2. else "far", seed=seed)
            if i and Q_[0] > eye+.2:
                m.add(string(Q_[0]+.02, Z_[0], seed+i))
    for a, b in zip(E, E[1:]):
        ra, rb, za, zb = R(a), R(b), z+rise*a, z+rise*b
        if laid:
            ringface(ra+.12, za, max(rb, eye)+.12, zb, True, .30)
        elif side != "out":
            ringface(ra, za, max(rb, eye)+.05, zb, True, .95-.22*a)
            ringface(max(rb, eye)+.05, zb, max(rb, eye), zb, True, .60)
        if side != "in":
            ringface(ra+thick, za, ra+thick-.05, zb, False, .95)
            ringface(ra+thick-.05, zb, max(rb, eye)+thick-(0 if b < 1 else thick), zb, False, 1.)
    if side != "out" and eye < .05:
        m.poly(STONE, [(R(1)*1.1*math.cos(a), R(1)*1.1*math.sin(a), z+rise-.01) for a in A[:-1]][::-1], None, .5)
    if side != "in":
        for a, b in ((a, b) for a, b in zip(E[::2], np.r_[E[2::2], 1.]) if b > a):
            m.hull([((R(a)+thick)*math.cos(v), (R(a)+thick)*math.sin(v), z+rise*a) for v in A[:-1:3]]+[((R(b)+thick*.6)*math.cos(v), (R(b)+thick*.6)*math.sin(v), z+rise*b) for v in A[:-1:3]])
    return m


# ---------------------------------------------------------------- tall things
def shaft(r0, r1, h, seed=0, lean=(0., 0.), broken_=0., cap=True, seg=16, moss=.3, bands=(), mat=FIELD, step=1.1):
    """A round tapering shaft: a chimney, a tower, a pillar. bands: heights with a ring of dressed stone. broken_: metres its broken head runs up and down."""
    m, g = Mesh(), np.random.default_rng(seed+5)
    W = math.tau*r0
    n = max(2, round(h/step))
    A = np.linspace(0, W, 25)
    Z = h-broken_*np.clip(.5+.5*np.sin(A/W*math.tau+seed), 0, 1)+(g.uniform(-.2, .2, 25) if broken_ else 0)
    Z[-1] = Z[0]
    region = Polygon([(0, -.3), (W, -.3), *np.column_stack((A, Z))[::-1]])
    axis = lambda z: np.stack([lean[0]*np.asarray(z)/h, lean[1]*np.asarray(z)/h], -1)
    def f(s, z):
        a, q = np.asarray(s)/r0, r0+(r1-r0)*np.clip(np.asarray(z)/h, 0, None)**.8
        q = q+.05*min(1, r0)*wave(np.stack([np.cos(a), np.sin(a), z], -1), .9, seed)
        c = axis(z)
        return np.stack([c[..., 0]+q*np.cos(a), c[..., 1]+q*np.sin(a), z], -1)
    def shade(P, s, z):
        c = (.80+.20*np.clip(z/2., 0, 1))*(1+.08*wave(P, 1.8, seed+2))
        k = np.clip(wave(P, 1.5, seed+3)*.8+moss-.25, 0, 1)[:, None]
        return np.stack([c]*3, 1)*(1-k*np.array([.40, .28, .60]))
    up = 2.0 if h > 7. else 1e3                              # what stands over a walker's head is the painted sheet, with a stone standing out here and there against the sky
    for part, near in ((region & box(-1, -1, W+1, up), "afar"), (region & box(-1, up, W+1, h+9), False)):
        if not part.is_empty:
            skin(m, mat, part, f, xs=np.linspace(0, W, seg+1), zs=np.unique(np.clip(np.linspace(-.3, h, n+1), part.bounds[1], part.bounds[3])), tint=shade, proud=.9 if mat == FIELD else 0, seed=seed, grain=max(1, round(W/4.))*4./W, near=near)
    for b in bands:
        k = max(8, round(math.tau*(r0+(r1-r0)*b/h)/.45))
        C = []
        q = r0+(r1-r0)*(b/h)**.8
        for i in range(k):
            a = (i+.5)*math.tau/k
            c = axis(b)
            C.append(cuboid((c[0]+(q+.02)*math.cos(a), c[1]+(q+.02)*math.sin(a), b-.12), (.26, math.tau*q/k*1.02, .24), a))
        stones(m, C, STONE, tone(g, k, .8, 1.), .03, .01, g, skip=(5,))
    if cap:
        C = []
        k = max(6, round(math.tau*r1/.42))
        for i in range(k):
            a = (i+.5)*math.tau/k
            z = float(np.interp((a*r0) % W, A, Z))-(.22 if broken_ else 0)
            c = axis(z)
            C.append(cuboid((c[0]+(r1-.10)*math.cos(a), c[1]+(r1-.10)*math.sin(a), z-.10), (.32, math.tau*r1/k*1.05, .26 if not broken_ else g.uniform(.34, .6)), a))
        stones(m, C, STONE, tone(g, k, .7, .95), .045, .02, g, skip=(0,))
    q = 8
    for a, b in zip(np.linspace(0, h-broken_*.5, max(2, round(h/4)+1)), np.linspace(0, h-broken_*.5, max(2, round(h/4)+1))[1:]):
        rr = lambda z: r0+(r1-r0)*(z/h)**.8
        m.hull([(*(axis(z)+rr(z)*np.array([math.cos(i*math.tau/q), math.sin(i*math.tau/q)])), z) for z in (a, b) for i in range(q)])
    return m


def chimney(h, r=.42, seed=0, soot=1.):
    """A chimney standing free, 2 to 7 m, black at its head."""
    m = shaft(r*1.25, r*.86, h, seed, seg=10, bands=(h-.55,), step=.9)
    m.shade(lambda P, N: 1-soot*.62*np.clip((P[:, 2]-h+1.5)/1.6, 0, 1))
    m.poly(STONE, [(r*.8*math.cos(a), r*.8*math.sin(a), h-.05) for a in np.linspace(0, math.tau, 11)[:-1]], None, .06)
    return m


def tower(h, r=.95, arms=5, reach=1.7, state="whole", seed=0, chimes=True):
    """A chime-tower: a thin tapering shaft with iron arms held out from its head and copper chimes on each. state: whole, or snapped at two thirds."""
    import ko_metal as metal
    g = np.random.default_rng(seed)
    if state == "snapped":
        return shaft(r, r*.72, h*.6, seed, broken_=1.6, bands=(1.3,), moss=.45)
    m = shaft(r, r*.55, h, seed, bands=(1.3, h*.5, h-1.0), moss=.3)
    r1 = r*.55
    C = [cuboid((0, 0, h+.1+.28*i), (r1*(2.3-.62*i), r1*(2.3-.62*i), .3), .4*i, top=.86) for i in range(4)]
    stones(m, C, STONE, None, .05, .01, g)
    for i in range(arms):
        a = i*math.tau/arms+seed
        L = reach*g.uniform(.86, 1.12)
        d = np.array([math.cos(a), math.sin(a), 0])
        P = [d*(r1-.1+L*t)+[0, 0, h-.62+.85*math.sin(t*2.3)] for t in (0, .3, .62, .86, 1.)]
        for p, q in zip(P, P[1:]):
            craft.member(m, p, q, .075, .10, IRON, "bar", arris=.01)
        craft.member(m, P[1]-[0, 0, .95]-d*L*.27, P[2], .05, .06, IRON, "bar", arris=0)
        if chimes and g.random() < .86:
            for t, n in ((1., 5), (.62, 3)):
                e = np.array([np.interp(t, (0, .3, .62, .86, 1.), [p[k] for p in P]) for k in range(3)])
                m.add(metal.cluster(n, g.uniform(.9, 1.7), .17 if n > 3 else .1, int(g.integers(99)), high=True), e-[0, 0, .04], a)
    return m


def fallen_tower(h, r=.95, seed=0):
    """The upper length of a chime-tower where it fell: three lengths of shaft lying in line, and the arms bent under it."""
    m, g = Mesh(), np.random.default_rng(seed)
    x = 0.
    for i, L in enumerate((h*.24, h*.2, h*.14)):
        q = shaft(r*(.8-.1*i), r*(.72-.1*i), L, seed+i, broken_=.5, seg=12, moss=.6)
        yaw, tip = g.uniform(-.2, .2), Mesh()
        c, s = math.cos(yaw), math.sin(yaw)
        for mat, rows in q.parts.items():
            for P, UV, C, N in rows:
                M = np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]).T
                tip._put(mat, P @ M @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])+[x, g.uniform(-.2, .2), r*(.62-.1*i)], UV, C, N @ M @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]))
        m.add(tip)
        m.hull([(x+u, v, w) for u in (0, L) for v in (-r*.6, r*.6) for w in (-.2, r*1.2)])
        x += L+g.uniform(.2, .6)
    heap(m, (x*.5, 0, 0), x*.6, .25, 26, g, (.2, .55), squash=.35)
    for i in range(3):
        a = g.uniform(-.9, .9)
        P = [np.array([x+.1+.6*t*math.cos(a), .8*(i-1)+.7*t*math.sin(a), .12+.35*math.sin(t*2.6)]) for t in (0, .5, 1., 1.5)]
        for p, q in zip(P, P[1:]):
            craft.member(m, p, q, .07, .09, IRON, "bar", arris=0)
    return m


def column(h, r=.42, seed=0, eye=True, broken_=0., lean=(0, 0)):
    """A column of drums, 1 to 20 m, with an iron eye at its head for a rope."""
    m = shaft(r*1.08, r*.86, h, seed, lean, broken_, seg=12, mat=STONE, moss=.35, bands=() if broken_ else (.25, h-.3))
    if eye and not broken_:
        A = np.linspace(-.3, math.pi+.3, 7)
        P = [np.array([lean[0]+.17*math.cos(a), lean[1], h+.12+.2*math.sin(a)+.1]) for a in A]
        for p, q in zip(P, P[1:]):
            craft.member(m, p, q, .05, .05, IRON, "bar", arris=0)
    return m


def pillar(h, r=1.5, lean=(2.2, 0.), stair=True, a0=180., turns=1.15, seed=0, wide=1.15):
    """A leaning pillar as thick as a room, plain or with a stair of stone treads winding up it and a wire for a rail. Gives (mesh, [the stair's line])."""
    import ko_metal as metal
    m, g = shaft(r*1.12, r*.9, h, seed, lean, bands=(.4, h-.35), seg=20, step=1.3), np.random.default_rng(seed)
    disc_ = Polygon([(r*.95*math.cos(a), r*.95*math.sin(a)) for a in np.linspace(0, math.tau, 13)[:-1]])
    skin(m, PAVE, disc_, lambda x, y: np.stack([x+lean[0], y+lean[1], 0*x+h+.02], -1), 1.2)
    line = []
    if stair:
        n = math.ceil(h/.235)
        C, K = [], []
        for i in range(n+1):
            z = h*(i+1)/(n+1)
            a = a0*D+turns*math.tau*i/n
            q = r*1.12+(r*.9-r*1.12)*(z/h)**.8+wide/2-.14
            c = np.array(lean)*z/h
            p = np.array([c[0]+q*math.cos(a), c[1]+q*math.sin(a), z])
            step = max(.40, q*turns*math.tau/n*1.22)
            C.append(cuboid(p-[0, 0, .20], (wide+.2, step, .20), a))
            K.append(cuboid(p-[0, 0, .66]-[.22*math.cos(a), .22*math.sin(a), 0], (.86, step*.92, .48), a, top=1.10))          # each tread lies on a great stone let into the pillar
            m.solid(p-[0, 0, .16], (wide+.2, step, .32), a)
            line.append((p, a, q))
        stones(m, C, STONE, tone(g, len(C), .8, 1.), .025, .008, g)
        stones(m, K, STONE, tone(g, len(K), .5, .75), .05, .02, g, skip=(1,))
        rail = [p+[(wide/2-.10)*math.cos(a), (wide/2-.10)*math.sin(a), .92] for p, a, q in line]
        for i in range(0, len(rail), 4):
            craft.member(m, rail[i]-[0, 0, .95], rail[i]+[0, 0, .05], .045, .045, IRON, "bar", arris=0)
        metal.wire(m, rail[::2]+[rail[-1]], .018)
    return m, line


def blade(h, reach, wide=1.7, thick=.75, seed=0, upto=1., guard=.17):
    """A knight's sword of stone: a grip and a carved guard at its foot, then courses that rise and curve over to a point `reach` metres out along +x. Its section is a sword's: a spine down
    the middle of each face and an edge at either side. upto: the share that still stands. guard: where the guard sits, as a share of the height."""
    m, g = Mesh(), np.random.default_rng(seed)
    n = max(8, round(h/.66))
    S = lambda t: np.array([reach*t**2.1, 0., h*math.sin(t*math.pi/2*.94)/math.sin(math.pi/2*.94)])
    C, F = [], []
    for i in range(n):
        a, b = i/n, (i+.988)/n
        if a > upto:
            break
        L, R, hull = [], [], []
        for t in (a, b):
            p, d = S(t), S(min(t+.01, 1.01))-S(max(t-.01, 0))
            d /= np.linalg.norm(d)
            o = np.array([d[2], 0, -d[0]])
            low = t < guard
            w, k = (wide*.86, thick*.92) if low else (wide*(1-.93*((t-guard)/(1-guard))**1.7), thick*(1-.72*t))
            e = k*(.34 if low else .13)
            q = [p-o*w/2-[0, e, 0], p-[0, k/2, 0], p+o*w/2-[0, e, 0], p+o*w/2+[0, e, 0], p+[0, k/2, 0], p-o*w/2+[0, e, 0]]
            L += [q[0], q[1], q[4], q[5]]
            R += [q[1], q[2], q[3], q[4]]
            hull += q
        L, R = np.array(L), np.array(R)
        if i == 0:
            L[:4, 2] -= .5
            R[:4, 2] -= .5
            hull += [v-[0, 0, .5] for v in hull[:6]]
        C += [L, R]
        F += [i, i]
        m.hull(hull)
    if upto < 1:
        for c in C[-2:]:
            c[4:] += g.uniform(-.35, .05, (4, 1))*[0, 0, 1]
    col = np.repeat(tone(g, len(C)//2, .82, 1.), 2, 0)*g.uniform(.97, 1.03, len(C))[:, None]
    up = np.clip(.62-np.array(F)/7, 0, .62)[:, None]                 # moss climbs from the foot
    stones(m, C, STONE, col*(1-up*np.array([.5, .32, .85])), .035, .010, g, skip=(0, 1) if False else ())
    p, d = S(guard), S(guard+.02)-S(guard-.02)
    a = math.atan2(d[0], d[2])
    M = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    # the guard: one carving for each face (ko_sculpt.py), its arm across the shaft, a leaf with the three-armed sign up the spine and a bound grip under it
    import ko_sculpt
    for s in (0., math.pi):
        q = Mesh()
        ko_sculpt.put(q, "guard", (0, 0, 0), s, col=np.array([.56, .57, .48]))
        for k_, L_ in q.parts.items():
            for P_, U_, C_, N_ in L_:
                P_ = (P_-[0, 0, 1.10])*[wide/1.7, thick/.75*.80, wide/1.7]
                m.tris(k_, P_ @ M.T+p, U_, C_, N_ @ M.T)
    m.hull([M @ np.array([x*wide*.74, y*thick*.55, z])+p for x in (-1, 1) for y in (-1, 1) for z in (-.14, .16)])
    fil = []
    for i in range(n):                                       # two raised bands up each face, cut on the courses' own stones, as a sword has beside its spine
        a_, b_ = i/n, (i+.988)/n
        if a_ < guard+.05 or b_ > min(upto, .97):
            continue
        for u_ in (-1, 1):
            for v_ in (-1, 1):
                q = []
                for d_ in (-.02, .06):
                    for t, x_ in ((a_, -1), (b_, -1), (b_, 1), (a_, 1)):
                        p_, e_ = S(t), S(t+.01)-S(t-.01)
                        e_ /= np.linalg.norm(e_)
                        o_ = np.array([e_[2], 0, -e_[0]])
                        w_, k_ = wide*(1-.93*((t-guard)/(1-guard))**1.7), thick*(1-.72*t)
                        x0 = u_*w_*.24+x_*w_*.045
                        q.append(p_+o_*x0+np.array([0, v_*(k_*(.5-.37*abs(x0)/(w_/2))+d_), 0]))
                fil.append(q)
    if fil:
        stones(m, fil, STONE, tone(g, len(fil), .84, 1.), .022, .006, g, skip=(0,))
    if upto == 1.:
        for t in (.46, .66, .84):
            q = S(t)
            u = (S(t+.02)-S(t-.02))/np.linalg.norm(S(t+.02)-S(t-.02))
            o = np.array([u[2], 0, -u[0]])
            w, k = wide*(1-.93*((t-guard)/(1-guard))**1.7)*1.05+.05, thick*(1-.72*t)*1.08+.06
            K_ = [q-o*w/2-[0, k*.14, 0], q-[0, k/2, 0], q+o*w/2-[0, k*.14, 0], q+o*w/2+[0, k*.14, 0], q+[0, k/2, 0], q-o*w/2+[0, k*.14, 0]]
            for a_, b_ in zip(K_, K_[1:]+K_[:1]):
                v0, v1 = COPPER.v("strap", .1), COPPER.v("strap", .9)
                m.quad(COPPER.mat, a_-u*.07, b_-u*.07, b_+u*.07, a_+u*.07, [(0, v0), (.3, v0), (.3, v1), (0, v1)], (.72, .80, .70))
                for e_ in (-.07, .07):
                    craft.member(m, a_+u*e_, b_+u*e_, .035, .035, COPPER, "strap", arris=0)
    return m


# ---------------------------------------------------------------- ground works
def terrace(r, h, a0, a1, t=.7, seed=0, coping=True, out=True, moss=.45, wet=None, lip=0., walk=1.5, foot=True, near=None):
    """A curved bank wall, h high, on an arc of radius r. out: it looks away from the middle (a hill), or toward it (a basin). It has earth behind it, so one face. walk: how wide a paved strip lies behind the coping."""
    m, g = Mesh(), np.random.default_rng(seed+3)
    side = drum(r-t if out else r, h, t, side="out" if out else "in", batter=.09, a0=a0, a1=a1, seed=seed, moss=moss, wet=wet, foot=out, cap=False, near=near)
    m.add(side)
    if out and foot:
        import ko_dress
        A_ = np.linspace(a1, a0, max(3, round((a1-a0)/4)+1))*D
        ko_dress.foot(m, [((r+.14)*math.cos(a), (r+.14)*math.sin(a)) for a in A_], seed)
    if walk and out:
        disc(m, r-.42, h-.01, PAVE, hole=r-.42-walk, a0=a0, a1=a1, seed=seed, thick=.25)
    if coping:
        n = max(1, round((a1-a0)*D*r/.75))
        C = []
        for i in range(n):
            a = (a0+(a1-a0)*(i+.5)/n)*D
            q = r-.24 if out else r+.24
            C.append(cuboid((q*math.cos(a), q*math.sin(a), h-.10+lip), (.66, (a1-a0)*D*r/n*g.uniform(.94, .99), .20), a+g.uniform(-.03, .03)))
        stones(m, C, STONE, tone(g, n, .74, 1.)*(1-moss*.3*np.array([.5, .3, .9])), .04, .02, g, skip=(0,))
    return m


def steps(n, wide, rise=.18, going=.36, seed=0, curve=0., cheeks=True, moss=.3, z0=0.):
    """A flight going up along +y from the origin, each tread of two to four stones. curve: the radius it bows out to, 0 for straight. Hollowed where feet go."""
    m, g = Mesh(), np.random.default_rng(seed)
    C = []
    for i in range(n):
        k = max(1, round(wide/g.uniform(.8, 1.3)))
        E = np.r_[-wide/2, np.sort(np.linspace(-wide/2, wide/2, k+1)[1:-1]+g.uniform(-.15, .15, k-1)), wide/2]
        for a, b in zip(E, E[1:]):
            x = (a+b)/2
            dy = curve-math.sqrt(max(curve**2-x*x, 0)) if curve else 0.
            yaw = math.asin(np.clip(x/curve, -1, 1)) if curve else 0.
            C.append(cuboid((x, i*going+going*.62+dy, z0+i*rise-.10), (b-a-.012, going*1.30, rise+.10), yaw))
        dy = curve-math.sqrt(max(curve**2-wide*wide/12, 0)) if curve else 0.
        m.solid((0, i*going+going/2+dy, z0+((i+1)*rise-.5)/2), (wide, going*1.05, (i+1)*rise+.5))          # filled to its foot, so that no hollow is left behind it
    stones(m, C, STONE, tone(g, len(C), .74, .98)*(1-moss*.3*np.array([.5, .3, .9])), .03, .010, g, skip=(0,))
    if cheeks:
        K = []
        for s in (-1, 1):
            for i in range(0, n+1, 2):
                K.append(cuboid((s*(wide/2+.17), i*going+going*.5, z0+i*rise-.5), (.36, going*2.02, .5+rise*2.1), 0, top=.94))
                m.hull(K[-1])
        stones(m, K, STONE, tone(g, len(K), .66, .9)*(1-moss*.3*np.array([.5, .3, .9])), .05, .02, g, skip=(0,))
    return m


def wall(L, h, t=WALL, holes=(), top=None, seed=0, bow=0., moss=.35, cap=True, side="both", lime=0., frames=True, wet=None, ends=True, glass=(), off=(), near="afar"):
    """A length of wall along x with its outer face toward -y: a house front that closes a gap in rock, a gate, a barracks. bow: how far its middle stands out."""
    m, g = Mesh(), np.random.default_rng(seed+13)
    top = top or (lambda x: np.full(np.shape(x), float(h)))
    X = np.r_[np.arange(-L/2, L/2-.1, .36), L/2]
    Z = np.asarray(top(X), float)
    region = Polygon(np.concatenate([[(-L/2, 0), (L/2, 0)], np.column_stack((X, Z))[::-1]]))
    O = []
    for q in holes:
        o = arch(q["x"], q.get("z", 0.), q["w"], q["h"], q.get("seg", 8), q.get("square", False))
        if q.get("z", 0.) <= 0:
            o[:2, 1] = -.05
        region = region-Polygon(o)
        O.append((q, o))
    y = lambda x: -bow*(1-(2*np.asarray(x)/L)**2)
    fo = lambda x, z, d=0.: np.stack(np.broadcast_arrays(np.asarray(x, float), y(x)-t/2-.03*(h-np.asarray(z, float))-d+.045*wave(np.stack(np.broadcast_arrays(np.asarray(x, float), 0., np.asarray(z, float)), -1), 1.1, seed), np.asarray(z, float)), -1)
    fi = lambda x, z, d=0.: np.stack(np.broadcast_arrays(np.asarray(x, float), y(x)+t/2+d+.04*wave(np.stack(np.broadcast_arrays(np.asarray(x, float), 1., np.asarray(z, float)), -1), 1.1, seed+1), np.asarray(z, float)), -1)
    def shade(P, s, z):
        c = (.80+.20*np.clip(z/.9, 0, 1))*(1+.08*wave(P, 2.4, seed+4))
        k = np.clip(wave(P, 1.9, seed+5)*.8+moss*1.2-.35-.1*z/max(h, 1), 0, 1)[:, None]*min(1, moss*2)
        c = np.stack([c]*3, 1)*(1-k*np.array([.42, .30, .62]))
        return c*(1-np.clip((wet-z)/.25, 0, 1)[:, None]*np.array([.5, .42, .48])) if wet is not None else c
    hot = lambda P, s, z: shade(P, s, z)*(1-lime)+lime*np.array([1., .98, .93])*(.90+.08*wave(P, 1.7, seed+8))[:, None] if lime else shade(P, s, z)
    if side != "in":
        skin(m, FIELD, region, fo, .85, tint=shade, proud=.9, seed=seed, near=near)
    if side != "out":
        skin(m, FIELD, region, fi, .85, flip=True, tint=hot, uv0=(1.3, .7), proud=0 if lime else .8, seed=seed+1)
    for x0, x1, z0, z1, n, sd in glass:                      # beads in the outer face, off its edges, its openings and what is carved on it (off: x, z, radius)
        ok = region.buffer(-.40)
        for x, z, q in off:
            ok = ok-sh.Point(x, z).buffer(q)
        beads(m, flatten(fo, *cells(region, .85)), x0, x1, z0, z1, n, sd, on=ok)
    mid = lambda x, z: (np.asarray(fo(x, z))+np.asarray(fi(x, z)))/2
    for q, o in O:
        reveal(m, FIELD, o, fo if side != "in" else mid, fi if side != "out" else mid, .9, foot=q.get("z", 0.) > .05, inner=.7)
        if frames and q.get("frame", True):
            w = min(.42, .16+q["w"]*.15)
            if side != "in":
                surround(m, fo, o, w, .07, .14, .36 if q["w"] < 2 else .5, g=g)
            if side != "out":
                surround(m, fi, o, w*.8, .05, .12, .42, g=g)
    if ends and side == "both":
        for s in (-1, 1):
            C, z = [], -.1
            while z < float(top(np.array([s*L/2]))[0])-.1:
                k = g.uniform(.28, .46)
                C.append(cuboid((s*(L/2-.12), float(y(s*L/2)), z), (.5*g.uniform(.7, 1.3), t+.12, k-.01), 0))
                z += k
            stones(m, C, STONE, tone(g, len(C), .74, .98), .04, .012, g)
    if cap:
        C, x = [], -L/2
        while x < L/2-.1:
            k = min(g.uniform(.32, .55), L/2-x)
            C.append(cuboid((x+k/2, float(y(x+k/2)), (lo_ := float(min(np.interp(v, X, Z) for v in (x+.03, x+k/2, x+k-.03))))-.16), (k*.99, t+.10, g.uniform(.28, .36)+float(max(np.interp(v, X, Z) for v in (x-.12, x+k/2, x+k+.12)))-lo_), 0))
            x += k
        stones(m, C, STONE, tone(g, len(C), .7, .96)*(1-moss*.3*np.array([.5, .3, .9])), .05, .02, g, skip=(0,))
    cut = sorted({*np.linspace(-L/2, L/2, max(2, round(L/2.)+1)), *(v for q, o in O if q["w"] > .5 for v in (o[:, 0].min(), o[:, 0].max()))})
    for a, b in zip(cut, cut[1:]):
        if b-a < .02:
            continue
        z = float(np.min(np.interp([a, b], X, Z)))
        hole = next((o for q, o in O if q["w"] > .5 and o[:, 0].min()-1e-6 <= a and b <= o[:, 0].max()+1e-6), None)
        for z0, z1 in ([(-.3, z)] if hole is None else [(hole[:, 1].max(), z)]+([(-.3, hole[:, 1].min())] if hole[:, 1].min() > .1 else [])):
            if z1-z0 > .08:
                m.hull([(v, float(y(v))+w, k) for v in (a, b) for w in (-t/2, t/2) for k in (z0, z1)])
    return m


# ---------------------------------------------------------------- stones that stand alone
def menhir(h, w=1., t=.55, seed=0, lean=(0., 0.), carve=None, mat=STONE):
    """A standing stone: split from the bed, wider at the shoulder than the head. carve: a cell of the carved sheet for its face (toward -y)."""
    m = Mesh()
    rows, seg = 8, 12
    T, A = np.linspace(0, 1, rows+1), np.linspace(0, math.tau, seg+1)
    P = np.zeros((rows+2, seg+1, 3))
    for i, q in enumerate(T):
        k = (1-.10*q-.34*max(0, q-.72)/.28)*(1+.10*math.sin(q*5+seed))
        c, s = np.cos(A), np.sin(A)
        x, y = np.sign(c)*np.abs(c)**.55*w/2*k, np.sign(s)*np.abs(s)**.55*t/2*(1-.25*q)
        P[i] = np.stack([x+lean[0]*q, y+lean[1]*q, np.full(seg+1, -.4+(h+.4)*q)], -1)
    P[-1] = P[-2].mean(0)+[0, 0, .10*w]
    P[:-1] += .06*wave(P[:-1], .8, seed)[..., None]*np.array([1., .8, .4])
    P[:, -1] = P[:, 0]
    P[-2, :, 2] += .12*w*np.sin(A+seed)
    U = np.stack([np.broadcast_to(A*w*.5/4+seed*.17, (rows+2, seg+1)), P[..., 2]/4], -1)
    z = P[..., 2:3]
    col = np.clip((.72+.24*np.clip(z/1.5, 0, 1))*(1-.35*np.clip(wave(P, 1., seed+3)[..., None], 0, 1)*np.array([.6, .35, 1.])), 0, 1)
    m.grid(mat, P, U, col, True)
    if carve:
        disc_cut(m, (lean[0]*.62, -t/2*(1-.25*.62)-.05+lean[1]*.62, h*.60), (0, -1, 0), w*.62, carve)
    m.hull([P[i, j] for i in (0, 4, rows) for j in range(0, seg, 2)])
    return m


def disc_cut(m, at, n, size, cell, up=(0, 0, 1), col=.95, square=False):
    """One carved picture on a face: a round or a square of the carved sheet. cell: a name in ko_paint.CELLS."""
    from ko_paint import CELLS
    i = CELLS.index(cell)
    r, q = divmod(i, 4)
    n = np.asarray(n, float)/np.linalg.norm(n)
    x = np.cross(up, n)
    x /= np.linalg.norm(x)
    y = np.cross(n, x)
    K = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if square else [(math.cos(a), math.sin(a)) for a in np.linspace(0, math.tau, 19)[:-1]]
    P = [np.asarray(at, float)+x*u*size/2+y*v*size/2 for u, v in K]
    m.poly(CARVE, P, [((q+.5+u*.49)/4, 1-(r+.5-v*.49)/4) for u, v in K], col)
    if not square and size > .3:                              # the mason's raised rim: a worn roll of stone all round the sign
        R_, w_ = size/2, .030+.030*size
        A_ = np.linspace(0, math.tau, 25)
        G_ = np.array([[np.asarray(at, float)+(x*math.cos(a)+y*math.sin(a))*(R_+d*w_)*(1+.010*math.sin(a*5+size*9))+n*h*w_*(.92+.08*math.sin(a*7)) for a in A_] for d, h in ((-.75, -.02), (-.35, .42), (.25, .55), (.85, .30), (1.15, -.5), (1.2, -2.2))])
        V_ = np.stack(np.broadcast_arrays((A_*R_/2.6)[None], np.array([0, .3, .7, 1.1, 1.7, 3.0])[:, None]*w_/1.6), -1)
        nn = np.cross(G_[0, 1]-G_[0, 0], G_[1, 0]-G_[0, 0]) @ n
        m.grid(STONE, G_, V_, np.array([.55, .9, 1., .94, .7, .5])[:, None, None]*col*np.ones((6, 25, 3)), True, back=bool(nn < 0))
    # the edge of the carved panel stands on a bed of the same stone, so its rim is never paper
    B = [p-n*.14+(p-np.asarray(at, float))*.07 for p in P]
    for j in range(len(P)):
        k = (j+1) % len(P)
        m.quad(STONE, B[j], B[k], P[k], P[j], None, .8)


def boulder(r, seed=0, squash=.7, carve=None, mat=ROCK):
    """A lump of living rock, r its half width: a few worn blocks grown together (lite/rock.py), its picture laid on it from three sides, moss on its back. carve: turned to show that sign in its face."""
    from lite import rock
    g, m = np.random.default_rng(seed+3), Mesh()
    lobes = [((0, 0, r*squash*.25), (r*.92, r*.80, r*squash*.85)), ((r*g.uniform(-.5, .5), r*.25, 0), (r*.6, r*.6, r*squash*.6))]
    q = rock.carve(seed+50, lobes, int(260+340*r), worn=.16, sides=13, beds=(.38*r, .05*r, (g.uniform(-.25, .25), g.uniform(-.2, .2))), joints=[((1, .3, .1), .2*r, .035, .2*r)] if r > .7 else [], rough=.03*r, moss=0., depth=.25*r, grid=56)
    for P, _, C, N in (p for v in q.parts.values() for p in v):
        n = np.abs(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])).argmax(1)[:, None, None]
        uv = np.stack([np.take_along_axis(P, np.array([1, 0, 0])[n].repeat(3, 1), 2)[..., 0], np.take_along_axis(P, np.array([2, 2, 1])[n].repeat(3, 1), 2)[..., 0]], -1)/2.8+.13*seed
        lum = np.asarray(C).mean(-1, keepdims=True)
        lum = np.clip(.45+.55*lum/max(float(np.percentile(lum, 80)), 1e-6), .3, 1.)
        k = np.clip(N[..., 2:]*1.3-.35+.5*wave(P, .8*max(r, .5), seed)[..., None], 0, 1)
        m.tris(mat, P, uv, np.clip(lum*(1-k*np.array([.42, .22, .66])), 0, 1), N)
    P = np.concatenate([p[0].reshape(-1, 3) for v in m.parts.values() for p in v])
    if carve:                                                # a mound that is somebody's: a broken kerb of stones about its foot, leaves and grit blown in between
        C_, n_ = [], round(math.tau*r*1.15/.42)
        for a in np.linspace(0, math.tau, n_+1)[:-1]:
            if g.random() < .18 or abs((a-1.5*math.pi+math.pi) % math.tau-math.pi) < .35:
                continue
            e = g.uniform(.20, .38)
            C_.append(cuboid((r*1.12*math.cos(a), r*1.0*math.sin(a), -.08), (e*.8, e*1.2, e*.85), a+g.normal(0, .25), lean=tuple(g.normal(0, .03, 2)), top=g.uniform(.7, .92)))
        stones(m, C_, STONE, tone(g, len(C_), .55, .9)*np.array([.94, 1., .84]), .055, .02, g, skip=(0,))
        import ko_dress
        ko_dress.litter(m, (0, 0, .01), r*3., r*2.8, 90, seed)
        f = P[(np.abs(P[:, 0]) < .3*r) & (P[:, 2] > .05*r) & (P[:, 2] < r*squash*.8)]
        disc_cut(m, np.array([0, float(np.percentile(f[:, 1], 3))-.02, r*squash*.38]), (0, -1, .18), r*.95, carve)
    m.hull(P[::7])
    return m


def altar(w=1.9, d=.95, h=.86, seed=0, cell="tri0"):
    """A flat stone on two feet, a sign cut in its front edge, a hollow worn in its top."""
    m, g = Mesh(), np.random.default_rng(seed)
    C = [cuboid((s*w*.31, 0, -.1), (.42, d*.8, h-.12), 0, top=.92) for s in (-1, 1)]+[cuboid((0, 0, h-.24), (w, d, .24), 0)]
    stones(m, C, STONE, tone(g, 3, .85, 1.), .045, .02, g)
    disc_cut(m, (0, -.04, h+.012), (0, 0, 1), d*.66, cell, up=(0, 1, 0))
    m.solid((0, 0, h/2), (w, d, h))
    return m


def bead(m, C, r, kinds, out=None):
    """Beads of glass at points: eight-sided gems of light. kinds: 0 red, 1 blue, 2 gold, 3 green, one for each."""
    C, k = np.asarray(C, float).reshape(-1, 3), np.asarray(kinds, int)
    n = len(C)
    if not n:
        return
    r = np.broadcast_to(np.asarray(r, float), n)[:, None]
    A = np.linspace(0, math.tau, 7)
    up, dn = (np.stack([.86*np.cos(A), .86*np.sin(A), 0*A+s*.5], -1) for s in (1, -1))
    top, bot = np.array([0, 0, .94]), np.array([0, 0, -.94])
    T, N = [], []
    for i in range(6):
        for q in ([up[i], up[i+1], top], [dn[i+1], dn[i], bot], [dn[i], dn[i+1], up[i+1]], [dn[i], up[i+1], up[i]]):
            T.append(q)
    T = np.array(T)
    P = C[:, None, None]+T[None]*r[:, None, None]
    uv = np.stack([.25+.5*(k % 2), .75-.5*(k//2)], 1)[:, None, None]+T[None][..., [0, 2]]*.16
    m.tris(BEAD, P.reshape(-1, 3, 3), np.broadcast_to(uv, (n, 24, 3, 2)).reshape(-1, 3, 2), 1., np.broadcast_to(T[None], P.shape).reshape(-1, 3, 3))


def setting(m, P, N, r, seed=3):
    """The stone that holds a bead in a wall: a small pale cobble let into the face, the glass sunk in its middle. A bead set straight on a wall seems to hang in the air before it."""
    P, N = np.asarray(P, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3)
    if not len(P):
        return
    g = np.random.default_rng(seed+len(P))
    N = N/np.linalg.norm(N, axis=1)[:, None]
    X = np.cross(np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.]], [[0, 1., 0]]), N)
    X /= np.linalg.norm(X, axis=1)[:, None]
    Y = np.cross(N, X)
    r = np.broadcast_to(np.asarray(r, float), len(P))
    w, h = (r*g.uniform(4.2, 6.4, len(P)))[:, None], (r*g.uniform(3.4, 4.6, len(P)))[:, None]
    C = np.stack([P+X*u*w/2*k+Y*v*h/2*k+N*d for k, d in ((1., -.05), (.9, r[:, None]*.35)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)
    stones(m, C, STONE, tone(g, len(P), .82, 1.04), .022, .004, g, skip=(0,))


def under(r, z, rise, x, y):
    """How high the inside of a dome hangs over (x, y): what is hung there reaches up to it."""
    k = min(1., math.hypot(x, y)/r)
    return z+rise*math.sin(math.acos(k**(1/1.04)))**1.12-.04


def under_corbel(r, z, rise, x, y):
    """The same under a dry-stone dome of rings."""
    k = min(.999, math.hypot(x, y)/r)
    return z+rise*min(1., (1-k*k)**(1/2.1)/.985)


def bead_on(m, mats, n, seed=0, r=(.022, .040), where=None, apart=.13):
    """n beads pressed into what is already built of `mats`: each sits on a real face, so none hangs before a hollow. where(C, N) -> which places may have one."""
    g, T = np.random.default_rng(seed), []
    for k in mats:
        T += [np.asarray(P, float).reshape(-1, 3, 3) for P, *_ in m.parts.get(k, ())]
    T = np.concatenate(T)
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    A = np.linalg.norm(N, axis=1)
    N = N/np.maximum(A, 1e-12)[:, None]
    k = g.choice(len(T), n*14, p=np.where(A > .003, A, 0)/np.where(A > .003, A, 0).sum())
    w = g.dirichlet((2.5, 2.5, 2.5), len(k))
    P, N = (T[k]*w[..., None]).sum(1), N[k]
    if where is not None:
        on = where(P, N)
        P, N = P[on], N[on]
    got = []
    for i in range(len(P)):
        if len(got) == n:
            break
        if all(np.abs(P[i]-P[q]).max() > apart for q in got):
            got.append(i)
    if got:
        q = g.uniform(*r, len(got))
        bead(m, P[got]+N[got]*q[:, None]*.25, q, g.integers(0, 4, len(got)))


def beads(m, f, s0, s1, z0, z1, n, seed=0, r=(.022, .05), depth=.012, on=None):
    """About n beads set in a face f(s, z, d) as the Kothringi drew with them: threefold spirals, one colour to an arm, along the wall."""
    g = np.random.default_rng(seed)
    R = min(.46, (z1-z0)*.46)
    k = max(1, min(round(n/28), int((s1-s0)/(R*2.1)) or 1))
    S, Z, K_ = [], [], []
    for i in range(k):
        cs, cz, turn_ = s0+(s1-s0)*(i+.5)/k, (z0+z1)/2+(.18*(z1-z0-2*R)*(-1)**i if k > 1 else 0), g.uniform(0, 2)
        S.append([cs]), Z.append([cz]), K_.append([3])
        for q in range(3):
            t = np.linspace(.20, 1, 9)
            a = turn_+q*math.tau/3+t*2.9
            S.append(cs+R*t*np.cos(a)), Z.append(cz+R*t*np.sin(a)), K_.append(np.full(9, q))
    s, z, c = np.concatenate(S), np.concatenate(Z), np.concatenate(K_)
    if on is not None:
        o = sh.contains_xy(on, s, z)
        s, z, c = s[o], z[o], c[o]
    if not len(s):
        return
    q, P = g.uniform(r[0], (r[0]+r[1])/2, len(s))*.85, np.asarray(f(s, z, .004))
    N = np.asarray(f(s, z, .10))-P
    bead(m, P+N/np.linalg.norm(N, axis=1)[:, None]*q[:, None]*.30, q, c)


def frieze(m, r, z, h=.20, cell="band0", col=(1.15, .42, .22), a0=0., a1=360.):
    """A painted band round the inside of a wall of radius r, its foot at z: one of the carved sheet's bands, in ochre."""
    from ko_paint import CELLS
    row, q = divmod(CELLS.index(cell), 4)
    k = max(1, round(math.radians(a1-a0)*r/(h*2.2)))
    A = np.radians(np.linspace(a0, a1, k+1))
    for a, b in zip(A, A[1:]):
        P = [(r*math.cos(w), r*math.sin(w), z+v) for w, v in ((b, 0), (a, 0), (a, h), (b, h))]
        m.quad(CARVE, *P, [((q+.03+.94*u)/4, 1-(row+.5-v*.24)/4) for u, v in ((0, -1), (1, -1), (1, 1), (0, 1))], col)


def cairn(h, shape="hive", seed=0, glass=26, opened=False, size=.42, r=None):
    """A cairn set with glass beads. shape: hive, cone, tower or boat. opened: robbers have pulled out its side."""
    m, g = Mesh(), np.random.default_rng(seed)
    r = r or h*dict(hive=.52, cone=.60, tower=.34, boat=.42)[shape]
    prof = dict(hive=lambda t: math.sqrt(max(0, 1-t**2.2)), cone=lambda t: 1-.86*t, tower=lambda t: 1-.32*t-.5*max(0, t-.85)/.15, boat=lambda t: math.sqrt(max(0, 1-t**1.8)))[shape]
    ex = 1.9 if shape == "boat" else 1.
    n, C = max(4, round(h/(size*.6))), []
    for i in range(n):
        t = i/n
        q = r*prof(t+.3/n)
        k = max(3, round(math.tau*q*(1+ex)/2/size))
        for j in range(k):
            a = (j+.5*(i % 2)+g.uniform(-.12, .12))*math.tau/k
            if opened and abs((a+math.pi/2+math.pi) % math.tau-math.pi) < .62 and t < .55:
                continue
            q2 = q-size*.28
            c = (q2*ex*math.cos(a), q2*math.sin(a), h*t-.06)
            C.append(cuboid(c, (size*g.uniform(.8, 1.1), math.tau*q*(1+ex)/2/k*g.uniform(.9, 1.08), h/n*g.uniform(1.0, 1.25)), math.atan2(math.sin(a), math.cos(a)/ex), top=.9))
    C.append(cuboid((0, 0, h-.12), (size*.9, size*.7, .22), g.uniform(0, 3), top=.8))
    stones(m, C, STONE, tone(g, len(C), .66, .98), .06, .025, g, skip=(0, 5))
    if glass:                                                # beads pressed into the stones that look outward
        bead_on(m, (STONE,), glass, seed, (.024, .038), lambda P, N: (N[:, :2]*P[:, :2]).sum(1) > .55*np.hypot(P[:, 0], P[:, 1]))
    A = np.linspace(0, math.tau, 13)
    P = np.array([[(r*prof(t)*.80*ex*math.cos(a), r*prof(t)*.80*math.sin(a), h*t) for a in A] for t in np.linspace(0, .96, 6)])
    m.grid(STONE, P, P[..., :2]/4, .22)
    m.hull([(q*ex*r*math.cos(a), q*r*math.sin(a), z) for q, z in ((1., 0), (prof(.5), h*.5), (prof(.95)*.8, h)) for a in A[:-1:2]])
    if opened:
        heap(m, (0, -r-.4, 0), .9, .3, 16, g, (.2, .45))
    return m


def kiln(r=1.25, seed=0, lit=False):
    """A domed kiln with a stoke hole toward -y and a vent: for pots, beads or bread by its size."""
    m = drum(r-.1, .75, .45, holes=[dict(a=-90, w=min(.80, .62*r), h=.70)], seed=seed, side="both", cap=False, moss=.1, batter=.02)
    m.add(corbel(r-.1, .75, r*1.05, 12, eye=.16, thick=.45, seed=seed, seg=32, mat=CLAY))
    g_ = np.random.default_rng(seed+6); C_, K_ = [], []      # stones of the vault show where the clay has fallen
    for _ in range(46):
        a, t = g_.uniform(0, math.tau), g_.beta(1.4, 1.6); w_ = math.radians(t*78); q = (r+.34)*math.cos(w_)+.02; z_ = .78+r*1.10*math.sin(w_); C_.append(cuboid((q*math.cos(a), q*math.sin(a), z_), (.16, g_.uniform(.16, .34), g_.uniform(.12, .22)), a, lean=(-math.tan(w_)*.06*math.cos(a), -math.tan(w_)*.06*math.sin(a)), top=.88)); K_.append(g_.uniform(.5, .8))
    stones(m, C_, STONE, np.array(K_)[:, None]*np.array([1., .86, .70]), .04, .02, g_)
    A = np.linspace(0, math.tau, 33)                         # a lip of clay laid over the joint of drum and dome, thumbed unevenly
    L_ = np.array([[((r+q)*math.cos(a), (r+q)*math.sin(a), .75+z+.025*math.sin(a*7+seed)) for a in A] for q, z in ((.33, -.10), (.42, -.05), (.42, .05), (.34, .13), (.27, .17))])
    m.grid(CLAY, L_, np.stack(np.broadcast_arrays(np.linspace(0, 2., 33)[None], np.linspace(0, .1, 5)[:, None]), -1), .95)
    if lit:                                                  # the fire is deep in: its bed glows through the mouth
        from lite import hearth as fires
        fires.fire(m, (0, -r*.72, .04), .27, COAL, TIMBER, seed=seed, logs=3)
    P_ = m.parts[CLAY]
    m.parts[CLAY] = [(P, U, np.clip(np.asarray(C)*np.array([.74, .54, .40]), 0, 1), N) for P, U, C, N in P_]
    m.shade(lambda P, N: 1-.6*np.clip(1-np.hypot(P[:, 0], P[:, 1]+r+.25)/1., 0, 1))
    return m


def pit(r, deep, seed=0):
    """A round casting pit lined in stone: its rim, its wall and its floor of sand."""
    m = drum(r, deep, .5, side="in", seed=seed, a0=0, a1=360, moss=.2, foot=False, solid=False)
    q = Mesh()
    q.add(m, (0, 0, -deep))
    disc(q, r, -deep+.02, CLAY, seed=seed, solid=True)
    g = np.random.default_rng(seed)
    k = round(math.tau*(r+.2)/.6)
    C = [cuboid(((r+.2)*math.cos(a), (r+.2)*math.sin(a), -.18), (.5, math.tau*(r+.2)/k*.97, .30), a) for a in np.linspace(0, math.tau, k+1)[:-1]]
    stones(q, C, STONE, tone(g, k, .7, .95), .04, .015, g, skip=(0,))
    return q


def leaf(w, h, kind="plank", seed=0):
    """A door leaf for a round-headed way, hinge at x = 0, its outer face toward -y. plank: old boards and copper straps. hide: a Chime-Keepers' curtain door of reed on a frame."""
    from shapely.geometry import box as rect
    m, g = Mesh(), np.random.default_rng(seed)
    o = Polygon(arch(w/2, 0, w-.03, h-.02, 8))
    st = TIMBER if kind == "plank" else NEW
    n, gap = max(3, round(w/.24)), .004 if kind == "plank" else 0.
    if kind != "plank":                                      # a mat of reed in a hem of rope
        from lite import cover
        H_, r_ = h-.02, (w-.03)/2; Z = np.r_[H_-r_*(1-np.sin(np.linspace(.35, math.pi/2, 6)[::-1])), np.linspace(H_-r_, .01, 6)[1:]]          # row under row, each as wide as the arch is there
        W = np.where(Z > H_-r_, np.sqrt(np.maximum(r_*r_-(Z-H_+r_)**2, .03)), r_); grid = np.stack([np.stack([w/2+q*W, np.full(len(Z), -.0), Z], -1) for q in np.linspace(-1, 1, 5)], 1)
        cover.mat_over(m, grid, NEW, out=(0, -1, 0), fringe=.05, seed=seed)
        n = 0
    for i in range(n):
        q = o & rect(i*w/n+gap, 0, (i+1)*w/n-gap, h)
        for p in sh.get_parts(q):
            if p.geom_type != "Polygon" or p.area < .003:
                continue
            V = np.array(sh.orient_polygons(p).exterior.coords)[:-1]
            row = f"board{i % 4}" if kind == "plank" else "mat"
            a, b = st.v(row, .05), st.v(row, .95)
            uv = [(z/st.metres+.13*i, a+(b-a)*(x-i*w/n)/(w/n)) for x, z in V] if kind == "plank" else [(x/st.metres, a+(b-a)*(z/.44 % 1)) for x, z in V]
            c = g.uniform(.72, 1.)
            m.poly(st.mat, [(x, -.03, z) for x, z in V], uv, c)
            m.poly(st.mat, [(x, .03, z) for x, z in V][::-1], uv[::-1], c*.9)
            for j in range(len(V)):
                (x0, z0), (x1, z1) = V[j], V[(j+1) % len(V)]
                m.quad(st.mat, (x0, .03, z0), (x1, .03, z1), (x1, -.03, z1), (x0, -.03, z0), [(0, a), (.2, a), (.2, a+.02), (0, a+.02)], .5)
    for z in (.28, h*.62):
        craft.member(m, (.02, -.045, z), (w*.86, -.045, z), .02, .09, COPPER if kind == "plank" else TIMBER, "strap" if kind == "plank" else "beam0", arris=.004)
        craft.member(m, (.05, .05, z), (w-.06, .05, z), .05, .11, TIMBER, "beam1", arris=.004)
    m.solid((w/2, 0, h/2), (w-.04, .09, h-.06))
    return m
