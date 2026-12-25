"""The giant: a seated figure of the Stone-Sleepers' old temple, 22 m to its open neck, half built again. Metres.

Its own frame: +y is the way it faces, -x its finished side, z = 0 the ground under it. The figure is drawn as a few large
squared masses (body), cut into courses by form.built. What a person climbs (stairs, lap, arm, neck) is laid block by block.
"""
import math

import numpy as np

import form
from form import ball, both, box, less, limb, soft
from stock import SEA
from lite import collide       # after stock, which knows where the shared code lies

SHO = np.array([7.3, -3.0, 16.9])       # a shoulder's middle (x mirrored)
HIP, KNEE, FOOT = np.array([5.3, -.6, 4.3]), np.array([6.6, 9.8, 11.7]), np.array([6.5, 11.4, 1.2])
ELBOW, WRIST = np.array([-7.6, 8.4, 15.6]), np.array([-12.6, 9.2, 2.2])
PALM = np.array([-18.0, 8.6, 0.])
LAP, NECK = 5.02, 22.0
TAIL = [(0, -6.0, 2.6, 5.2), (4.6, -10.6, 2.1, 4.4), (10.4, -11.4, 1.7, 3.5), (15.0, -8.2, 1.2, 2.5), (16.9, -3.6, .7, 1.5), (16.6, .6, .35, .7)]


def leg(P, s):
    """A bent leg: thigh, knee cap, a shin with its calf behind, heel and three long toes."""
    m = np.array([s, 1, 1])
    hip, knee, foot = HIP*m, KNEE*m, FOOT*m
    thigh = limb(P, hip, knee+(0, .2, .1), (5.6, 6.2), (4.4, 4.4), 1.9)
    cap = ball(P, knee+(0, 1.0, .35), (4.7, 4.3, 5.2))
    shin = limb(P, knee+(0, .7, .2), foot+(0, -.1, 1.2), (4.1, 4.3), (2.9, 3.2), 1.35, up=(0, 1, 0))
    calf = ball(P, knee+(.15*s, -.35, -4.2), (4.5, 4.7, 7.2))
    heel = ball(P, foot+(0, -1.5, .5), (3.5, 4.2, 3.6))
    sole = limb(P, foot+(0, -1.6, .35), foot+(0, 3.9, -.35), (3.3, 2.7), (4.8, 1.6), .75)
    out = soft(.8, soft(1.0, thigh, soft(.8, shin, calf)), cap)
    out = soft(.7, out, heel, sole)
    for i in (-1, 0, 1):       # three toes, each with its claw
        a = foot+(i*1.6, 3.4, -.25)
        out = soft(.16, out, limb(P, a, a+(i*.35, 2.4, -.1), (1.45, 1.9), (1.2, 1.4), .55))
        out = soft(.05, out, limb(P, a+(i*.35, 2.1, .1), a+(i*.6, 4.0, -.75), (.8, 1.05), (.18, .24), .12))
    return out


def trunk(P):
    """Hips, a drawn-in waist, a broad chest of two plates, and shoulders that slope up to a short neck."""
    Q = P*(0, 1, 1)+abs(P)*(1, 0, 0)       # both sides alike
    seat = limb(P, (0, -2.6, -.6), (0, -2.6, 6.2), (13.4, 8.8), (11.6, 7.8), 2.2, up=(0, 1, 0))
    belly = limb(P, (0, -2.7, 3.5), (0, -3.0, 11.6), (10.8, 7.4), (9.0, 6.2), 2.4, up=(0, 1, 0))
    chest = limb(P, (0, -3.0, 9.6), (0, -3.3, 18.4), (9.0, 6.4), (15.4, 7.6), 2.5, up=(0, 1, 0))
    breast = limb(Q, (.25, -.75, 15.1), (6.4, -1.25, 16.1), (3.3, 5.0), (2.7, 3.8), 1.15)
    trap = limb(Q, (.6, -3.1, 19.7), (7.6, -3.2, 17.4), (5.4, 4.4), (4.8, 4.0), 1.5)
    neck = limb(P, (0, -3.1, 17.0), (0, -2.8, 23.4), (7.6, 7.2), (6.7, 6.7), 1.6, up=(0, 1, 0))
    out = soft(1.0, soft(1.2, seat, belly, chest), trap)
    out = soft(.45, out, breast)
    for i in range(4):       # a crocodile's belly: broad bands stepped down the front, below the breast
        z = 6.2+i*1.72
        out = soft(.12, out, limb(P, (0, .15-.16*i, z), (0, .1-.16*i, z+1.45), (6.6-.35*i, 1.5), (6.6-.35*i, 1.8), .35, up=(0, 1, 0)))
    return soft(1.0, out, neck)


