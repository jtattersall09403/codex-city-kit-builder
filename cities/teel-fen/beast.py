"""The first seed doll a grower ever made here: a wooden crocodile as long as a barge, grown of root and pared.

It lies on its right side, along y, its back to the east (+x) and its belly open to the west (-x). Two rows of plates run down the back, four legs
with elbows and clawed feet, and a tail that is one root as thick as a leg. The head rotted off: the neck is a splintered stump, open to
the north. It is a shell with mud for its floor, and it stands on ground made level at 0.
"""
import math

import numpy as np

from stock import MOSS, MUD, SKIN, STRAND, Body, V, mesh, tube, unit
from lite import cover  # noqa: E402  (after stock, which finds it)
from grown import sheet, spline  # noqa: E402,I001

HALF = 10.6
WALL = .34
NECK = (10.15, 1.18, 1.30)            # where the hole is along y, the height of its middle, its radius
FLOOR = 0.
S0 = np.array([-10.6, -9.6, -7.6, -4.5, -1., 2.5, 5.5, 8., 9.6, 10.6, 12.6])
WX = np.array([1.00, 1.45, 2.15, 2.45, 2.35, 2.35, 2.50, 2.30, 1.90, 1.68, 1.62])       # half its depth, east to west
WZ = np.array([1.05, 1.55, 2.45, 2.82, 2.60, 2.55, 2.75, 2.45, 1.95, 1.68, 1.62])       # half its height
CZ = np.array([1.05, 1.30, 1.85, 2.12, 2.00, 1.95, 2.08, 1.85, 1.45, 1.22, 1.18])
CX = np.array([.35, .25, .10, 0, .05, .05, 0, .05, .10, .10, .10])

LEGS = [        # hip or shoulder, elbow, ankle, foot; how thick; the way the toes point; the side the palm is on
    ([(-.4, -7.9, 1.35), (-2.2, -7.2, 1.55), (-3.7, -7.0, 1.10), (-4.5, -8.0, .70), (-5.2, -9.2, .48), (-5.7, -9.6, .30)], (1.15, 1.05, .70, .52, .42, .40), (-.75, -.65, -.12), (0, 0, -1)),
    ([(-.1, -6.6, 3.7), (-.45, -7.3, 4.9), (-.75, -8.05, 5.85), (-1.50, -7.45, 6.85), (-2.35, -6.95, 7.30), (-2.90, -6.65, 7.05)], (1.20, .98, .72, .52, .40, .40), (-.50, .30, -.80), (.75, -.1, -.55)),
    ([(-.5, 6.3, 3.6), (-2.1, 5.9, 3.9), (-3.6, 5.6, 3.35), (-4.4, 5.9, 2.1), (-4.9, 6.2, .85), (-5.2, 6.2, .36)], (1.10, .88, .62, .50, .42, .40), (-.95, -.25, -.12), (0, 0, -1)),
    ([(-.4, 8.0, 1.3), (-2.0, 8.6, 1.30), (-3.4, 9.0, .95), (-4.4, 8.6, .60), (-5.4, 8.0, .42), (-5.9, 7.9, .28)], (1.05, .85, .62, .50, .42, .40), (-.96, .12, -.10), (0, 0, -1))]
TAIL = [(.33, -9.2, 1.10), (.45, -10.8, 1.02), (.60, -12.6, .82), (.35, -14.4, .62), (-.70, -15.9, .44), (-2.30, -16.7, .28), (-3.90, -16.6, .14), (-5.0, -15.9, .06)]
TAIL_R = (1.12, .98, .80, .64, .50, .36, .22, .08)
CAGE = (-6.05, -1.15, -.45, .25, 5.0)          # where its ribs cross the open belly; two ways in are left between them


def section(y):
    f = lambda A: np.interp(y, S0, A)
    return f(CX), f(CZ), f(WX), f(WZ)


