"""The dried water lily on leaf 1: three rings of petals like old paper, half closed, and the room inside it. Its own frame: the middle of its floor at 0, z 0 on the leaf.

The way in is between two petals of the inner ring, towards DOOR; the outer petal that stood before it has fallen flat and is walked over.
"""
import math

import numpy as np

import leaf
from stock import HORN, HORNS, PETAL, mesh, rand, unit

DOOR = 40.                       # degrees against the clock from east
GAP = 1.5                        # metres clear between the two petals at the floor
FLOOR = 2.95                     # the room's radius
LAMP = (0., 0., 3.35)
# the sheet's cells: a petal from its foot (v 0) to its tip, seen from inside, from outside, and the green one
CELL = dict(inside=(0., .40), outside=(.40, .80), sepal=(.80, 1.))


def petal(M, a, spine, half, R, cell="outside", thick=.06, cup=.5, wave=.07, rows=8, cols=6, keel=.11, col=1., back="inside", limp=0., tip=.10):
    """spine: (radius, height) from foot to tip. half: half the width in metres along it, as (share, metres)."""
    S = leaf.curve(np.array([(r, 0, z) for r, z in spine]), rows+1)[:, [0, 2]]
    t = np.linspace(0, 1, rows+1)
    w = np.interp(t, *half)
    v = np.linspace(-1, 1, cols+1)
    ph, ph2 = R.uniform(0, 6), R.uniform(0, 6)
    a0 = math.radians(a)
    T, V = np.meshgrid(t, v, indexing="ij")
    W = w[:, None]*V
    # the petal wraps about the flower's middle where it is near it, and flattens towards its tip
    bend = np.clip(1-T*.75, .2, 1)
    r0 = S[:, :1]
    rr = np.maximum(r0, 1.2)
    th = W/rr*bend
    out = -(1-bend)*0*W+cup*(-1)*(W**2)/np.maximum(3.2, rr)*(1-bend)*1.0
    rip = wave*np.sin(T*9+ph+V*2.2)*np.abs(V)**2*(.3+T)+.5*wave*np.sin(T*17+ph2)*np.abs(V)**3
    rip = rip+keel*np.exp(-(V/.22)**2)*np.clip(T*4, 0, 1)*(1-.5*T)+.13*np.abs(V)**5*np.clip(T-.25, 0, 1)      # a keel down its middle, and its sides roll out
    side = np.stack([-math.sin(a0)*np.ones_like(T), math.cos(a0)*np.ones_like(T)], -1)
    d = np.stack([np.cos(a0+th), np.sin(a0+th)], -1)
    P = np.concatenate([d*(r0+out+rip)[..., None]+side*(W*(1-bend))[..., None], (np.broadcast_to(S[:, 1:], T.shape)-limp*np.abs(V)**2*T)[..., None]], -1)
    nib = np.array([R.uniform(-1, 1) for _ in range(cols+1)])*tip                          # a ragged tip
    P[-1, :, 2] += nib
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = unit(np.cross(dv, du))
    c0 = np.array([math.cos(a0), math.sin(a0), 0])
    if np.sum(N[rows//2] @ c0) < 0:
        N = -N
    e = thick*(1-.35*np.abs(V)**4)*(1-.45*T)
    A, B = P+N*(e/2)[..., None], P-N*(e/2)[..., None]
    for Q, NN, c in ((A, N, cell), (B, -N, back)):
        x0, x1 = CELL[c]
        U = np.stack([x0+.012+(x1-x0-.024)*(V+1)/2, .01+.98*T], -1)
        shade = np.clip(np.asarray(col)*(.72+.28*np.clip(T*2.2, 0, 1)), 0, 1)
        for i in range(rows):
            for j in range(cols):
                k = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
                if np.cross(Q[k[1]]-Q[k[0]], Q[k[2]]-Q[k[0]]) @ NN[k[0]] < 0:
                    k = [k[0], k[3], k[2], k[1]]         # the same corner to corner on both sides, or a thin twisted petal crosses itself
                M.quad(PETAL, *[Q[q] for q in k], [U[q] for q in k], np.array([[shade[q]]*3 for q in k]), [NN[q] for q in k])
    ring = [(i, 0) for i in range(rows)]+[(rows, j) for j in range(cols)]+[(i, cols) for i in range(rows, -1, -1)]
    x0 = CELL[cell][0]+.004
    for p, q in zip(ring, ring[1:]):
        f = [A[p], A[q], B[q], B[p]]
        m = (P[p]+P[q])/2-P[min(p[0], rows-1), cols//2]
        if np.cross(f[1]-f[0], f[2]-f[0]) @ m < 0:
            f = f[::-1]
        M.quad(PETAL, *f, [(x0, .3), (x0, .5), (x0+.012, .5), (x0+.012, .3)], 1.)
    return P


WIDE = ((0, .15, .36, .55, .74, .90, 1.), (1.30, 1.62, 1.80, 1.52, .92, .36, .04))
INNER = ((2.95, -.02), (3.45, 1.1), (3.75, 2.5), (3.60, 4.2), (3.15, 5.7), (2.75, 7.0))
OUTER = ((3.10, -.04), (3.80, 1.0), (4.40, 2.2), (4.90, 3.6), (5.30, 4.9), (5.75, 5.8))


def shell():
    M, R = mesh.Mesh(), rand("highwater flower")
    g = math.degrees(GAP/2/2.95)+math.degrees(1.40/2.95)       # from the way's middle to the middle of the petal beside it
    n = 7
    step = (360-2*g)/(n-1)
    P = []
    for i in range(n):
        a = DOOR+g+step*i
        k = R.uniform(.94, 1.03)
        s = [(r+R.uniform(-.10, .10)*z/4, z*k) for r, z in INNER]
        P.append(petal(M, a, s, (WIDE[0], [w*(1. if j else .95) for j, w in enumerate(WIDE[1])]), R, col=R.uniform(.88, 1.), wave=.08, tip=.16))
    for i in range(6):       # the outer ring stands behind the joints; the one before the way has fallen
        a = DOOR+g+step*(i+.5)+R.uniform(-3, 3)
        k = R.uniform(.80, 1.0)
        s = [(r+R.uniform(0, .5)*z/5, z*k) for r, z in OUTER]
        if i == 3:           # one has folded over outward
            s = [(3.1, -.04), (3.8, 1.1), (4.4, 2.3), (5.1, 3.0), (5.75, 2.6), (5.95, 1.6)]
        petal(M, a, s, WIDE, R, col=R.uniform(.80, .94), wave=.13, tip=.25, limp=.2)
    petal(M, DOOR+3, [(2.7, .10), (3.6, .09), (4.6, .07), (5.5, .10), (6.3, .13), (6.9, .24)], (WIDE[0], [w*.8 for w in WIDE[1]]), R, cell="inside", back="outside", col=.85, wave=.0, cup=0., rows=5, cols=4, keel=0.)
    for i in range(5):       # the green ones that once wrapped the bud lie back on the leaf
        a = DOOR+62+59*i+R.uniform(-8, 8)
        petal(M, a, [(3.0, .06), (3.9, .22), (4.6, .75), (5.2, 1.05), (5.9, .95)] if i % 2 else [(3.0, .06), (4.0, .25), (4.8, .52), (5.6, .50), (6.3, .22)], ((0, .3, .7, 1.), (1.0, 1.15, .75, .08)), R, cell="sepal", back="sepal", rows=5, cols=2, keel=.06, wave=.05, thick=.08, col=.95)
    # the floor: the flower's own seat, a hand above the leaf
    ring = [(FLOOR*1.04*math.cos(t), FLOOR*1.04*math.sin(t)) for t in np.linspace(0, math.tau, 25)[:-1]]
    z = .10
    for i in range(24):
        p, q = ring[i], ring[(i+1) % 24]
        M.quad(PETAL, (p[0], p[1], -.08), (q[0], q[1], -.08), (q[0], q[1], z), (p[0], p[1], z), [(.1, .02), (.2, .02), (.2, .06), (.1, .06)], .5)
    # where the petals leave the floor: a row of short scales, each over the joint of the next two
    for i in range(26):
        a = math.tau*i/26+.05
        if abs((math.degrees(a)-DOOR+180) % 360-180) < math.degrees(GAP/2/2.95)+3:
            continue
        w, up, r = 3.0*math.pi/26*1.25, R.uniform(.62, .88), 2.93+.02*(i % 2)
        o, s = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        rows = [[o*(r+d)+s*w*k*u+(0, 0, z-.02+up*h) for k in (-1, 0, 1)] for h, u, d in ((0, 1., .0), (.55, .92, .035), (1., .12, .16))]
        for q in rows:
            q[1] = q[1]-o*.045
        c, x0 = R.uniform(.62, .86)*np.array([1., .90, .80]), R.uniform(.06, .22)
        for j in (0, 1):
            for k in (0, 1):
                q = [rows[j][k], rows[j][k+1], rows[j+1][k+1], rows[j+1][k]]
                uv = [(x0+.06*k, 1-.05-.25*j), (x0+.06*k+.06, 1-.05-.25*j), (x0+.06*k+.06, 1-.30-.25*j), (x0+.06*k, 1-.30-.25*j)]
                if np.cross(q[1]-q[0], q[2]-q[0]) @ o > 0:
                    q, uv = q[::-1], uv[::-1]
                M.quad(PETAL, *q, uv, c*(.7 if j == 0 else 1.))
    # three rings of old scales, each ring's ends lying on the feet of the next
    for r0, r1, n_, lift in ((1.90, FLOOR*1.04, 17, 0.), (1.08, 2.08, 12, .022), (.40, 1.24, 8, .044)):
        for i in range(n_):
            a, w = math.tau*(i+R.uniform(-.06, .06))/n_, math.pi/n_*1.12
            up = z+lift+.007*(i % 2)
            tip = R.uniform(.008, .030)
            at = lambda q, k, h: (q*math.cos(a+k*w), q*math.sin(a+k*w), up+h)
            r2 = r1*(1. if lift == 0 else .93)
            E = [at(r2, -1, tip*.5), at(r1, 0, tip), at(r2, 1, tip*.5)]
            F_ = [at(r0, -1, -.004), at(r0, 0, .004), at(r0, 1, -.004)]
            c = (R.uniform(.62, .84))*np.array([1., R.uniform(.92, 1.), R.uniform(.88, 1.)])
            x0, v0 = R.uniform(.05, .10), R.uniform(.05, .45)
            u = lambda k, q: (x0+.12+.12*k*q/r1, v0+(q-r0)/4)
            for k in (0, 1):
                M.quad(PETAL, F_[k], E[k], E[k+1], F_[k+1], [u(k-1, r0), u(k-1, r1), u(k, r1), u(k, r0)], np.array([c*.62, c, c, c*.62]), [(0, 0, 1.)]*4)
                if lift:
                    M.quad(PETAL, E[k]-np.array([0, 0, .034]), E[k+1]-np.array([0, 0, .034]), E[k+1], E[k], [(.012, .3), (.012, .4), (.02, .4), (.02, .3)], c*.55)
    # its heart: a low knob, flat on top
    prof = [(.48, z), (.40, .30), (.47, .47), (.43, .54), (0., .50)]
    A = np.linspace(0, math.tau, 13)
    Q = np.array([[(r*math.cos(a), r*math.sin(a), h) for a in A] for r, h in prof])
    UV = np.stack(np.broadcast_arrays(np.linspace(0, .5, 13)[None], np.array([HORNS.v("rib", v) for v in (0, .3, .6, .75, 1.)])[:, None]), -1)
    M.grid(HORN, Q, UV, .9, True)
    # stamens: horn threads that stand in from the wall and nod
    pegs = []
    for i in range(15):
        a = math.radians(DOOR+34+(360-68)*i/14)+R.uniform(-.05, .05)
        h = R.uniform(2.3, 3.6) if i % 3 else R.uniform(1.85, 2.05)
        r0, r1 = 2.72, R.uniform(1.9, 2.3)
        path = leaf.curve([(r0*math.cos(a), r0*math.sin(a), .06), ((r0+.12)*math.cos(a+.03), (r0+.12)*math.sin(a+.03), h*.55), (r1*math.cos(a+.05), r1*math.sin(a+.05), h), ((r1-.20)*math.cos(a+.06), (r1-.20)*math.sin(a+.06), h+.03), ((r1-.36)*math.cos(a+.07), (r1-.36)*math.sin(a+.07), h-.10), ((r1-.40)*math.cos(a+.07), (r1-.40)*math.sin(a+.07), h-.30)], 40)
        path = path[[0, 9, 18, 24, 27, 30, 33, 36, 39]]
        dust = np.array([1.05, .80, .42])
        thread(M, path, [.070, .052, .042, .036, .034, .040, .062, .055, .016], R, 6, .62, [np.array([.92, .86, .70])]*5+[dust*.8, dust, dust, dust*.8])       # flat, broad at the foot, a pollen sac nodding at its end
        pegs.append(path[4])
    solids(M, g, step, n)
    M.pegs = pegs
    return M


def thread(M, P, rad, R, sides=4, flat=1., col=.95):
    from lite import craft
    T = unit(np.gradient(P, axis=0))
    A = np.linspace(0, math.tau, sides+1)
    x = unit(np.cross(T[0], (0, 1., 0) if abs(T[0][1]) < .8 else (1., 0, 0)))
    Q = []
    for p, t, r in zip(P, T, rad):
        x = unit(x-t*(x @ t))
        y = np.cross(t, x)
        Q.append([p+(x*math.cos(a)*flat+y*math.sin(a))*r for a in A])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/3+R.random()
    v = HORNS.v("vein", 1-np.abs(np.linspace(-1, 1, sides+1)))
    M.grid(HORN, np.array(Q), np.stack(np.broadcast_arrays(L[:, None], v[None]), -1), np.repeat(np.asarray(col, float)[:, None], sides+1, 1) if np.ndim(col) else col, True)
    M.poly(HORN, np.array(Q[-1][:-1]), [(.1, HORNS.v("rib", .5))]*sides, .9)


def solids(M, g, step, n):
    from lite import craft  # noqa: F401
    M.hull([(FLOOR*math.cos(t), FLOOR*math.sin(t), h) for t in np.linspace(0, math.tau, 17)[:-1] for h in (-.05, .12)])
    M.hull([(.62*math.cos(t), .62*math.sin(t), h) for t in np.linspace(0, math.tau, 9)[:-1] for h in (.1, .52)])
    first, last = DOOR+math.degrees(GAP/2/2.95)+1, DOOR+360-math.degrees(GAP/2/2.95)-1
    k = np.linspace(first, last, 11)
    for a, b in zip(np.radians(k), np.radians(k[1:])):
        M.hull([(r*math.cos(t), r*math.sin(t), z) for t in (a, b) for r, z in ((3.05, -.1), (3.6, -.1), (3.70, 2.6), (4.05, 2.6))])