JAG = {-3: .7, -2: 1.25, -1: 2.3, 0: 1.7, 1: 2.75, 2: 1.5, 3: .9}       # how high each stone of the broken nape still stands, across the neck


def nape(P):
    """What the break left standing of the neck: its back and one side, ragged, highest behind."""
    x, y, z = P.T
    k = np.clip(np.floor(x/1.12+.5), -3, 3)       # it broke along the joints
    top = NECK+np.where(y < -4.0, sum(np.where(k == i, h, 0) for i, h in JAG.items()), np.where(y < -2.7, 1.25, .62))
    wall = np.maximum(np.minimum(y+4.3, np.maximum(2.1-x, y+1.3)), z-top)
    return both(limb(P, (0, -3.1, 19.0), (0, -2.85, 26.5), (7.5, 7.2), (6.5, 6.7), 1.4, up=(0, 1, 0)), wall, NECK-.6-z)


def spines(P):
    """The ridge down the back, tall enough to stand out against the sky from the road."""
    out = np.full(len(P), 99.)
    for i, z in enumerate((3.6, 6.4, 9.3, 12.3, 15.3, 18.2)):
        y, h = (-6.6, -6.3, -6.1, -6.2, -6.6, -6.3)[i], (1.9, 2.5, 3.0, 3.1, 2.8, 2.1)[i]
        out = np.minimum(out, limb(P, (0, y+1.0, z-.1), (0, y-h, z+1.35), (1.7, 3.0), (.5, .7), .18))
    return out


def tail(P):
    out = None
    for (x, y, z, w), (x2, y2, z2, w2) in zip(TAIL, TAIL[1:]):
        d = limb(P, (x, y, z*.75), (x2, y2, z2*.75), (w, w*.95), (w2, w2*.95), .9*min(1, w2/2.4), round_ends=True)
        out = d if out is None else soft(.8, out, d)
    for i in range(8):
        t = .35+i*.52
        k = int(t)
        a, b = np.array(TAIL[k]), np.array(TAIL[k+1])
        p = a+(b-a)*(t-k)
        d = form.unit((b-a)[:3]*(1, 1, 0))
        out = np.minimum(out, limb(P, (p[0], p[1], p[2]*.75+p[3]*.3), (*(p[:2]+d[:2]*.35), p[2]*.75+p[3]*.5+.75), (.95*p[3]/4.4, 1.3*p[3]/4.4), (.3, .35), .1, up=d))
    return out


def arm(P):
    """The finished arm: along to the elbow on the knee, then straight down to the hand on the ground."""
    sh = SHO*(-1, 1, 1)
    up = limb(P, sh, ELBOW+(0, -.3, 0), (4.5, 4.5), (3.7, 3.8), 1.5)
    elbow = ball(P, ELBOW+(-.1, .3, -.3), (4.5, 4.6, 4.6))
    fore = limb(P, ELBOW+(-.2, .1, .2), WRIST, (3.9, 4.0), (2.7, 2.9), 1.3, up=(0, 1, 0))
    swell = ball(P, ELBOW+(WRIST-ELBOW)*.33, (4.9, 4.8, 7.6))
    cuff = limb(P, ELBOW+(WRIST-ELBOW)*.70, ELBOW+(WRIST-ELBOW)*.82, (3.55, 3.7), (3.3, 3.45), .7, up=(0, 1, 0))
    return soft(.15, soft(.8, ball(P, sh+(-.3, 0, -.2), (6.6, 6.4, 6.4)), up, elbow, soft(.9, fore, swell)), cuff)