def barrel(Q, off=0.):
    """Metres from the body's outer face, `off` inside it."""
    y = Q[:, 1]
    cx, cz, a, b = section(y)
    a, b = np.maximum(a-off, .05), np.maximum(b-off, .05)
    d = (np.sqrt(((Q[:, 0]-cx)/a)**2+((Q[:, 2]-cz)/b)**2)-1)*np.minimum(a, b)
    if off <= 0:          # broad bands of hide across the back
        t = np.arctan2(Q[:, 2]-cz, Q[:, 0]-cx)
        w = np.clip(1.4-abs(t-.65)/1.1, 0, 1)*np.clip((9.5-abs(y))/1.2, 0, 1)
        d = d-w*(.05+.10*np.abs(np.cos((y+.12*np.sin(t*3))*math.pi/STEP))**.6)
    ends = np.maximum(-HALF+off-y, y-13.2)
    k = .5
    h = np.maximum(k-abs(d-ends), 0)/k
    return np.maximum(d, ends)+h*h*k/4


STEP = 1.02          # from one plate of the back to the next


def snapped(Q):
    """Beyond the line where the neck rotted through: long splinters above, less below."""
    t = np.arctan2(Q[:, 2]-NECK[1], Q[:, 0]-CX[-1])
    saw = lambda n, p: 1-2*abs((t*n/(2*math.pi)+p) % 1-.5)
    return 10.75+.75*saw(7, .2)**1.5+.55*saw(17, .5)**1.4+.30*saw(31, .1)+.25*np.sin(t*2+.6)-Q[:, 1]


def belly(Q):
    """What is open to the west, between the legs: from a step over the mud to well over a head."""
    y, z = Q[:, 1], Q[:, 2]
    top = 2.75+.25*np.sin(y*.55+.6)
    d = np.stack([abs(y+.4)-6.9, z-top, Q[:, 0]+np.where(z < 1.6, .45, 1.0), -Q[:, 0]-3.05], 1)+.7
    return np.linalg.norm(np.maximum(d, 0), axis=1)+np.minimum(d.max(1), 0)-.7


def ring(y, th, off=0.):
    cx, cz, a, b = section(y)
    return np.stack([cx+(a+off)*np.cos(th), np.broadcast_to(y, np.shape(th)), cz+(b+off)*np.sin(th)], -1)


def rim():
    """The torn edge of the belly, as a line half way through the shell, from the mud at the south end over the top to the mud at the north."""
    from skimage.measure import find_contours
    y, t = np.linspace(-8.6, 7.8, 165), np.linspace(1.2, 4.3, 160)
    Y, T = np.meshgrid(y, t, indexing="ij")
    C = max(find_contours(belly(ring(Y.ravel(), T.ravel(), -WALL/2)).reshape(Y.shape), 0.), key=len)
    P = ring(np.interp(C[:, 0], np.arange(165), y), np.interp(C[:, 1], np.arange(160), t), -WALL/2)
    P = P[P[:, 2] > -.35]
    k = np.flatnonzero(np.linalg.norm(np.diff(P, axis=0), axis=1) > 1.)          # the line may begin anywhere: join it at the mud
    if len(k):
        P = np.concatenate([P[k[0]+1:], P[:k[0]+1]])
    return spline(P if P[0, 1] < P[-1, 1] else P[::-1], 44)


def masses():
    """The plain body: shell, legs, tail."""
    B = Body(11)
    B.fine = .9
    B.add(barrel, 0)
    legs = [Body(1).limb(P, R, 0, n=13) for P, R, _, _ in LEGS]
    for L in legs:
        B.add(L.near_only, .7)
    B.tail = Body(1).limb(TAIL, TAIL_R, 0, n=18)
    B.add(B.tail.near_only, .5)
    B.legs = legs
    return B


def hollowed(B):
    B.cut(lambda Q: barrel(Q, WALL), .08)
    B.cut(belly, .16)
    B.cut(snapped, .02)
    B.cut(lambda Q: np.maximum(np.hypot(Q[:, 0]-CX[-1], Q[:, 2]-NECK[1])-NECK[2], 8.8-Q[:, 1]), .10)


def bundles(B, g):
    """Roots over the plain body, as sinew lies over a carcass. They are part of the mass: a valley stays between each and the next."""
    S = Body(5)          # the plain body, to seat them on
    S.ops = list(B.ops)
    hug = lambda P, out: S.seat(np.array(P, float), out, most=1.2, turns=6)
    put = lambda P, R, k=.05, out=.0, n=None: B.sinew(spline(hug(P, out), n or max(6, round(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1).sum()/.45))), np.array(R, float), k)
    # legs: over the shoulder from the back and the flank, down the limb, winding
    for L, (P, R, _, _) in zip(B.legs, LEGS):
        s = L.s[-1]
        for i in range(9):
            t = 2*math.pi*(i+g.uniform(-.2, .2))/9
            o = L.A[1]*math.cos(t)+L.B[1]*math.sin(t)
            fan = L.P[1]+o*R[0]*g.uniform(1.5, 2.3)-L.T[1]*g.uniform(.2, .8)
            q = [fan, L.point(np.array(.16*s), np.array(t)), L.point(np.array(.34*s), np.array(t+.35)), L.point(np.array(.52*s), np.array(t+.7))]
            q = [p for p in q if p[2] > -.2]
            if len(q) > 2:
                put(q, np.array((.04, .22, .21, .11))*g.uniform(.8, 1.15), out=.0)
            t += .35
            put([L.point(np.array(a*s), np.array(t+b)) for a, b in ((.40, 0), (.54, .25), (.70, .6), (.86, .8), (.985, .9))], np.array((.09, .19, .16, .13, .12))*g.uniform(.8, 1.2), out=.02)
    # over the opening: roots that cross one another, thick and thin, and split
    for i in range(16):
        l = g.uniform(3.5, 8)
        m = g.uniform(-7.4+l/2, 7.6-l/2)
        y = np.linspace(m-l/2, m+l/2, round(l/.6))
        a, b = g.uniform(1.62, 2.50), g.uniform(1.62, 2.50)
        P = np.array([ring(q, t+.08*math.sin(q*1.3+i)) for q, t in zip(y, np.linspace(a, b, len(y)))])
        ok = belly(P) > .20
        if ok.sum() < 5:
            continue
        r = g.uniform(.09, .21)
        put(P[ok], (r*.35, r, r*1.1, r*.9, r*.3), k=.04, out=.05)
    # flank and shoulder: long roots that run its whole length below the plates, east side to the mud and west side to the opening
    for i in range(30):
        a0 = g.uniform(1.55, 2.25) if i % 3 == 0 else -1.1+1.05*(i % 15+g.uniform(-.4, .4))/14
        l = g.uniform(5, 11)
        m = g.uniform(-9.6+l/2, 10.4-l/2)
        y = np.linspace(m-l/2, m+l/2, round(l/.9))
        P = np.array([ring(q, a0+.10*math.sin(q*.8+i)) for q in y])
        if P[:, 2].min() < -.25 or belly(P).min() < .28:
            continue
        r = g.uniform(.11, .20)
        put(P, (r*.35, r, r*1.1, r*.9, r*.35), out=.02)
    # the neck: strands that ran on into the head, and break off
    for i in range(22):
        t = 2*math.pi*(i+g.uniform(-.3, .3))/22
        P = [ring(q, t+.10*math.sin(q+i)) for q in (7.6+g.uniform(-.8, .8), 9.0, 10.0, 11.0, 12.2)]
        if np.min(P, 0)[2] < -.2 or belly(np.array(P)).min() < .3:
            continue
        put(P, np.array((.06, .17, .19, .16, .13))*g.uniform(.75, 1.25), out=.0)
    # the tail: roots wound along one root
    T = B.tail
    for i in range(9):
        t = 2*math.pi*(i+g.uniform(-.2, .2))/9
        s = T.s[-1]
        put([T.point(np.array(a*s), np.array(t+a*2.2)) for a in (0, .12, .28, .45, .62, .80)], np.array((.10, .22, .20, .15, .11, .04))*g.uniform(.85, 1.15), out=.0)
    # feet: five toes to each, spread as if it had leaned on them
    for L, (P, R, d, palm) in zip(B.legs, LEGS):
        d, p = unit(V(*d)), unit(V(*palm))
        x, e = unit(np.cross(d, p)), L.P[-1]
        for i in range(5):
            a = (i-2)*.40
            f = d*math.cos(a)+x*math.sin(a)
            l = (.72, .98, 1.08, .95, .68)[i]*g.uniform(.92, 1.08)          # short thick toes, joined by a web at the root
            Q = [e-d*.55+x*math.sin(a)*.25-p*.10, e+f*.20-p*.10, e+f*l*.45-p*.16, e+f*l*.80-p*.02, e+f*l+p*.06]
            B.sinew(spline(Q, 9), (.19, .23, .19, .185, .14, .09), .07)
            B.claws.append((e+f*(l-.04)+p*.04, f, p))