def hand(P):
    x, y, _ = PALM
    out = soft(.7, box(P, (x+.2, y, -.1), (9.0, 8.8, 2.0), .5), limb(P, WRIST, (x+3.6, y+.1, .5), (3.6, 3.4), (5.6, 1.9), .7, up=(0, 0, 1)))
    out = less(out, box(P, (x-.1, y, 1.9), (7.4, 7.5, 2.4), .3), .25)       # the hollow of the palm: a level floor .7 m up
    for i in range(4):       # four fingers half curled over the outer edge
        yy = y-3.45+i*2.3
        L = (.86, 1., 1.04, .9)[i]
        a = np.array([x-3.7, yy, .5])
        b, c, d = a+(-2.2*L, 0, .7), a+(-3.3*L, 0, 3.0*L), a+(-1.8*L, 0, 4.9*L)
        f = soft(.55, limb(P, a, b, (2.05, 1.9), (2.0, 1.9), .55), limb(P, b, c, (2.0, 1.9), (1.85, 1.75), .55, up=(0, 1, 0)))
        f = soft(.5, f, limb(P, c, d, (1.85, 1.7), (1.55, 1.45), .5, up=(0, 1, 0)))
        out = np.minimum(soft(.2, out, f), limb(P, d+(-.25, 0, -.15), d+(1.9*L, 0, .55*L), (1.05, .95), (.16, .16), .1, up=(0, 1, 0)))
    a = np.array([x+1.4, y+4.0, .6])       # and the thumb
    b, c = a+(-1.2, 1.9, 1.0), a+(-2.4, 2.3, 3.0)
    out = soft(.25, out, limb(P, a, b, (2.3, 2.1), (2.0, 1.9), .5), limb(P, b, c, (2.0, 1.9), (1.5, 1.5), .45, up=(0, 1, 0)))
    return soft(.05, out, limb(P, c, c+(-.3, -.4, 1.5), (1.0, .95), (.2, .2), .1, up=(0, 1, 0)))


def stump(P):
    sh = SHO
    return soft(.8, ball(P, sh+(.3, 0, -.2), (6.6, 6.4, 6.4)), limb(P, sh, sh+(1.0, 2.9, -4.6), (4.6, 4.5), (4.1, 4.1), 1.4, up=(0, 1, 0)))


REST = np.array([(7.7, 4.6, 12.0), (7.0, 9.3, 14.9)])       # the forearm that never fell: from its break to its wrist


def rest(P):
    """The other arm's end, still where it was carved: the forearm lies along the thigh and the hand hangs over the knee. Between it and the stump the masons work."""
    a, w = REST
    out = soft(.8, limb(P, a, w, (3.7, 3.5), (2.7, 2.3), 1.15), limb(P, w+(0, -.5, .1), w+(-.2, 2.9, .1), (3.1, 2.1), (5.0, 1.8), .7))
    for i in range(4):       # four long fingers, spread, each with its knuckle and its claw
        u, L = i-1.5, (3.5, 4.4, 4.2, 3.3)[i]
        r = w+(-.2+u*1.26, 2.6, .05)
        k, t = r+(u*.16, 1.75, -.45), r+(u*.42, 2.0, -L)
        f = soft(.4, limb(P, r, k, (1.18, 1.5), (1.15, 1.5), .45), limb(P, k+(0, -.1, .3), t, (1.12, 1.4), (.92, 1.05), .4, up=(0, 1, 0)))
        out = soft(.07, out, f, limb(P, t+(0, 0, .3), t+(u*.08, .25, -1.45), (.72, .8), (.14, .16), .1, up=(0, 1, 0)))
    thumb = w+(-2.3, 1.2, -.2)
    return soft(.15, out, limb(P, thumb+(.6, -.6, .2), thumb+(-.55, 1.3, -1.9), (1.3, 1.3), (.95, 1.0), .4), limb(P, thumb+(-.5, 1.2, -1.7), thumb+(-.6, 1.6, -3.0), (.7, .7), (.14, .14), .1))


def lap(P):
    """The loin cloth, stretched between the thighs: a level floor at LAP, its hem hanging in folds between the shins."""
    out = box(P, (0, 5.0, LAP-2.6), (8.2, 9.0, 5.2), .25)
    for i in range(5):
        out = soft(.12, out, limb(P, (-3.0+i*1.5, 9.35, .1), (-3.0+i*1.5, 9.35, LAP-.5), (1.05, 1.0), (.95, .7), .25, up=(0, 1, 0)))
    return out


# The climb, in the order it is walked: (from, to) of each flight's foot and head on its middle line, and how wide it is.
FLIGHTS = [((0, 16.2, 0.), (0, 9.8, LAP), 2.9),                    # between the feet to the lap
           ((-3.1, 1.0, LAP), (-3.1, 10.2, 13.95), 1.35),          # beside the thigh to the knee
           ((-4.9, 9.7, 13.95), (-4.9, 5.7, 17.55), 1.35),         # back over the knee to the top of the arm
           ((-6.6, -3., 19.1), (-3.25, -3., NECK), 1.4)]           # from the shoulder up to the neck
RISE = .37