def bound(B):
    """What stands in the opening itself."""
    # two ropes of root bind the upper edge of the opening, crossing as they go
    E = B.rim.P
    for i, (r, ph) in enumerate(((.19, 0.), (.16, 2.2), (.12, 4.2))):
        w = np.linspace(0, 1, 44)*9+ph
        P = E+np.stack([-.24+.17*np.cos(w), .10*np.sin(w*1.3), .19*np.sin(w)+.02], -1)
        B.sinew(P, np.interp(np.linspace(0, 1, 44), [0, .08, .5, .92, 1], [r*1.4, r*1.1, r, r*1.1, r*1.4]), .04)
    for i, (r, ph) in enumerate(((.17, 1.), (.12, 3.6))):          # and two more bind it on the inside, so that no edge of the shell is bare
        w = np.linspace(0, 1, 44)*8+ph
        P = E+np.stack([.20+.10*np.cos(w), .10*np.sin(w*1.3), .10*np.sin(w)+.06], -1)
        B.sinew(P, np.interp(np.linspace(0, 1, 44), [0, .08, .5, .92, 1], [r*1.4, r*1.1, r, r*1.1, r*1.4]), .04)
    # ribs over the open belly
    for i, y in enumerate(CAGE):
        t = np.linspace(2.5, 4.30, 13)
        P = np.array([ring(y+.16*math.sin(q*2+i*2), q, -.20) for q in t])
        r = (.21, .20, .25, .19, .21)[i]
        B.sinew(P, (r*.6, r*1.05, r, r*.9, r, r*1.35), .06)


def solid(B, step, faces, agg=4):
    return B.solid(step, faces, lo=(-7.6, -17.6, -.45), hi=(3.4, 13.4, 10.0), agg=agg, keep=lambda c: c[:, 2] > -.36)


def scute(M, B, p, n, d, long, wide, high, g, col=1., worn=0., res=(5, 6)):
    """One plate of the back: a keel that rises towards the tail, thick at its edge, sunk in the hide. p on the face, n out of it, d to the head."""
    x = unit(np.cross(n, d))
    d = np.cross(x, n)*-1 if np.cross(x, n) @ d < 0 else np.cross(x, n)
    u, v = np.linspace(-1, 1, res[0]), np.linspace(-1, 1, res[1]+1-res[1] % 2)
    U, W = np.meshgrid(u, v, indexing="ij")
    w = np.interp(U, [-1, -.5, .4, 1], [.42, .92, 1.06, .90])          # pointed behind
    X = p+d*(U*long/2)[..., None]+x*(W*w*wide/2)[..., None]
    X = B.seat(X.reshape(-1, 3), 0., most=.6, turns=4).reshape(X.shape) if B else X
    keel = np.maximum(1-abs(W), 0)**2.1          # flat at the sides, sharp along the middle
    ramp = np.interp(U, [-1, -.62, -.25, .5, 1], [.95, 1.22, .82, .34, .06])
    h = high*keel*ramp*(1-worn*.5)+.05*high**.5*(1-abs(W)**3)*np.interp(U, [-1, -.6, .4, 1], [.5, 1, .8, 0])
    h = h+g.normal(0, .045*high, h.shape)
    X = X+n*h[..., None]
    X[(abs(U) == 1) | (abs(W) == 1)] -= n*(.12+.10*high)          # the edge goes down into the hide
    a, b = np.gradient(X, axis=0), np.gradient(X, axis=1)
    N = unit(np.cross(a, b))
    N *= np.sign((N @ n).sum()) or 1
    N = unit(N+n*.25)
    shade = np.interp(h/high, [0, .25, .9], [.62, .85, 1.10])
    shade[(abs(U) == 1) | (abs(W) == 1)] = .50
    o = g.random(2)*3
    sheet(M, STRAND, X, np.stack([(U*long/2)/mesh.TILE[STRAND]*.9+o[0], (W*wide/2)/mesh.TILE[STRAND]*.9+o[1]], -1), N, 1.)          # of the same wood as the hide, its grain along the keel
    # the shade goes on corner by corner
    q = M.parts[STRAND][-1]
    from scipy.spatial import cKDTree
    k = cKDTree(X.reshape(-1, 3)).query(q[0].reshape(-1, 3))[1]
    q[2][:] = (shade.reshape(-1)[k][:, None]*col*np.ones(3)).reshape(q[2].shape)


def plates(M, S, g, coarse=False):
    """Two rows of keeled plates down the back that run together on the tail, and smaller ones on either side."""
    res = (4, 4) if coarse else (6, 6)
    rows = [(.34, 1.02, 1.0, .60), (.96, 1.02, 1.0, .66)] + ([] if coarse else [(-.14, .90, .74, .30), (1.44, .90, .74, .32), (-.54, .80, .62, .20), (1.84, .76, .58, .20)])
    for k, (t, l, w, h) in enumerate(rows):
        for i in range(20 if k < 2 else 19):
            y = 9.4-STEP*(i+.5*(k % 2))+g.uniform(-.16, .16)
            if y < -9.8:
                break
            q = min(1, .55+.45*min((9.9-y)/3, 1))*np.interp(y, [-10, -6], [.80, 1])
            th = t+.05*math.sin(i*2.3+k)+g.uniform(-.035, .035)
            p = ring(np.array(y), np.array(th))
            if belly(p[None])[0] < .45 or min(q.near(p[None])[0][0] for q in S.legs) < .6:          # none over the opening, and none where a leg goes into the back
                continue
            f = lambda e: ring(np.array(y), np.array(th+e))
            n = unit(np.cross(f(.02)-f(-.02), V(0, 1, 0)))
            n = n if n @ (p-V(CX[3], y, 2)) > 0 else -n
            lost = g.random() < (.05 if k < 2 else .16)
            if lost:
                continue
            e = g.uniform(.80, 1.20)          # no two alike: one is broad and low, the next has worn to a stub, and each has settled its own way
            scute(M, S, p, n, unit(V(0, 1, 0)+np.cross(n, V(0, 1, 0))*g.uniform(-.22, .22)), l*q*1.34*e, w*q*g.uniform(.86, 1.14)*e, h*q*g.uniform(.62, 1.25), g, g.uniform(.74, 1.12), worn=float(g.random() < .16)*g.uniform(.6, 1.2), res=res)
    T = S.tail
    for i in range(17):          # the crest of the tail
        s = T.s[-1]*(.10+.84*(i/16)**.92)
        j = lambda A: np.array([np.interp(s, T.s, A[:, c]) for c in range(3)])
        c, d, r = j(T.P), unit(j(T.T)), float(np.interp(s, T.s, T.R))
        up = V(.75, 0, 1) if i < 6 else V(.35, 0, 1)
        up = unit(up-d*(up @ d))
        up = unit(up+np.cross(d, up)*g.uniform(-.16, .16))
        side = np.cross(d, up)
        for q in ((-1, 1) if i < 6 else (0,)):
            n = unit(up+side*q*.42)
            w = 1-.72*i/16
            scute(M, None, c+n*r*1.02, n, -d, .92*w+.12, .74*w+.06, (.50*w+.05)*g.uniform(.70, 1.2), g, g.uniform(.74, 1.1), res=res)