def slope(P, a, b, w, more=0., down=99.):
    """The solid under a flight: its top runs through the steps' inner corners."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b-a)*(1, 1, 0)
    L = np.linalg.norm(d)
    d = d/L
    n = np.array([-d[1], d[0], 0])
    t, s = (P-a) @ d, abs((P-a) @ n)
    top = a[2]+np.clip(t, 0, L)/L*(b[2]-a[2])-.30
    return np.maximum(np.maximum((P[:, 2]-top)*.75, s-w/2), np.maximum(-t, t-L-more)), top, t, L, s


def stairs(P):
    d = np.full(len(P), 99.)
    for k, (a, b, w) in enumerate(FLIGHTS[1:3]):
        q, top, *_ = slope(P, a, b, w+.1, 0.)
        low = np.maximum(top-3.6, 0) if k == 0 else 10.       # it is carried by the thigh, with the sky under it by the knee
        d = np.minimum(d, np.maximum(q, low-P[:, 2]))
    q, *_ = slope(P, *FLIGHTS[3][:2], 1.5)
    d = np.minimum(d, np.maximum(q, 17.5-P[:, 2]))
    return np.minimum(d, limb(P, (-3.95, 11.0, 13.9), (-5.7, 10.9, 8.0), (3.0, 1.75), (1.2, 1.3), .12, up=(0, 1, 0)))       # the landing's bracket, grown out of the knee


def free(P):
    """Room to walk: what is cut away over the steps, the landing and the arm."""
    out = np.full(len(P), 99.)
    for a, b, w in FLIGHTS[1:]:
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b-a)*(1, 1, 0)
        L = np.linalg.norm(d)
        d = d/L
        n = np.array([-d[1], d[0], 0])
        t, s = (P-a) @ d, abs((P-a) @ n)
        z = a[2]+np.clip(t, 0, L)/L*(b[2]-a[2])-.28
        out = np.minimum(out, np.max([(z-P[:, 2])*.75, P[:, 2]-z-2.9, s-w/2-.05, -t-.3, t-L-.25], 0))
    out = np.minimum(out, box(P, (-5.2, 11.15, 13.9+1.6), (6.0, 2.6, 3.2), .1))                       # the landing on the knee
    y = P[:, 1]
    arm = 17.55+(5.7-y)*.215
    out = np.minimum(out, np.max([(arm-P[:, 2])*.97, P[:, 2]-arm-3, abs(P[:, 0]+6.9)-1.45, y-5.9, -4.2-y], 0))       # along the top of the arm
    out = np.minimum(out, np.max([19.1-P[:, 2], P[:, 2]-22, abs(P[:, 0]+6.9)-1.3, abs(y+3.)-1.3], 0))
    return out


def body(P):
    return soft(.45, soft(.5, trunk(P), leg(P, 1), leg(P, -1)), lap(P))


HOLE = (0, -2.45, 20.8, 3.9, 3.4)       # the open neck: middle, its floor, its size


def fist(P):
    """The hand and the wrist it hangs from: small forms, so it is meshed finer and by itself."""
    return np.maximum(soft(.9, hand(P), arm(P)), np.maximum(np.where(P[:, 0] > PALM[0]+3.6, P[:, 2]-3.8, -9.), -P[:, 2]-1.2))


def mass(P):
    """All of it at once, uncut: for the dark skin behind the joints."""
    d = np.maximum(np.min([body(P), spines(P), tail(P), arm(P), hand(P), stump(P), rest(P), stairs(P)], 0), -free(P))
    x, y, z, w, e = HOLE
    return np.minimum(both(less(d, box(P, (x, y, z+3), (w, e, 6), .15), .05), P[:, 2]-NECK, -P[:, 2]-1.2), nape(P))


def whole(P):
    d = np.min([body(P), spines(P), tail(P), np.maximum(arm(P), 3.8-P[:, 2]), stump(P), rest(P), stairs(P)], 0)
    d = np.maximum(d, -free(P))
    x, y, z, w, e = HOLE
    d = less(d, box(P, (x, y, z+3), (w, e, 6), .15), .05)
    return np.minimum(both(d, P[:, 2]-NECK, -P[:, 2]-1.2), nape(P))


def steps(M, R, block, tone):
    """The steps of every flight, stone by stone, and the walking blocks."""
    for k, (a, b, w) in enumerate(FLIGHTS):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = math.ceil((b[2]-a[2])/RISE)
        d = (b-a)*(1, 1, 0)
        L = np.linalg.norm(d)
        d = d/L
        side = np.array([-d[1], d[0], 0])
        rise, run = (b[2]-a[2])/n, L/n
        for i in range(n):
            z = a[2]+(i+1)*rise
            cuts = [-w/2, w/2] if w < 2 else [-w/2, R.uniform(-.4, .4), w/2]
            for s0, s1 in zip(cuts, cuts[1:]):
                p = a+d*(i*run)+side*s0
                q = a+d*((i+1)*run+.10)+side*s1
                lo, hi = np.minimum(p, q), np.maximum(p, q)
                lo[2], hi[2] = z-rise-(.22 if k else .12), z-R.uniform(0, .012)
                e = .006
                lo[:2] += e*abs(side[:2])
                hi[:2] -= e*abs(side[:2])
                back = {(1, 0): "e", (-1, 0): "w", (0, 1): "n", (0, -1): "s"}[tuple(np.rint(d[:2]).astype(int))]
                block(M, lo, hi, R, tone(R, .66, .92)*(.93 if i % 2 else 1.), show="".join(c for c in "nsewt" if c != back))
        c = [a, b]
        M.hull([v+side*s*w/2+np.array([0, 0, dz]) for v in c for s in (-1, 1) for dz in (0, -.5)])
        if k == 0:       # its two flanks, down to the ground
            for s0 in (-w/2, w/2):
                p = [a+side*s0+(0, 0, -.6), b+side*s0+(0, 0, -5.4), b+side*s0+(0, 0, -.35), a+side*s0+(0, 0, -.1)]
                p = p[::-1] if (np.cross(p[1]-p[0], p[2]-p[0]) @ side)*s0 < 0 else p
                M.quad("TsoIn_rubble", *p, None, .82)


def within(f, lo, hi, axis, cuts):
    """Convex solids that lie inside the form f: one for each slice of the box between two cuts, reaching as far as its stone does and no further."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    P = np.stack(np.meshgrid(*[np.arange(a, b+.1, .2) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3)
    P = P[f(P) < -.05]
    D = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if i or j or k], float)
    out = []
    for a, b in zip(cuts, cuts[1:]):
        Q = P[(P[:, axis] >= a-.11) & (P[:, axis] <= b+.11)]
        if len(Q) > 20:
            out.append(np.unique(Q[(Q @ D.T).argmax(0)], axis=0))
    return out