def near(step=.085, faces=20500, dress=True):
    M = mesh.Mesh()
    g = np.random.default_rng(3)
    B = masses()
    S = Body(5)
    S.ops, S.tail, S.legs = list(B.ops), B.tail, B.legs
    B.claws = []
    B.rim = Body(1).limb(rim(), [.13], 0, n=44)
    if dress:
        bundles(B, g)
    hollowed(B)
    if dress:
        bound(B)
    T, N = solid(B, step, faces)
    axis = Body(2).limb([(0, -11, 2), (0, 13, 2)], [2.4, 2.4], n=2)
    c = T.mean(1)
    if not dress:
        M.tris(STRAND, T, B.bark(T, STRAND, [axis, *B.legs, B.tail]), 1., N)
        plates(M, S, g, True)
        return M, B
    inner = barrel(c, WALL) < .12
    bare = np.min([q.near(c)[0] for q in B.roots], 0) > .05
    for on, L in ((inner | bare, [axis]), (~inner & ~bare, B.roots)):
        if not on.any():
            continue
        t, n = T[on], N[on]
        a = B.hollow(t.reshape(-1, 3), n.reshape(-1, 3), reach=(.10, .26, .6), low=.16, power=1.6).reshape(-1, 3)
        m = B.hollow(t.mean(1), unit(n.mean(1)), reach=(.10, .26, .6), low=.16, power=1.6)[:, None]
        who = np.stack([q.near(t.mean(1))[0] for q in L]).argmin(0)
        tint = (.82+.36*np.array([q.u0/3 for q in L])[who])[:, None]
        M.tris(STRAND, t, B.bark(t, STRAND, L), np.repeat((np.minimum(a, .4*a+.6*m)*tint).reshape(-1, 1), 3, 1), n)
    plates(M, S, g)
    for e, f, p in B.claws:
        tube(M, spline([e-f*.12, e+f*.12-p*.02, e+f*.34+p*.10], 5), [.095, .085, .012], 6, SKIN, .62)
    within(M, B, g)
    floor(M, np.random.default_rng(17))
    for q in (-1, 1):          # the marsh has drifted up along the tail, so that no dark line is left under it
        P = np.array([(x+q*r*.80, y, -.10) for (x, y, _), r in zip(TAIL[:7], TAIL_R)])
        tube(M, spline(P, 14), np.array([.10, .34, .36, .32, .28, .22, .10]), 7, MUD, .85, up=(0, 0, 1), flat=1.5)
    splinters(M, B, g)
    growth(M, S, g)
    hair(M, B, np.random.default_rng(29))
    collide(M, B)
    return M, B


def within(M, B, g):
    """Inside: the skin's roots run lengthwise, and ribs as thick as an arm cross them down to the mud on both sides."""
    for i in range(30):
        a0, L = -1.15+4.3*(i+g.uniform(-.4, .4))/29, g.uniform(3.5, 8)
        m = g.uniform(-9.4+L/2, 9.6-L/2)
        y = np.linspace(m-L/2, m+L/2, round(L/.8))
        P = np.array([ring(q, a0+.07*math.sin(q*.9+i), -WALL-.02) for q in y])
        if P[:, 2].min() < -.1 or belly(P).min() < .3:
            continue
        B.wrap(M, P, g.uniform(.05, .10), .2, STRAND, g.uniform(.45, .8), ease=2, out=.4, foot=.3)
    for i, y in enumerate(np.linspace(-8.6, 9.0, 13)):
        t = np.linspace(-1.55, 4.6, 32)
        P = np.array([ring(y+.22*math.sin(q*2+i)+.05*math.sin(q*5), q, -WALL-.02) for q in t])
        ok = (belly(P) > .05) & (P[:, 2] > -.55)
        k = int(np.argmin(ok[4:]))+4 if not ok[4:].all() else len(ok)
        a = int(np.argmax(ok))
        if k-a > 4:
            B.wrap(M, P[a:k], g.uniform(.12, .19), 1., STRAND, g.uniform(.75, 1.05), ease=1, foot=1., out=.55)


FREE = ((.45, 7.1, 1., 1.7), (.45, -5.4, .9, 1.4))          # where the crate and jars stand, and the mat: no litter there (x, y, half widths)