def solids(M):
    """What stops a walker: a few blocks for each limb, and the floors he walks on."""
    def bar(a, b, wa, wb, up=(0, 0, 1), cut=.12):
        a, b = np.asarray(a, float), np.asarray(b, float)
        f = form.unit(b-a)
        s = form.unit(np.cross(f, up))
        q = np.cross(s, f)
        return [c+s*x*w[0]*(.5-c0)+q*y*w[1]*(.5-c1) for c, w in ((a, wa), (b, wb)) for x in (-1, 1) for y in (-1, 1) for c0, c1 in ((cut, 0), (0, cut))]
    H = {"GiantTrunk": [], "GiantLegs": [], "GiantArm": [], "GiantTail": []}
    t, l, a, g = (H[k] for k in H)
    M_ = {k: M[k] for k in H}
    M_["GiantTrunk"].solid((0, -2.85, 3.), (14.0, 7.9, 6.4))
    t += [bar((0, -2.8, 6), (0, -3.1, 11), (11.0, 7.2), (11.3, 7.0), (0, 1, 0)), bar((0, -3.1, 11), (0, -3.4, 18.4), (11.6, 7.0), (12.0, 5.8), (0, 1, 0)),
          bar(SHO, SHO+(1., 2.9, -4.6), (5.4, 5.2), (4.3, 4.2), (0, 1, 0))]
    t.append(bar((1.0, -3.1, 19.6), (7.4, -3.2, 17.4), (5.0, 4.0), (4.4, 3.7)))
    x, y, z, w, e = HOLE
    M_["GiantTrunk"].solid((0, -5.25, NECK+.6), (5.6, 1.5, 1.6))       # the nape
    M_["GiantTrunk"].solid((x, y, (18.4+z)/2), (7.0, 6.6, z-18.4))
    for cx, cy, sx, sy in ((x-w/2-.55, -2.6, 1.1, 6.4), (x+w/2+.55, -2.6, 1.1, 6.4), (x, y-e/2-.75, w, 1.5), (x, y+e/2+.55, w, 1.1)):
        M_["GiantTrunk"].solid((cx, cy, (z+NECK)/2), (sx, sy, NECK-z))
    for s in (-1, 1):
        m = np.array([s, 1, 1])
        l += [bar(HIP*m, KNEE*m+(0, -.8 if s < 0 else .6, -.3 if s < 0 else .2), (4.9, 5.0), (4.2, 4.2))]
        l += within(lambda P, s=s: leg(P, s), (min(s*2.5, s*10.5), 6.6, 1.6), (max(s*2.5, s*10.5), 14.6, 14.4), 2, (1.6, 2.3, 3., 3.8, 4.8, 6., 7.8, 9.8, 12., 14.4))
        l += within(lambda P, s=s: leg(P, s), (min(s*2, s*12), 7, -1.4), (max(s*2, s*12), 20, 2.4), 1, (7, 9.4, 11.8, 13., 14.6))
        for i in (-1, 0, 1):       # each toe by itself: a foot goes between them
            c = FOOT*m+(i*1.6, 3.4, -.25)
            l += within(lambda P, c=c, i=i: np.minimum(limb(P, c, c+(i*.35, 2.4, -.1), (1.45, 1.9), (1.2, 1.4), .55), limb(P, c+(i*.35, 2.1, .1), c+(i*.6, 4., -.75), (.8, 1.05), (.18, .24), .12)), c-(1.8, 1.2, 1.4), c+(1.8, 4.2, 1.2), 1, (c[1]-.4, c[1]+1.1, c[1]+2.3, c[1]+4.))
    M_["GiantLegs"].solid((0, 4.95, LAP/2-.6), (8.2, 8.9, LAP+1.2))
    l += [bar((-3.95, 11.0, 13.85), (-5.7, 10.9, 8.0), (3.0, 1.75), (1.2, 1.3), (0, 1, 0)), bar(REST[0], REST[1], (3.2, 3.0), (2.6, 2.0)), bar(REST[1]+(0, -.4, 0), REST[1]+(-.2, 3.4, -.1), (3.0, 1.8), (4.0, 1.4)),
          bar(REST[1]+(-.2, 4.2, .2), REST[1]+(-.2, 4.6, -3.9), (4.8, 1.3), (4.6, .9), (0, 1, 0))]
    M_["GiantLegs"].solid((-6.6, 11.1, 13.4), (4.2, 2.3, 1.1))
    for (p, q, w), low in ((FLIGHTS[1], (4., 9.9)), (FLIGHTS[2], (10.5, 11.))):
        p, q = np.array(p), np.array(q)
        l.append([np.array([v[0]+s*w/2, v[1], z]) for v, z0 in ((p, low[0]), (q, low[1])) for s in (-1, 1) for z in (z0, v[2]-.05)])
    a += [bar(ELBOW+(-.2, .6, .0), ELBOW+(WRIST-ELBOW)*.18, (4.0, 3.6), (4.2, 4.), (0, 1, 0))]
    a += within(arm, (-16.6, 4.5, .4), (-5, 13.6, 13.6), 2, (.4, 1.8, 3.2, 5.2, 7.4, 9.6, 11.6, 13.6))
    for rows, lo, hi in ((a, (-10.9, -7.2, 14.2), (-3.4, 6.6, 19.6)), (t, (3.4, -7.2, 14.2), (10.9, .6, 19.6))):       # the shoulders, the finished one with the way along its arm
        G = [np.arange(u, v, .1) for u, v in zip(lo, hi)]
        F = whole(np.stack(np.meshgrid(*G, indexing="ij"), -1).reshape(-1, 3)).reshape([len(g) for g in G])
        for i in range(3):
            np.moveaxis(F, i, 0)[[0, -1]] = np.maximum(np.moveaxis(F, i, 0)[[0, -1]], .01)
        rows += collide.follow(F, G, tol=.12, limit=10)
    p, q, w = FLIGHTS[3]
    t.append([np.array([v[0], v[1]+s*w/2, z]) for v in (p, q) for s in (-1, 1) for z in (18., v[2]-.05)])
    x, y, _ = PALM
    M_["GiantArm"].solid((x+.2, y, -.2), (8.9, 8.7, 1.8))
    M_["GiantArm"].solid((x-4.6, y, 1.0), (1.4, 9.0, 1.8))
    for i in range(4):
        L = (.86, 1., 1.04, .9)[i]
        c = np.array([x-3.7, y-3.45+i*2.3, .5])
        a.append(bar(c+(-2.0*L, 0, .5), c+(-2.9*L, 0, 4.0*L), (1.8, 1.8), (1.5, 1.6), (0, 1, 0)))
        M_["GiantArm"].solid((x-5.2, c[1], .9), (2.6, 1.9, 2.2))
    c = np.array([x+1.4, y+4., .6])
    a.append(bar(c, c+(-2.4, 2.3, 4.), (2.1, 2.), (1.2, 1.2), (0, 1, 0)))
    for (x0, y0, z0, w0), (x1, y1, z1, w1) in zip(TAIL, TAIL[1:]):
        g.append(bar((x0, y0, z0*.4), (x1, y1, z1*.4), (w0*.95, z0*2.2), (w1*.95, z1*2.2)))
    for k, rows in H.items():
        for r in rows:
            M_[k].hull(r)