def floor(M, g):
    """What has come down inside: lengths of rib and slabs of the inner skin, half sunk in black leaf mud."""
    y, x = np.linspace(-9.2, 9.9, 24), np.r_[-1.5, np.linspace(-1, 1, 9)]
    Y, U = np.meshgrid(y, x, indexing="ij")
    cx, cz, a, b = section(Y)
    U = np.where(abs(Y+.4) < 5.6, U, np.maximum(U, -1))          # through the opening it runs out under the grass
    w = (a-WALL)*np.sqrt(np.clip(1-((cz-.06)/(b-WALL))**2, .02, 1))+.12
    X = cx+U*w-.35*np.clip(-U, 0, 1)*(abs(Y+.4) < 6)
    Z = .05+.03*np.sin(Y*2.1+U*3)+.03*np.sin(Y*4.7-U*5)+.16*np.clip(abs(U)-.62, 0, 1)*(U > 0)-.22*np.clip(-U-.75, 0, 1)/.25-.30*(abs(Y-.35) > 9.4)
    P = np.stack([X, Y, Z], -1)
    q = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = unit(np.cross(q[1], q[0]))
    sheet(M, MUD, P, np.stack([Y, X], -1)/2.4, N, V(.62, .56, .46)*(1-.30*np.sin(y*1.7)**2)[:, None])
    for i in range(34):
        c, s = g.uniform(-8.6, 9.), g.uniform(-.85, .75)
        cx, _, a, _ = section(np.array(c))
        p, t = V(cx+s*a*.62, c, .06), g.uniform(-.7, .7)+math.pi/2*(i % 3 == 0)
        if any(abs(p[0]-q[0]) < q[2] and abs(p[1]-q[1]) < q[3] for q in FREE):
            continue
        d, l, r = V(math.sin(t), math.cos(t), 0), g.uniform(.25, 1.1), g.uniform(.03, .10)
        e = V(d[1], -d[0], 0)*g.uniform(-.12, .12)*l
        tube(M, spline([p-d*l*.5-(0, 0, .10+r), p-d*l*.2+e+(0, 0, r*.4), p+d*l*.2+e*.6+(0, 0, r*.5), p+d*l*.5-(0, 0, .07)], 6), [r*.7, r, r*.9, r*.4], 5, STRAND, g.uniform(.40, .85), up=(0, 0, 1), flat=(1., 1.9, 1.3)[i % 3])


def splinters(M, B, g):
    """The stump: the wood came apart along its grain, in slabs and slivers."""
    for i in range(38):
        t = 2*math.pi*(i+g.uniform(-.4, .4))/38
        o = V(math.cos(t), 0, math.sin(t))
        r = g.uniform(1.34, 1.66)
        c = V(CX[-1], 0, NECK[1])+o*r
        if c[2] < .05:
            continue
        y1 = float(snapped(V(c[0], 0, c[2])[None])[0])
        l, w, h = g.uniform(.15, .8), g.uniform(.07, .24), g.uniform(.03, .07)
        x = unit(np.cross(o, V(0, 1, 0)))
        lean = o*g.uniform(-.04, .16)+x*g.uniform(-.10, .10)
        P = [c+(0, y1-.75, 0), c+(0, y1-.05, 0), c+(0, y1+l*.55, 0)+lean*.5, c+(0, y1+l, 0)+lean]
        tube(M, P, [w, w, w*.80, w*(.55, .15, .75, .4)[i % 4]], 5, STRAND, g.uniform(.62, 1.12), up=x, flat=h/w)


def growth(M, S, g):
    """What lives on its upper side: brackets of fungus in steps, and roots that have let go and hang."""
    for (y, t, n) in ((3.6, 2.25, 4), (-3.2, 2.30, 5), (8.9, 2.1, 3), (1.4, 2.2, 3)):
        for i in range(n):
            p = S.seat(ring(np.array(y+g.uniform(-.35, .35)), np.array(t+g.uniform(-.10, .10)+.06*i))[None], 0.)[0]
            o = S.grad(p[None])[0]
            flat = unit(o*(1, 1, 0)+(0, 0, 1e-3))
            x, r = np.cross(flat, V(0, 0, 1)), g.uniform(.16, .34)
            a = np.linspace(-1.9, 1.9, 9)
            ringed = [p+flat*(np.cos(a)*r*q)[:, None]+x*(np.sin(a)*r*q*1.15)[:, None]+V(0, 0, 1)*z for q, z in ((.12, .10*r+.05), (.6, .22*r+.04), (1., .10*r), (.93, -.05*r), (.12, -.30*r))]
            X = np.stack(ringed)
            N = unit(np.stack([np.tile(V(0, 0, 1), (9, 1)), np.tile(V(0, 0, 1), (9, 1)), flat+(X[2]-p)*.5+(0, 0, .2), flat*.3-(0, 0, 1)+0*X[3], np.tile(V(0, 0, -1), (9, 1))]))
            sheet(M, SKIN, X, np.stack([np.repeat(np.linspace(0, .3, 5)[:, None], 9, 1), np.tile(a*.12, (5, 1))], -1), N, V(1.28, 1.12, .88)*np.array([.75, 1.1, 1.3, .8, .4])[:, None])
    for i in range(24):
        y, t = g.uniform(-8.5, 9), g.uniform(1.5, 2.1)
        if i % 2:          # on the belly's side alone: on the other the hide goes into the mud
            continue
        p = ring(np.array(y), np.array(t))
        if belly(p[None])[0] < .4:
            continue
        o = V(math.cos(t), 0, math.sin(t))
        l = g.uniform(.5, 1.3)
        tube(M, spline([p-o*.1, p+o*.10, p+o*.20-(0, 0, l*.5), p+o*.12-(g.uniform(-.1, .1), g.uniform(-.2, .2), l)], 6), [.05, .05, .035, .010], 5, STRAND, g.uniform(.55, .95))


def hair(M, B, g):
    """Moss that has got in and hangs down the inside of the shell in locks: thick by the round hole, thin along the back. The library's own (cover.moss), each lock's
    head in the wall."""
    P = [(y+g.uniform(-.10, .10), math.pi-g.uniform(.25, 1.0)) for y in np.arange(6.2, 9.6, .055)]
    for y in (9.0, 8.1, 6.9, 5.6, 4.0, 2.2, .2, -1.8, -3.4, -5.0, -6.8):          # in drifts on the other side, with bare wall between them
        P += [(y+g.normal(0, .22), g.uniform(.35, 1.0)) for _ in range(int(g.integers(5, 11)))]
    cover.moss(M, [ring(np.array(y), np.array(a), -WALL+.09)+(0, 0, .10) for y, a in P], MOSS, seed=31, long=(.45, 1.25), wide=(.28, .50), col=.9)


def hollow(p):
    """Whether a point lies in the room inside the shell."""
    if not -10.6 < p[1] < 11.0:
        return False
    q = np.array([ring(p[1], t, -WALL) for t in np.linspace(0, 2*math.pi, 49)])[:, [0, 2]]
    e, v = q[1:]-q[:-1], p[[0, 2]]-q[:-1]
    return bool((np.sign(e[:, 0]*v[:, 1]-e[:, 1]*v[:, 0]) > 0).mean() > .95)


def collide(M, B):
    """The shell as staves, a leg as lengths, a rib as a post. Open where the belly, the neck and the mud are."""
    T = np.linspace(0, 2*math.pi, 13)
    Yv = [-10.6, -9.4, -7.3, -4.5, -1., 2.5, 6.4, 8.6, 11.0]
    for y0, y1 in zip(Yv, Yv[1:]):
        for t0, t1 in zip(T, T[1:]):
            P = np.array([ring(y, t, o) for y in (y0, y1) for t in (t0, t1) for o in (0, -WALL)])
            c = P.mean(0)[None]
            if P[:, 2].max() < .1 or (belly(c)[0] < 0):
                continue
            M.hull(P)
    a = np.array([ring(y, t, 0) for y in (-10.6, -10.2) for t in T[:-1]])
    M.hull(a[a[:, 2] > -.6])
    A = np.linspace(0, 2*math.pi, 7)[:-1]
    for L in [*B.legs, B.tail]:
        n = len(L.P)-1
        i = 0
        while i < n-1 and hollow(L.P[i]):          # it is drawn from the shell outwards: its beginning on the body's middle line would stand unseen in the way inside
            i += 1
        for i in range(i, n-1, 3):
            j = min(i+3, n)
            Q = np.concatenate([L.P[k]+L.R[k]*.98*(L.A[k]*np.cos(A)[:, None]+L.B[k]*np.sin(A)[:, None]) for k in (i, j)])
            M.hull(Q[[not hollow(q) for q in Q]])
    for y in CAGE:
        for t0, t1 in ((2.5, 3.1), (3.1, 3.7), (3.7, 4.3)):
            M.hull(np.concatenate([ring(np.array(y), np.array(t), -.20)+.2*np.stack([np.cos(A), np.sin(A), 0*A], -1) for t in (t0, t1)]))


def far():
    M, _ = near(.22, 1250, False)
    return M