def palm_steps(M, R, block, tone):
    """Two stones up into the palm, on the side the fire is."""
    x, y, _ = PALM
    for k, z in ((0, .28), (1, .62)):
        block(M, (x-2.2, y+4.35, z-.7), (x-.2, y+5.35-k*.45, z), R, tone(R, .74, .95), show="nsewt")
        M.solid((x-1.2, y+4.85-k*.22, z-.35), (2.0, 1.0-k*.45, .7))


def lid(M, R, block, tone):
    """The kerb round the shaft at the giant's seat; its lid is a door of its own."""
    x, y = LID[:2]
    for s in (-1, 1):
        block(M, (x+s*.98-.33, y-1.3, -.5), (x+s*.98+.33, y+1.3, .42), R, tone(R, .6, .78), show="nsewt", mat="YsaSea")
        block(M, (x-.64, y+s*.98-.33, -.5), (x+.64, y+s*.98+.33, .42), R, tone(R, .6, .78), show="nst", mat="YsaSea")
        M.solid((x+s*.98, y, 0), (.66, 2.6, .84))
        M.solid((x, y+s*.98, 0), (1.3, .66, .84))
    M.quad("TsoIn_rubble", (x-.7, y-.7, .1), (x+.7, y-.7, .1), (x+.7, y+.7, .1), (x-.7, y+.7, .1), None, .2)


LID = (-4.4, -8.6, .34)
SHELF = (1.25, -1.05, HOLE[2]+.42)       # where the small find lies
VIEW = (.1, -2.7, HOLE[2])


def bed(x, y):
    """How high the giant's stone stands here."""
    z = np.arange(NECK+.1, 12, -.02)
    on = whole(np.stack([np.full(len(z), float(x)), np.full(len(z), float(y)), z], 1)) < 0
    return float(z[on.argmax()]) if on.any() else 0.


def rim(M, R, tone):
    """The top course of the open neck: thick stones shoulder to shoulder round the hole, each a little higher or lower than the next, so that no plate and no daylight shows."""
    x, y, _z, w, e = HOLE
    q = np.linspace(0, math.tau, 181)
    D = np.stack([np.cos(q), np.sin(q)], 1)
    S = np.arange(1.2, 5.5, .02)
    P = np.array([x, y])+D[:, None]*S[None, :, None]
    on = (trunk(np.concatenate([P.reshape(-1, 2), np.full((P.size//2, 1), NECK-.22)], 1)) < 0).reshape(P.shape[:2])
    far = S[on.shape[1]-1-on[:, ::-1].argmax(1)]+.02
    near = np.minimum((w/2-.03)/np.maximum(abs(D[:, 0]), 1e-6), (e/2-.03)/np.maximum(abs(D[:, 1]), 1e-6))
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(D*((far+near)/2)[:, None], axis=0).T))])
    n = 14
    cut = np.interp((np.arange(n)+.5+np.array([R.uniform(-.17, .17) for _ in range(n)]))/n*run[-1], run, q)
    corners = [math.atan2(b*e, a*w) % math.tau for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    at = lambda a, r: np.array([x, y])+np.array([math.cos(a), math.sin(a)])*np.interp(a % math.tau, q, r)
    for k in range(n):
        a, b = cut[k]+.008, (cut[k+1] if k < n-1 else cut[0]+math.tau)-.008
        inner = sorted([a, b]+[c+t for c in corners for t in (0, math.tau) if a+.06 < c+t < b-.06])
        F = np.array([at(t, far) for t in np.linspace(a, b, 4)]+[at(t, near) for t in inner[::-1]])
        h = NECK+R.uniform(.06, .20)
        mat = "YsaSea" if R.random() < .4 else "YsaStone"       # old stones kept, new ones set between them
        out = np.roll(F, -1, 0)-np.roll(F, 1, 0)
        norm = np.stack([out[:, 1], -out[:, 0]], 1)/np.linalg.norm(out, axis=1)[:, None]
        T = F-norm*.07
        c, off = tone(R, .74, .98), np.array([R.random(), R.random()])
        M.poly(mat, np.column_stack([T, np.full(len(T), h)]), T/4+off, c)
        for i in range(len(F)):
            j = (i+1) % len(F)
            u = np.linalg.norm(F[j]-F[i])/4
            A, B = (*F[i], h-.06), (*F[j], h-.06)
            up = [np.array([*norm[i]*.7, .7]), np.array([*norm[j]*.7, .7]), np.array([0, 0, 1.]), np.array([0, 0, 1.])]
            M.quad(mat, A, B, (*T[j], h), (*T[i], h), [off, off+(u, 0), off+(u, .02), off+(0, .02)], np.minimum(c*1.05, 1), up)
            M.quad(mat, (*F[i], NECK-.85), (*F[j], NECK-.85), B, A, [off+(0, -.24), off+(u, -.24), off+(u, 0), off], c*(.55 if i in (3, len(F)-1) else .9))


def toothing(M, R, block, tone):
    """Where the work stops: the stump's bare block ends, and the first stones of the neck's next course."""
    a, b = SHO, SHO+np.array([1.0, 2.9, -4.6])
    f = form.unit(b-a)
    s = form.unit(np.cross(f, (0, 1, 0)))
    q = np.cross(s, f)
    for i in range(3):
        for j in range(3):
            L = (.35, 1.15, .75)[(i*2+j) % 3]+R.uniform(-.08, .08)
            c = b+s*(i-1)*1.34+q*(j-1)*1.30+f*(L/2-.55)
            block(M, (-.655, -.635, -(L+.9)/2), (.655, .635, (L+.9)/2), R, tone(R, .8, 1.), turn=(np.stack([s, q, f], 1), c), show="nsewt" if f @ np.array([0, 0, 1]) > 9 else "nsewtb")
    x, y, _z, w, e = HOLE
    H = .74       # the next course is begun on the sound side, up against what still stands
    for cx, cy, up, sx, sy in ((2.64, .20, 0, 1.12, 1.20),):
        F = [bed(cx+i*sx*.4, cy+j*sy*.4) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        if max(F)-min(F) > .3 and not up:       # nothing level to stand on: no stone there
            continue
        z = NECK+H if up else min(F)
        block(M, (cx-sx/2+.01, cy-sy/2, z-.03), (cx+sx/2-.01, cy+sy/2, (z if up else NECK)+H-.01), R, tone(R, .78, 1.), wear=.05)
        M.solid((cx, cy, z+H/2), (sx, sy, H))
    for i in range(3):       # down into the neck, and its hidden shelf under the rim
        block(M, (-1.95, -3.1, _z-.1), (-1.95+.42*(3-i), -1.8, _z+.31*(i+1)), R, tone(R, .7, .9), show="nset")
        M.solid((-1.95+.21*(3-i), -2.45, _z+.155*(i+1)), (.42*(3-i), 1.3, .31*(i+1)))
    for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):       # behind the joints of the rim, so that no crack shows the sky
        p, q = [np.array([x+i*(w/2+.16), y+j*(e/2+.16), 0]) for i, j in ((ax, ay), (bx, by))]
        for m, n in ((p, q), (q, p)):
            tops = [min(bed(*(k[:2]+(x-k[0], y-k[1])/np.hypot(x-k[0], y-k[1])*-.1)), NECK)-.25 for k in (m, n)]
            M.quad(SEA, m+(0, 0, _z-.3), n+(0, 0, _z-.3), n+(0, 0, max(tops[1], _z)), m+(0, 0, max(tops[0], _z)), None, .3)
    M.quad(SEA, (x-w/2-.3, y-e/2-.3, _z-.09), (x+w/2+.3, y-e/2-.3, _z-.09), (x+w/2+.3, y+e/2+.3, _z-.09), (x-w/2-.3, y+e/2+.3, _z-.09), None, .3)
    M.quad("TsoIn_rubble", (x-w/2, y-e/2, _z+.004), (x+w/2, y-e/2, _z+.004), (x+w/2, y+e/2, _z+.004), (x-w/2, y+e/2, _z+.004), None, .5)
    block(M, (.6, y+e/2-.62, _z), (x+w/2+.02, y+e/2+.02, _z+.42), R, tone(R, .7, .85), show="wst")
